"""Dashboard (inventory) module UI tests."""

import pytest


@pytest.mark.ui
@pytest.mark.dashboard
class TestDashboard:
    def test_dashboard_loads_after_login(self, logged_in_page) -> None:
        logged_in_page.expect_loaded()
        logged_in_page.expect_title("Products")

    def test_inventory_shows_six_products(self, logged_in_page) -> None:
        logged_in_page.expect_product_count(6)

    def test_sort_by_price_low_to_high(self, logged_in_page) -> None:
        logged_in_page.sort_by("Price (low to high)")
        prices = logged_in_page.get_product_prices()
        assert prices == sorted(prices)

    def test_add_to_cart_updates_badge(self, logged_in_page) -> None:
        logged_in_page.add_first_product_to_cart()
        logged_in_page.expect_cart_badge("1")

    def test_logout_returns_to_login(self, logged_in_page, login_page) -> None:
        logged_in_page.logout()
        login_page.expect_on_login_page()

    def test_burger_menu_opens(self, logged_in_page) -> None:
        logged_in_page.open_menu()
        logged_in_page.page.locator("#logout_sidebar_link").wait_for(state="visible")