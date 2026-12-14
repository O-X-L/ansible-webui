from types import SimpleNamespace
from unittest.mock import Mock


def _workload(once=True, manager=None, execution=None):
    from aw.execute.threader import Workload
    job = SimpleNamespace(id=1, name='job1', schedule='* * * * *', enabled=True)
    return Workload(job=job, manager=manager, name='test-thread', execution=execution, once=once)


def test_retry_or_stop_once_stops_immediately(monkeypatch):
    from aw.execute import threader as t

    monkeypatch.setattr(t, 'log', Mock())

    w = _workload(once=True)
    w.stop = Mock()

    w._retry_or_stop()

    w.stop.assert_called_once()
    assert w.exec_errors == 0


def test_retry_or_stop_scheduled_bounded_retry(monkeypatch):
    from aw.execute import threader as t

    monkeypatch.setattr(t, 'log', Mock())

    w = _workload(once=False)
    w.stop = Mock()
    w.run = Mock()

    w._retry_or_stop()
    w._retry_or_stop()

    assert w.exec_errors == 2
    assert w.run.call_count == 2
    w.run.assert_called_with(error=True)
    w.stop.assert_not_called()

    w._retry_or_stop()

    assert w.exec_errors == 3
    w.stop.assert_called_once()
    assert w.run.call_count == 2


def test_run_operational_error_closes_connection(monkeypatch):
    from django.db.utils import OperationalError
    from aw.execute import threader as t

    w = _workload(once=True)
    w.run_playbook = Mock(side_effect=OperationalError('db down'))
    w._retry_or_stop = Mock()
    conn = Mock()
    monkeypatch.setattr(t, 'connection', conn)
    monkeypatch.setattr(t, 'close_old_db_connections', Mock())
    monkeypatch.setattr(t, 'log', Mock())

    w.run()

    t.close_old_db_connections.assert_called_once()
    w._retry_or_stop.assert_called_once()
    conn.close.assert_called_once()


def test_run_generic_error_retries_without_closing_db(monkeypatch):
    from aw.execute import threader as t

    w = _workload(once=True)
    w.run_playbook = Mock(side_effect=RuntimeError('boom'))
    w._retry_or_stop = Mock()
    conn = Mock()
    close_old = Mock()
    monkeypatch.setattr(t, 'connection', conn)
    monkeypatch.setattr(t, 'close_old_db_connections', close_old)
    monkeypatch.setattr(t, 'log', Mock())

    w.run()

    w._retry_or_stop.assert_called_once()
    close_old.assert_not_called()
    conn.close.assert_called_once()


def test_run_config_error_increments_counter(monkeypatch):
    from aw.execute import threader as t
    from aw.utils.handlers import AnsibleConfigError

    w = _workload(once=True)
    w.run_playbook = Mock(side_effect=AnsibleConfigError('bad config'))
    w.stop = Mock()
    monkeypatch.setattr(t, 'connection', Mock())
    monkeypatch.setattr(t, 'close_old_db_connections', Mock())
    monkeypatch.setattr(t, 'log', Mock())

    w.run()

    assert w.config_invalid == 1
    w.stop.assert_called_once()


def test_connection_closed_on_success(monkeypatch):
    from aw.execute import threader as t

    w = _workload(once=True)
    w.manager = SimpleNamespace(threads=[w])
    w.run_playbook = Mock()
    w.stop = Mock()
    conn = Mock()
    monkeypatch.setattr(t, 'connection', conn)
    monkeypatch.setattr(t, 'log', Mock())

    w.run()

    conn.close.assert_called_once()
    w.stop.assert_called_once()
    assert w not in w.manager.threads


def test_exec_errors_reset_after_successful_run(monkeypatch):
    from aw.execute import threader as t

    w = _workload(once=False)
    w.exec_errors = 5
    w.run_playbook = Mock()
    monkeypatch.setattr(t, 'get_next_cron_execution_sec', Mock(side_effect=[0, -1]))
    monkeypatch.setattr(t, 'get_next_cron_execution_str', Mock(return_value='soon'))
    monkeypatch.setattr(t, 'log', Mock())
    monkeypatch.setattr(t, 'connection', Mock())

    w.run()

    assert w.exec_errors == 0
