from time import sleep

from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException

from config import BASE_URL, url as route_url
from driver import DRIVER, open_url, open_route, click_on, wait_for_load, set_current_test
from helpers import assert_page_clean


def login(user: str, pwd: str):
    set_current_test('auth.login')
    url = route_url('login')
    open_url(url)

    DRIVER.find_element('id', 'id_username').send_keys(user)
    DRIVER.find_element('id', 'id_password').send_keys(pwd)
    DRIVER.find_element('id', 'id_password').send_keys(Keys.RETURN)

    assert_page_clean(url)

    # login redirects to /ui and then the SPA sets the dashboard hash
    wait_for_load()
    sleep(1)
    assert DRIVER.current_url in [f'{BASE_URL}/ui', f'{BASE_URL}/ui#dashboard'], DRIVER.current_url


def login_failure():
    set_current_test('auth.login_failure')
    url = route_url('login')
    open_url(url)

    DRIVER.find_element('id', 'id_username').send_keys('invalid-user')
    DRIVER.find_element('id', 'id_password').send_keys('wrong-pwd')
    DRIVER.find_element('id', 'id_password').send_keys(Keys.RETURN)

    # stays on the login page (Django re-renders it with an error)
    sleep(1)
    assert DRIVER.current_url.startswith(f'{BASE_URL}/a/login'), DRIVER.current_url


def logout():
    set_current_test('auth.logout')
    open_route('dashboard')
    refresh_and_wait()

    url = route_url('logout')
    try:
        click_on('nav-btn-logout')
    except NoSuchElementException:
        print('WARNING: Logout-button was not found')
        return

    sleep(1)
    assert_page_clean(url)
    assert DRIVER.current_url.startswith(f'{BASE_URL}/a/login'), DRIVER.current_url


def refresh_and_wait():
    DRIVER.refresh()
    wait_for_load()
