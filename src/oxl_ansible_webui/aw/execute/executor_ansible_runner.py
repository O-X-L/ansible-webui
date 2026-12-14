from pathlib import Path
from time import sleep, time
from signal import SIGINT, SIGKILL, SIGTERM
from json import loads as json_loads, JSONDecodeError
from importlib.util import find_spec
from shlex import quote as shlex_quote

# see: https://ansible.readthedocs.io/projects/runner/en/latest/intro/
from ansible_runner import RunnerConfig
from ansible_runner.utils import get_callback_dir

from oxl_ansible_executor.utils.subps import Process, ProcessArgs
from oxl_ansible_executor.config import SELECTOR_STATS_RECAP_BEGIN, SELECTOR_STATS_RECAP_END, \
    CALLBACK_PLUGIN_STATS_RECAP, ENV_ANSIBLE_CALLBACK_PLUGINS, ENV_ANSIBLE_CALLBACKS_ENABLED

from aw.config.main import config
from aw.config.environment import AW_ENV_VARS, AW_ENV_VARS_SECRET
from aw.utils.deployment import deployment_dev
from aw.execute.util import update_status
from aw.execute.secret_pipe import create_secret_pipe, cleanup_secret_pipe
from aw.model.job_credential import BaseJobCredentials
from aw.execute.play_util import log_save_ansible_command
from aw.utils.db_handler import close_old_db_connections
from aw.utils.util import datetime_w_tz, is_set
from aw.utils.filesystem import write_file_0640
from aw.model.job import Job, JobExecution, JobExecutionResult, JobExecutionResultHost
from aw.model.base import JOB_EXEC_STATUS_FAILED, JOB_EXEC_STATUS_SUCCESS, JOB_EXEC_STATUS_STOPPED

ANSIBLE_STATS_CATEGORIES = ['ok', 'changed', 'unreachable', 'failures', 'skipped', 'rescued', 'ignored']


# NOTE: ansible-runner in "subprocess" mode cannot handle live-log-streaming to file-descriptors &
#   using its internal stats-collection-plugin at the same time.
#   That's why '_build_valid_stats', '_extract_stats_from_log' & '_build_env' are used for handling it the same way
#   the "oxl-ansible-executor" stats-collection-plugin does.
def _build_valid_stats(raw_stats: dict) -> dict:
    valid_stats = {}
    if not isinstance(raw_stats, dict):
        return valid_stats

    for host, host_stats in raw_stats.items():
        if not isinstance(host, str) or not isinstance(host_stats, dict):
            continue

        any_valid = False
        valid_host_stats = {}
        for category in ANSIBLE_STATS_CATEGORIES:
            value = host_stats.get(category, 0)
            valid_host_stats[category] = value
            if value != 0:
                any_valid = True

        if any_valid:
            valid_stats[host] = valid_host_stats

    return valid_stats


def _extract_stats_from_log(log_file: (str, Path)) -> dict:
    try:
        with open(log_file, 'r', encoding='utf-8') as file:
            content = file.read()

    except (FileNotFoundError, OSError):
        return {}

    last_begin = content.rfind(SELECTOR_STATS_RECAP_BEGIN)
    if last_begin == -1:
        return {}

    after_begin = content[last_begin + len(SELECTOR_STATS_RECAP_BEGIN):]
    last_end = after_begin.find(SELECTOR_STATS_RECAP_END)
    if last_end == -1:
        return {}

    stats_json = after_begin[:last_end]
    try:
        raw_stats = json_loads(stats_json)

    except JSONDecodeError:
        return {}

    return _build_valid_stats(raw_stats)


