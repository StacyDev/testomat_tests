from selenium.common import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from tests.fixtures.config import Config


def test_selenium_login_and_search(driver: WebDriver, configs: Config):
    wait = WebDriverWait(
        driver, 10, 0.1, ignored_exceptions=[NoSuchElementException, StaleElementReferenceException]
    )

    login_txt_selector: str = "form#new_user #user_email"
    password_txt_selector: str = "form#new_user #user_password"
    btn_selector: str = "form#new_user input[type='submit']"
    search_input: str = "#content-desktop input#search"

    driver.get(configs.base_url_app)
    if driver.find_element(By.CSS_SELECTOR, login_txt_selector).is_displayed():
        driver.find_element(By.CSS_SELECTOR, login_txt_selector).send_keys(configs.email)
        driver.find_element(By.CSS_SELECTOR, password_txt_selector).send_keys(configs.password)
        driver.find_element(By.CSS_SELECTOR, btn_selector).click()

    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, search_input)))
    driver.find_element(By.CSS_SELECTOR, search_input).click()
