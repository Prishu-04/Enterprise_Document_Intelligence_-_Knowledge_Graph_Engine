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

This specification holds 137 requirements: 73 functional, 44 non-functional (including security), 4 data, 5 API and 11 ML/RAG quality. Acceptance criteria for each ID are in the companion file. **Refs** shows change requests (CR), pending decisions (D) and study metrics (S).

### 6.1 Measurement conditions
**Reference machine (proposed, D-10):** 8 logical CPU cores, 16 GB RAM, SSD, no GPU, all services on one host, external provider time reported separately. Performance data set: 50,000 chunks from permitted or synthetic text, spread over 3 workspaces with one holding at least 80%.

### 6.2 Functional requirements

#### FR-AUTH: Authentication

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-AUTH-001 | **Registration.** The system shall let a visitor register with an email address and password. | Must | CR-004, D-07 |
| FR-AUTH-002 | **Sign in.** The system shall authenticate a registered, enabled user and issue a session. | Must | - |
| FR-AUTH-003 | **Sign out.** The system shall let a user end the current session. | Must | - |
| FR-AUTH-004 | **Session expiry and renewal.** The system shall expire sessions and require sign-in again after expiry. | Must | D-07 |
| FR-AUTH-005 | **Change password.** The system shall let a signed-in user change the password after entering the current one. | Should | CR-004 |

#### FR-WS: Workspaces and membership

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-WS-001 | **Create workspace.** The system shall let a signed-in user create a workspace and become its owner. | Must | - |
| FR-WS-002 | **List and select workspace.** The system shall list only the workspaces the user belongs to and scope every workspace view to the selected one. | Must | - |
| FR-WS-003 | **Add member.** The system shall let an owner add an already registered user to the workspace as member or owner. | Must | CR-004 |
| FR-WS-004 | **Change role and remove member.** The system shall let an owner change a member's role or remove a member, and let a member leave. | Must | - |
| FR-WS-005 | **Role permissions.** The system shall enforce the permission matrix in SRS section 3.2 on the server for every operation. | Must | D-11 |
| FR-WS-006 | **External processing setting.** The system shall provide a per-workspace setting, off by default and changeable only by an owner, that permits sending workspace content or questions to the external language model. | Must | D-04 |

#### FR-UPL: File upload and validation

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-UPL-001 | **Upload documents.** The system shall let a member or owner upload 1-20 files per action to the selected workspace. | Must | - |
| FR-UPL-002 | **Type and signature check.** The system shall accept only PDF, DOCX and TXT files whose extension and content agree. | Must | S02 |
| FR-UPL-003 | **Size and page limits.** The system shall enforce a 25 MB file limit and a 300 page PDF limit. | Must | D-08 |
| FR-UPL-004 | **Empty and unsafe files.** The system shall reject empty files and files that break safety limits. | Must | S02 |
| FR-UPL-005 | **Duplicate detection.** The system shall detect an identical file already present in the same workspace. | Must | - |
| FR-UPL-006 | **Safe storage.** The system shall store original files under server-generated names that cannot be requested as static web content. | Must | - |
| FR-UPL-007 | **Capacity limits.** The system shall refuse work beyond 500 documents or 50,000 chunks per deployment, both configurable. | Must | CR-005 |

#### FR-DOC: Document lifecycle

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-DOC-001 | **Lifecycle states.** The system shall keep each document in exactly one state defined in SRS section 4.1 and allow only the listed transitions. | Must | - |
| FR-DOC-002 | **Observe processing.** The system shall show each document's state, current stage and last update to workspace members. | Must | - |
| FR-DOC-003 | **Failure reason.** The system shall record a stable error code and a readable explanation for every failed document. | Must | - |
| FR-DOC-004 | **Automatic retry.** The system shall retry temporary processing errors at most 3 times with increasing delay, and not retry permanent errors. | Must | - |
| FR-DOC-005 | **Manual retry.** The system shall let the uploader or an owner retry a FAILED document. | Must | - |
| FR-DOC-006 | **Idempotent, recoverable jobs.** The system shall make every processing stage safe to repeat and shall recover jobs that stop reporting progress. | Must | S13 |
| FR-DOC-007 | **List and inspect documents.** The system shall let members list documents and inspect one document's metadata, warnings, extracted text with locators, topics and graph mentions. | Must | CR-008 |

