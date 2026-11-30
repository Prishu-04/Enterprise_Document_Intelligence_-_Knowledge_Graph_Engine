# Software Requirements Specification: Enterprise Document Intelligence & Knowledge Graph Engine

| Field | Value |
|---|---|
| Lifecycle stage | 2 of 7: SRS |
| Version | 0.2 draft, 2026-11-30 |
| Status | Awaiting approval |
| Baseline | [feasibility study](../01_feasibility/feasibility-study.md), [open questions](../01_feasibility/open-questions.md), project directory guide (supplied 2026-11-30) |
| Companions | [acceptance-criteria.md](acceptance-criteria.md), [requirements-traceability-matrix.csv](requirements-traceability-matrix.csv) |

## 0. Approval basis and proposed changes

The request for this SRS referred to the **approved** feasibility study. No individual answers to conditions C1-C4 were given, so this draft **assumes** the published defaults. Please confirm them (decisions D-01 to D-05).

Items below differ from, or add to, the study. They are **not approved scope**. Requirements that depend on one show `Proposed (CR-nnn)` in the traceability file and can be removed or changed if it is rejected.

### 0.1 Change requests

| CR | Proposed change | Why | If rejected | Added effort, estimate |
|---|---|---|---|---|
| CR-001 | Add answer feedback (rating, reasons, comment) | Requested journey; not in study section 11 | Remove FR-FDBK and journey J11 | 6-12 h |
| CR-002 | Add administration: operator commands, owner status and audit views. No platform-wide web administrator | Study names audit log and two roles only | Audit recorded but not viewable; maintenance by direct database work | 10-18 h |
| CR-003 | Store each user's questions, answers and citations; private to that user; no multi-turn context | Needed to open citations later and attach feedback; study mentions cached answers only | No history; feedback limited to the open session | 6-12 h |
| CR-004 | Open registration (can be disabled), owners add registered users, password change; no email verification, invitations or self-service reset | No email service exists in the study | Operator creates all accounts | 2-6 h |
| CR-005 | Enforce 500 documents and 50,000 chunks per deployment | Turns a study assumption into a limit | Behaviour above tested size is undefined | 2-4 h |
| CR-006 | Add targets: other API latency, page load, accessibility, usability, coverage, hit-rate, faithfulness, false abstention, data formats | Request requires measurable quality attributes the study did not set | Those items become unmeasured or removed | 15-35 h |
| CR-007 | Keep a deletion record outside backups and reapply it on restore | Without it, a restore brings deleted data back | Accept resurrection until backups expire and say so to users | 4-8 h |
| CR-008 | Add extracted-text document viewer and metadata search filters | Requested journeys; study does not describe them | Citation view shows the passage only; no filters | 8-16 h |
| CR-009 | Enlarge evaluation set to at least 100 questions, at least 50 held out with at least 15 unanswerable | Study allows 60-100 questions with 15-20 unanswerable in total, too few held out for S05 and S06 | Report results with very wide uncertainty | 6-12 h |
| CR-010 | Selectable providers: Gemini, OpenAI, local Ollama; xAI Grok optional | Directory guide asks for them; study assessed Gemini only | Gemini only, behind the neutral interface | 16-32 h |
| CR-011 | Optional local reranking | Directory guide includes it; study deferred it | RAG-04 covers context assembly only | 8-16 h |

If all are accepted the rough addition is **83-171 hours** on top of the study's 440-840 (about 523-1,011). These are unmeasured estimates. Decision D-05 must account for them.

### 0.2 Clarifications (interpretations of the study)

| ID | Clarification |
|---|---|
| CL-01 | External processing is off by default (study section 7). So question answering and graph construction do not work in a new workspace until an owner enables it. Search and topics do. |
| CL-02 | Graph construction is started on request (study section 8.3, "extraction on demand"), not automatically after upload. |
| CL-03 | "Inspect a document" means metadata and extracted text; rendering or downloading the original file is out of scope. |
| CL-04 | Study targets S01-S15 are adopted as provisional (Q11). |
| CL-05 | Each question is answered on its own, without earlier questions as context. The study does not include conversational follow-up. |
| CL-06 | Topic modelling compares K-Means and LDA, as the directory guide names them; NMF becomes an optional comparison. FR-TOP requirements are unchanged. |
| CL-07 | The directory guide adds an Acceptance stage between system testing and maintenance. Passing tests does not replace stakeholder sign-off. |
| CL-08 | The guide lists "PDF, DOCX, TXT, HTML, etc." under parsers. HTML and other formats stay out of the MVP. |
| CL-09 | Parsers are built in ML-01 in `packages/document_processing/`; RAG-01 reuses them and adds chunking. |

