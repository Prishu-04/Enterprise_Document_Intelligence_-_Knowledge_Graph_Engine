# Operational, data, privacy and security feasibility

> Part of the [feasibility study](feasibility-study.md). Section numbers are those of the study.

## 5. Operational feasibility

### 5.1 Developer machine (estimates, to be benchmarked in M3)

| Resource | Minimum | Comfortable |
|---|---|---|
| CPU | 4 cores | 8 cores |
| RAM | 8 GB, running services selectively | 16 GB |
| Free disk | 20 GB | 40 GB |
| GPU | Not required | Optional, for bulk re-embedding |
| OS | Windows with WSL2, macOS or Linux | Same |

- **CPU:** the small embedding model is expected to be adequate for MVP volumes. Throughput was not measured. Topic fitting at hundreds of documents should be light.
- **Models:** about 133 MB of weights for the proposed model plus tokenizer files. Download once, cache in a volume, pin the revision, support offline start.
- **Concurrency:** start with one worker process; each additional one may load its own model copy.

### 5.2 Operations

| Area | MVP approach |
|---|---|
| External API | Timeouts, bounded retries with jitter, circuit breaker, cached extraction results. Without the LLM, upload, search and topics still work; answering and extraction show a clear unavailable or pending state. |
| Secrets | Environment variables; `.env.example` only in git; secret scanning; log redaction; separate keys per environment; documented rotation. Key stays server-side. |
| Backup | `pg_dump` plus a copy of the file volume taken as one set, encrypted, kept off the host. Redis is not the source of truth: job state lives in PostgreSQL and lost jobs are re-queued. Models are re-downloadable. |
| Restore | Scripted restore into an empty environment, rehearsed before release. Proposed targets: lose at most 24 h of data, restore within 4 h. |
| Monitoring | JSON logs with request and job IDs, liveness and readiness endpoints, queue depth, job failure and retry counts, LLM latency, errors and token use. No separate metrics stack in MVP. |
| Support | Best effort by the maintainers. No uptime commitment. Monthly dependency and security update pass. |

## 7. Data, privacy and security feasibility

Feasible for an MVP if the following are requirements from the start. This is not a legal or compliance assessment.

| Area | Required control |
|---|---|
| Multi-tenancy | `workspace_id` on every tenant row, vector and graph edge; derived from the authenticated membership, never from the client alone; composite foreign keys; scoped repository layer. Add [PostgreSQL row-level security](https://www.postgresql.org/docs/18/ddl-rowsecurity.html) as a second layer, with an application role that is not owner or superuser (those can bypass it), `FORCE ROW LEVEL SECURITY` and transaction-local context. Cache keys include the workspace. Topics and entities are never merged across workspaces. |
| File handling | Extension, signature and size allow-list; proposed limits 25 MB and 300 pages; DOCX expansion and XML entity limits; no macros or external links followed; random storage names outside the web root; parsing in the worker with time and memory limits; encrypted or corrupt files rejected clearly. Malware scanning is deferred and listed as a limitation. |
| Prompt injection | Document text is untrusted data. [OWASP notes that retrieval does not fully remove the risk](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). The model gets no tools, secrets or write access; output is validated; rendered answers allow no raw HTML or remote images; injected-instruction fixtures are tested. Residual risk remains: a hostile document can still bias an answer. |
| External processing | In the retrieved [Gemini API terms](https://ai.google.dev/gemini-api/terms-archive/terms_10_07_25?authuser=2) (version effective 2025-10-07), content sent to unpaid services is used to improve Google products, and paid services are treated differently; regional rules also apply. The [earlier archived version](https://ai.google.dev/gemini-api/terms-archive/terms_09_25_25?authuser=3) says not to submit sensitive, confidential or personal data to unpaid services. **Check the current terms.** Provide a per-workspace switch for external processing, off by default, and send only the passages needed. |
| Retention and deletion | Deletion removes file, chunks, vectors, graph evidence, orphaned entities and relations, topic assignments, cached answers and queued jobs, idempotently. Topic models are refitted. Backups expire on a schedule (proposed 30 days). Data already sent to a provider follows the provider's retention. |
| Auditability | Append-only audit table: actor, workspace, action, object ID, time, outcome. Cover login, upload, access, query, delete, membership change. No document text, tokens or passwords. Tamper-proof storage is deferred. |
| Authentication | Salted adaptive password hashing, expiring sessions or tokens, rate limits, TLS outside localhost. Mechanism chosen in design. |