#### FR-EXT: Text extraction and chunking

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-EXT-001 | **PDF extraction.** The system shall extract text from digital PDFs and record the 1-based physical page index of every text span. | Must | D-03, S01 |
| FR-EXT-002 | **DOCX extraction.** The system shall extract DOCX paragraphs and tables with heading path and paragraph or table index. | Must | S01 |
| FR-EXT-003 | **TXT extraction.** The system shall extract TXT content with 1-based line ranges. | Must | S01 |
| FR-EXT-004 | **Unusable and partial content.** The system shall fail documents with no usable text and report parts that could not be read. | Must | - |
| FR-EXT-005 | **Parser isolation.** The system shall parse files outside the API process under time and memory limits (defaults 5 min and 1 GB). | Must | D-08, S02 |
| FR-EXT-006 | **Chunking with provenance.** The system shall split extracted text into ordered chunks of at most 400 embedding-model tokens, each linked to its document and source locators. | Must | - |

#### FR-TOP: Document topics

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-TOP-001 | **Document-level topic model.** The system shall group documents of one workspace into topics from whole-document content, separately from chunk embeddings and graph extraction. | Must | - |
| FR-TOP-002 | **Small-corpus behaviour.** The system shall apply the corpus-size rules: below 10 READY documents no topic model; 10-29 experimental; 30 or more standard. | Must | - |
| FR-TOP-003 | **Refresh topics.** The system shall let a member or owner request a topic refresh and shall mark topics stale when the document set changes. | Must | - |
| FR-TOP-004 | **Browse topic groups.** The system shall list topics with top terms and document counts and let a user open a topic's documents. | Must | - |

#### FR-IDX: Retrieval indexing

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-IDX-001 | **Local embeddings.** The system shall compute an embedding for every chunk with a locally run model and store model name, revision and dimension with it. | Must | - |
| FR-IDX-002 | **Full-text index.** The system shall index every chunk for keyword search in English. | Must | - |
| FR-IDX-003 | **Atomic visibility.** The system shall expose a document to search and chat only when it is READY. | Must | - |
| FR-IDX-004 | **Reindex.** The system shall let an operator rebuild embeddings or indexes after a model or chunking change without mixing model revisions in one query. | Should | - |

#### FR-SRCH: Search and filtering

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-SRCH-001 | **Hybrid search.** The system shall search a workspace by combining keyword and vector results with rank fusion and return ranked passages. | Must | - |
| FR-SRCH-002 | **Filters.** The system shall filter search by document, file type, upload date range, uploader and topic from the current run. | Must | CR-008 |
| FR-SRCH-003 | **Result limits.** The system shall return 10 results by default and at most 50 per request, with pagination to at most 200 results. | Must | - |
| FR-SRCH-004 | **Reranking.** The system shall provide optional local reranking of retrieved passages, enabled by default only when it improves held-out MRR@10 while NFR-PERF-001 still passes. | Should | CR-011, D-02 |

#### FR-CHAT: Question answering and streaming

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-CHAT-001 | **Ask a question.** The system shall answer a question of 1-2,000 characters using only passages retrieved from the selected workspace, optionally limited to chosen documents or filters. | Must | - |
| FR-CHAT-002 | **Answer outcome.** The system shall finish every question with exactly one status: ANSWERED, INSUFFICIENT_EVIDENCE, FAILED or INTERRUPTED. | Must | S06 |
| FR-CHAT-003 | **Streaming over SSE.** The system shall stream answers with Server-Sent Events following the event contract in SRS section 8.4. | Must | D-13 |
| FR-CHAT-004 | **Interrupted streams.** The system shall handle a lost connection without presenting a partial answer as complete. | Must | - |
| FR-CHAT-005 | **Provider failures.** The system shall bound provider calls and report timeouts, quota errors, blocked, empty and malformed responses. | Must | D-08 |
| FR-CHAT-006 | **Token budgets.** The system shall enforce monthly token budgets per workspace and per deployment before calling the provider. | Must | D-08 |
| FR-CHAT-007 | **Answer history.** The system shall keep each user's questions, answers, statuses and citations and show them only to that user in that workspace. | Must | CR-003 |

