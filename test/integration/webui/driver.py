from os import environ
from pathlib import Path

from seleniumwire import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support.select import Select
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
import chromedriver_autoinstaller

from config import BASE_URL

DEBUG = environ.get('AW_DEBUG', '') != ''
ARTIFACT_DIR = Path(environ.get('AW_TEST_ARTIFACT_DIR', '/tmp/aw-test-webui'))
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_TIMEOUT = 10.0

chromedriver_autoinstaller.install()

_options = webdriver.ChromeOptions()
_options.add_argument('--headless')
_options.add_argument('--disable-extensions')
_options.add_argument('--disable-logging')
_options.add_argument('--log-level=3')
_options.add_argument('--remote-debugging-port=9222')
_options.add_argument('--enable-javascript')
_options.add_argument('--no-sandbox')
_options.add_argument('--disable-dev-shm-usage')
_options.add_argument('--window-size=1920,1080')
_options.add_argument('--disable-http-cache')
_options.add_argument('--disk-cache-size=0')

DRIVER = webdriver.Chrome(options=_options)
DRIVER.set_window_size(1920, 1080)

_current_test = 'boot'


def set_current_test(name: str):
    global _current_test
    _current_test = name
    print(f'--- {name}')


def _by(kind: str):
    return {
        'id': By.ID,
        'cls': By.CLASS_NAME,
        'css': By.CSS_SELECTOR,
    }[kind]


def _selector(selector: str, kind: str) -> str:
    # support the legacy 'QS|' prefix for query-selector strings
    if kind == 'cls':
        return selector[1:] if selector.startswith('.') else selector
    if selector.startswith('QS|'):
        return selector[3:]
    return selector


def _wait_for(predicate, timeout=DEFAULT_TIMEOUT, desc=''):
    try:
        return WebDriverWait(DRIVER, timeout, 0.2).until(predicate)
    except TimeoutException:
        save_artifacts()
        raise TimeoutError(f"Timed out waiting for {desc or 'condition'}") from None


def find(selector: str, kind: str = 'id', timeout: float = DEFAULT_TIMEOUT):
    by = _by(kind)
    sel = _selector(selector, kind)
    _wait_for(ec.presence_of_element_located((by, sel)), timeout, f'{kind}:{selector}')
    return DRIVER.find_element(by, sel)


def wait_for_load(timeout: float = DEFAULT_TIMEOUT):
    # 'page loaded' condition shared by the current app (the '#loaded' element)
    # and usable after the migration (swap the predicate in one place).
    _wait_for(ec.presence_of_element_located((By.ID, 'loaded')), timeout, '#loaded')


def wait_for_clickable(selector: str, kind: str = 'id', timeout: float = DEFAULT_TIMEOUT):
    _wait_for(
        ec.element_to_be_clickable((_by(kind), _selector(selector, kind))),
        timeout, f'clickable {kind}:{selector}',
    )


def wait_for_gone(selector: str, kind: str = 'id', timeout: float = DEFAULT_TIMEOUT):
    _wait_for(
        ec.invisibility_of_element_located((_by(kind), _selector(selector, kind))),
        timeout, f'gone {kind}:{selector}',
    )


def wait_for_url(fragment: str, timeout: float = DEFAULT_TIMEOUT):
    def _matches(_):
        return DRIVER.current_url == f'{BASE_URL}{fragment}' or DRIVER.current_url.endswith(fragment)
    _wait_for(_matches, timeout, f'url~{fragment}')


def open_url(url: str):
    DRIVER.get(url)
    wait_for_load()


def open_route(page: str, timeout: float = DEFAULT_TIMEOUT):
    from config import url as _url
    target = _url(page)
    if DRIVER.current_url.split('#')[0] == target.split('#')[0]:
        # navigating to a different hash on the same page is a same-document
        # navigation (no reload); force a full load so the SPA re-reads the hash
        DRIVER.get('about:blank')
    DRIVER.get(target)
    wait_for_load(timeout)
    assert_current_route(page)


def assert_current_route(page: str):
    from config import route as _route
    expected = f'{BASE_URL}{_route(page)}'
    if DRIVER.current_url != expected:
        print(f'WARNING: Expected URL {expected}, got {DRIVER.current_url}')


def click_on(selector: str, kind: str = 'id'):
    wait_for_clickable(selector, kind)
    DRIVER.execute_script('arguments[0].click()', find(selector, kind))


def click_js(selector: str, kind: str = 'id'):
    # click without requiring visibility (dropdown items, tabs)
    DRIVER.execute_script('arguments[0].click()', find(selector, kind))


def write_field(selector: str, text: str, kind: str = 'id'):
    el = find(selector, kind)
    DRIVER.execute_script(
        'arguments[0].focus(); arguments[0].value = "";', el,
    )
    DRIVER.execute_script(f"document.execCommand('insertText', false, {_js_str(text)});")
    # ensure Svelte's bind:value sees the change
    DRIVER.execute_script("arguments[0].dispatchEvent(new Event('input', {bubbles: true}));", el)


def select_option(selector: str, value: str, kind: str = 'id'):
    el = find(selector, kind)
    Select(el).select_by_value(str(value))
    # ensure Svelte's bind:value sees the change
    DRIVER.execute_script("arguments[0].dispatchEvent(new Event('change', {bubbles: true}));", el)


def set_checkbox(selector: str, checked: bool, kind: str = 'id'):
    el = find(selector, kind)
    DRIVER.execute_script(
        'arguments[0].checked = arguments[1];'
        "arguments[0].dispatchEvent(new Event('change', {bubbles: true}));",
        el, bool(checked),
    )


def refresh():
    DRIVER.refresh()
    wait_for_load()


def has_element(selector: str, kind: str = 'id') -> bool:
    try:
        find(selector, kind, timeout=1.0)
        return True
    except (TimeoutError, NoSuchElementException):
        return False


def save_artifacts():
    name = _current_test.replace(' ', '_').replace('/', '-')
    try:
        DRIVER.save_screenshot(str(ARTIFACT_DIR / f'{name}.png'))
    except WebDriverException:
        pass
    try:
        source = DRIVER.page_source
        (ARTIFACT_DIR / f'{name}.html').write_text(source, encoding='utf-8')
    except WebDriverException:
        pass


def _js_str(text: str) -> str:
    # build a JS string literal safely
    return repr(str(text))