## 1. Introduction

### 1.1 Purpose
This document states what the product must do and how it will be accepted. It is the input to system design. It does not fix implementation, schemas or screen layouts.

### 1.2 Scope
A self-hosted web application in which teams upload documents into isolated workspaces, group them by topic, search them, ask questions answered with traceable citations, and explore a small knowledge graph of entities found in them.

### 1.3 Definitions

| Term | Meaning |
|---|---|
| Workspace | Isolation boundary (tenant) for documents and everything derived from them |
| Document | One uploaded file and its derived data |
| Chunk | Ordered passage of at most 400 embedding-model tokens |
| Locator | Source position: PDF page index; DOCX heading path and paragraph or table index; TXT line range |
| Topic | Group derived from whole-document content; never used as evidence |
| Embedding | Vector for a chunk, used for retrieval |
| Entity, relation | Graph item extracted from a chunk and backed by evidence |
| Hybrid retrieval | Fusion of keyword and vector rankings |
| Citation | Link from an answer statement to a retrieved chunk and its locator |
| Abstention | Reply that the available evidence is insufficient |
| External processing | Sending questions or passages to the language model provider |
| SSE | Server-Sent Events, a one-way HTTP stream |
| p95 | 95th percentile |
| Core journeys | J01-J12; core pages are the pages they use |
| Must, Should | Must is required for release; Should may be deferred with a recorded limitation |

## 2. Overall description

### 2.1 Product perspective
A new, standalone modular application: web frontend, API, background worker, PostgreSQL with pgvector, Redis and a file store, started with Docker Compose. The language model is reached through a provider-neutral interface; Gemini is the default and the only external service required at run time (other providers: CR-010). Model files are downloaded once.

### 2.2 Target users

| User | Main tasks |
|---|---|
| Analyst or knowledge worker | Upload, search, ask with citations, explore entities |
| Team lead (workspace owner) | Manage members and data policy, run extraction, review audit and feedback |
| Operator | Install, back up, restore and maintain the deployment |

### 2.3 Operating environment
Single host. Linux containers on Linux, macOS (Apple silicon) or Windows 11 with WSL2. Python 3.12. CPU only; GPU optional. Minimum 4 cores, 8 GB RAM, 20 GB free disk; 16 GB RAM recommended (estimates from the study). Supported browsers are in NFR-PORT-002. Exact versions are pinned in design.

### 2.4 Assumptions
English content; digital PDF, DOCX and TXT; up to 500 documents and 50,000 chunks per deployment; fewer than 10 concurrent users in normal use; uploaded documents are public or synthetic, with no regulated or confidential data (D-04); account email addresses and names appearing in public documents may still be personal data (D-14); developers can obtain a Gemini key.

### 2.5 Constraints
- Lifecycle order, and within coding: ML, RAG and knowledge graph, backend, frontend.
- Stack: scikit-learn, sentence-transformers, PostgreSQL with pgvector and full-text search, FastAPI, Redis, background worker, Next.js, TypeScript, Tailwind, Docker Compose.
- No Kubernetes, Neo4j, second vector database or microservices without an approved decision record (ADR).
- PDF parser chosen to satisfy the licence decision D-03.
- No real secrets in the repository; minimal paid services.
- Repository layout and sub-stage order follow the project directory guide.

### 2.6 Dependencies
Gemini API terms, quota and model availability; package, image and model downloads; a labelled evaluation set (MLQ-001); a decision on the two reference repositories (not yet supplied, D-15).

### 2.7 Out of scope
OCR and scanned documents; XLSX, PPTX, HTML, email and image inputs; table and figure understanding; non-English content; external connectors; SSO and fine-grained permissions; email delivery; self-service password reset; account self-deletion (open decision D-14); original-file viewer or download; multi-turn conversational context; fine-tuning; reranking unless CR-011 is accepted; manual graph editing and advanced entity resolution; deep graph analytics; local or additional language model providers unless CR-010 is accepted; malware scanning; real-time collaboration; billing; mobile apps; high availability and autoscaling; compliance certification.