#### FR-CIT: Citations

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-CIT-001 | **Citation validity.** The system shall display a citation only if it refers to a chunk retrieved for that question in the same workspace. | Must | S04 |
| FR-CIT-002 | **Citation presence.** The system shall attach at least one valid citation to every paragraph or list item of an ANSWERED response that states document facts. | Must | - |
| FR-CIT-003 | **Locator provenance.** The system shall build each citation's document name and locator from stored parser data, never from model output. | Must | S04 |
| FR-CIT-004 | **Open a citation.** The system shall let the user open a citation and see the cited passage in its document context. | Must | - |

#### FR-GRAPH: Knowledge graph

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-GRAPH-001 | **Request extraction.** The system shall extract entities and relations only when an owner requests it for selected or all unprocessed READY documents. | Must | D-11 |
| FR-GRAPH-002 | **Fixed ontology.** The system shall store only entity types Person, Organization, Location and Concept and relation types WORKS_FOR, PART_OF, LOCATED_IN and RELATED_TO with the allowed type pairs in SRS section 4.2. | Must | D-06 |
| FR-GRAPH-003 | **Evidence required.** The system shall store an entity mention or relation only with a chunk ID and a quotation found in that chunk. | Must | - |
| FR-GRAPH-004 | **Structured output handling.** The system shall validate model output against a schema, retry invalid output at most 2 times and then mark the chunk failed. | Must | - |
| FR-GRAPH-005 | **Conservative entity merging.** The system shall merge mentions into one entity only within a workspace, with the same type and the same normalised name. | Must | - |
| FR-GRAPH-006 | **Explore entities.** The system shall let members search entities by name and type and view a 1 or 2 hop neighbourhood with evidence. | Must | - |

#### FR-FDBK: Feedback

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-FDBK-001 | **Rate an answer.** The system shall let the asking user rate an answer up or down, with optional reasons and a comment of at most 1,000 characters. | Must | CR-001 |
| FR-FDBK-002 | **Review feedback.** The system shall let an owner view workspace feedback ratings, reasons, comments and counts without showing other users' questions or answers. | Should | CR-001 |

#### FR-AUD: Audit

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-AUD-001 | **Record events.** The system shall record the events in SRS section 9.2 with actor, workspace, action, object ID, time, outcome and request ID. | Must | - |
| FR-AUD-002 | **View audit trail.** The system shall let an owner view and filter their workspace's events by date, actor and action. | Must | CR-002 |

#### FR-ADM: Administration

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-ADM-001 | **Operator commands.** The system shall provide command-line operations for the deployment operator to disable or enable a user, reset a password, set budgets and list or requeue failed jobs. | Must | CR-002 |
| FR-ADM-002 | **Workspace status.** The system shall show owners document counts by state, queue backlog for the workspace, token use and external processing status. | Should | CR-002 |

#### FR-DEL: Deletion

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-DEL-001 | **Delete document.** The system shall let the uploader or an owner delete a document after confirmation. | Must | D-11, S14 |
| FR-DEL-002 | **Cascade and redaction.** The system shall remove all derived data and redact stored answers and quotations that relied on a deleted document. | Must | S14 |
| FR-DEL-003 | **Delete workspace.** The system shall let an owner delete a workspace after typing its name. | Must | - |
| FR-DEL-004 | **Reliable deletion.** The system shall retry incomplete deletions until complete and report ones older than 1 h. | Must | S14 |

