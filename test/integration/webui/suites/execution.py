from time import sleep

from config import BASE_URL
from api import (
    count_executions, wait_execution_running, wait_execution_finished,
)
from driver import (
    DRIVER, open_route, wait_for_clickable, click_on, write_field, select_option,
    set_checkbox, find, set_current_test,
)
from helpers import assert_page_clean


def _open_jobs_tab():
    open_route('jobs')


def _open_exec_prompt(job_id: int):
    click_on(f'jobs-btn-exec-{job_id}')
    wait_for_clickable('jobs-btn-exec-start')


def _start_execution():
    click_on('jobs-btn-exec-start')


def _assert_no_execution(job_id: int):
    assert count_executions(job_id) == 0, f'Job {job_id} should not have been executed'


def _field(job_id: int, name: str) -> str:
    return f'job_prompt_{job_id}_{name}'


def test_execution_basic(ids: dict):
    set_current_test('execution.basic')
    job_id = ids['basic']
    _open_jobs_tab()

    # minimal execution prompt: only start/close + jump-to-logs toggle
    _open_exec_prompt(job_id)
    assert find('jobs-btn-exec-start') is not None
    find(_field(job_id, 'jump_to_logs'))
    _start_execution()

    execution = wait_execution_finished(job_id)
    assert execution['status_name'] == 'Finished', execution
    assert execution['failed'] is False, execution


def test_execution_options(ids: dict):
    set_current_test('execution.options')
    job_id = ids['options']
    _open_jobs_tab()
    _open_exec_prompt(job_id)

    # every configured execution-prompt field should be rendered
    for name in ['limit', 'mode_check', 'mode_diff', 'tags', 'tags_skip',
                 'env_vars', 'cmd_args', 'verb', 'cmt', 'extra_vars']:
        assert find(_field(job_id, name)) is not None, f'Missing execution field: {name}'

    # fill in different options
    write_field(_field(job_id, 'limit'), 'srv1')
    set_checkbox(_field(job_id, 'mode_check'), True)
    set_checkbox(_field(job_id, 'mode_diff'), True)
    write_field(_field(job_id, 'tags'), 'myTag')
    write_field(_field(job_id, 'tags_skip'), 'skipTag')
    write_field(_field(job_id, 'env_vars'), 'MY=1,SUPER=2')
    write_field(_field(job_id, 'cmd_args'), '--forks 5')
    select_option(_field(job_id, 'verb'), '2')
    write_field(_field(job_id, 'cmt'), 'My Comment')
    write_field(_field(job_id, 'extra_vars'), '{"service":"apache2"}')

    _start_execution()
    execution = wait_execution_finished(job_id)

    assert execution['comment'] == 'My Comment', execution
    command = execution['command'] or ''
    for expected in ['--check', '--diff', '--limit', 'srv1', '--tags', 'myTag',
                     '--skip-tags', 'skipTag', '--forks 5', 'apache2', '-vv']:
        assert expected in command, f"Missing '{expected}' in command: {command}"


def test_execution_limit_required(ids: dict):
    set_current_test('execution.limit-required')
    job_id = ids['limit_req']
    _open_jobs_tab()
    _open_exec_prompt(job_id)

    # starting without a required limit must be rejected client-side
    _start_execution()
    sleep(1)
    assert find('jobs-btn-exec-start') is not None, 'Modal should stay open (required limit missing)'
    _assert_no_execution(job_id)

    # filling the limit allows execution
    write_field(_field(job_id, 'limit'), 'srv1')
    _start_execution()
    wait_execution_finished(job_id)


def test_execution_extra_vars_validation(ids: dict):
    set_current_test('execution.extra-vars-validation')
    job_id = ids['extra_vars']
    _open_jobs_tab()
    _open_exec_prompt(job_id)

    # invalid JSON
    write_field(_field(job_id, 'extra_vars'), 'not-valid-json')
    _start_execution()
    sleep(1)
    assert find('jobs-btn-exec-start') is not None, 'Modal should stay open (invalid extra-vars)'
    _assert_no_execution(job_id)

    # valid JSON
    write_field(_field(job_id, 'extra_vars'), '{"service":"nginx"}')
    _start_execution()
    execution = wait_execution_finished(job_id)
    assert 'nginx' in (execution['command'] or ''), execution


def test_execution_prompt_var(ids: dict):
    set_current_test('execution.prompt-var')
    job_id = ids['var_prompt']
    _open_jobs_tab()
    _open_exec_prompt(job_id)

    var_field = _field(job_id, 'var_0')

    # required var missing
    _start_execution()
    sleep(1)
    assert find('jobs-btn-exec-start') is not None, 'Modal should stay open (required var missing)'
    _assert_no_execution(job_id)

    # regex mismatch
    write_field(var_field, 'staging')
    _start_execution()
    sleep(1)
    assert find('jobs-btn-exec-start') is not None, 'Modal should stay open (regex mismatch)'
    _assert_no_execution(job_id)

    # valid value
    write_field(var_field, 'prod')
    _start_execution()
    execution = wait_execution_finished(job_id)
    assert 'prod' in (execution['command'] or ''), execution


def test_execution_stop(ids: dict):
    set_current_test('execution.stop')
    job_id = ids['stop']
    _open_jobs_tab()
    _open_exec_prompt(job_id)
    _start_execution()

    wait_execution_running(job_id)
    wait_for_clickable(f'jobs-btn-stop-{job_id}')
    click_on(f'jobs-btn-stop-{job_id}')

    execution = wait_execution_finished(job_id)
    assert execution['status_name'] in ['Stopped', 'Failed'], execution


def test_execution_failure_and_logs(ids: dict):
    set_current_test('execution.failure-and-logs')
    job_id = ids['fail']
    _open_jobs_tab()
    _open_exec_prompt(job_id)
    _start_execution()

    execution = wait_execution_finished(job_id)
    assert execution['failed'] is True, execution
    assert execution['status_name'] == 'Failed', execution

    test_logs_view(job_id, execution['id'], 'e2e-exec-fail')


def test_execution_stop_from_logs(ids: dict):
    set_current_test('execution.stop-from-logs')
    job_id = ids['stop']
    _open_jobs_tab()
    _open_exec_prompt(job_id)
    _start_execution()

    execution = wait_execution_running(job_id)
    exec_id = execution['id']

    # open the log-detail modal of the running execution and stop it from there
    open_route('logs')
    click_on(f'logs-job-{job_id}', kind='cls')
    wait_for_clickable(f'logs-job-{job_id}-{exec_id}-show')
    click_on(f'logs-job-{job_id}-{exec_id}-show')

    wait_for_clickable('logs-btn-stop')
    click_on('logs-btn-stop')

    e = wait_execution_finished(job_id, exec_count=2)
    assert e['status_name'] in ['Stopped', 'Failed'], e


def test_logs_view(job_id: int, exec_id: int, job_name: str):
    set_current_test('execution.logs-view')
    open_route('logs')

    # expand the job accordion and open the execution log modal
    click_on(f'logs-job-{job_id}', kind='cls')
    wait_for_clickable(f'logs-job-{job_id}-{exec_id}-show')
    click_on(f'logs-job-{job_id}-{exec_id}-show')

    assert find('logs-btn-close') is not None, 'Logs modal did not open'
    sleep(1)
    # the modal should actually show content (job name in the heading)
    assert job_name in DRIVER.page_source, f'Log modal did not show job {job_name!r}'
    assert_page_clean(f'{BASE_URL}/ui#logs', sub=True)
    click_on('logs-btn-close')
