# Migration plan: re-add the official `ansible-runner` as a compatible executor on Python >= 3.13

Status: draft (for review — no code changed yet)

---

## 1. Problem statement

Running a playbook through the **`ansible-runner`** executor on Python >= 3.13 fails with:

```
OSError: [Errno 9] Bad file descriptor
```

The error is raised inside `ptyprocess.PtyProcess.spawn()` (`ptyprocess.py:336`) and is
reported by the child process after it fails to `exec`. The full chain is:

```
ansible_runner.Runner.run()          # runner.py
  -> pexpect.spawn(...)              # ansible-runner spawns ansible-playbook via pexpect
    -> pty.fork() -> os.forkpty()    # pexpect/ptyprocess allocate a PTY + fork
      -> os.execvpe(...) -> EBADF    # child is left with a broken fd state
```

### Root cause (established)

1. The webui runs every job in a background thread (`Workload(Thread)` in
   `src/oxl_ansible_webui/aw/execute/threader.py`). So `pexpect.spawn()` → `pty.fork()` →
   `os.forkpty()` is invoked **from a non-main thread in a multi-threaded process**.
2. Python 3.13 reworked `os.fork()`/`os.forkpty()` (the new "stop-the-world" machinery,
   `PyOS_BeforeFork` → `_PyEval_StopTheWorldAll` in `Modules/posixmodule.c`). This path did
   not exist in 3.12 and is what trips up the old, unmaintained `ptyprocess 0.7.0` fork code.
3. **The symlinked log files are a red herring.** We reproduced the exact `_runner_logs`
   symlink logic on 3.13 glibc and it runs fine. The earlier "works in alpine" result was
   because that test was single-threaded, not because of musl.

### Why ansible-runner itself is unaffected

`ansible-runner` has no upstream fix and is not itself broken — the breakage is exclusively
in the `pexpect`/`ptyprocess` *fork* path, which `ansible-runner` uses by default
(`runner_mode="pexpect"`), even when there are no interactive prompts to answer (pexpect is
also how it streams stdout).

---

## 2. Goal & non-goals

### Goal

Re-enable `ansible-runner` as a supported execution framework on Python >= 3.13, while keeping:

- live stdout/stderr streaming to the job log files,
- user-initiated job cancellation,
- secrets kept off disk (read-once FIFOs, same as `oxl-ansible-executor`),
- per-host playbook stats in the job result.

### Non-goals (explicitly out of scope for now)

- Containerized execution for the `ansible-runner` executor (current code already has
  `# todo: containerization support`; the `oxl-ansible-executor` executor remains the
  containerized option).
- Fixing/upstreaming a CPython or pexpect/ptyprocess patch.

---

## 3. Chosen approach

**Keep `ansible-runner` for command + environment generation (`RunnerConfig.prepare()`),
but stop using `Runner.run()` (pexpect). Execute the generated command ourselves with the
same subprocess layer already used by the `oxl-ansible-executor`, passing secrets as
read-once FIFO files and implementing cancellation with signals.**

This keeps the "official ansible-runner" integration (its battle-tested
`generate_ansible_command()` logic — inventory, limit, tags, extra-vars, cmdline, env,
callback-plugin setup) while sidestepping the broken pexpect fork entirely.

### What this looks like functionally

```
executor_ansible_runner()
  1. Build RunnerConfig (as today, minus passwords/ssh_key kwargs)
  2. Create read-once FIFOs for each secret (ssh_key, connect_pass, become_pass, vault_pass)
  3. Append --conn-pass-file/--become-pass-file/--vault-pass-file to cmdline
     (and wrap the ssh key with ssh-agent, like oxl-ansible-executor)
  4. runner_cfg.prepare()  -> runner_cfg.command + runner_cfg.env
  5. Execute runner_cfg.command via Process(...)  (subprocess.Popen)
       - stdout/stderr -> log files (live streaming, no symlinks)
       - env = runner_cfg.env (secret env-vars stripped)
       - control loop for timeout + cancellation (signals)
  6. Parse recap stats -> JobExecutionResult
```

### Rejected alternatives

| Alternative | Why rejected |
|---|---|
| Middle-worker subprocess running `Runner.run()` (pexpect) | More moving parts; needs a worker process + secret IPC; user prefers no worker. |
| `Runner.run()` with `runner_mode="subprocess"` | Loses user-initiated cancellation (no `cancel_callback` path in subprocess mode); streaming only via `output_fd`/`error_fd`. |
| Patch/fork ansible-runner | Maintenance burden on a vendored copy. |

