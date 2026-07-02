#!/usr/bin/env python3
"""CLI entry point for the AI SDET test automation framework."""

from __future__ import annotations

import argparse
import subprocess
import sys

from generators.test_case_generator import TestCaseGenerator


def run_generate(modules: list[str] | None, count: int) -> None:
    generator = TestCaseGenerator()
    targets = modules or ["Login", "Dashboard", "REST API"]
    for module in targets:
        result = generator.generate(module, count=count)
        cases = len(result.get("test_cases", []))
        print(f"[OK] Generated {cases} test cases for {module}")


def run_tests(args: list[str]) -> int:
    cmd = ["pytest", *args]
    print(f"Running: {' '.join(cmd)}")
    return subprocess.call(cmd)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="AI-powered SDET test automation framework"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate LLM test cases")
    gen.add_argument(
        "--module",
        action="append",
        choices=["Login", "Dashboard", "REST API"],
        help="Module to generate (repeatable; default: all)",
    )
    gen.add_argument("--count", type=int, default=8, help="Cases per module")

    test = sub.add_parser("test", help="Run pytest suite")
    test.add_argument(
        "--suite",
        choices=["all", "ui", "api", "login", "dashboard", "demo-failure"],
        default="all",
    )

    args = parser.parse_args()

    if args.command == "generate":
        run_generate(args.module, args.count)
        return 0

    suite_map = {
        "all": [],
        "ui": ["-m", "ui and not demo_failure"],
        "api": ["-m", "api"],
        "login": ["-m", "login"],
        "dashboard": ["-m", "dashboard"],
        "demo-failure": ["-m", "demo_failure"],
    }
    return run_tests(suite_map[args.suite])


if __name__ == "__main__":
    sys.exit(main())