from __future__ import annotations

import logging
import time

from selenium.common import TimeoutException
from selenium.webdriver.common.by import By

from src.web.selenium.core.driver_actions import DriverActions
from src.web.selenium.core.element_actions import ElementActions

logger = logging.getLogger(__name__)

# testomat.io blocks sign-in for a while after several failed attempts
RATE_LIMIT_WAIT_SEC = 60


class LoginPageSelenium:
    def __init__(self, driver_actions: DriverActions, element_actions: ElementActions):
        self.driver_actions = driver_actions
        self.element_actions = element_actions

        self._loc_sign_in_block: tuple[By | str, str] = (
            By.CSS_SELECTOR,
            "form#new_user",
        )
        self._loc_email_inp: tuple[By | str, str] = (
            By.CSS_SELECTOR,
            "form#new_user #user_email",
        )
        self._loc_password_inp: tuple[By | str, str] = (
            By.CSS_SELECTOR,
            "form#new_user input#user_password",
        )
        self._loc_submit_btn: tuple[By | str, str] = (
            By.CSS_SELECTOR,
            "form#new_user input[type='submit']",
        )
        self._loc_invalid_creds_msg: tuple[By | str, str] = (
            By.XPATH,
            "//*[text()[contains(., 'Invalid email or password.')]]",
        )
        self._loc_invalid_fields: tuple[By | str, str] = (
            By.CSS_SELECTOR,
            "form#new_user :invalid",
        )
        self._loc_rate_limit_msg: tuple[By | str, str] = (
            By.XPATH,
            "//*[contains(text(), 'Rate Limit Reached')]",
        )
        # exists on app pages after login, not on the sign-in page
        self._loc_app_content: tuple[By | str, str] = (By.CSS_SELECTOR, "#content-desktop")

    def open(self, url: str) -> LoginPageSelenium:
        self.driver_actions.open_url(url)
        return self

    def is_loaded(self) -> LoginPageSelenium:
        self.element_actions.wait.for_element_present(self._loc_sign_in_block)
        self.element_actions.wait.for_visible(self._loc_email_inp)
        self.element_actions.wait.for_visible(self._loc_password_inp)
        self.element_actions.wait.for_visible(self._loc_submit_btn)
        return self

    def login(self, email: str, password: str) -> LoginPageSelenium:
        # if the server answers "Rate Limit Reached", wait once and retry
        sign_in_url = self.driver_actions.driver.current_url
        self._submit(email, password)
        if self._is_rate_limited():
            logger.warning("Sign-in rate limited, retrying in %s s", RATE_LIMIT_WAIT_SEC)
            time.sleep(RATE_LIMIT_WAIT_SEC)  # deliberate hard wait: the block is time-based
            self.open(sign_in_url).is_loaded()._submit(email, password)
        return self

    def _submit(self, email: str, password: str) -> None:
        self.element_actions.type_text(self._loc_email_inp, email)
        self.element_actions.type_text(self._loc_password_inp, password)
        self.element_actions.click(self._loc_submit_btn)

    def _is_rate_limited(self) -> bool:
        find_now = self.element_actions.wait.find_now
        if find_now(self._loc_invalid_fields):
            return False  # blocked by browser validation: nothing was sent to the server

        # wait for any server answer: app page (login ok), error message, or rate limit
        try:
            self.element_actions.wait.until(
                lambda driver: (
                    find_now(self._loc_app_content)
                    or find_now(self._loc_invalid_creds_msg)
                    or find_now(self._loc_rate_limit_msg)
                )
            )
        except TimeoutException:
            return False  # no known answer; the test's own checks will report it
        return bool(find_now(self._loc_rate_limit_msg))

    def is_invalid_message_visible(self) -> LoginPageSelenium:
        self.element_actions.wait.for_visible(self._loc_invalid_creds_msg)
        return self

    def is_blocked_by_browser_validation(self) -> LoginPageSelenium:
        # HTML5 validation (required / type="email") stops the form before it reaches the server
        invalid_fields = self.element_actions.wait.find_now(self._loc_invalid_fields)
        assert invalid_fields, (
            "Expected browser validation to block the form, but all fields are valid"
        )
        return self
