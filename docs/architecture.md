# Architecture and delivery roadmap

1. Establish the independent feature branch and verify UiPath service availability, folder security and job dispatch interfaces.
2. Implement database migrations, identity, least-privilege roles, reference data and private document storage. Verify fresh installation and authorization failures.
3. Implement email-file and manual intake, extraction, matching, approval gates, durable jobs, ledger and event history. Exercise duplicate, rejection and interrupted execution paths.
4. Connect a responsive operations console to the API. Validate intake, review, monitoring, reporting and admin flows.
5. Package PostgreSQL and the application with Compose. Run regression tests and build checks, record outstanding tenant acceptance steps, then publish for review.

```mermaid
flowchart LR
    Mail[EML attachment] --> API
    Upload --> API[FastAPI / JWT]
    API --> Rules[Extract and match]
    Rules --> Review[Independent reviewer]
    Rules --> Jobs[Durable job queue]
    Review --> Jobs
    Jobs --> Worker
    Worker --> Robot[Simulator or UiPath Orchestrator]
    Robot --> Ledger[Simulated ERP ledger]
    API --> DB[(PostgreSQL)]
    Worker --> DB
    DB --> Console[Operations console via API]
```

The deployment boundary is one organization. Both worker and API use the same database. Document bytes, extracted fields, decisions and job state are transactional. PostgreSQL is the deployment store and SQLite supports single-host development. Every financial posting is simulated. External model output is advisory only. Approval and posting authority remain in deterministic server code.
