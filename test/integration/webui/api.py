from os import environ
from sys import exit as sys_exit
from time import sleep, time

from requests import Session

from config import BASE_URL

API_URL = f'{BASE_URL}/api'
API_KEY = environ.get('AW_API_KEY', '')

EXEC_STATUS_ACTIVE = ['Waiting', 'Starting', 'Running', 'Stopping', 'Retry']

api = Session()
api.headers['X-Api-Key'] = API_KEY
api.headers['accept'] = 'application/json'


def api_request(location: str, method: str = 'get', data: dict = None):
    url = f'{API_URL}/{location}'

    res = None
    if method == 'get':
        res = api.get(url)
    elif method == 'post':
        res = api.post(url=url, data=data)
    elif method == 'put':
        res = api.put(url=url, data=data)
    elif method == 'delete':
        res = api.delete(url)
    else:
        print(f'ERROR: Unsupported method: {method}')
        sys_exit(1)

    if res is None:
        print('ERROR: Empty response')
        sys_exit(1)

    return res


def api_request_ok(location: str, method: str = 'get', data: dict = None) -> dict:
    print(f' > API {method.upper()} {location}')
    res = api_request(location, method, data)
    if not res.ok:
        print(f'ERROR: API {method.upper()} {location} => {res.status_code}: {res.content}')
        sys_exit(1)
    return res.json()


def wait_execution_running(job_id: int, timeout: int = 60) -> dict:
    start = time()
    while time() - start < timeout:
        data = api_request_ok(f'job/{job_id}?executions=true')
        executions = data.get('executions', [])
        if executions and executions[0]['status_name'] == 'Running':
            return executions[0]
        sleep(1)
    raise TimeoutError(f'Job {job_id} did not reach "Running" within {timeout}s')


def wait_execution_finished(job_id: int, exec_count: int = 1, timeout: int = 120) -> dict:
    start = time()
    while time() - start < timeout:
        data = api_request_ok(f'job/{job_id}?executions=true')
        executions = data.get('executions', [])
        if len(executions) >= exec_count:
            e = executions[0]
            if e['status_name'] not in EXEC_STATUS_ACTIVE:
                return e
        sleep(1)
    raise TimeoutError(f'Job {job_id} did not finish within {timeout}s')


def count_executions(job_id: int) -> int:
    data = api_request_ok(f'job/{job_id}?executions=true')
    return len(data.get('executions', []))


def seed_data() -> dict:
    path_play = environ.get('AW_PATH_PLAY', '/play')

    print('SEEDING TEST DATA')

    cred_user = api_request_ok('credentials/user', 'post', {
        'name': 'e2e-user-creds', 'connect_user': 'root', 'become_user': 'root',
        'become_pass': 'superSecret', 'vault_pass': 'myVaultPass',
    })
    cred_shared = api_request_ok('credentials/shared', 'post', {
        'name': 'e2e-shared-creds', 'connect_user': 'svc', 'vault_id': 'e2e',
    })
    repo_static = api_request_ok('repository', 'post', {
        'name': 'e2e-static-repo', 'rtype': 1, 'static_path': path_play,
    })
    job = api_request_ok('job', 'post', {
        'name': 'e2e-job', 'playbook_file': 'play1.yml', 'inventory_file': 'inv/empty.yml',
    })
    perm = api_request_ok('permission', 'post', {'name': 'e2e-perm', 'jobs_all': True})
    alert_global = api_request_ok('alert/global', 'post', {'name': 'e2e-global-alert'})

    return {
        'cred_user': cred_user['id'],
        'cred_shared': cred_shared['id'],
        'repo_static': repo_static['id'],
        'job': job['id'],
        'perm': perm['id'],
        'alert_global': alert_global['id'],
    }


def seed_execution_jobs() -> dict:
    print('SEEDING EXECUTION TEST JOBS')

    def add(name: str, payload: dict) -> int:
        payload = {'playbook_file': 'play1.yml', 'inventory_file': 'inv/empty.yml', **payload}
        return api_request_ok('job', 'post', {**payload, 'name': name})['id']

    ids = {
        'basic': add('e2e-exec-basic', {}),
        'options': add('e2e-exec-options', {
            'execution_prompts_json': (
                '{"fields": ["limit", "mode_check", "mode_diff", "tags", "tags_skip", '
                '"environment_vars", "cmd_args", "verbosity", "comment", "extra_vars"], "vars": []}'
            ),
        }),
        'limit_req': add('e2e-exec-limit-req', {
            'execution_prompts_json': '{"fields": ["limit", "limit_req"], "vars": []}',
        }),
        'extra_vars': add('e2e-exec-extra-vars', {
            'execution_prompts_json': '{"fields": ["extra_vars"], "vars": []}',
        }),
        'var_prompt': add('e2e-exec-var-prompt', {
            'execution_prompts_json': (
                '{"fields": [], "vars": [{"name": "Env", "varName": "env", "kind": "text", '
                '"required": true, "regex": "^(dev|prod)$", "choices": [], "defaultChoice": null}]}'
            ),
        }),
        'stop': add('e2e-exec-stop', {'extra_vars': '{"test": "run3"}'}),
        'fail': add('e2e-exec-fail', {'extra_vars': '{"test": "run4"}'}),
    }

    return ids
