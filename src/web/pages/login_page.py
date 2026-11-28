from __future__ import annotations

import re

import allure
from playwright.sync_api import Page, expect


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

    @allure.step
    def open(self) -> LoginPage:
        self.page.goto("/users/sign_in")
        return self

    @allure.step
    def is_loaded(self) -> LoginPage:
        expect(self._loc_sign_in_block).to_be_visible()
        return self

    @allure.step
    def login(self, email: str, password: str):
        self._loc_email_inp.type(email)
        self._loc_password_inp.type(password)
        self._loc_submit_btn.click()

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
