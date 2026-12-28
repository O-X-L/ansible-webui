from os import environ

BASE_URL = environ.get('AW_BASE_URL', 'http://127.0.0.1:8000')

# Single source of truth for page URLs.
#
# Phase-0 (pre-migration): every test references a *logical page name* only, never a
# raw URL. After the SvelteKit migration, only the values below change (e.g. '#jobs'
# -> '/ui/jobs') and the assertion logic stays untouched.
ROUTES = {
    'dashboard': '/ui#dashboard',
    'jobs': '/ui#jobs',
    'logs': '/ui#logs',
    'repositories': '/ui#repositories',
    'credentials': '/ui#credentials',
    'alerts': '/ui#alerts',
    'system_settings': '/ui/system#settings',
    'system_permissions': '/ui/system#permission',
    'system_admin': '/ui/system#admin',
    'system_environment': '/ui/system#env',
    'system_api_keys': '/ui/system#api_keys',
    'system_api_docs': '/ui/system#api_docs',
    'system_hostkeys': '/ui/system#hostkey',
    'login': '/a/login/',
    'login_fallback': '/a/login/fallback/',
    'logout': '/o/',
}

# Tab selector (CSS class) -> logical page name.
# Clicking the tab should navigate to the corresponding ROUTES entry.
TABS = {
    'dashboard': '.tab-dashboard',
    'jobs': '.tab-jobs',
    'logs': '.tab-logs',
    'repositories': '.tab-repositories',
    'credentials': '.tab-credentials',
    'alerts': '.tab-alerts',
    'system_settings': '.tab-settings',
    'system_permissions': '.tab-perm',
    'system_admin': '.tab-admin',
    'system_api_keys': '.tab-api-keys',
    'system_api_docs': '.tab-api-docs',
    'system_environment': '.tab-env',
    'system_hostkeys': '.tab-ssh-hostkey',
}

# Pages grouped by the top-level location that hosts them.
LOCATIONS = {
    'ui': ['dashboard', 'jobs', 'logs', 'repositories', 'credentials', 'alerts'],
    'ui/system': [
        'system_settings', 'system_permissions', 'system_admin',
        'system_api_keys', 'system_api_docs', 'system_environment', 'system_hostkeys',
    ],
}


def route(page: str) -> str:
    return ROUTES[page]


def url(page: str) -> str:
    return f'{BASE_URL}{ROUTES[page]}'
