from types import SimpleNamespace
from unittest.mock import Mock


def _recap_line(stats: str) -> str:
    from oxl_ansible_executor.config import SELECTOR_STATS_RECAP_BEGIN, SELECTOR_STATS_RECAP_END
    return f"{SELECTOR_STATS_RECAP_BEGIN}{stats}{SELECTOR_STATS_RECAP_END}"


# --- _build_valid_stats ---

def test_build_valid_stats_empty_and_invalid():
    from aw.execute.executor_ansible_runner import _build_valid_stats

    assert _build_valid_stats(None) == {}
    assert _build_valid_stats([]) == {}
    assert _build_valid_stats('not-a-dict') == {}


def test_build_valid_stats_filters_and_defaults():
    from aw.execute.executor_ansible_runner import _build_valid_stats

    raw = {
        'host1': {'ok': 3, 'changed': 1, 'failures': 0, 'unreachable': 0, 'skipped': 2, 'rescued': 0, 'ignored': 0},
        # all-zero -> should be dropped
        'host2': {'ok': 0, 'changed': 0, 'unreachable': 0, 'failures': 0, 'skipped': 0, 'rescued': 0, 'ignored': 0},
        # non-dict -> should be dropped
        'host3': 'not-a-dict',
    }
    result = _build_valid_stats(raw)

    assert set(result.keys()) == {'host1'}
    assert result['host1']['ok'] == 3
    assert result['host1']['changed'] == 1
    assert result['host1']['skipped'] == 2


def test_build_valid_stats_fills_missing_categories():
    from aw.execute.executor_ansible_runner import _build_valid_stats

    result = _build_valid_stats({'host1': {'ok': 1}})

    assert result['host1']['failures'] == 0
    assert result['host1']['unreachable'] == 0
    assert result['host1']['changed'] == 0
    assert result['host1']['skipped'] == 0
    assert result['host1']['rescued'] == 0
    assert result['host1']['ignored'] == 0


# --- _extract_stats_from_log ---

def test_extract_stats_from_log(tmp_path):
    from aw.execute.executor_ansible_runner import _extract_stats_from_log

    log_file = tmp_path / 'stdout.log'
    stats = '{"localhost": {"ok": 1, "failures": 0, "unreachable": 0, "changed": 0, "skipped": 0, "rescued": 0, "ignored": 0}}'
    log_file.write_text(f"PLAY RECAP\n{_recap_line(stats)}\n")

    result = _extract_stats_from_log(log_file)
    assert result['localhost']['ok'] == 1


def test_extract_stats_from_log_no_file(tmp_path):
    from aw.execute.executor_ansible_runner import _extract_stats_from_log

    assert _extract_stats_from_log(tmp_path / 'missing.log') == {}


def test_extract_stats_from_log_no_recap(tmp_path):
    from aw.execute.executor_ansible_runner import _extract_stats_from_log

    log_file = tmp_path / 'stdout.log'
    log_file.write_text('some output without recap\n')
    assert _extract_stats_from_log(log_file) == {}


def test_extract_stats_from_log_invalid_json(tmp_path):
    from aw.execute.executor_ansible_runner import _extract_stats_from_log

    log_file = tmp_path / 'stdout.log'
    log_file.write_text(f"{_recap_line('not-json')}\n")
    assert _extract_stats_from_log(log_file) == {}


def test_extract_stats_from_log_uses_last_recap(tmp_path):
    from aw.execute.executor_ansible_runner import _extract_stats_from_log

    log_file = tmp_path / 'stdout.log'
    first = '{"h1": {"ok": 1, "failures": 0, "unreachable": 0, "changed": 0, "skipped": 0, "rescued": 0, "ignored": 0}}'
    last = '{"h2": {"ok": 9, "failures": 0, "unreachable": 0, "changed": 0, "skipped": 0, "rescued": 0, "ignored": 0}}'
    log_file.write_text(f"{_recap_line(first)}\n{_recap_line(last)}\n")

    result = _extract_stats_from_log(log_file)
    assert set(result.keys()) == {'h2'}
    assert result['h2']['ok'] == 9


# --- _clean_stats_from_log ---

def test_clean_stats_from_log(tmp_path):
    from aw.execute.executor_ansible_runner import _clean_stats_from_log
    from oxl_ansible_executor.config import SELECTOR_STATS_RECAP_BEGIN

    log_file = tmp_path / 'stdout.log'
    stats = '{"localhost": {"ok": 1, "failures": 0, "unreachable": 0, "changed": 0, "skipped": 0, "rescued": 0, "ignored": 0}}'
    log_file.write_text(f"PLAY RECAP\n{_recap_line(stats)}\nother line\n")

    _clean_stats_from_log(log_file)

    content = log_file.read_text()
    assert SELECTOR_STATS_RECAP_BEGIN not in content
    assert 'PLAY RECAP' in content
    assert 'other line' in content