#### FR-UI: User interface behaviour

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-UI-001 | **Complete journeys.** The web interface shall support journeys J01-J12 in SRS section 5. | Must | - |
| FR-UI-002 | **State and error display.** The web interface shall show loading, empty, failure and permission states for every data view with a next action where one exists. | Must | - |

#### FR-LLM: Language model providers

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| FR-LLM-001 | **Selectable provider.** The system shall let the operator select the language model provider by configuration among Gemini, OpenAI and a local Ollama server, with xAI Grok optional. | Should | CR-010, D-02 |

### 6.3 Non-functional requirements
Security requirements are in section 9.

#### NFR-PERF: Performance (reference machine in section 6.1)

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-PERF-001 | **Retrieval latency.** Search retrieval shall take at most 1.5 s at the 95th percentile with 50,000 chunks and 5 concurrent users. | Must | D-10, S10 |
| NFR-PERF-002 | **First answer text.** Time from question acceptance to first answer text shall be at most 5 s at the 95th percentile while the provider is healthy. | Must | D-10, S11 |
| NFR-PERF-003 | **Processing time.** A 20-page digital PDF shall become searchable within 2 min on CPU with an empty queue, excluding graph extraction. | Must | D-10, S12 |
| NFR-PERF-004 | **Other API latency.** List and detail requests shall take at most 500 ms, and acceptance of a 25 MB upload at most 5 s, at the 95th percentile on the local network. | Must | CR-006, D-10 |
| NFR-PERF-005 | **Page load.** Core pages shall reach Largest Contentful Paint within 2.5 s on the reference machine in a production build. | Should | CR-006, D-10 |

#### NFR-CONC: Concurrency and capacity

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-CONC-001 | **Concurrent users.** With 10 concurrent users performing the mixed load profile for 30 min, fewer than 1% of requests shall fail with a server error. | Must | D-10 |
| NFR-CONC-002 | **Queued work.** A backlog of 100 documents shall be processed with one worker with no lost or duplicated job. | Must | S13 |

#### NFR-REL: Reliability

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-REL-001 | **No lost accepted work.** An accepted upload or deletion shall survive restart of any single service, including loss of Redis data. | Must | - |
| NFR-REL-002 | **Database outage.** While PostgreSQL is unavailable, requests needing it shall fail within 10 s with 503 SERVICE_UNAVAILABLE and the readiness check shall fail. | Must | - |
| NFR-REL-003 | **Redis outage.** While Redis is unavailable, sign-in, upload and chat shall return 503; authenticated reads and search shall continue; readiness shall report degraded. | Must | D-12 |
| NFR-REL-004 | **Availability commitment.** No uptime commitment applies to the MVP; a target is pending decision D-10 before any hosted use. | Must | D-10 |

#### NFR-PRIV: Privacy

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-PRIV-001 | **Minimal disclosure.** Only the passages needed for the current question or extraction shall be sent externally, without user email, name or internal user ID added by the system. | Must | D-04 |
| NFR-PRIV-002 | **Data notice.** Before enabling external processing and uploading the first file, the interface shall state what data is stored, what leaves the deployment and that only permitted data may be used. | Must | D-04 |
| NFR-PRIV-003 | **Content-free logs.** Logs and metrics shall contain no document text, question, answer, comment, password or token. | Must | - |

#### NFR-ACC: Accessibility

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-ACC-001 | **WCAG conformance.** Core journeys shall meet WCAG 2.2 level AA (proposed target). | Must | CR-006, D-10 |
| NFR-ACC-002 | **Keyboard and screen reader.** Every core journey shall be completable by keyboard alone, and processing and streaming status shall be announced to screen readers. | Must | CR-006, D-10 |

#### NFR-USE: Usability

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-USE-001 | **First-use task success.** At least 4 of 5 first-time test users shall upload a document, ask a question and open a citation within 10 min after it is ready, without help (proposed). | Should | CR-006, D-10 |
| NFR-USE-002 | **Actionable errors.** Every user-facing error shall state what happened, whether data was saved and what the user can do. | Must | CR-006 |

