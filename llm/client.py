"""Unified LLM client supporting OpenAI, Gemini, and mock fallback."""

from __future__ import annotations

import json
import re
from typing import Any

from config.settings import PROMPTS_DIR, settings


class LLMClient:
    """Thin wrapper around LLM providers with JSON response parsing."""

    def __init__(self) -> None:
        self.provider = settings.llm_provider.lower()

    def complete(self, prompt: str, temperature: float = 0.2) -> str:
        if self.provider == "openai":
            return self._complete_openai(prompt, temperature)
        if self.provider == "gemini":
            return self._complete_gemini(prompt, temperature)
        return self._complete_mock(prompt)

    def complete_json(self, prompt: str, temperature: float = 0.2) -> dict[str, Any]:
        raw = self.complete(prompt, temperature)
        return self._parse_json(raw)

    def render_prompt(self, template_name: str, **kwargs: Any) -> str:
        path = PROMPTS_DIR / template_name
        template = path.read_text(encoding="utf-8")
        return template.format(**kwargs)

    def _complete_openai(self, prompt: str, temperature: float) -> str:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise QA automation assistant. Return only the requested format.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content or ""

    def _complete_gemini(self, prompt: str, temperature: float) -> str:
        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel(settings.gemini_model)
        response = model.generate_content(
            prompt,
            generation_config={"temperature": temperature},
        )
        return response.text or ""

    def _complete_mock(self, prompt: str) -> str:
        """Deterministic fallback when no API key is configured."""
        if "test_cases" in prompt or "Generate exactly" in prompt:
            module = "Login"
            for candidate in ("Login", "Dashboard", "REST API"):
                if candidate in prompt:
                    module = candidate
                    break
            return json.dumps(self._mock_test_cases(module))
        return json.dumps(self._mock_failure_analysis(prompt))

    def _mock_test_cases(self, module: str) -> dict[str, Any]:
        cases_by_module = {
            "Login": [
                {
                    "id": "TC-L01",
                    "title": "Valid login with standard user",
                    "type": "positive",
                    "priority": "high",
                    "preconditions": "User is on login page",
                    "steps": ["Enter valid username", "Enter valid password", "Click Login"],
                    "expected_result": "User lands on inventory dashboard",
                    "automation_hint": "#user-name, #password, #login-button",
                },
                {
                    "id": "TC-L02",
                    "title": "Invalid password shows error",
                    "type": "negative",
                    "priority": "high",
                    "preconditions": "User is on login page",
                    "steps": ["Enter valid username", "Enter wrong password", "Click Login"],
                    "expected_result": "Error message displayed, user stays on login",
                    "automation_hint": "[data-test='error']",
                },
                {
                    "id": "TC-L03",
                    "title": "Locked out user cannot login",
                    "type": "negative",
                    "priority": "medium",
                    "preconditions": "User is on login page",
                    "steps": ["Enter locked_out_user", "Enter password", "Click Login"],
                    "expected_result": "Locked out error message shown",
                    "automation_hint": "locked_out_user credentials",
                },
            ],
            "Dashboard": [
                {
                    "id": "TC-D01",
                    "title": "Inventory page loads with products",
                    "type": "positive",
                    "priority": "high",
                    "preconditions": "User is logged in",
                    "steps": ["Login", "Wait for inventory page"],
                    "expected_result": "Product list is visible",
                    "automation_hint": ".inventory_item",
                },
                {
                    "id": "TC-D02",
                    "title": "Sort products by price low to high",
                    "type": "positive",
                    "priority": "medium",
                    "preconditions": "User is on inventory page",
                    "steps": ["Select 'Price (low to high)' from sort dropdown"],
                    "expected_result": "Products sorted by ascending price",
                    "automation_hint": ".product_sort_container select",
                },
                {
                    "id": "TC-D03",
                    "title": "Logout returns to login page",
                    "type": "positive",
                    "priority": "high",
                    "preconditions": "User is logged in",
                    "steps": ["Open burger menu", "Click Logout"],
                    "expected_result": "Login page is displayed",
                    "automation_hint": "#react-burger-menu-btn, #logout_sidebar_link",
                },
            ],
            "REST API": [
                {
                    "id": "TC-A01",
                    "title": "GET users returns 200 with user list",
                    "type": "positive",
                    "priority": "high",
                    "preconditions": "API is reachable",
                    "steps": ["Send GET /users?page=1"],
                    "expected_result": "200 OK with data array",
                    "automation_hint": "GET /api/users",
                },
                {
                    "id": "TC-A02",
                    "title": "POST user creates resource",
                    "type": "positive",
                    "priority": "high",
                    "preconditions": "API is reachable",
                    "steps": ["POST /users with name and job"],
                    "expected_result": "201 Created with id",
                    "automation_hint": "POST /api/users",
                },
                {
                    "id": "TC-A03",
                    "title": "GET non-existent user returns 404",
                    "type": "negative",
                    "priority": "medium",
                    "preconditions": "API is reachable",
                    "steps": ["GET /users/9999"],
                    "expected_result": "404 Not Found",
                    "automation_hint": "GET /api/users/9999",
                },
            ],
        }
        return {"module": module, "test_cases": cases_by_module.get(module, [])}

    def _mock_failure_analysis(self, prompt: str) -> dict[str, Any]:
        test_name = "unknown_test"
        if "Test name:" in prompt:
            match = re.search(r"Test name:\s*(.+)", prompt)
            if match:
                test_name = match.group(1).strip()

        return {
            "test_name": test_name,
            "failure_reason": "Assertion failed: expected element or value not found",
            "likely_cause": "Locator may be outdated or page did not finish loading before assertion",
            "evidence": [
                "Stack trace indicates TimeoutError or assertion mismatch",
                "HTML snippet shows page structure differs from expected state",
            ],
            "suggested_fix": "Add explicit wait for element visibility; verify selector matches current DOM",
            "confidence_score": 0.78,
            "category": "locator",
            "retry_recommended": True,
        }

    @staticmethod
    def _parse_json(raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                return json.loads(match.group())
            raise