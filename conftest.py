"""Pytest fixtures and Failure Explainer hook."""

from __future__ import annotations

import json

import pytest
from playwright.sync_api import Page

from agents.failure_explainer import FailureExplainerAgent
from api.api_client import JsonPlaceholderClient
from config.settings import settings
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def base_url() -> str:
    return settings.base_url


@pytest.fixture
def login_page(page: Page, base_url: str) -> LoginPage:
    return LoginPage(page, base_url)


@pytest.fixture
def dashboard_page(page: Page, base_url: str) -> DashboardPage:
    return DashboardPage(page, base_url)


@pytest.fixture
def api_client() -> JsonPlaceholderClient:
    return JsonPlaceholderClient()


@pytest.fixture
def logged_in_page(login_page: LoginPage, dashboard_page: DashboardPage) -> DashboardPage:
    login_page.goto()
    login_page.login(settings.standard_user, settings.standard_password)
    dashboard_page.expect_loaded()
    return dashboard_page


def _infer_module(node: pytest.Item) -> str:
    markers = {m.name for m in node.iter_markers()}
    if "login" in markers:
        return "Login"
    if "dashboard" in markers:
        return "Dashboard"
    if "api" in markers:
        return "REST API"
    return "Unknown"


def _infer_test_type(node: pytest.Item) -> str:
    return "api" if "api" in {m.name for m in node.iter_markers()} else "ui"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or report.passed:
        return

    if not settings.enable_failure_explainer:
        return

    exc = call.excinfo.value if call.excinfo else None
    if exc is None:
        return

    page = item.funcargs.get("page")
    api_client = item.funcargs.get("api_client")
    api_response = ""

    if api_client is not None and hasattr(exc, "response"):
        try:
            api_response = json.dumps(exc.response.json(), indent=2)
        except Exception:
            api_response = str(getattr(exc, "response", ""))

    agent = FailureExplainerAgent()
    context = agent.from_exception(
        exc=exc,
        test_name=item.nodeid,
        module=_infer_module(item),
        test_type=_infer_test_type(item),
        page=page,
        api_response=api_response,
    )
    analysis = agent.explain(context)

    report.sections.append(
        (
            "AI Failure Analysis",
            (
                f"Reason: {analysis.get('failure_reason')}\n"
                f"Cause: {analysis.get('likely_cause')}\n"
                f"Fix: {analysis.get('suggested_fix')}\n"
                f"Confidence: {analysis.get('confidence_score')}\n"
                f"Report: {analysis.get('report_path')}"
            ),
        )
    )