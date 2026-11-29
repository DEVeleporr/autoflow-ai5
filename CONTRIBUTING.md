# Contributing

Start a feature branch from main, keep financial state transitions in backend services and add regression coverage for changes to approval, posting and replay behavior. Use fictional invoice data.

From an activated environment at the repository root:

```sh
python -m pip install -r backend/requirements-dev.txt
python -m pytest
ruff check .
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
cd frontend
npx playwright install chromium
cd ..
python -m scripts.e2e
```

The browser harness generates an ephemeral credential and database, starts API and worker, and removes its data after the test. To use installed Chrome set CHROME_CHANNEL=chrome. Pytest defaults to a temporary SQLite database. TEST_DATABASE_URL must name a disposable PostgreSQL database because fixture setup clears test tables. CI runs PostgreSQL regressions, builds and boots Compose, tests the compiled browser app and checks dependencies and Python source.

For a new operations domain, separate extraction and policy from storage, allocate its own job type and ledger semantics, add domain-specific approval checks, then validate restart and duplicate behavior before enabling a worker.
