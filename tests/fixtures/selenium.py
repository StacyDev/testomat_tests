from typing import Generator

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver

from src.web.selenium.core.driver_actions import DriverActions
from src.web.selenium.core.element_actions import ElementActions
from src.web.selenium.core.waits import Wait
from src.web.selenium.selenium_application import SeleniumApplication
from tests.fixtures.config import Config


@pytest.fixture(scope="module")
def driver(request) -> Generator[WebDriver, None, None]:
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--force-device-scale-factor=1")
    options.add_argument("--disable-infobars")
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()


@pytest.fixture(scope="module")
def wait(driver) -> Wait:
    return Wait(driver, timeout=10)


@pytest.fixture(scope="function")
def element_actions(wait: Wait) -> ElementActions:
    return ElementActions(wait_wrapper=wait)


@pytest.fixture(scope="function")
def driver_actions(driver: WebDriver, wait: Wait) -> Generator[DriverActions, None, None]:
    yield DriverActions(driver=driver, wait=wait)
    driver.delete_all_cookies()
    driver.get("about:blank")


@pytest.fixture(scope="function")
def selenium_app(
    element_actions: ElementActions, driver_actions: DriverActions
) -> SeleniumApplication:
    return SeleniumApplication(element_actions, driver_actions)


@pytest.fixture(scope="module")
def selenium_session(
    driver: WebDriver, wait: Wait, configs: Config
) -> Generator[SeleniumApplication, None, None]:
    # log in once per module: testomat.io rate-limits sign-in requests
    selenium_app = SeleniumApplication(
        ElementActions(wait_wrapper=wait), DriverActions(driver, wait)
    )
    (
        selenium_app.login_page.open(configs.base_sing_in_url)
        .is_loaded()
        .login(configs.email, configs.password)
    )
    (selenium_app.projects_page.is_loaded().is_login_ok_msg_visible())
    yield selenium_app
    driver.delete_all_cookies()


@pytest.fixture(scope="function")
def selenium_logged_app(
    selenium_session: SeleniumApplication, driver: WebDriver, configs: Config
) -> SeleniumApplication:
    # fresh projects page for every test, reusing the logged-in session
    driver.get(configs.base_url_app)
    return selenium_session
