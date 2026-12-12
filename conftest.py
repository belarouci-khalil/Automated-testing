import os
import shutil
import pytest
from selenium import webdriver
from helpers.base_page import BasePage
from helpers.test_files import ensure_test_assets


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run Chrome in headless mode (default is visible browser for live demo).",
    )


@pytest.fixture(scope="session")
def test_assets():
    assets_dir = os.path.join(os.path.dirname(__file__), "test_data")
    return ensure_test_assets(assets_dir)


@pytest.fixture(scope="session")
def download_dir():
    path = os.path.abspath(os.path.join(os.path.dirname(__file__), "downloads"))
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path, exist_ok=True)
    return path


@pytest.fixture(scope="session")
def shared_state():
    """Share created employee ID/name between Scenario 1 and Scenario 2."""
    return {}


@pytest.fixture(scope="function")
def driver(request, download_dir):
    options = webdriver.ChromeOptions()
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")
    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
    }
    options.add_experimental_option("prefs", prefs)

    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(2)
    yield browser
    browser.quit()


@pytest.fixture(scope="function")
def logged_in_page(driver):
    page = BasePage(driver)
    page.login()
    return page