## 3. Roles and permissions

### 3.1 Roles

| Role | Definition |
|---|---|
| Visitor | Not signed in |
| Member | Signed-in user belonging to a workspace |
| Owner | Member with management rights; every workspace has at least one |
| Operator | Person with host access; not an application web role |

### 3.2 Permission matrix (proposed values: D-11)

All actions apply within one workspace. Visitors can only register and sign in. Non-members get no access.

| Action | Member | Owner |
|---|---|---|
| View documents, topics, graph; search | Yes | Yes |
| Upload documents | Yes | Yes |
| Retry or delete a document | Own uploads | Any |
| Ask questions (when enabled) | Yes | Yes |
| View or delete own question history; rate own answers | Yes | Yes |
| View another user's questions or answers | No | No |
| Refresh topics | Yes | Yes |
| Request graph extraction | No | Yes |
| Leave workspace | Yes | Yes, unless last owner |
| Add, remove or change members | No | Yes |
| Change external processing setting | No | Yes |
| View feedback, audit events, usage and status | No | Yes |
| Delete workspace | No | Yes |

Any signed-in user may create a workspace. The operator manages users and budgets by command line and has host-level access to stored data; this must be disclosed to users.

## 4. Behaviour models

### 4.1 Document states

| From | Allowed next states |
|---|---|
| (accepted upload) | UPLOADED |
| UPLOADED | QUEUED, DELETING |
| QUEUED | PARSING, FAILED, DELETING |
| PARSING | CHUNKING, QUEUED (automatic retry), FAILED, DELETING |
| CHUNKING | EMBEDDING, QUEUED, FAILED, DELETING |
| EMBEDDING | READY, QUEUED, FAILED, DELETING |
| READY | DELETING |
| FAILED | QUEUED (manual retry), DELETING |
| DELETING | DELETED |
| DELETED | none; only the deletion record remains |

Reindexing (FR-IDX-004) keeps the document READY on the old revision until the new one is complete. Topic runs and graph extraction have their own job states (PENDING, RUNNING, SUCCEEDED, PARTIAL, FAILED, CANCELLED) and never change a document's state.

### 4.2 Graph ontology (proposed: D-06)

| Relation | Allowed source to target |
|---|---|
| WORKS_FOR | Person to Organization |
| PART_OF | Organization to Organization; Location to Location; Concept to Concept |
| LOCATED_IN | Person or Organization to Location |
| RELATED_TO | Any entity type to Concept |

## 5. User journeys

| ID | Journey | Main flow | Alternative and failure flows | Requirements |
|---|---|---|---|---|
| J01 | Register and sign in | Register, sign in, see workspace list | Duplicate email, weak password, wrong credentials, rate limit, expired session | FR-AUTH-001 to 005 |
| J02 | Create or select workspace | Create or pick; add members | No workspace yet; non-member; last owner | FR-WS-001 to 005 |
| J03 | Upload documents | Choose files, see per-file result | Wrong type, too large, empty, duplicate, capacity, service down | FR-UPL-001 to 007 |
| J04 | Observe processing | Watch stages until ready | Warnings for unreadable pages; failure with reason | FR-DOC-001 to 003 |
| J05 | Retry a failure | Open failed document, retry | Permanent error fails again; not permitted; already retrying | FR-DOC-004 to 006 |
| J06 | Browse topic groups | Open topics, open a topic, open a document | Too few documents; experimental or stale; refresh fails | FR-TOP-001 to 004 |
| J07 | Inspect a document | Open metadata, text, topics, mentions; search and filter | Not ready; deleted; no permission | FR-DOC-007, FR-SRCH-001 to 003 |
| J08 | Explore graph entities | Owner extracts; search entity; view neighbours and evidence | Processing disabled; partial extraction; empty or truncated view | FR-GRAPH-001 to 006 |
| J09 | Ask a question | Enter question, watch draft, receive verified answer | Disabled; insufficient evidence; provider or budget error; interrupted | FR-CHAT-001 to 007, FR-WS-006 |
| J10 | Open citations | Select citation, see passage and locator | Source deleted; access removed | FR-CIT-001 to 004 |
| J11 | Provide feedback | Rate answer, add reason and comment | Update rating; comment too long | FR-FDBK-001 to 002 |
| J12 | Delete document or workspace | Confirm, item disappears, removal completes | Not permitted; deletion retried; wrong confirmation name | FR-DEL-001 to 004 |

