from os import environ
from sys import exit as sys_exit

from requests import Session, get

# pylint: disable=R0801

BASE_URL = 'http://127.0.0.1:8000'
PREFIX = '/aw'
API_KEY = environ['AW_API_KEY']

api = Session()
api.headers['X-Api-Key'] = API_KEY
api.headers['accept'] = 'application/json'


def _fail(msg: str):
    print(f'GOT ERROR: {msg}')
    sys_exit(1)


def test_api():
    print(f'TESTING GET {BASE_URL}{PREFIX}/api/credentials')
    response = api.get(f'{BASE_URL}{PREFIX}/api/credentials', timeout=5)
    if not response.ok:
        _fail(f'API not reachable under prefix: {response.status_code} {response.content}')


def test_login_page():
    url = f'{BASE_URL}{PREFIX}/a/login/'
    print(f'TESTING GET {url}')
    response = get(url, allow_redirects=False, timeout=5)
    if response.status_code != 200:
        _fail(f'Login page not reachable under prefix: {response.status_code}')

    if f'{PREFIX}/static/' not in response.text:
        _fail('Login page does not reference the prefixed static path')


def test_ui_redirect():
    url = f'{BASE_URL}{PREFIX}/ui'
    print(f'TESTING GET {url}')
    response = get(url, allow_redirects=False, timeout=5)
    if response.status_code != 302:
        _fail(f'UI did not redirect to login: {response.status_code}')

    location = response.headers.get('Location', '')
    if not location.startswith(f'{PREFIX}/a/login/'):
        _fail(f'UI redirect target is not prefixed: {location}')


def test_redirect_without_prefix():
    for path in ['/ui', '/_admin/']:
        url = f'{BASE_URL}{path}'
        print(f'TESTING GET {url} (without prefix)')
        response = get(url, allow_redirects=False, timeout=5)
        if response.status_code != 301:
            _fail(f'Request without prefix did not return 301: {path} ({response.status_code})')

        location = response.headers.get('Location', '')
        if not location.startswith(f'{PREFIX}{path}'):
            _fail(f'Redirect target is not prefixed: {location}')


def main():
    test_api()
    test_login_page()
    test_ui_redirect()
    test_redirect_without_prefix()
    print('SUB-LOCATION TEST PASSED')


if __name__ == '__main__':
    main()
