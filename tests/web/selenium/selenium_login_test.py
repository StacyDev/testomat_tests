import pytest

from src.web.selenium.selenium_application import SeleniumApplication
from tests.fixtures.config import Config
from tests.web.login_page_test import (
    BROWSER,
    fill_out_test_data_placeholders,
    invalid_login_data,
)

# valid logins are defined (and so run) BEFORE the invalid ones: testomat.io rate-limits
# sign-in after several failed attempts, which would block the valid logins

valid_login_data = [
    pytest.param(
        f"   {'placeholder_email'}   ",
        "placeholder_password",
        id="leading_and_trailing_space_in_email",
    ),
    pytest.param("placeholder_email", "placeholder_password", id="valid_credential"),
]


@pytest.mark.parametrize("email, password", valid_login_data)
def test_login_valid_creds(
    selenium_app: SeleniumApplication, configs: Config, email, password
) -> None:
    email_value = fill_out_test_data_placeholders(configs, email)
    password_value = fill_out_test_data_placeholders(configs, password)
    (
        selenium_app.login_page.open(configs.base_sing_in_url)
        .is_loaded()
        .login(email_value, password_value)
    )
    (selenium_app.projects_page.is_loaded().is_login_ok_msg_visible())


@pytest.mark.parametrize("email, password, rejected_by", invalid_login_data)
def test_login_invalid_creds(
    selenium_app: SeleniumApplication, configs: Config, email, password, rejected_by
) -> None:
    email_value = fill_out_test_data_placeholders(configs, email)
    password_value = fill_out_test_data_placeholders(configs, password)
    (
        selenium_app.login_page.open(configs.base_sing_in_url)
        .is_loaded()
        .login(email_value, password_value)
    )
    if rejected_by == BROWSER:
        selenium_app.login_page.is_blocked_by_browser_validation()
    else:
        selenium_app.login_page.is_invalid_message_visible()
