"""Login module UI tests — aligned with LLM-generated regression scenarios."""

import pytest

from config.settings import settings


@pytest.mark.ui
@pytest.mark.login
class TestLogin:
    def test_valid_login_redirects_to_inventory(
        self, login_page, dashboard_page
    ) -> None:
        login_page.goto()
        login_page.login(settings.standard_user, settings.standard_password)
        dashboard_page.expect_loaded()

    def test_invalid_password_shows_error(self, login_page) -> None:
        login_page.goto()
        login_page.login(settings.standard_user, "wrong_password")
        login_page.expect_error_contains("do not match")

    def test_invalid_username_shows_error(self, login_page) -> None:
        login_page.goto()
        login_page.login("invalid_user", settings.standard_password)
        login_page.expect_error_contains("do not match")

    def test_empty_fields_show_required_error(self, login_page) -> None:
        login_page.goto()
        login_page.submit_empty_form()
        login_page.expect_error_contains("Username is required")

    def test_locked_out_user_cannot_login(self, login_page) -> None:
        login_page.goto()
        login_page.login(settings.locked_user, settings.standard_password)
        login_page.expect_error_contains("locked out")

    def test_sql_injection_attempt_is_rejected(self, login_page) -> None:
        login_page.goto()
        login_page.login_with_sql_injection_attempt()
        login_page.expect_on_login_page()

    def test_xss_attempt_is_rejected(self, login_page) -> None:
        login_page.goto()
        login_page.login_with_xss_attempt()
        login_page.expect_on_login_page()