## 6. Functional and non-functional requirements

This specification holds {{COUNTS}}. Acceptance criteria for each ID are in the companion file. **Refs** shows change requests (CR), pending decisions (D) and study metrics (S).

### 6.1 Measurement conditions
**Reference machine (proposed, D-10):** 8 logical CPU cores, 16 GB RAM, SSD, no GPU, all services on one host, external provider time reported separately. Performance data set: 50,000 chunks from permitted or synthetic text, spread over 3 workspaces with one holding at least 80%.

### 6.2 Functional requirements
{{FR}}

### 6.3 Non-functional requirements
Security requirements are in section 9.
{{NFR}}

## 7. Data requirements

{{DR}}

### 7.1 Data classes, retention and deletion (periods proposed: D-09)

| Data | Sensitivity | Kept until | Removed by | In backups |
|---|---|---|---|---|
| Account and membership | Personal | Membership removed; account kept (D-14) | Membership removal or workspace deletion | Yes, 30 days |
| Session credentials (hashed) | Secret | Expiry, at most 7 days | Sign-out, expiry | May be present; revoked on restore |
| Original files | Workspace content | Document or workspace deletion | Deletion job | Yes, 30 days |
| Extracted text and locators | Workspace content | Same | Cascade | Yes |
| Chunks and keyword index | Workspace content | Same | Cascade | Yes |
| Vectors | Derived content | Same, or superseded revision after reindex | Cascade; reindex cleanup | Yes |
| Topic runs, terms, assignments | Derived content | Latest successful run and one earlier | Cascade removes affected runs; refit | Yes |
| Entities and mentions | Derived content, may name people | Last supporting evidence removed | Cascade and orphan removal | Yes |
| Graph edges and evidence quotes | Derived content | Same | Cascade and orphan removal | Yes |
| Questions, answers, citations | Private to user | 90 days, user deletion or workspace deletion | Expiry; deletion; redaction when a source is deleted | Yes |
| Feedback | Workspace-visible comment | Its answer entry is removed | Cascade | Yes |
| Caches and queued jobs | Derived content or IDs | Cache at most 24 h | Expiry and deletion cascade | No |
| Provider usage records | Counts only | 365 days | Expiry | Yes |
| Audit events | IDs and actions | 365 days, including after workspace deletion | Retention job only | Yes |
| Operational logs | IDs, no content | 30 days | Rotation | No by default |
| Deletion record | IDs and times only | At least 35 days, longer than any backup | Expiry | Kept separately (CR-007) |

Removing a member keeps their uploaded documents in the workspace; their question history in that workspace is deleted. Data already sent to the provider follows the provider's terms and cannot be recalled by this system; the interface must say so. Legal retention duties have not been assessed (D-14).

## 8. API requirements (contract level)

{{API}}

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

## 9. Security requirements

{{SEC}}

### 9.1 Threats addressed
Cross-workspace access, credential attack and theft, malicious files, prompt injection, unsafe rendering, secret leakage, resource and cost abuse, audit tampering. Design must produce a threat model covering them. Not addressed in the MVP: malware scanning, tamper-proof external audit storage, protection against a malicious host operator.

### 9.2 Audited events
Registration; sign-in success and failure; sign-out; password change or reset; user disable or enable; workspace create and delete; member add, remove and role change; setting and budget change; upload accept and reject; document read of extracted text or citation; retry; delete request and completion; search and question (no text); extraction and topic requests; feedback submit; audit view; permission denial; backup, restore and operator commands.

## 10. ML and RAG quality requirements

{{MLQ}}

