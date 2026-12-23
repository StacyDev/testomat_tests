from __future__ import annotations

import logging
import re

import allure
from playwright.sync_api import Page, TimeoutError, expect

logger = logging.getLogger(__name__)

# testomat.io blocks sign-in for a while after several failed attempts
RATE_LIMIT_WAIT_SEC = 60


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self._loc_sign_in_block = self.page.locator("form#new_user")
        self._loc_email_inp = self._loc_sign_in_block.locator("#user_email")
        self._loc_password_inp = self._loc_sign_in_block.locator("input#user_password")
        self._loc_submit_btn = self._loc_sign_in_block.locator("input[type='submit']")
        self._loc_invalid_creds_msg = self.page.get_by_text(
            "Invalid email or password.", exact=False
        )
        self._loc_rate_limit_msg = self.page.get_by_text("Rate Limit Reached")
        # exists on app pages after login, not on the sign-in page
        self._loc_app_content = self.page.locator("#content-desktop")

    @allure.step
    def open(self) -> LoginPage:
        self.page.goto("/users/sign_in")
        return self

    @allure.step
    def is_loaded(self) -> LoginPage:
        expect(self._loc_sign_in_block).to_be_visible()
        return self

    def login(self, email: str, password: str) -> LoginPage:
        # not @allure.step: the decorator records all arguments (incl. password) in the report
        with allure.step("Log in"):
            # if the server answers "Rate Limit Reached", wait once and retry
            self._submit(email, password)
            if self._is_rate_limited():
                logger.warning("Sign-in rate limited, retrying in %s s", RATE_LIMIT_WAIT_SEC)
                self.page.wait_for_timeout(RATE_LIMIT_WAIT_SEC * 1000)  # the block is time-based
                self.open().is_loaded()._submit(email, password)
        return self

    def _submit(self, email: str, password: str) -> None:
        self._loc_email_inp.type(email)
        self._loc_password_inp.type(password)
        self._loc_submit_btn.click()

    def _is_rate_limited(self) -> bool:
        if self._loc_sign_in_block.locator(":invalid").count() > 0:
            return False  # blocked by browser validation: nothing was sent to the server

        # wait for any server answer: app page (login ok), error message, or rate limit
        any_answer = self._loc_app_content.or_(self._loc_invalid_creds_msg).or_(
            self._loc_rate_limit_msg
        )
        try:
            any_answer.first.wait_for(state="attached", timeout=10_000)
        except TimeoutError:
            return False  # no known answer; the test's own checks will report it
        return self._loc_rate_limit_msg.count() > 0

    @allure.step
    def is_invalid_message_visible(self) -> LoginPage:
        expect(self._loc_invalid_creds_msg).to_be_visible()
        return self

    @allure.step
    def is_blocked_by_browser_validation(self) -> LoginPage:
        # HTML5 validation (required / type="email") stops the form before it reaches the server
        expect(self._loc_sign_in_block.locator(":invalid").first).to_be_attached()
        expect(self.page).to_have_url(re.compile(r"/users/sign_in"))
        return self
