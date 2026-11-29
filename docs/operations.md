# Operating the platform

## Intake and review

Operators can upload a labelled UTF-8 invoice, a text-bearing PDF of up to 20 pages, or an EML containing one supported attachment. Requests are limited to 2 MiB, including email encoding. Use one label and value per line as in the fixtures. Scanned PDFs with no text enter exception review. Only approvers and administrators can retrieve original bytes. Incoming attachments are stored under a SHA-256 digest in the database and served as downloads.

For an IMAPS mailbox, configure IMAP_HOST, IMAP_USER and IMAP_PASSWORD for a dedicated inbox with TLS and an allowed app password. Run `python -m scripts.mailbox` as a scheduled job using the same database settings as the API. It reads up to 50 unread messages per invocation. Successful messages and permanently rejected formats are marked seen after the database commit. Transient connection failures can be retried. Use Integration Service with the organization's approved OAuth connection when basic mailbox credentials are unavailable.

Matching uses vendor, invoice number, currency and the full purchase order amount. Currency amounts are stored in minor units. The example policy uses one invoice per order and a threshold of 10,000 in each supported currency. Taxes must lie between zero and total. Split orders, credit notes and exchange rate conversion need additional policy. Any unresolved discrepancy prevents approval. Reject it with a reason and upload corrected bytes. An independent approver must review high values and model-suggested fields.

## AI settings

Leave AI_PROVIDER=rules for local operation. For provider-assisted analysis, set AI_PROVIDER=openai or gemini, set AI_MODEL to a model enabled for your account, and configure its server-side key. Restart the API. The assistant sends the user's question and aggregate workload counts. Set AI_EXTRACT_DOCUMENTS=true only when the data owner has approved transmitting invoice text to the provider. This enables missing-field suggestions on unstructured text. Existing labelled fields take priority and model-assisted invoices enter review. A provider failure leaves unresolved fields in review. The assistant has no executable tools. [OpenAI chat interface](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=chat) · [Gemini generateContent](https://ai.google.dev/api/generate-content)

## Monitoring and recovery

Use Jobs for individual attempts, Queue for waiting and escalated work, and System health for the last worker heartbeat. Admins can pause dispatch while intake continues. In-flight jobs can finish. On transient local execution failures the worker makes at most three attempts. On restart it checks running jobs older than ten minutes. Unknown UiPath outcomes escalate for human reconciliation. In Orchestrator search the job reference stored in the local job ID and inspect the terminal state and logs before changing a workflow. Preserve the incident and decision in your change-management record. The application provides no blind replay of a remote job.

The ERP ledger uses a unique invoice and purchase order key. Posting, terminal job state and audit entries commit together. Export ledger and events in Reports and Audit log. In-app workflow notifications derive from recorded events and survive restarts.

## Deployment

Build a release image from the reviewed Git revision and use the same image for API and worker. Keep PostgreSQL private, enable encrypted disks, TLS and backups. Run the initial migration and provision accounts before exposing the ingress. The API and worker apply numbered migrations at startup. PostgreSQL serializes migration runners with an advisory lock. Verify restoration of both metadata and documents together in a disposable database. Restrict production database access to the service identities and operators responsible for recovery. For larger installations, move parsing to isolated workers, add external append-only audit retention, object storage and organization-specific retention policies.

Native installations can use Windows unattended Robots remotely. The app and worker do not require a Windows desktop for simulation. The supplied Docker image contains the simulator. For live dispatch run a native worker with the official uip CLI, an authenticated dedicated identity and access to the same PostgreSQL database, then stop the Compose simulation worker. Apply the same ROBOT_MODE to API and worker. Test in a nonproduction folder before rollout.

## Troubleshooting

| Symptom | Check |
|---|---|
| Login succeeds but upload is hidden | The viewer role is read-only. An admin manages account roles in Users. |
| Registration closed | Provision an account from the console. ALLOW_REGISTRATION=true grants new users viewer access to this organization's records. |
| Queued invoices remain pending | Inspect worker heartbeat, workflow pause state and the API/worker database URLs. |
| High-value approval disabled | Use a reviewer account distinct from the uploader. Discrepancies require rejection and corrected data. |
| Empty landing page or 404 at root | Build the frontend before starting FastAPI. Use Vite for hot reload. |
| CLI fails, unknown response or timeout | Reconcile the job reference in Orchestrator. Check folder access, runtime and package arguments. |
| Existing setup reports that .env exists | Keep the existing signing key and database password. Edit the file explicitly for configuration changes. |

## Release acceptance

Run the tests in CONTRIBUTING.md. Verify backup restoration, identity provisioning, gateway limits, malware screening and incident handling with the deployment owner. For a connected tenant also exercise a successful robot, robot fault, interrupted network response, and rejection at Action Center if that extension is deployed.
