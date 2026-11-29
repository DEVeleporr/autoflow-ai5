# AutoFlow AI

An invoice operations workspace for finance teams. Intake, exception review, job execution, simulated payments and audit history share a transactional database. The default configuration runs entirely on your own machine.

## Invoice walkthrough

The $2,480 invoice posts automatically. The $14,800 invoice waits for an independent reviewer. Both payments are simulated.

![Recorded invoice upload, review and ERP posting](docs/demo/invoice-walkthrough.gif)

## Start with Docker

Install Docker with the Compose plugin and Python 3.11 or newer. Run from the repository root on macOS, Linux or Windows.

```sh
python3 scripts/configure.py
docker compose up --build -d
docker compose exec api python -m scripts.account operator@example.org operator
docker compose exec api python -m scripts.account reviewer@example.org approver
docker compose exec api python -m scripts.account admin@example.org admin
docker compose exec api python -m scripts.seed
```

On Windows use `py scripts/configure.py` for the first command. Each account command prompts privately for a password. The seed command is optional. Open [the workspace](http://localhost:8000) and sign in. The API schema and interactive explorer are at [Swagger UI](http://localhost:8000/docs). Compose stores PostgreSQL data in a named volume. Stop with `docker compose down`.

## Try the workflow

| Synthetic input | Expected outcome |
|---|---|
| `sample-data/northstar.txt` or `inbound.eml` | USD 2,480 matches PO-401. The worker posts a single simulated payment. Re-upload returns the original invoice. |
| `sample-data/forma.txt` | USD 14,800 matches PO-402 and enters independent review. The approver supplies a reason before execution. |
| `sample-data/atlas.txt` | USD 990 exceeds the USD 850 order. Reject and submit a corrected document. |

For a manual walkthrough on an empty ledger, upload these files before seeding. For a populated dashboard, seed first. The monitor refreshes every five seconds. The register shows the latest 500 records, audit history shows the latest 300 events, and CSV reports cover the full history.

## Native development

Use Python 3.11+, Node 22.12+ or 24, and npm. From the root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
python scripts/configure.py
npm --prefix frontend ci
npm --prefix frontend run build
python -m scripts.account admin@example.org admin
python -m scripts.seed
python -m uvicorn backend.app:app --port 8000
```

In a second terminal activate the same environment and run `python -m backend.worker`. The default native database is `autoflow.db` in the current directory. Use the repository root in both terminals. To use PostgreSQL set `DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST/DB` in the ignored .env file before starting either process. On Windows create the environment with `py -m venv .venv` and activate with `.\.venv\Scripts\Activate.ps1`. Alternatively invoke `.venv\Scripts\python.exe` directly. For hot reload, run `npm --prefix frontend run dev`; Vite proxies API requests to port 8000.

## Repository guide

| Directory | Responsibility |
|---|---|
| frontend | React, TypeScript, Vite, Tailwind, Vitest and Playwright |
| backend, database | FastAPI, authentication, migrations, reference records, durable robot worker |
| agents, integrations | Extraction and policy, optional model providers, Orchestrator job adapter, email/PDF parsing |
| scripts, sample-data | Provisioning, synthetic fixtures, mailbox ingestion and isolated browser testing |
| uipath | Robot contract, configuration and tenant acceptance instructions |
| tests, .github/workflows | API and policy regression tests, PostgreSQL CI, container health checks and security scans |

Read the [architecture and roadmap](docs/architecture.md), [operations guide](docs/operations.md), [UiPath integration guide](docs/uipath.md), [security model](SECURITY.md) and [contributor instructions](CONTRIBUTING.md).
