"""LLM-powered test case generator for Login, Dashboard, and REST API modules."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.settings import REPORTS_DIR, settings
from llm.client import LLMClient

MODULES = ("Login", "Dashboard", "REST API")


class TestCaseGenerator:
    """Generates structured regression test cases using an LLM."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()
        self.output_dir = REPORTS_DIR / "generated_test_cases"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, module: str, count: int = 8) -> dict[str, Any]:
        if module not in MODULES:
            raise ValueError(f"Unknown module '{module}'. Choose from: {MODULES}")

        prompt = self.llm.render_prompt(
            "test_case_generator.txt",
            module=module,
            base_url=settings.base_url,
            api_base_url=settings.api_base_url,
            count=count,
        )
        result = self.llm.complete_json(prompt)
        self._save(module, result)
        return result

    def generate_all(self, count: int = 8) -> dict[str, dict[str, Any]]:
        return {module: self.generate(module, count) for module in MODULES}

    def _save(self, module: str, data: dict[str, Any]) -> Path:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        slug = module.lower().replace(" ", "_")
        path = self.output_dir / f"{slug}_{timestamp}.json"
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return path


def main() -> None:
    generator = TestCaseGenerator()
    results = generator.generate_all()
    for module, data in results.items():
        count = len(data.get("test_cases", []))
        print(f"[OK] {module}: generated {count} test cases")


if __name__ == "__main__":
    main()