"""Intentional failure test to demo the Failure Explainer agent.

Run with: pytest -m demo_failure -v
"""

import pytest


@pytest.mark.demo_failure
def test_demo_intentional_failure_for_explainer(login_page) -> None:
    login_page.goto()
    login_page.page.locator("#non-existent-login-btn").click()