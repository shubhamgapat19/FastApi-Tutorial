# Phase 6 — Testing & Quality

Writing tests that actually catch bugs, and tooling that keeps code clean automatically.

## Structure

```
Phase_6_Testing_Quality/
├── 01_TestClient/              → httpx-based TestClient, first API tests
├── 02_Pytest_Fixtures/         → Fixtures, conftest, parametrize
├── 03_DB_Testing/              → Test database, transactions, isolation
├── 04_Dependency_Overrides/    → Mocking dependencies in tests
├── 05_Async_TestClient/        → httpx.AsyncClient, async test patterns
├── 06_Code_Quality/            → Ruff, mypy, pre-commit hooks
```

## Timeline

- Week 11: All 6 lessons (testing is fast to learn, practice makes perfect)

## Key Concepts

| Topic | Why It Matters |
|-------|---------------|
| TestClient | Test endpoints without starting a server |
| Pytest Fixtures | Reusable setup/teardown, DRY tests |
| DB Testing | Isolated tests that don't corrupt real data |
| Dependency Overrides | Swap real services for fakes in tests |
| Async TestClient | Test async endpoints properly |
| Code Quality | Catch bugs before they reach production |

## Prerequisites

- Phase 5 complete (project structure, async concepts)
- `pip install pytest httpx pytest-asyncio`