def _clean_stats_from_log(log_file: (str, Path)) -> None:
    try:
        with open(log_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()

    except (FileNotFoundError, OSError):
        return

    cleaned_lines = [
        line for line in lines
        if not line.startswith(SELECTOR_STATS_RECAP_BEGIN)
    ]
    if len(cleaned_lines) == len(lines):
        return

    with open(log_file, 'w', encoding='utf-8') as file:
        file.writelines(cleaned_lines)


def _run_stats(pb_stats: dict, db_result: JobExecutionResult) -> bool:
    any_task_failed = False

    for host, host_stats in pb_stats.items():
        result_host = JobExecutionResultHost(hostname=host)

        result_host.tasks_ok = host_stats['ok']
        result_host.tasks_changed = host_stats['changed']
        result_host.unreachable = host_stats['unreachable'] > 0
        result_host.tasks_failed = host_stats['failures']
        result_host.tasks_skipped = host_stats['skipped']
        result_host.tasks_rescued = host_stats['rescued']
        result_host.tasks_ignored = host_stats['ignored']

        if result_host.unreachable:
            any_task_failed = True

        elif result_host.tasks_failed > 0:
            any_task_failed = True

        result_host.result = db_result
        close_old_db_connections()
        result_host.save()

    return any_task_failed


def _parse_run_result(
        execution: JobExecution, db_result: JobExecutionResult, stats: dict,
        rc: int, canceled: bool, timed_out: bool,
):
    db_result.time_fin = datetime_w_tz()
    close_old_db_connections()
    db_result.save()

    any_task_failed = False
    if len(stats) > 0:
        any_task_failed = _run_stats(pb_stats=stats, db_result=db_result)

    final_status = JOB_EXEC_STATUS_SUCCESS
    if execution.is_stopping or canceled:
        final_status = JOB_EXEC_STATUS_STOPPED

    elif rc != 0 or timed_out or any_task_failed:
        db_result.failed = True
        final_status = JOB_EXEC_STATUS_FAILED

    update_status(execution, status=final_status)


def _build_secret_pipes(creds: BaseJobCredentials, path_run: (Path, str)) -> dict:
    pipes = {
        'connect_pass': None,
        'become_pass': None,
        'vault_pass': None,
    }

    if not is_set(creds):
        return pipes

    if is_set(creds.connect_pass):
        pipes['connect_pass'] = create_secret_pipe(secret=creds.connect_pass, run_dir=path_run)

    if is_set(creds.become_pass):
        pipes['become_pass'] = create_secret_pipe(secret=creds.become_pass, run_dir=path_run)

    if is_set(creds.vault_pass):
        pipes['vault_pass'] = create_secret_pipe(secret=creds.vault_pass, run_dir=path_run)

    return pipes


# NOTE: sadly, the ansible-runner does not have any config-attributes for these options :'(
def _commandline_arguments(
        job: Job, execution: JobExecution, creds: BaseJobCredentials,
        ssh_known_hosts_file: (None, str, Path), secret_pipes: dict,
) -> list[str]:
    cmd_arguments = []
    if execution.mode_check or job.mode_check:
        cmd_arguments.append('--check')

    if execution.mode_diff or job.mode_diff:
        cmd_arguments.append('--diff')

    if ssh_known_hosts_file is not None:
        extra_var = f'ansible_ssh_extra_args="-o UserKnownHostsFile={ssh_known_hosts_file}"'
        cmd_arguments.append(f'-e {shlex_quote(extra_var)}')

    if is_set(creds):
        if secret_pipes['become_pass'] is not None:
            cmd_arguments.append(f'--become-pass-file {shlex_quote(str(secret_pipes["become_pass"]))}')

        if is_set(creds.become_user):
            cmd_arguments.append(f'--become-user {shlex_quote(creds.become_user)}')

        if secret_pipes['connect_pass'] is not None:
            cmd_arguments.append(f'--conn-pass-file {shlex_quote(str(secret_pipes["connect_pass"]))}')

        if is_set(creds.connect_user):
            cmd_arguments.append(f'--user {shlex_quote(creds.connect_user)}')

        if secret_pipes['vault_pass'] is not None:
            cmd_arguments.append(f'--vault-pass-file {shlex_quote(str(secret_pipes["vault_pass"]))}')

    return cmd_arguments


def _get_callback_plugin_path() -> str:
    # cannot 'import oxl_ansible_executor_plugins' here: its __init__ does a fragile
    # 'from __script__ import ..' that collides with our own top-level '__script__' module
    spec = find_spec('oxl_ansible_executor_plugins')
    if spec is None or not spec.submodule_search_locations:
        raise ImportError('Package "oxl-ansible-executor-plugins" is not installed')

    return str(Path(spec.submodule_search_locations[0]) / 'callback')


def _build_env(runner_env: dict) -> dict:
    env = dict(runner_env)

    # we don't use ansible-runner's event-processing (Runner.run()) => the 'awx_display'
    # stdout-callback (and its plugin-path) would only write base64-event-tokens into our logs
    env['ANSIBLE_STDOUT_CALLBACK'] = env.get('ORIGINAL_STDOUT_CALLBACK') or 'default'

    # add the recap-stats callback (same plugin as the oxl-ansible-executor)
    callback_paths = []
    if env.get(ENV_ANSIBLE_CALLBACK_PLUGINS):
        callback_paths = env[ENV_ANSIBLE_CALLBACK_PLUGINS].split(':')

    # remove ansible-runner's callback-dir (contains 'awx_display')
    callback_paths = [p for p in callback_paths if p and p != get_callback_dir()]

    path_callback = _get_callback_plugin_path()
    if path_callback not in callback_paths:
        callback_paths.append(path_callback)

    env[ENV_ANSIBLE_CALLBACK_PLUGINS] = ':'.join(callback_paths)

    callbacks_enabled = []
    if env.get(ENV_ANSIBLE_CALLBACKS_ENABLED):
        callbacks_enabled = env[ENV_ANSIBLE_CALLBACKS_ENABLED].split(',')

    if CALLBACK_PLUGIN_STATS_RECAP not in callbacks_enabled:
        callbacks_enabled.append(CALLBACK_PLUGIN_STATS_RECAP)

    env[ENV_ANSIBLE_CALLBACKS_ENABLED] = ','.join(callbacks_enabled)

    # do not leak webui-secrets to the ansible-process
    secret_env_keys = set()
    for config_key in AW_ENV_VARS_SECRET:
        for env_key in AW_ENV_VARS.get(config_key, []):
            secret_env_keys.add(env_key)

    for env_key in secret_env_keys:
        env.pop(env_key, None)

    return env


# see also: https://github.com/O-X-L/ansible-executor/blob/latest/src/oxl_ansible_executor/runner_executor_base.py
# NOTE: ansible-runner in "subprocess" mode does not supply any cancellation logic
def _process_control_loop(execution: JobExecution, process: Process, timeout_sec: int) -> tuple[bool, bool]:
    canceled = False
    timed_out = False
    time_start = time()
    last_stop_check = time_start

    while not process.finished:
        sleep(0.1)

        now = time()
        if now - last_stop_check >= 1:
            last_stop_check = now
            if execution.is_stopping:
                canceled = True
                break

        if now - time_start > timeout_sec:
            timed_out = True
            break

    if canceled or timed_out:
        # try to end ansible 'gracefully'
        process.send_signal(SIGINT)
        sleep(5)

        if not process.finished:
            process.send_signal(SIGKILL)
            sleep(2)

        if not process.finished:
            process.send_signal(SIGTERM)

    process.wait_until_finished()
    return canceled, timed_out


# pylint: disable=R0914
def executor_ansible_runner(
        job: Job, execution: (JobExecution, None), result: JobExecutionResult, creds: BaseJobCredentials,
        log_files: dict, ssh_known_hosts_file: (None, str, Path),
        executor_kwargs: dict,
):
    path_run = executor_kwargs['private_data_dir']

    # secrets are passed as read-once FIFOs (see the oxl-ansible-executor)
    secret_pipes = _build_secret_pipes(creds=creds, path_run=path_run)

    try:
        cmdline = list(executor_kwargs.get('cmdline') or [])
        cmdline.extend(_commandline_arguments(
            job=job,
            execution=execution,
            creds=creds,
            ssh_known_hosts_file=ssh_known_hosts_file,
            secret_pipes=secret_pipes,
        ))
        executor_kwargs['cmdline'] = ' '.join(cmdline) if len(cmdline) > 0 else None

        runner_cfg = RunnerConfig(
            # user config
            project_dir=executor_kwargs['project_dir'],
            playbook=executor_kwargs['playbook'],
            inventory=executor_kwargs['inventory'],
            ## native ansible-runner ssh-key handling: writes a read-once FIFO + wraps the command via ssh-agent
            ssh_key=creds.ssh_key if is_set(creds) and is_set(creds.ssh_key) else None,
            limit=executor_kwargs['limit'],
            tags=executor_kwargs['tags'],
            skip_tags=executor_kwargs['skip_tags'],
            verbosity=executor_kwargs['verbosity'],
            envvars=executor_kwargs['envvars'],
            ## contains check-mode, diff-mode, extra-vars, ssh-known-hosts-file, users & password-files, vault-id
            cmdline=executor_kwargs['cmdline'],
            extravars=executor_kwargs['extra_vars'],
            # system-relevant
            private_data_dir=path_run,
            timeout=config['run_timeout'],
            quiet=True,
            # todo: containerization support
        )
        runner_cfg.prepare()

        command = runner_cfg.command
        command_str = ' '.join(command)
        log_save_ansible_command(job=job, execution=execution, command=command_str)

        env = _build_env(runner_env=runner_cfg.env)

        # create empty log-files before they are used as process-output
        for log_file in [log_files['stdout'], log_files['stderr']]:
            write_file_0640(file=log_file, content='')

        process = Process(cmd=command, args=ProcessArgs(
            cwd=executor_kwargs['project_dir'],
            env=env,
            env_inherit=False,
            file_stdout=log_files['stdout'],
            file_stderr=log_files['stderr'],
        ))
        process.start()

        update_status(execution, status='Running')

        canceled, timed_out = _process_control_loop(
            execution=execution,
            process=process,
            timeout_sec=config['run_timeout'],
        )

        rc = process.result.rc
        process.close()

        stats = _extract_stats_from_log(log_file=log_files['stdout'])
        if not (deployment_dev() or config['debug']):
            # keep the stats-section in the log while debug is on (same as the oxl-ansible-executor)
            _clean_stats_from_log(log_file=log_files['stdout'])

        _parse_run_result(
            execution=execution,
            db_result=result,
            stats=stats,
            rc=rc,
            canceled=canceled,
            timed_out=timed_out,
        )

    finally:
        # NOTE: IDE might flag this as unreachable as it does not know for sure that "_process_control_loop" will exit
        for secret_pipe in secret_pipes.values():
            cleanup_secret_pipe(secret_pipe)
