"""Page Object Model for Sauce Demo login page."""

from playwright.sync_api import Page, expect


class LoginPage:
    URL = "/"

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def goto(self) -> None:
        self.page.goto(f"{self.base_url}{self.URL}")

    def login(self, username: str, password: str) -> None:
        self.page.fill("#user-name", username)
        self.page.fill("#password", password)
        self.page.click("#login-button")

    def login_with_sql_injection_attempt(self) -> None:
        self.login("' OR '1'='1", "' OR '1'='1")

    def login_with_xss_attempt(self) -> None:
        self.login("<script>alert('xss')</script>", "password")

    def submit_empty_form(self) -> None:
        self.page.click("#login-button")

    def expect_error_contains(self, text: str) -> None:
        error = self.page.locator("[data-test='error']")
        expect(error).to_be_visible()
        expect(error).to_contain_text(text)

    def expect_on_login_page(self) -> None:
        expect(self.page).to_have_url(f"{self.base_url}/")
        expect(self.page.locator("#login-button")).to_be_visible()