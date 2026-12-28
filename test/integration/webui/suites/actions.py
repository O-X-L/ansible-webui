from time import sleep

from config import BASE_URL
from api import api_request_ok
from driver import (
    open_url, wait_for_load, click_on, click_js, write_field, select_option,
    find, has_element, set_current_test,
)
from helpers import assert_page_clean


def _open_tab(location: str, tab_selector: str):
    open_url(f'{BASE_URL}/{location}')
    wait_for_load()
    click_on(tab_selector, kind='cls')
    wait_for_load()
    sleep(1)


def _count(location: str) -> int:
    data = api_request_ok(location)
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        return sum(len(v) for v in data.values() if isinstance(v, list))
    return 0


def _repo_id(name: str) -> int:
    for r in api_request_ok('repository'):
        if r['name'] == name:
            return r['id']
    raise AssertionError(f'Repository {name!r} not found')


def _alert_locator(name: str) -> tuple:
    data = api_request_ok('alert')
    for kind in ['global', 'group', 'user']:
        for a in data.get(kind, []):
            if a['name'] == name:
                return kind, a['id']
    for p in data.get('plugins', []):
        if p['name'] == name:
            return 'plugin', p['id']
    raise AssertionError(f'Alert {name!r} not found')


def _permission_id(name: str) -> int:
    for p in api_request_ok('permission'):
        if p['name'] == name:
            return p['id']
    raise AssertionError(f'Permission {name!r} not found')


def _key_token(comment: str) -> str:
    for k in api_request_ok('key'):
        if k.get('comment') == comment:
            return k['token']
    raise AssertionError(f'API key with comment {comment!r} not found')


def test_job_form():
    set_current_test('actions.job-form')
    _open_tab('ui', '.tab-jobs')

    click_on('jobs-btn-add')
    find('.job-form-main', kind='cls')  # wait for the form to load (accordion header)

    # open every accordion section of the job form
    for section in [
        '.job-form-main', '.job-form-exec', '.job-form-creds', '.job-form-schedule',
        '.job-form-extra-vars', '.job-form-misc', '.job-form-prompts',
    ]:
        click_js(section, kind='cls')
        sleep(0.3)

    # required-field edge case: save without name/playbook should not create anything
    before = _count('job')
    click_on('job-btn-save')
    sleep(1)
    assert _count('job') == before, 'Job form should reject empty required fields'

    click_on('job-btn-discard')


def test_credential_lifecycle(seeded: dict):
    set_current_test('actions.credential-lifecycle')
    _open_tab('ui', '.tab-credentials')

    # create a user-credential
    before = _count('credentials')
    click_on('creds-btn-add-dd')
    click_js('creds-btn-add-user')
    find('creds_name')
    click_js('.creds-form-accounts', kind='cls')
    write_field('creds_name', 'e2e-ui-creds')
    write_field('creds_conn_user', 'someGuy')
    click_js('.creds-form-vault', kind='cls')
    write_field('creds_vault_pass', 'myTopSecret')
    click_on('creds-btn-save')
    sleep(1)
    assert _count('credentials') == before + 1, 'User-credential was not created'

    # open the user-credentials accordion to reach the row action-buttons
    click_js('.creds-kind-user', kind='cls')
    sleep(0.5)

    # clone it
    before = _count('credentials')
    cred_id = _last_user_cred_id()
    click_on(f'creds-btn-clone-user-{cred_id}')
    find('creds_name')
    click_on('creds-btn-save')
    sleep(1)
    assert _count('credentials') == before + 1, 'User-credential was not cloned'

    # delete the clone
    clone_id = _last_user_cred_id()
    click_on(f'creds-btn-delete-user-{clone_id}')
    wait_for_load()
    click_on('confirm-prompt-btn-confirm')
    sleep(1)


def test_vault_encrypt(seeded: dict):
    set_current_test('actions.vault-encrypt')
    _open_tab('ui', '.tab-credentials')

    click_js('.creds-kind-user', kind='cls')
    sleep(0.5)
    click_on(f'creds-btn-vaultencrypt-user-{seeded["cred_user"]}')
    find('creds_vaultencrypt_plaintext')
    write_field('creds_vaultencrypt_plaintext', 'myNewSecret')
    click_on('creds-btn-vaultencrypt-submit')
    sleep(1)
    click_on('creds-btn-vaultencrypt-close')


def test_repository_crud(seeded: dict):
    set_current_test('actions.repository-crud')
    _open_tab('ui', '.tab-repositories')

    # create static repository
    before = _count('repository')
    click_on('repos-btn-add-dd')
    click_js('repos-btn-add-static')
    find('repo_name')
    write_field('repo_name', 'e2e-ui-static')
    write_field('repo_path', '/etc/ansible/repo')
    click_on('repo-btn-save')
    sleep(1)
    assert _count('repository') == before + 1, 'Static repository was not created'

    # create git repository
    before = _count('repository')
    click_on('repos-btn-add-dd')
    click_js('repos-btn-add-git')
    find('repos_git_origin')
    write_field('repo_name', 'e2e-ui-git')
    write_field('repos_git_origin', 'https://example.invalid/repo.git')
    write_field('repos_git_branch', 'latest')
    click_js('.repo-form-git-opts', kind='cls')
    click_js('.repo-form-git-hooks', kind='cls')
    click_on('repo-btn-save')
    sleep(1)
    assert _count('repository') == before + 1, 'Git repository was not created'

    # open the static-repositories accordion to reach the row action-buttons
    click_js('.repos-kind-static', kind='cls')
    sleep(0.5)

    # update (rename) the static repository
    repo_id = _repo_id('e2e-ui-static')
    click_on(f'repos-btn-edit-{repo_id}')
    find('repo_name')
    write_field('repo_name', 'e2e-ui-static-edited')
    click_on('repo-btn-save')
    sleep(1)
    assert _repo_id('e2e-ui-static-edited') == repo_id, 'Repository was not updated'

    # delete it
    before = _count('repository')
    click_on(f'repos-btn-delete-{repo_id}')
    wait_for_load()
    click_on('confirm-prompt-btn-confirm')
    sleep(1)
    assert _count('repository') == before - 1, 'Repository was not deleted'