def test_clean_stats_from_log_no_file(tmp_path):
    from aw.execute.executor_ansible_runner import _clean_stats_from_log

    # should not raise
    _clean_stats_from_log(tmp_path / 'missing.log')


# --- _build_env ---

def test_build_env_defaults():
    from aw.execute.executor_ansible_runner import _build_env, _get_callback_plugin_path
    from ansible_runner.utils import get_callback_dir
    from oxl_ansible_executor.config import CALLBACK_PLUGIN_STATS_RECAP

    runner_env = {
        'ANSIBLE_STDOUT_CALLBACK': 'awx_display',
        'ANSIBLE_CALLBACK_PLUGINS': get_callback_dir(),
    }
    env = _build_env(runner_env)

    assert env['ANSIBLE_STDOUT_CALLBACK'] == 'default'
    callback_paths = env['ANSIBLE_CALLBACK_PLUGINS'].split(':')
    assert get_callback_dir() not in callback_paths
    assert _get_callback_plugin_path() in callback_paths
    assert CALLBACK_PLUGIN_STATS_RECAP in env['ANSIBLE_CALLBACKS_ENABLED'].split(',')


def test_build_env_keeps_original_stdout_callback():
    from aw.execute.executor_ansible_runner import _build_env

    env = _build_env({'ORIGINAL_STDOUT_CALLBACK': 'yaml', 'ANSIBLE_STDOUT_CALLBACK': 'awx_display'})
    assert env['ANSIBLE_STDOUT_CALLBACK'] == 'yaml'


def test_build_env_appends_to_existing_callbacks():
    from aw.execute.executor_ansible_runner import _build_env
    from oxl_ansible_executor.config import CALLBACK_PLUGIN_STATS_RECAP

    env = _build_env({'ANSIBLE_CALLBACKS_ENABLED': 'oxl_executor_stats_live'})
    enabled = env['ANSIBLE_CALLBACKS_ENABLED'].split(',')
    assert 'oxl_executor_stats_live' in enabled
    assert CALLBACK_PLUGIN_STATS_RECAP in enabled


def test_build_env_strips_secret_env_vars():
    from aw.execute.executor_ansible_runner import _build_env

    env = _build_env({'AW_SECRET': 'topsecret', 'AW_DB_PWD': 'dbpass', 'KEEP_ME': '1'})

    assert 'AW_SECRET' not in env
    assert 'AW_DB_PWD' not in env
    assert env['KEEP_ME'] == '1'


def test_get_callback_plugin_path():
    from pathlib import Path
    from aw.execute.executor_ansible_runner import _get_callback_plugin_path

    path = _get_callback_plugin_path()
    assert path.endswith('callback')
    assert (Path(path) / 'oxl_executor_stats_recap.py').is_file()


# --- _commandline_arguments ---

def test_commandline_arguments():
    from aw.execute.executor_ansible_runner import _commandline_arguments

    job = SimpleNamespace(mode_check=False, mode_diff=True)
    execution = SimpleNamespace(mode_check=True, mode_diff=False)
    creds = SimpleNamespace(become_user='root', connect_user='admin')
    secret_pipes = {
        'become_pass': '/run/.become',
        'connect_pass': '/run/.connect',
        'vault_pass': '/run/.vault',
    }

    args = _commandline_arguments(job, execution, creds, '/tmp/known_hosts', secret_pipes)

    assert '--check' in args
    assert '--diff' in args
    assert '--become-pass-file /run/.become' in args
    assert '--become-user root' in args
    assert '--conn-pass-file /run/.connect' in args
    assert '--user admin' in args
    assert '--vault-pass-file /run/.vault' in args
    assert any('UserKnownHostsFile=/tmp/known_hosts' in arg for arg in args)


def test_commandline_arguments_no_creds():
    from aw.execute.executor_ansible_runner import _commandline_arguments

    job = SimpleNamespace(mode_check=False, mode_diff=False)
    execution = SimpleNamespace(mode_check=False, mode_diff=False)
    secret_pipes = {'become_pass': None, 'connect_pass': None, 'vault_pass': None}

    args = _commandline_arguments(job, execution, None, None, secret_pipes)

    assert args == []


def test_commandline_arguments_no_password_pipes():
    from aw.execute.executor_ansible_runner import _commandline_arguments

    job = SimpleNamespace(mode_check=False, mode_diff=False)
    execution = SimpleNamespace(mode_check=False, mode_diff=False)
    creds = SimpleNamespace(become_user='root', connect_user=None)
    secret_pipes = {'become_pass': None, 'connect_pass': None, 'vault_pass': None}

    args = _commandline_arguments(job, execution, creds, None, secret_pipes)

    assert '--become-user root' in args
    assert '--become-pass-file' not in ' '.join(args)
    assert '--user' not in ' '.join(args)
    assert '--vault-pass-file' not in ' '.join(args)


