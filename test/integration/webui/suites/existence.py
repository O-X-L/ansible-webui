from config import BASE_URL
from driver import open_url, find, set_current_test
from helpers import assert_page_clean


def test_existence():
    set_current_test('existence.nav-elements')
    elements = [
        'nav-btn-home',
        'nav-btn-system',
        'nav-btn-lang',
        'nav-btn-darkmode',
        'nav-btn-docs',
        'nav-btn-repo',
        'nav-btn-bugs',
        'nav-btn-user-settings',
        'nav-btn-logout',
    ]

    url = f'{BASE_URL}/ui'
    open_url(url)
    assert_page_clean(url)

    for element_id in elements:
        print(f'CHECK ELEMENT {element_id}')
        assert find(element_id) is not None, f"Element '{element_id}' not found @ '{url}'"
