# Testomat.io Test Automation Framework

[![E2E Tests](https://github.com/StacyDev/testomat_tests/actions/workflows/tests.yml/badge.svg?branch=master)](https://github.com/StacyDev/testomat_tests/actions/workflows/tests.yml)

Python test automation framework for [testomat.io](https://testomat.io) — a test management web app.
Covers **web UI** (Playwright, plus a smaller Selenium suite) and **REST API** (requests + Pydantic) testing, with CI in
GitHub Actions and Allure reporting.

## Tech stack

| Area          | Tools                                                      |
|---------------|------------------------------------------------------------|
| Language      | Python 3.14                                                |
| Test runner   | pytest (fixtures, `parametrize`, markers)                  |
| UI automation | Playwright (sync API), pytest-playwright, Selenium         |
| API testing   | requests, Pydantic models for request/response validation  |
| Test data     | Faker                                                      |
| Reporting     | Allure, pytest-html, Playwright traces, screenshots, video |
| Code quality  | Ruff (linter + formatter)                                  |
| Dependencies  | uv (`pyproject.toml`, `uv.lock`)                           |
| CI/CD         | GitHub Actions, Allure report published to GitHub Pages    |

## What is tested

**Web UI**

- Login: valid login and negative cases (empty fields, wrong password, non-existent user, very long input, SQL injection
  and XSS payloads)
- Projects: create (Classic / BDD), delete, search
- Company switching, free plan vs enterprise plan behaviour
- Feature flags set via cookies

**Web UI — Selenium**

- Login: valid and invalid credentials
- Projects: search

**API**

- Suite creation: positive case and negative case (missing title)
- Test case creation: positive case and negative case (missing suite ID)
- Response validation with strict Pydantic models; "relaxed" models allow invalid payloads for negative tests

## Design approach

- **Page Object Model** — each page is a class in `src/web/pages/`, shared UI parts in `src/web/components/`
- **Application object** — `Application` gives tests one entry point to all pages
- **Method chaining** — page methods return the page, so steps read as one flow:
  `app.projects_page.is_loaded().open_company_projects(name).click_create_project()`
- **API controllers** — one class per API resource in `src/api/controllers/`
- **Fixtures for setup and cleanup** — login state is saved once per session (`storage_state`) and reused; test projects
  are deleted after tests
- **Debug artifacts** — Playwright traces are saved only for failed tests and attached to Allure with a screenshot;
  videos are recorded on local runs
- **Why both Playwright and Selenium** — Playwright is the main framework. The Selenium suite covers the same
  login and search flows to show the other widely used tool: since Selenium has no built-in auto-waiting, it uses
  custom wait and action helpers (`src/web/selenium/core/`)

## Project structure

```text
src/
  api/
    controllers/        # API clients per resource (suites, tests)
    models/             # Pydantic request/response models
  web/
    pages/              # Page Objects
    components/         # Reusable UI components (side bar)
    selenium/           # Selenium page objects and wait/action helpers
    application.py      # Entry point to all pages
tests/
  api/                  # API tests
  web/                  # UI tests (Playwright)
    selenium/           # UI tests (Selenium)
  fixtures/             # pytest fixtures: config, browser, app, API, cleanup
  conftest.py           # Fixture registration and pytest hooks
.github/workflows/      # CI pipelines
```

## How to run locally

1. Install [uv](https://docs.astral.sh/uv/) and dependencies:

```bash
uv sync
uv run playwright install chromium
```

2. Create a `.env` file in the project root (it is git-ignored):

```dotenv
BASE_URL=https://app.testomat.io
BASE_APP_URL=https://app.testomat.io
EMAIL=your_email
PASSWORD=your_password
TOKEN=your_api_token
```

3. Run tests:

```bash
uv run pytest                 # all tests
uv run pytest -m smoke        # smoke suite
uv run pytest -m regression   # regression suite
uv run pytest -m api          # API tests only
```

4. Open the Allure report (requires the [Allure CLI](https://allurereport.org/docs/install/) and Java):

```bash
allure serve test-result/allure-results
```

## CI/CD

**Full pipeline** (`.github/workflows/tests.yml`) — all tests:

1. **Lint** — Ruff check and format check
2. **Smoke tests** — run first, as a quality gate
3. **Regression tests** — run only if smoke tests pass
4. **Publish report** — Allure report deployed to GitHub Pages

**API pipeline** (`.github/workflows/api_tests.yml`) — an alternative, faster flow that runs only API tests (no
browser): lint → API smoke → API regression.

Both pipelines are triggered by pull requests to `master`, a weekday schedule, and a manual run with suite choice
(smoke / regression / all). Credentials are stored as GitHub Secrets.

## Author

**Anastasiia (Stacy) Pavlenko** — QA Engineer
[LinkedIn](https://www.linkedin.com/in/anastasiia-pavlenko-stacy-qa/)
