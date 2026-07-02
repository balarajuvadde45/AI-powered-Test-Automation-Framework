"""Autonomous Failure Explainer agent — analyzes test failures with multi-step evidence collection."""

from __future__ import annotations

import json
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.settings import REPORTS_DIR, SCREENSHOTS_DIR, settings
from llm.client import LLMClient


@dataclass
class FailureContext:
    test_name: str
    module: str
    test_type: str
    error_message: str
    stack_trace: str = ""
    page_url: str = ""
    html_snippet: str = ""
    api_response: str = ""
    screenshot_path: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


class FailureExplainerAgent:
    """
    Agentic failure analysis pipeline:
    1. Collect evidence (stack trace, HTML, screenshot, API response)
    2. Build structured prompt from template
    3. LLM analyzes and returns root cause + fix
    4. Persist JSON report for CI/review
    """

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()
        self.output_dir = REPORTS_DIR / "failure_analysis"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def explain(self, context: FailureContext) -> dict[str, Any]:
        prompt = self.llm.render_prompt(
            "failure_explainer.txt",
            test_name=context.test_name,
            module=context.module,
            test_type=context.test_type,
            error_message=context.error_message,
            stack_trace=context.stack_trace[:3000],
            page_url=context.page_url or "N/A",
            html_snippet=context.html_snippet[:4000] or "N/A",
            api_response=context.api_response[:2000] or "N/A",
            has_screenshot=bool(context.screenshot_path),
        )

        analysis = self.llm.complete_json(prompt)
        analysis["timestamp"] = datetime.now(timezone.utc).isoformat()
        analysis["screenshot_path"] = context.screenshot_path
        analysis["evidence_sources"] = self._evidence_sources(context)

        report_path = self._save_report(context.test_name, analysis)
        analysis["report_path"] = str(report_path)
        return analysis

    @staticmethod
    def from_exception(
        exc: BaseException,
        test_name: str,
        module: str = "Unknown",
        test_type: str = "ui",
        page=None,
        api_response: str = "",
    ) -> FailureContext:
        stack_trace = "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)
        )
        html_snippet = ""
        page_url = ""
        screenshot_path = ""

        if page is not None:
            try:
                page_url = page.url
                html_snippet = page.content()
                timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
                safe_name = test_name.replace("/", "_").replace("::", "_")[:80]
                screenshot_path = str(
                    SCREENSHOTS_DIR / f"failure_{safe_name}_{timestamp}.png"
                )
                page.screenshot(path=screenshot_path, full_page=True)
            except Exception:
                pass

        return FailureContext(
            test_name=test_name,
            module=module,
            test_type=test_type,
            error_message=str(exc),
            stack_trace=stack_trace,
            page_url=page_url,
            html_snippet=html_snippet,
            api_response=api_response,
            screenshot_path=screenshot_path,
        )

    def _evidence_sources(self, context: FailureContext) -> list[str]:
        sources = ["stack_trace", "error_message"]
        if context.page_url:
            sources.append("page_url")
        if context.html_snippet:
            sources.append("html_snippet")
        if context.api_response:
            sources.append("api_response")
        if context.screenshot_path:
            sources.append("screenshot")
        return sources

    def _save_report(self, test_name: str, analysis: dict[str, Any]) -> Path:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        safe_name = test_name.replace("/", "_").replace("::", "_")[:80]
        path = self.output_dir / f"analysis_{safe_name}_{timestamp}.json"
        path.write_text(json.dumps(analysis, indent=2), encoding="utf-8")
        return path