#### NFR-MNT: Maintainability

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-MNT-001 | **Independent modules.** ML and RAG modules shall import and test without the web API, database, Redis or network, using interfaces and test doubles. | Must | - |
| NFR-MNT-002 | **Static checks and tests.** Each sub-stage shall have 0 lint and type errors and at least 80% line coverage of its domain logic (proposed). | Must | CR-006, D-10 |
| NFR-MNT-003 | **Documentation and decisions.** API contracts, data contracts, ADRs and run instructions shall be updated in the same change that alters behaviour. | Must | - |
| NFR-MNT-004 | **Reproducible dependencies.** Dependencies shall be pinned with committed lock files and database changes applied only by versioned migrations. | Must | - |
| NFR-MNT-005 | **Provider-neutral model interface.** Retrieval, answering and graph extraction shall call the language model only through one provider-neutral interface. | Must | - |

#### NFR-PORT: Portability and compatibility

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-PORT-001 | **Clean setup.** A documented setup shall work on Windows 11 with WSL2, a current Ubuntu LTS and macOS on Apple silicon, within 60 min excluding downloads. | Must | D-10 |
| NFR-PORT-002 | **Browser support.** The interface shall support Chrome, Edge and Firefox 111 or later and Safari 16.4 or later at widths from 360 px. | Must | - |

#### NFR-OBS: Observability

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-OBS-001 | **Structured logs.** Services shall log JSON with time, level, service, event, request ID or job ID and error code. | Must | - |
| NFR-OBS-002 | **Health checks.** The API and worker shall expose liveness and readiness that reflect database, Redis and model availability. | Must | - |
| NFR-OBS-003 | **Operational measures.** The system shall record queue depth, job duration, failures and retries, request latency, provider latency, errors and token use. | Must | - |

#### NFR-BKP: Backup and restore

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-BKP-001 | **Backup set.** A documented command shall create an encrypted, consistent set of database and original files at least every 24 h and keep it off the primary disk. | Must | D-09 |
| NFR-BKP-002 | **Restore.** The system shall be restorable into an empty environment within 4 h. | Must | S15 |
| NFR-BKP-003 | **Backup expiry.** Backup sets shall be destroyed 30 days after creation. | Must | D-09 |
| NFR-BKP-004 | **Deletions after restore.** A restore shall reapply later deletions from a content-free deletion record kept outside the restored set, before user access resumes. | Must | CR-007, D-09, S14 |

## 7. Data requirements


#### DR: Data requirements

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| DR-001 | **Ownership key.** Every tenant record, including files, chunks, vectors, topics, entities, edges, answers and feedback, shall carry a workspace ID that cannot differ from its parent's. | Must | S03 |
| DR-002 | **Provenance.** Every derived record shall identify its source document and the version of the parser, chunker, model or prompt that produced it. | Must | - |
| DR-003 | **Retention.** The system shall apply the retention periods and deletion triggers in SRS section 7. | Must | D-09 |
| DR-004 | **Timestamps and identifiers.** Stored times shall be UTC and externally visible object identifiers shall be non-sequential. | Should | CR-006 |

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

## 9. Security requirements