---

## 4. Implementation steps

### Step 1 — Extract a reusable secret-FIFO helper

The read-once pipe logic already exists in
`oxl_ansible_executor/runner_execution.py` (`_get_secret_pipe_or_none`, `_create_secret_pipe`,
`_write_secret_to_pipe`). Extract an equivalent helper into the webui codebase so both
executors share it, e.g.:

- `src/oxl_ansible_webui/aw/execute/secret_pipe.py`
  - `create_secret_pipe(secret: str, run_dir: Path) -> Path`
  - uses `os.mkfifo(path, mode=0o600)` + a background writer thread that opens the FIFO,
    writes the secret, then removes the node (mirror of `_write_secret_to_pipe`).
  - `cleanup_secret_pipe(path)` → `overwrite_and_delete_file`.

Rationale: identical semantics to what `oxl-ansible-executor` already relies on, kept in the
webui so the ansible-runner executor doesn't need to reach into the other library's internals.

### Step 2 — Rework credential handling in `executor_ansible_runner.py`

Replace the pexpect-oriented helpers:

- `_get_credentials_args` (currently returns `{'ssh_key': str, 'passwords': {regex: value}}`)
  → produce FIFO paths instead.
- `_commandline_arguments` (currently appends `--ask-become-pass`, `--ask-pass`,
  `--ask-vault-pass`) → append file-based flags:
  - `--conn-pass-file <fifo>` (only if `connect_pass` is set)
  - `--become-pass-file <fifo>` (only if `become_pass` is set)
  - `--vault-pass-file <fifo>` (only if `vault_pass` is set)
  - keep `--user`, `--become-user`, `--vault-id`, `--check`, `--diff`, extra-vars as today.

For the SSH key: reuse the ssh-agent wrap pattern from
`oxl_ansible_executor/runner_executor_command.py:wrap_cmd_in_ssh_agent`, i.e.

```
['ssh-agent', 'sh', '-c', 'ssh-add <key_fifo> && <original command>']
```

Do **not** use `--private-key <fifo>`: ansible/ssh reads the key once per connection, and a
FIFO can only be read once — hence the ssh-agent (single read) wrap.

Note: the FIFO flags are plain strings, so they can be appended to the existing `cmdline`
string (which `RunnerConfig` `shlex.split`s). FIFO paths live under `run_dir`
(`config['path_run']` equivalent / `private_data_dir`), which is a controlled path with no
spaces.

### Step 3 — Generate command/env, but don't call `Runner.run()`

Keep `RunnerConfig(...)` construction and `runner_cfg.prepare()`. This yields:

- `runner_cfg.command` — the full `ansible-playbook` argv (including our FIFO flags),
- `runner_cfg.env` — the prepared env (callback plugins, `awx_display`,
  `AWX_ISOLATED_DATA_DIR`, fact-cache, etc.).

Change: remove the `passwords=` and `ssh_key=` kwargs from `RunnerConfig` (they are the
pexpect inputs). The `cmdline` now carries the secret-file flags from Step 2.

### Step 4 — Execute with the existing subprocess layer

Replace `runner = Runner(config=...); runner.run()` with an execution using
`oxl_ansible_executor.utils.subps.Process` (or a copy of that small class), configured with:

- `cmd = runner_cfg.command`
- `cwd = project_dir`
- `env = runner_cfg.env`, `env_inherit=False`, `env_remove=AW_ENV_VARS_SECRET`
  (do not leak webui secrets such as `secret`/`db_pwd` into the ansible env)
- `file_stdout = log_files['stdout']`, `file_stderr = log_files['stderr']` → **live streaming,
  and the `_runner_logs` symlink hack can be deleted**.
- `timeout_sec = config['run_timeout']`

Add a control loop (copy the pattern from `oxl_ansible_executor/runner_executor_base.py`
`_process_control_loop` / `_send_signal_to_ansible`):

