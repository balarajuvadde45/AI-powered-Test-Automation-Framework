# AI SDET Test Agent

AI-powered test automation framework built for the **TestMu AI SDET-1** sprint assignment.

Replaces manual regression test writing with:
1. **LLM Test Case Generator** — produces structured cases for Login, Dashboard, and REST API modules
2. **Playwright + pytest** — executes UI and API regression tests
3. **Failure Explainer Agent** — autonomously analyzes failures using stack traces, HTML, screenshots, and API responses

## Target Applications

| Module | Target | URL |
|--------|--------|-----|
| Login | Sauce Demo | https://www.saucedemo.com |
| Dashboard | Sauce Demo Inventory | https://www.saucedemo.com/inventory.html |
| REST API | JSONPlaceholder | https://jsonplaceholder.typicode.com |

## Architecture

```
┌─────────────────────┐     ┌──────────────────────┐
│ LLM Test Case       │────▶│ Generated Cases JSON │
│ Generator           │     │ reports/generated_*  │
└─────────────────────┘     └──────────────────────┘
                                      │
                                      ▼
┌─────────────────────┐     ┌──────────────────────┐
│ Playwright UI Tests │────▶│  pytest runner       │
│ REST API Tests      │     │                      │
└─────────────────────┘     └──────────┬───────────┘
                                       │ on failure
                                       ▼
                            ┌──────────────────────┐
                            │ Failure Explainer    │
                            │ Agent (LLM)          │
                            └──────────┬───────────┘
                                       ▼
                            ┌──────────────────────┐
                            │ Root Cause JSON +    │
                            │ Screenshot evidence  │
                            └──────────────────────┘
```

## Project Structure

```
├── agents/           # Failure Explainer agent
├── api/              # REST API client
├── config/           # Settings from .env
├── generators/       # LLM test case generator
├── llm/              # LLM client + prompt templates
├── pages/            # Page Object Model
├── tests/
│   ├── ui/           # Login + Dashboard tests
│   └── api/          # REST API tests
├── reports/          # Generated cases + failure analysis
├── screenshots/      # Failure screenshots
├── main.py           # CLI entry point
├── conftest.py       # Fixtures + Failure Explainer hook
├── AI_USAGE_LOG.md   # Mandatory AI transparency log
└── requirements.txt
```

## Quick Start

### 1. Clone and install

```bash
git clone <your-repo-url>
cd ai-sdet-test-agent
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
LLM_PROVIDER=openai        # or gemini | mock
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
ENABLE_FAILURE_EXPLAINER=true
```

Use `LLM_PROVIDER=mock` to run without an API key (deterministic demo responses).

### 3. Generate test cases (LLM)

```bash
python main.py generate
python main.py generate --module Login --count 10
```

Output: `reports/generated_test_cases/*.json`

### 4. Run tests

```bash
# All tests
python main.py test

# UI only
python main.py test --suite ui

# API only
python main.py test --suite api

# Demo Failure Explainer (intentional failure)
python main.py test --suite demo-failure
```

Or directly:

```bash
pytest -m ui -v
pytest -m api -v
pytest -m demo_failure -v
```

## Failure Explainer Agent

When any test fails, the pytest hook in `conftest.py` automatically:

1. Captures stack trace and error message
2. Takes a full-page screenshot (UI tests)
3. Grabs page HTML snippet or API response body
4. Sends evidence to the LLM via structured prompt
5. Saves analysis to `reports/failure_analysis/analysis_*.json`

Example output:

```json
{
  "failure_reason": "Locator #non-existent-login-btn not found",
  "likely_cause": "Selector does not exist in current DOM",
  "suggested_fix": "Update locator to #login-button",
  "confidence_score": 0.92,
  "category": "locator",
  "retry_recommended": false
}
```

## Test Coverage

### Login (7 tests)
- Valid login, invalid password, invalid username
- Empty fields, locked user
- SQL injection and XSS rejection

### Dashboard (6 tests)
- Page load, product count, sort by price
- Add to cart badge, logout, burger menu

### REST API (10 tests)
- GET/POST/PUT/DELETE against JSONPlaceholder
- Status codes, JSON schema validation
- Bearer auth header, invalid payload, timeout
- ReqRes 401 auth guard test (x-api-key required)

## Prompt Examples

See `llm/prompts/`:
- `test_case_generator.txt` — module-scoped regression case generation
- `failure_explainer.txt` — agentic failure root-cause analysis

## AI Tools Used

Full transparent log: **[AI_USAGE_LOG.md](AI_USAGE_LOG.md)**

## CI/CD

GitHub Actions workflow runs on push:
- Generates test cases (mock LLM)
- Runs API + UI tests on Chromium
- Uploads reports as artifacts

## Future Improvements

- **Self-healing locators** — LLM suggests updated selectors on DOM change
- **Flaky test classifier** — learn pass/fail/retry patterns over N runs
- **RAG over past failures** — retrieval-augmented fix suggestions
- **Parallel sharding** — pytest-xdist for large suites
- **Allure reporting** — richer HTML dashboards

## Author

Built for TestMu AI SDET-1 assignment — demonstrating AI-wielding ability, not just AI usage.