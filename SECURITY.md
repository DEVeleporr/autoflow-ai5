# Security model

This is a single-organization workspace. Viewers can read operational and financial records. Public registration is disabled by default. Operators can submit invoices, approvers can inspect source documents and decide exceptions, and admins can manage roles, reference data and dispatch. An uploader cannot authorize their own sensitive invoice. Model instructions and remote outcomes do not override these checks.

Passwords use Argon2id. Signed, short-lived bearer tokens are kept in browser session storage. Authorization re-reads the user's current role on every request. Host the application behind HTTPS, apply a strict deployment-specific Content Security Policy and protect the ingress with request size, timeout and distributed rate limits. The bundled rate limiter is per API process. Use an identity provider, MFA and centralized token revocation for a production enterprise rollout.

Generate secrets with scripts/configure.py, keep .env out of Git and supply secrets from a managed store in deployment. Serve attachments only through the authenticated download route. Protect the database volume, backups and worker host with encryption and access controls. For external senders, scan incoming files with an approved malware engine and isolate parsers with resource limits. The simulator includes file type, size and page checks. Financial postings use bound SQL parameters and unique transaction keys.

Keep original invoice data, production event exports, tokens and mailbox credentials out of issue reports. Report vulnerabilities privately to the repository owner using the organization's approved channel. Rotate compromised secrets and revoke affected identities.
