# AI Usage Log

Transparent record of every AI tool used to build this assignment, per TestMu AI requirements.

| Tool | How It Was Used |
|------|-----------------|
| **Cursor (Claude)** | End-to-end project scaffolding: architecture, Page Objects, pytest hooks, Failure Explainer agent, README, and refactoring |
| **ChatGPT / Claude** | Prompt template design for test case generation and failure analysis JSON schemas |
| **GitHub Copilot** | Boilerplate for pytest fixtures, API client methods, and JSON schema definitions |
| **OpenAI API** | Runtime LLM calls for test case generation and Failure Explainer analysis (when `LLM_PROVIDER=openai`) |
| **Google Gemini API** | Alternative LLM provider support (when `LLM_PROVIDER=gemini`) |
| **Mock LLM mode** | Deterministic fallback responses when no API key is configured — enables CI and local demo without billing |

## Workflow Details

### 1. Test Case Generator
- **Prompt:** `llm/prompts/test_case_generator.txt`
- **Input:** Module name (Login, Dashboard, REST API), base URLs, case count
- **Output:** Structured JSON test cases saved to `reports/generated_test_cases/`
- **AI role:** Generates regression scenarios beyond hand-written tests

### 2. Failure Explainer Agent
- **Prompt:** `llm/prompts/failure_explainer.txt`
- **Input:** Stack trace, error message, page HTML, screenshot path, API response
- **Output:** Root-cause JSON report in `reports/failure_analysis/`
- **AI role:** Multi-step agentic pipeline — collect evidence → analyze → suggest fix with confidence score

### 3. Development Assistance
- Architecture decisions (Playwright + pytest + agent pattern) were iterated with AI pair programming
- Test scenario coverage was cross-checked against assignment requirements using AI review

## What Was NOT AI-Generated
- Playwright test execution logic (deterministic assertions)
- Page Object Model selectors (hand-verified against Sauce Demo DOM)
- ReqRes API schema validation rules
- CI workflow and dependency pinning

## Honest Disclosure
This project was built with heavy AI assistance. The value demonstrated is **knowing how to wield AI**: structured prompts, agentic pipelines, fallback modes, and production-quality integration — not hiding AI usage.