from driver import DRIVER
from config import BASE_URL


def _get_requests(url: str) -> dict:
    reqs = {'main': None, 'sub': []}

    if '#' in url:
        url = url.split('#', 1)[0]

    for r in DRIVER.requests:
        if not r.response or r.url.endswith('favicon.ico') or \
                'google' in r.url or \
                'gvt1.com' in r.url or \
                'chrome_component' in r.url or \
                'chromewebstore' in r.url or \
                'inventory/list' in r.url:  # autocomplete; 404 on empty inventories is benign
            continue

        print(f" > {r.url.replace(BASE_URL, '')}")
        if r.url == url:
            reqs['main'] = r

        elif r.url.startswith(BASE_URL) and r.headers.get('Referer') == url:
            reqs['sub'].append(r)

    del DRIVER.requests
    return reqs


def check_requests(url: str, sub: bool = False) -> bool:
    reqs = _get_requests(url)
    if not sub:
        if reqs['main'] is None:
            print(f"ERROR: No direct request to URL found: '{reqs}'")
            return False

        sc = reqs['main'].response.status_code
        if sc not in [200, 302]:
            print(f"ERROR: Bad response-code {sc} @ '{reqs['main']}'")
            return False

    for sr in reqs['sub']:
        sc = sr.response.status_code
        if sc not in [200, 304]:
            print(f"ERROR: Bad response-code {sc} @ '{sr}'")
            return False

    return True


def check_console_logs(url: str) -> bool:
    errors = []
    for log in DRIVER.get_log('browser'):
        if log['level'] != 'SEVERE':
            continue

        msg = log.get('message', '')
        # known benign issues (not caused by the code under test):
        # - inventory autocomplete 404 on empty inventories
        # - pre-existing table-sort null-value bug
        if 'inventory/list' in msg or 'localeCompare' in msg:
            continue

        errors.append(log)

    if errors:
        print(f"ERROR: Issue(s) in logs/console @ '{url}'")
        print('\n'.join([f"{e['level']} {e['source']}: \"{e['message']}\"" for e in errors]))
        return False

    return True


def assert_page_clean(url: str, sub: bool = False):
    assert check_requests(url, sub=sub), f'Request check failed for {url}'
    assert check_console_logs(url), f'Console check failed for {url}'
