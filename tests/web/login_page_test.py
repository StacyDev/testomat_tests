import pytest
from faker import Faker

from src.web.application import Application
from tests.fixtures.config import Config

fake = Faker()

# where the invalid input is rejected:
# BROWSER - HTML5 validation blocks the form (required fields, type="email"), no request is sent
# SERVER - the request is sent and the app shows "Invalid email or password."
BROWSER = "browser"
SERVER = "server"

invalid_login_data = [
    # --- Format & Empty Fields ---
    pytest.param("", "", BROWSER, id="empty_credentials"),
    pytest.param("placeholder_email", "", BROWSER, id="missing_password"),
    pytest.param(fake.user_name(), "placeholder_password", BROWSER, id="invalid_email_format"),
    # --- Authentication Logic ---
    pytest.param(fake.email(), fake.password(10), SERVER, id="non_existent_user"),
    pytest.param("placeholder_email", "wrong_password_123", SERVER, id="wrong_password"),
    # --- Security & Edge Cases ---
    pytest.param(
        f"{fake.lexify('?' * 1000)}@gmail.com",
        fake.password(10),
        SERVER,
        id="extreme_long_login",
    ),
    pytest.param("placeholder_email", fake.password(1000), SERVER, id="extreme_long_password"),
    pytest.param(
        "admin' OR '1'='1", "placeholder_password", BROWSER, id="sql_injection_attempt_email"
    ),
    pytest.param(
        "placeholder_email", "admin' OR '1'='1", SERVER, id="sql_injection_attempt_password"
    ),
    pytest.param(
        "<script>alert(1)</script>@test.com",
        "placeholder_password",
        BROWSER,
        id="xss_payload_in_email",
    ),
]


def fill_out_test_data_placeholders(configs: Config, data_item: str) -> str:
    if "placeholder_email" in data_item:
        data_item = data_item.replace("placeholder_email", configs.email)

    if "placeholder_password" in data_item:
        data_item = data_item.replace("placeholder_password", configs.password)

    return data_item


@pytest.mark.regression
@pytest.mark.parametrize("email, password, rejected_by", invalid_login_data)
def test_login_invalid(app: Application, configs: Config, email, password, rejected_by):
    email_value = fill_out_test_data_placeholders(configs, email)
    password_value = fill_out_test_data_placeholders(configs, password)

    (app.login_page.open().is_loaded())

    app.login_page.login(email_value, password_value)
    if rejected_by == BROWSER:
        app.login_page.is_blocked_by_browser_validation()
    else:
        app.login_page.is_invalid_message_visible()


valid_login_data = [
    # --- Format & Empty Fields ---
    pytest.param(
        f"   {'placeholder_email'}   ",
        "placeholder_password",
        id="leading_and_trailing_space_in_email",
    ),
    pytest.param("placeholder_email", "placeholder_password", id="valid_credential"),
]


@pytest.mark.regression
@pytest.mark.smoke
@pytest.mark.parametrize("email, password", valid_login_data)
def test_login_success(app: Application, configs: Config, email, password):
    app = app
    email_value = fill_out_test_data_placeholders(configs, email)
    password_value = fill_out_test_data_placeholders(configs, password)

    (app.login_page.open().is_loaded())
    app.login_page.login(email_value, password_value)

    (app.projects_page.is_loaded().is_login_ok_msg_visible())