### 10.1 Review method
- **Gold set:** each answerable question lists the passages, by document and locator, that are sufficient to answer it, so labels survive re-chunking.
- **Recall@10:** gold evidence items found in the top 10 divided by all gold items, averaged over answerable questions. **Hit-rate@5:** share of questions with at least one gold item in the top 5. **Precision@5:** relevant results in the top 5 divided by 5.
- **Faithfulness and citation support** are different: faithfulness asks whether each claim is supported; support precision asks whether each citation supports its claim.
- **Uncertainty:** report counts and 95% intervals. At 85 of 100 the interval is roughly 77% to 91%, so small differences between runs are not evidence of change.
- A solo reviewer's bias is a recorded limitation.

## 11. Acceptance and traceability
Scenarios AT-01 to AT-22 and the release gate are in [acceptance-criteria.md](acceptance-criteria.md). The CSV maps every requirement to a proposed design module, test case, scenario and delivery sub-stage. Paths come from the directory guide and are confirmed in design. The sub-stage shown is where the requirement is first verified in full; supporting sub-stages contribute parts. After system testing, a release also needs recorded stakeholder acceptance (CL-07). Requirements assigned to Backend that ML or RAG touch are first met there through interfaces and test doubles.

## 12. Study metric mapping

| Study | Requirement | Study | Requirement |
|---|---|---|---|
| S01 | FR-EXT-001 to 003 | S09 | MLQ-009 |
| S02 | FR-UPL-002, FR-UPL-004, FR-EXT-005 | S10 | NFR-PERF-001 |
| S03 | NFR-SEC-001 | S11 | NFR-PERF-002 |
| S04 | FR-CIT-001, MLQ-004 | S12 | NFR-PERF-003 |
| S05 | MLQ-005 | S13 | FR-DOC-006 |
| S06 | MLQ-007 | S14 | FR-DEL-001, FR-DEL-002 |
| S07 | MLQ-002 | S15 | NFR-BKP-002 |
| S08 | MLQ-010 | | |

## 13. Decisions required before system design

| ID | Decision | Proposed answer |
|---|---|---|
| D-01 | Confirm the study approval and this SRS baseline | Approve |
| D-02 | Accept, change or reject CR-001 to CR-011 individually | Accept CR-001 to CR-009; accept CR-010 and CR-011 as Should, built after Gemini and baseline retrieval pass |
| D-03 | PDF parser and project licence (C1, Q2) | pypdfium2 or pypdf behind an interface unless AGPL terms are accepted |
| D-04 | Data classes and external processing (C2, Q3), including privacy notice | Public or synthetic data only; off by default |
| D-05 | Team, weekly hours, deadline and effect of added effort (C4, Q4) | Solo, part-time, no fixed deadline |
| D-06 | Graph entity and relation types (Q8) | Section 4.2 |
| D-07 | Password, registration and session values | As in FR-AUTH-001 and NFR-SEC-004 |
| D-08 | File, rate, resource, provider-time and token limits | As written; token budget 1,000,000 per workspace and 3,000,000 per deployment per month |
| D-09 | Retention and backup periods (Q10) | Section 7.1 |
| D-10 | Quality and performance targets, reference machine (Q11) | As written; no availability commitment |
| D-11 | Role permissions and who may run extraction | Section 3.2 |
| D-12 | Behaviour during Redis outage | NFR-REL-003 |
| D-13 | Streaming presentation (Q18) | Unverified draft replaced by verified final text |
| D-14 | Account deletion and applicable data protection law (legal review) | Out of MVP; review before any personal data |
| D-15 | Reference repository URLs (Q13) | Needed before design, or formally waived |

Known tension for D-13: an unverified draft can show unsupported text for a short time. The alternative, releasing only verified segments, is safer but makes the 5 s first-text target harder.

## 14. Review checklist

- [ ] Purpose, users, scope and out-of-scope list match your intent
- [ ] Every change request has an answer
- [ ] Clarifications CL-01 to CL-05 are acceptable
- [ ] Roles and permission matrix are correct
- [ ] Document states and ontology are correct
- [ ] Journeys J01-J12 cover the work users do
- [ ] Limits, retention and deletion rules are acceptable
- [ ] Numeric targets are achievable enough to commit to, and nothing important is unmeasured
- [ ] External data flow and operator access are acceptable
- [ ] Release gate non-negotiables are right
- [ ] Effort still fits team and deadline
- [ ] Decisions D-01 to D-15 are recorded