#### NFR-SEC: Security

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-SEC-001 | **Tenant isolation.** No request, job, cache entry, vector query, topic run or graph traversal shall read or change data of a workspace the actor is not authorised for. | Must | S03 |
| NFR-SEC-002 | **Server-side authorization.** The server shall derive identity from the session and permission from stored membership on every request, ignoring client-supplied ownership. | Must | S03 |
| NFR-SEC-003 | **Database second layer.** Tenant tables shall also be protected by database row-level security using an application role that is neither superuser nor table owner. | Must | - |
| NFR-SEC-004 | **Session and token handling.** Access credentials shall live at most 15 min; sessions shall end after 24 h idle or 7 days total; renewal credentials shall be single-use and stored hashed. | Must | D-07 |
| NFR-SEC-005 | **Password storage.** Passwords shall be stored only as salted hashes from an adaptive password-hashing algorithm with parameters recorded in an ADR. | Must | D-07 |
| NFR-SEC-006 | **Rate limits.** The system shall limit: sign-in 5 failures per 15 min per account and per source address; registration 5 per hour per address; per user uploads 100 files per hour, searches 60 per minute, questions 10 per minute. | Must | D-08 |
| NFR-SEC-007 | **Secret handling.** Secrets shall be supplied only through environment or secret files, never committed, logged or sent to the browser. | Must | - |
| NFR-SEC-008 | **Prompt injection resistance.** Document content shall be treated as data: the model gets no tools, credentials or write access, and its output is validated before use. | Must | S02 |
| NFR-SEC-009 | **Safe rendering.** The interface shall render document, model, filename and feedback text without executing HTML or script or loading remote resources. | Must | - |
| NFR-SEC-010 | **Transport and headers.** Any access beyond localhost shall use TLS, and cross-origin access shall be limited to configured origins. | Must | - |
| NFR-SEC-011 | **Audit integrity.** The application database role shall be able to add and read audit events but not update or delete them, except through the retention job's separate role. | Must | - |
| NFR-SEC-012 | **Dependency review.** Releases shall have no known critical or high vulnerability in locked dependencies without a recorded, dated exception. | Must | - |

### 9.1 Threats addressed
Cross-workspace access, credential attack and theft, malicious files, prompt injection, unsafe rendering, secret leakage, resource and cost abuse, audit tampering. Design must produce a threat model covering them. Not addressed in the MVP: malware scanning, tamper-proof external audit storage, protection against a malicious host operator.

### 9.2 Audited events
Registration; sign-in success and failure; sign-out; password change or reset; user disable or enable; workspace create and delete; member add, remove and role change; setting and budget change; upload accept and reject; document read of extracted text or citation; retry; delete request and completion; search and question (no text); extraction and topic requests; feedback submit; audit view; permission denial; backup, restore and operator commands.

## 10. ML and RAG quality requirements


#### MLQ: ML and RAG quality

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| MLQ-001 | **Evaluation dataset.** The project shall keep a versioned, usage-permitted evaluation set: 30-50 documents; at least 100 questions with gold passages, of which at least 50 are held out including at least 15 unanswerable; at least 50 annotated chunks; at least 20 injection cases. | Must | CR-009, D-02 |
| MLQ-002 | **Retrieval recall.** Held-out mean Recall@10 shall be at least 0.85 and hybrid Recall@10 not lower than keyword-only or vector-only. | Must | S07 |
| MLQ-003 | **Hit rate.** Held-out hit-rate@5 shall be at least 0.90 (proposed). | Must | CR-006, D-10 |
| MLQ-004 | **Citation validity.** Displayed citation validity shall be 100%. | Must | S04 |
| MLQ-005 | **Citation support precision.** At least 85% of at least 100 reviewed held-out citations shall support the statement they are attached to. | Must | S05 |
| MLQ-006 | **Answer faithfulness.** At least 90% of factual claims in held-out answered responses shall be supported by the cited passages (proposed). | Must | CR-006, D-10 |
| MLQ-007 | **Abstention.** At least 80% of held-out unanswerable questions shall return INSUFFICIENT_EVIDENCE. | Must | S06 |
| MLQ-008 | **False abstention.** At most 15% of held-out answerable questions shall return INSUFFICIENT_EVIDENCE (proposed). | Must | CR-006, D-10 |
| MLQ-009 | **Topic review.** On a corpus of at least 30 documents, at least 70% of topics shall be rated understandable by a reviewer. | Must | S09 |
| MLQ-010 | **Graph quality.** Entity precision shall be at least 0.80 and relation precision at least 0.70 on held-out annotated chunks. | Must | D-10, S08 |
| MLQ-011 | **Evaluation record.** Each evaluation shall record dataset, model, prompt, chunking and code versions, and changes to any of them shall rerun the affected evaluation before release. | Must | - |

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
