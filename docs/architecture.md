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

## State transitions

| Current state | Event and policy | Next state |
|---|---|---|
| New document | Match vendor, PO, total, currency, tax and invoice identity | Queued when all checks pass; otherwise Review |
| Review | Independent approver accepts a high value or verifies model-extracted fields | Queued |
| Review | Reviewer rejects and records a reason | Rejected; a corrected document can claim the released invoice identity |
| Queued | Worker claims job and reserves its PO | Running |
| Running | Confirmed execution, unique invoice and PO, transaction committed | Posted |
| Running | Local transient failure with attempts remaining | Queued |
| Running | Duplicate PO, exhausted attempts or ambiguous remote result | Escalated |

The worker commits its claim before external dispatch. A database reservation prevents two invoices for the same PO from reaching the robot. The claim's attempt number fences off late job completions. The append-only application event stream records actor, UTC timestamp, action, subject and reason. ERP amount summaries are grouped by currency.

## Extension roadmap

1. **Tenant pilot.** Bind a nonproduction UiPath process and runtime, validate output contracts, then test robot failure and uncertain delivery with a process owner. Capture a reconciliation procedure and an approval audit sample.
2. **Document coverage.** Evaluate a labelled sample by vendor and layout in Document Understanding. Measure field accuracy and manual-review volume before changing the extraction policy. Add controlled support for scans, credits and split orders.
3. **Enterprise operations.** Integrate SSO, centralized rate limiting, enterprise audit retention and restore exercises. Load-test intake and worker contention against the target PostgreSQL service.
4. **New business domains.** Introduce a separate domain aggregate for procurement requests or HR onboarding, reuse role checks and event history, and define independent approval and idempotency rules for each side effect.
