from config import BASE_URL, LOCATIONS, TABS, ROUTES
from driver import open_url, wait_for_load, click_on, wait_for_url, set_current_test
from helpers import assert_page_clean


def test_get_locations():
    set_current_test('navigation.locations')
    for location, pages in LOCATIONS.items():
        base = f'{BASE_URL}/{location}'
        print(f'TESTING GET /{location}')
        open_url(base)
        assert_page_clean(base)

        for page in pages:
            tab = TABS[page]
            print(f'TESTING TAB {tab} -> {ROUTES[page]}')
            click_on(tab, kind='cls')
            wait_for_load()
            wait_for_url(ROUTES[page])
            assert_page_clean(base, sub=True)