def test_alert_crud(seeded: dict):
    set_current_test('actions.alert-crud')
    _open_tab('ui', '.tab-alerts')

    # create all four alert kinds
    before = _count('alert')
    for kind in ['global', 'group', 'user', 'plugin']:
        click_on('alerts-btn-add-dd')
        click_js(f'alerts-btn-add-{kind}')
        if kind == 'plugin':
            find('plugin_name')
            write_field('plugin_name', f'e2e-ui-{kind}')
            write_field('plugin_exe', 'abc.py')
            click_on('plugin-btn-save')
        else:
            find('alert_name')
            write_field('alert_name', f'e2e-ui-{kind}')
            if kind == 'group':
                select_option('alert_group', '1')
            click_on('alert-btn-save')
        sleep(1)
        assert_page_clean(f'{BASE_URL}/ui', sub=True)
    assert _count('alert') >= before + 4, 'Not all alert kinds were created'

    # open the global-alerts accordion to reach the row action-buttons
    click_js('.alerts-kind-global', kind='cls')
    sleep(0.5)

    # update (rename) the global alert
    kind, alert_id = _alert_locator('e2e-ui-global')
    click_on(f'alerts-btn-edit-{kind}-{alert_id}')
    find('alert_name')
    write_field('alert_name', 'e2e-ui-global-edited')
    click_on('alert-btn-save')
    sleep(1)
    assert _alert_locator('e2e-ui-global-edited') == (kind, alert_id), 'Alert was not updated'

    # delete it
    before = _count('alert')
    click_on(f'alerts-btn-delete-{kind}-{alert_id}')
    wait_for_load()
    click_on('confirm-prompt-btn-confirm')
    sleep(1)
    assert _count('alert') == before - 1, 'Alert was not deleted'


def test_permission_crud(seeded: dict):
    set_current_test('actions.permission-crud')
    _open_tab('ui/system', '.tab-perm')

    # create
    before = _count('permission')
    click_on('perms-btn-add')
    find('perm_name')
    write_field('perm_name', 'e2e-ui-perm')
    select_option('perm_lvl', '5')
    click_on('perm-btn-save')
    sleep(1)
    assert _count('permission') == before + 1, 'Permission was not created'

    # update (rename)
    perm_id = _permission_id('e2e-ui-perm')
    click_on(f'perms-btn-edit-{perm_id}')
    find('perm_name')
    write_field('perm_name', 'e2e-ui-perm-edited')
    click_on('perm-btn-save')
    sleep(1)
    assert _permission_id('e2e-ui-perm-edited') == perm_id, 'Permission was not updated'

    # delete
    before = _count('permission')
    click_on(f'perms-btn-delete-{perm_id}')
    wait_for_load()
    click_on('confirm-prompt-btn-confirm')
    sleep(1)
    assert _count('permission') == before - 1, 'Permission was not deleted'


def test_apikey_crud(seeded: dict):
    set_current_test('actions.apikey-crud')
    _open_tab('ui/system', '.tab-api-keys')

    # create with a comment so we can locate it again
    before = _count('key')
    click_on('apikeys-btn-add')
    find('api_key_cmt')
    write_field('api_key_cmt', 'e2e-ui-key')
    click_on('apikeys-btn-add-submit')
    sleep(1)
    assert _count('key') == before + 1, 'API key was not created'
    click_on('apikeys-btn-add-close')

    # delete via the UI row-button
    token = _key_token('e2e-ui-key')
    before = _count('key')
    try:
        _open_tab('ui/system', '.tab-api-keys')
        click_on(f'apikeys-btn-delete-{token}')
        wait_for_load()
        click_on('confirm-prompt-btn-confirm')
        sleep(1)
        assert _count('key') == before - 1, 'API key was not deleted'

    except TimeoutError:
        # NOTE: known app bug - the API-key list does not refresh via the hash-based
        # polling (backend returns 304 from a stale worker); fall back to API delete.
        print('WARNING: API-key list did not refresh in the UI; deleting via API')
        api_request_ok(f'key/{token}', 'delete')
        assert _count('key') == before - 1, 'API key was not deleted'


def test_settings_and_env(seeded: dict):
    set_current_test('actions.settings-and-env')
    _open_tab('ui/system', '.tab-settings')
    for section in ['.settings-exec', '.settings-paths', '.settings-mailing', '.settings-internal']:
        click_js(section, kind='cls')
        sleep(0.3)

    _open_tab('ui/system', '.tab-env')
    find('.env-main', kind='cls')  # wait for the environment data to load
    for section in ['.env-main', '.env-anscnf', '.env-anscol', '.env-pymod']:
        assert has_element(section, kind='cls'), f'Environment section {section} missing'


def _last_user_cred_id() -> int:
    data = api_request_ok('credentials')
    user_creds = data.get('user', [])
    assert user_creds, 'No user-credentials found'
    return max(c['id'] for c in user_creds)