- poll the process; on `execution.is_stopping` → send `SIGINT`, wait, then `SIGKILL`, then
  `SIGTERM` (mirror of the oxl executor's graceful-shutdown sequence),
- enforce `run_timeout`.

This replaces the current `cancel_callback`-based cancellation (which only exists in the
pexpect branch).

### Step 5 — Stats via the recap callback

`Runner.run()` provided `runner.stats`; without it we need stats from elsewhere. Reuse the
recap stats callback already used by the oxl executor
(`oxl_ansible_executor_plugins` → `CALLBACK_PLUGIN_STATS_RECAP = 'oxl_executor_stats_recap'`):

- Add the recap plugin path to `ANSIBLE_CALLBACK_PLUGINS` and `oxl_executor_stats_recap` to
  `ANSIBLE_CALLBACKS_ENABLED` (same as `ExecutorBase._enable_stats_plugins`).
- Parse the recap block (`SELECTOR_STATS_RECAP_BEGIN/END`) into per-host stats.

This unifies the two executors' `_parse_run_result`/`_run_stats` (they become effectively
identical). `awx_display` remains the stdout callback (via `runner_cfg.env`) so log output
formatting is unchanged.

### Step 6 — Cleanup & result parsing

- Remove FIFO nodes (`cleanup_secret_pipe`) after execution.
- Remove `_runner_logs` (symlinks) and the `overwrite_and_delete_file(... env/passwords)`,
  `... env/ssh_key` calls (those files are no longer produced by this path).
- `_parse_run_result`: keep `rc` / `canceled` / `timed_out` handling; swap `runner.stats`
  for the parsed recap stats.

### Step 7 — Config / executor selection (no changes needed)

The executor switch already exists (`config['ansible_executor']`, `ANSIBLE_EXECUTOR_OFFICIAL`
/ `ANSIBLE_EXECUTOR_OXL` in `aw/model/system.py`, selected in `aw/execute/play.py`). The
`ansible-runner (official)` choice simply now runs through the new execution path.

---

## 5. Testing & CI

- Re-enable the commented-out CI matrix entries in `.github/workflows/test_job_execution.yml`
  (currently `# ansible-runner / python_version: '3.13'` and `'3.14'` are disabled).
- Add a minimal **multi-threaded** reproduction test (fork/exec via the executor from a
  `threading.Thread` with an active main thread) so the regression is pinned down in CI
  rather than only via full integration tests.
- Verify existing integration suites still pass for the `ansible-runner` executor:
  - `test_1_simple.py`, `test_2_params.py`, `test_3_credentials.py`,
    `test_4_repositories.py`, `test_5_cancel_execution.py` (cancellation is the key one to
    re-validate after the control-loop change).
- Verify secrets are not present on disk as regular files after a run (only FIFOs, and they
  are removed afterward).

---

## 6. Risks & open decisions

1. **Stats source.** Confirmed approach is the recap callback (consistent with the oxl
   executor). Open question: keep `awx_display` as the stdout callback (recommended) or
   switch to default ansible output.
2. **Cancellation propagation through the ssh-agent wrapper.** With
   `ssh-agent sh -c "ssh-add <fifo> && ansible-playbook ..."`, the direct child is
   `ssh-agent`; signaling it may not forward cleanly to `ansible-playbook`. The oxl executor
   already uses this pattern and its cancel test passes, but this should be explicitly
   re-validated for the ansible-runner command shape.
3. **Reuse vs. copy of `Process`.** Prefer extracting/copying the small `Process` class into
   the webui to avoid a hard dependency on `oxl_ansible_executor.utils` internals.
4. **Env leaking.** Ensure `env_inherit=False` + `env_remove=AW_ENV_VARS_SECRET` so the
   spawned `ansible-playbook` does not receive webui secrets via environment.
5. **`--vault-pass-file` multiple reads.** If a project uses multiple vaults/ids, ansible may
   read the vault password more than once; a single FIFO is read-once. Track as a follow-up
   if multi-vault-id jobs are in scope (the oxl executor has the same limitation today).

---

## 7. Rollout

1. Land the executor changes behind the existing `ansible_executor` setting (default stays
   `ansible-runner (official)`).
2. Re-enable 3.13/3.14 CI for `ansible-runner`; run the full job-execution matrix.
3. Keep `oxl-ansible-executor` as the documented fallback; update
   `docs/` (ansible-executor page) and `CHANGELOG.md`.
4. Bump `requires-python`/classifiers if `pyproject.toml` still blocks `>=3.13`
   (currently `>=3.11,<3.13`).
