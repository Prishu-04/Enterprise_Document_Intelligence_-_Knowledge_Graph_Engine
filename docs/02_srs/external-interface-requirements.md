# External interface requirements

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

### 2.1 Product perspective
A new, standalone modular application: web frontend, API, background worker, PostgreSQL with pgvector, Redis and a file store, started with Docker Compose. The language model is reached through a provider-neutral interface; Gemini is the default and the only external service required at run time (other providers: CR-010). Model files are downloaded once.

### 2.3 Operating environment
Single host. Linux containers on Linux, macOS (Apple silicon) or Windows 11 with WSL2. Python 3.12. CPU only; GPU optional. Minimum 4 cores, 8 GB RAM, 20 GB free disk; 16 GB RAM recommended (estimates from the study). Supported browsers are in NFR-PORT-002. Exact versions are pinned in design.

## 8. API requirements (contract level)


#### API: API contract

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| API-001 | **Versioned contract.** The API shall be served under /api/v1 and described by a committed OpenAPI document. | Must | - |
| API-002 | **Error envelope.** Every non-stream error shall return the structure in section 8.2 with a stable code and request ID. | Must | - |
| API-003 | **Pagination.** List endpoints shall use cursor pagination with a default of 20 and maximum of 100 items; search follows FR-SRCH-003. | Must | - |
| API-004 | **Idempotency.** Upload, question, retry and extraction requests shall accept an idempotency key valid for 24 h. | Must | - |
| API-005 | **Asynchronous operations.** Operations that exceed one request, including processing, topics, extraction and deletion, shall return 202 with an object or job that reports status. | Must | - |

### 8.1 Operation groups
Paths are indicative; design fixes names and payloads. All except registration, sign-in, renewal and health require authentication. Workspace resources are addressed under a workspace and re-authorized.

| Group | Operations |
|---|---|
| Authentication | Register, sign in, renew, sign out, change password, current user |
| Workspaces | Create, list, read, delete; members; settings; usage and status |
| Documents | Upload, list, read, read text, retry, delete |
| Topics | Request refresh, read current run, list topic documents |
| Search | Search with filters |
| Chat | Ask (stream), list, read and delete own history, read citation |
| Graph | Request extraction, read job, search entities, neighbourhood, evidence |
| Feedback | Create or update, list for owner |
| Audit | List for owner |
| Operations | Liveness, readiness; operator measures |

### 8.2 Error structure
`{ "error": { "code": "STABLE_CODE", "message": "readable text", "request_id": "id", "details": [] } }`. `details` lists field problems and never contains secrets or other users' data.

### 8.3 Error semantics

| HTTP or state | Codes | Meaning and client action |
|---|---|---|
| 400 / 422 | VALIDATION_ERROR | Correct the input |
| 401 | UNAUTHENTICATED, INVALID_CREDENTIALS | Sign in |
| 403 | FORBIDDEN, REGISTRATION_DISABLED, EXTERNAL_PROCESSING_DISABLED | Not permitted; for the last, an owner may enable it |
| 404 | NOT_FOUND, USER_NOT_FOUND | Missing or not visible. USER_NOT_FOUND only for owner member addition |
| 409 | DUPLICATE_DOCUMENT, INVALID_STATE, LAST_OWNER, IDEMPOTENCY_CONFLICT, CAPACITY_EXCEEDED | Resolve the conflict |
| 413 / 415 | FILE_TOO_LARGE / UNSUPPORTED_FILE | Use a permitted file |
| 422 | EMPTY_FILE, UNSAFE_FILE | Use a different file |
| 429 | RATE_LIMITED, BUDGET_EXCEEDED | Wait as indicated, or ask the operator about budget |
| 503 | SERVICE_UNAVAILABLE | Retry later; nothing is claimed as saved |
| Document FAILED | TOO_MANY_PAGES, UNSAFE_FILE, NO_EXTRACTABLE_TEXT, ENCRYPTED_FILE, CORRUPT_FILE, RESOURCE_LIMIT, CAPACITY_EXCEEDED, PROCESSING_ERROR | Fix the file or retry |
| Stream or job error | PROVIDER_TIMEOUT, PROVIDER_RATE_LIMITED, PROVIDER_BLOCKED, PROVIDER_INVALID_RESPONSE, SERVICE_UNAVAILABLE, BUDGET_EXCEEDED | Ask or run again where permitted |

A registration attempt with an existing email returns VALIDATION_ERROR with a generic message and is rate limited; without email verification some account discovery remains possible (limitation, D-07).

### 8.4 Stream event contract

| Event | Content | Rule |
|---|---|---|
| meta | answer ID, request ID | Exactly once, first |
| delta | draft text | Zero or more; unverified |
| heartbeat | none | At least every 15 s |
| done | status ANSWERED or INSUFFICIENT_EVIDENCE, final text, citations | Terminal; final text replaces the draft |
| error | code, message, request ID | Terminal; status FAILED |

A connection that ends without a terminal event means INTERRUPTED. Errors found before the stream opens use normal HTTP errors. Automatic resume is not offered.
