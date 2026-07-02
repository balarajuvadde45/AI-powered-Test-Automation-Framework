"""Page Object Model for Sauce Demo inventory (dashboard) page."""

from playwright.sync_api import Page, expect


class DashboardPage:
    INVENTORY_URL = "/inventory.html"

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url(f"{self.base_url}{self.INVENTORY_URL}")
        expect(self.page.locator(".inventory_item")).to_have_count(6)

    def expect_title(self, title: str = "Products") -> None:
        expect(self.page.locator(".title")).to_have_text(title)

    def sort_by(self, label: str) -> None:
        self.page.select_option("select.product_sort_container", label=label)

    def get_product_prices(self) -> list[float]:
        prices = self.page.locator(".inventory_item_price").all_text_contents()
        return [float(p.replace("$", "")) for p in prices]

    def add_first_product_to_cart(self) -> None:
        self.page.locator(".btn_inventory").first.click()

    def expect_cart_badge(self, count: str) -> None:
        expect(self.page.locator(".shopping_cart_badge")).to_have_text(count)

    def open_menu(self) -> None:
        self.page.click("#react-burger-menu-btn")

    def logout(self) -> None:
        self.open_menu()
        self.page.click("#logout_sidebar_link")

    def expect_product_count(self, count: int) -> None:
        expect(self.page.locator(".inventory_item")).to_have_count(count)