def test_commandline_arguments_roundtrip_via_shlex(tmp_path):
    from shlex import split as shlex_split
    from aw.execute.executor_ansible_runner import _commandline_arguments

    job = SimpleNamespace(mode_check=False, mode_diff=False)
    execution = SimpleNamespace(mode_check=False, mode_diff=False)
    creds = SimpleNamespace(become_user='root', connect_user='admin with space')
    known_hosts = str(tmp_path / 'known hosts')
    secret_pipes = {
        'become_pass': str(tmp_path / ".pass'with'quote"),
        'connect_pass': str(tmp_path / '.normal'),
        'vault_pass': str(tmp_path / '.vault"quote'),
    }

    args = _commandline_arguments(job, execution, creds, known_hosts, secret_pipes)
    tokens = shlex_split(' '.join(args))  # must not raise

    idx = tokens.index('--become-pass-file')
    assert tokens[idx + 1] == str(tmp_path / ".pass'with'quote")

    idx = tokens.index('--vault-pass-file')
    assert tokens[idx + 1] == str(tmp_path / '.vault"quote')

    idx = tokens.index('--user')
    assert tokens[idx + 1] == 'admin with space'

    idx = tokens.index('-e')
    assert tokens[idx + 1] == f'ansible_ssh_extra_args="-o UserKnownHostsFile={known_hosts}"'


# --- _build_secret_pipes ---

def test_build_secret_pipes_no_creds(tmp_path):
    from aw.execute.executor_ansible_runner import _build_secret_pipes

    pipes = _build_secret_pipes(None, tmp_path)
    assert pipes == {'connect_pass': None, 'become_pass': None, 'vault_pass': None}


def test_build_secret_pipes_creates_read_once_fifos(tmp_path):
    from aw.execute.executor_ansible_runner import _build_secret_pipes

    creds = SimpleNamespace(connect_pass='cpass', become_pass='bpass', vault_pass='vpass')
    pipes = _build_secret_pipes(creds, tmp_path)

    for key, secret in [('connect_pass', 'cpass'), ('become_pass', 'bpass'), ('vault_pass', 'vpass')]:
        pipe = pipes[key]
        assert pipe is not None
        assert pipe.exists()
        assert not pipe.is_file()  # is a FIFO, not a regular file
        with open(pipe, 'r', encoding='utf-8') as f:
            assert f.read() == secret


# --- _process_control_loop ---

def test_process_control_loop_finished_immediately():
    from aw.execute.executor_ansible_runner import _process_control_loop

    process = Mock()
    process.finished = True
    execution = SimpleNamespace(is_stopping=False)

    canceled, timed_out = _process_control_loop(execution, process, timeout_sec=3600)

    assert (canceled, timed_out) == (False, False)
    process.wait_until_finished.assert_called_once()
    process.send_signal.assert_not_called()


def test_process_control_loop_cancel(monkeypatch):
    from signal import SIGINT, SIGKILL, SIGTERM
    from aw.execute import executor_ansible_runner as m

    process = Mock()
    process.finished = False
    execution = SimpleNamespace(is_stopping=True)

    times = iter([0.0, 1.1])  # time_start=0, then now=1.1 -> triggers stop-check
    monkeypatch.setattr(m, 'time', lambda: next(times))
    monkeypatch.setattr(m, 'sleep', lambda _: None)

    canceled, timed_out = m._process_control_loop(execution, process, timeout_sec=3600)

    assert (canceled, timed_out) == (True, False)
    assert [call.args[0] for call in process.send_signal.call_args_list] == [SIGINT, SIGKILL, SIGTERM]
    process.wait_until_finished.assert_called_once()


def test_process_control_loop_timeout(monkeypatch):
    from signal import SIGINT, SIGKILL, SIGTERM
    from aw.execute import executor_ansible_runner as m

    process = Mock()
    process.finished = False
    execution = SimpleNamespace(is_stopping=False)

    times = iter([0.0, 100.0])  # time_start=0, then now=100 > timeout 10
    monkeypatch.setattr(m, 'time', lambda: next(times))
    monkeypatch.setattr(m, 'sleep', lambda _: None)

    canceled, timed_out = m._process_control_loop(execution, process, timeout_sec=10)

    assert (canceled, timed_out) == (False, True)
    assert [call.args[0] for call in process.send_signal.call_args_list] == [SIGINT, SIGKILL, SIGTERM]
    process.wait_until_finished.assert_called_once()
