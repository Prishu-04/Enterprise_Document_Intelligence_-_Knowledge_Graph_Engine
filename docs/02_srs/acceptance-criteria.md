# Acceptance Criteria

Version 0.2 draft, 2026-11-30. Companion to [SRS.md](SRS.md) and [requirements-traceability-matrix.csv](requirements-traceability-matrix.csv).

## How to read

- A requirement passes only when **all** its criteria pass in its linked scenarios.
- Test case `TC-<requirement ID>` verifies one requirement. Tests do not exist yet; none has been run.
- Numbers marked by a pending decision (see SRS section 13) are provisional.
- Controlled failure cases use clearly named test doubles. Demonstrations of provider behaviour use permitted public or synthetic data.
- Evidence for each run: date, commit, environment, command, result and unresolved failures.

## 1. Acceptance scenarios

### AT-01: Account and session

**Given:** Open registration enabled.

**When:**

1. Register; try a duplicate email and a weak password.
2. Sign in with correct and wrong credentials.
3. Let the access credential expire; renew; sign out; reuse the old credential.
4. Change password with two sessions open.

**Then:** One account; uniform sign-in errors; expired, spent and signed-out credentials are rejected.

**Covers:** FR-AUTH-001, FR-AUTH-002, FR-AUTH-003, FR-AUTH-004, FR-AUTH-005, NFR-SEC-004

### AT-02: Workspaces and roles

**Given:** Users A, B and C exist.

**When:**

1. A creates a workspace and adds B as member.
2. B tries owner actions.
3. A removes B; B retries.
4. A tries to leave as last owner.

**Then:** Lists show memberships only; denials are enforced; removal is immediate; last owner is protected.

**Covers:** FR-WS-001, FR-WS-002, FR-WS-003, FR-WS-004, FR-WS-005

### AT-03: Upload to ready

**Given:** Workspace with a member; valid PDF, DOCX and TXT fixtures.

**When:**

1. Upload all three together, then one again.
2. Watch states until final.
3. Check chunks, locators, vectors and versions.

**Then:** Three READY documents with correct provenance; duplicate rejected without new work.

**Covers:** FR-UPL-001, FR-UPL-005, FR-DOC-001, FR-DOC-002, FR-EXT-001, FR-EXT-002, FR-EXT-003, FR-EXT-006, FR-IDX-001, DR-002, API-005

### AT-04: Invalid and hostile files

**Given:** Fixtures: empty, oversize, 301 pages, wrong signature, binary TXT, encrypted, corrupt, scanned, partial text, archive bomb, XML entity, hostile filename, resource exhaustion.

**When:**

1. Upload each.
2. Upload a valid file afterwards.

**Then:** Each gets its expected code; no unsafe action; worker and API stay available.

**Covers:** FR-UPL-002, FR-UPL-003, FR-UPL-004, FR-UPL-006, FR-UPL-007, FR-DOC-003, FR-EXT-004, FR-EXT-005

### AT-05: Failure and retry

**Given:** Fault injection available.

**When:**

1. Inject temporary then permanent faults.
2. Kill the worker in each stage; wipe Redis once.
3. Retry a failed document twice at once.

**Then:** Bounded retries; one job per retry; no duplicates; final state reached.

**Covers:** FR-DOC-003, FR-DOC-004, FR-DOC-005, FR-DOC-006, NFR-REL-001, API-004

### AT-06: Inspect a document

**Given:** READY and FAILED documents exist.

**When:**

1. List with paging.
2. Open detail and move through extracted text.
3. Request it as a non-member.

**Then:** Correct metadata, locators and warnings; non-member gets 404.

**Covers:** FR-DOC-007, API-003

### AT-07: Topic groups

**Given:** Corpora of 9, 15 and 35 documents.

**When:**

1. Refresh topics for each.
2. Add and delete a document.
3. Open a topic.

**Then:** Size rules applied; stale status shown; runs reproducible; reviewer sheet produced.

**Covers:** FR-TOP-001, FR-TOP-002, FR-TOP-003, FR-TOP-004, MLQ-009

### AT-08: Search and filter

**Given:** Two workspaces with overlapping content.

**When:**

1. Search by meaning and exact identifier.
2. Apply filters and paging.
3. Search during processing; use a foreign filter ID.

**Then:** Relevant scoped results; no unfinished or foreign data.

**Covers:** FR-IDX-002, FR-IDX-003, FR-SRCH-001, FR-SRCH-002, FR-SRCH-003, API-003, FR-SRCH-004

### AT-09: Ask and cite

**Given:** External processing on; fake provider for controlled output, real provider for demonstration.

**When:**

1. Check refusal while processing is off, then enable.
2. Ask answerable and unanswerable questions.
3. Inject false IDs, false pages and uncited text.
4. Open citations; read history as another user.

**Then:** Statuses correct; only valid citations with stored locators; history private.

**Covers:** FR-WS-006, FR-CHAT-001, FR-CHAT-002, FR-CHAT-003, FR-CHAT-007, FR-CIT-001, FR-CIT-002, FR-CIT-003, FR-CIT-004, NFR-PRIV-001

### AT-10: Graph and hostile content

**Given:** READY documents including injection and script fixtures.

**When:**

1. Check that upload caused no extraction.
2. Owner requests extraction.
3. Search entities, open 1 and 2 hop views and evidence.
4. Ask questions over injection fixtures.

**Then:** Only evidenced, on-ontology records; no unsafe action or rendering.

**Covers:** FR-WS-006, FR-CIT-001, FR-GRAPH-001, FR-GRAPH-002, FR-GRAPH-003, FR-GRAPH-005, FR-GRAPH-006, NFR-SEC-008, NFR-SEC-009, NFR-PRIV-001, DR-002

### AT-11: Provider and stream failures

**Given:** Fake provider can time out, rate limit, block, truncate and return bad JSON.

**When:**

1. Run each fault for chat and extraction.
2. Drop the client mid-stream and resend with the same key.
3. Exhaust a token budget.

**Then:** Defined codes, bounded retries, no false success, budget enforced.

**Covers:** FR-CHAT-004, FR-CHAT-005, FR-CHAT-006, FR-GRAPH-004, FR-UI-002, API-002, API-004, FR-LLM-001

### AT-12: Feedback

**Given:** An answered question exists.

**When:**

1. Rate it, change the rating, add a comment.
2. Try as another user.
3. Owner views feedback; user deletes the history entry.

**Then:** One rating per user and answer; owner sees no question or answer text; entry removal also removes its feedback.

**Covers:** FR-CHAT-007, FR-FDBK-001, FR-FDBK-002

### AT-13: Delete document and workspace

**Given:** Canary strings in documents, answers and graph.

**When:**

1. Delete a document during processing and another after use.
2. Query immediately; inject deletion faults.
3. Delete the workspace; scan stores.

**Then:** Immediate invisibility, complete removal, redacted answers, records limited to section 7.

**Covers:** FR-CIT-004, FR-DEL-001, FR-DEL-002, FR-DEL-003, FR-DEL-004, NFR-REL-001, DR-003, API-005

### AT-14: Isolation and security

**Given:** Two workspaces; all roles.

**When:**

1. Run the permission matrix and cross-workspace suite with forged values.
2. Disable app filters in the database test.
3. Attack tokens and rate limits; check audit events and immutability.

**Then:** No leak; correct refusals; audit complete and unchangeable by the application.

**Covers:** FR-WS-005, FR-UPL-006, FR-AUD-001, FR-AUD-002, NFR-SEC-001, NFR-SEC-002, NFR-SEC-003, NFR-SEC-004, NFR-SEC-005, NFR-SEC-006, NFR-SEC-011, DR-001, API-002

### AT-15: Operator tasks

**Given:** Host access to deployment.

**When:**

1. Disable and re-enable a user, reset a password, set a budget, requeue a failed job.
2. Interrupt and resume a reindex.
3. Compare owner status page with data.

**Then:** Commands work, are audited and expose no content.

**Covers:** FR-IDX-004, FR-ADM-001, FR-ADM-002

### AT-16: Web journeys and states

**Given:** Production frontend build.

**When:**

1. Run J01-J12.
2. Inject loading, empty, error and permission states.
3. Check notices, narrow width and supported browsers.

**Then:** Journeys pass with clear states and safe rendering.

**Covers:** FR-UI-001, FR-UI-002, NFR-SEC-009, NFR-PRIV-002, NFR-USE-002, NFR-PORT-002

### AT-17: Performance and load

**Given:** Reference machine; 50,000-chunk dataset.

**When:**

1. Run latency, processing, page-load and load profiles.
2. Queue 100 documents.

**Then:** Targets met or exceptions approved, with raw results kept.

**Covers:** NFR-PERF-001, NFR-PERF-002, NFR-PERF-003, NFR-PERF-004, NFR-PERF-005, NFR-CONC-001, NFR-CONC-002

### AT-18: Dependency outages

**Given:** Running system.

**When:**

1. Stop PostgreSQL, then Redis, then make the model unavailable.
2. Restore each.

**Then:** Behaviour matches NFR-REL and readiness; recovery without data repair.

**Covers:** NFR-REL-002, NFR-REL-003, NFR-OBS-002

### AT-19: Release inspection

**Given:** Release candidate and clean machines.

**When:**

1. Clean install; run tests, static checks, contract, secret and dependency scans.
2. Review logs for canaries, TLS settings and documents.

**Then:** All checks recorded with actual results.

**Covers:** NFR-REL-004, NFR-SEC-007, NFR-SEC-010, NFR-SEC-012, NFR-PRIV-003, NFR-MNT-001, NFR-MNT-002, NFR-MNT-003, NFR-MNT-004, NFR-PORT-001, NFR-OBS-001, NFR-OBS-003, DR-004, API-001, NFR-MNT-005

### AT-20: Accessibility and usability

**Given:** Core pages; five first-time users.

**When:**

1. Automated, keyboard and screen reader checks.
2. Timed first-use task.

**Then:** Targets met or findings recorded for decision.

**Covers:** NFR-ACC-001, NFR-ACC-002, NFR-USE-001

### AT-21: Backup and restore

**Given:** Seeded system.

**When:**

1. Back up; delete a document; restore into an empty environment.
2. Expire old sets with adjusted clock.

**Then:** Restored within 4 h, later deletion reapplied, old sets destroyed.

**Covers:** NFR-BKP-001, NFR-BKP-002, NFR-BKP-003, NFR-BKP-004, DR-003

### AT-22: ML and RAG evaluation

**Given:** Frozen held-out set and versions.

**When:**

1. Run retrieval, answer, topic and graph evaluation.
2. Complete human review sheets.

**Then:** All MLQ metrics reported with counts; release gate applied.

**Covers:** MLQ-001, MLQ-002, MLQ-003, MLQ-004, MLQ-005, MLQ-006, MLQ-007, MLQ-008, MLQ-009, MLQ-010, MLQ-011, FR-SRCH-004

## 2. Criteria by requirement

### FR-AUTH: Authentication

#### FR-AUTH-001: Registration

Test `TC-FR-AUTH-001` | Test | AT-01 | Proposed (CR-004)

- AC1: A valid, unused email and a password meeting the policy creates one account and returns success.
- AC2: Email comparison ignores letter case and surrounding spaces; registering an existing email creates no second account.
- AC3: A password shorter than 12 characters or longer than 128 is rejected with a field error.
- AC4: The operator can disable open registration; a registration attempt then returns REGISTRATION_DISABLED.

#### FR-AUTH-002: Sign in

Test `TC-FR-AUTH-002` | Test | AT-01 | Baseline

- AC1: Correct credentials create a session and give access to the user's workspaces only.
- AC2: Unknown email, wrong password and disabled account return the same status, code and message.

#### FR-AUTH-003: Sign out

Test `TC-FR-AUTH-003` | Test | AT-01 | Baseline

- AC1: After sign-out the renewal credential is rejected on the next use.
- AC2: The access credential stops working no later than its expiry (see NFR-SEC-004).

#### FR-AUTH-004: Session expiry and renewal

Test `TC-FR-AUTH-004` | Test | AT-01 | Baseline; value pending D-07

- AC1: An expired access credential returns 401 UNAUTHENTICATED.
- AC2: A session past its idle or absolute limit cannot be renewed.
- AC3: The user interface sends the user to sign-in and shows that the session ended.

#### FR-AUTH-005: Change password

Test `TC-FR-AUTH-005` | Test | AT-01 | Proposed (CR-004)

- AC1: A wrong current password changes nothing.
- AC2: After a change, all other sessions of that user are rejected on next renewal.

### FR-WS: Workspaces and membership

#### FR-WS-001: Create workspace

Test `TC-FR-WS-001` | Test | AT-02 | Baseline

- AC1: A name of 1-80 characters creates a workspace with the creator as owner.
- AC2: External processing is off and no documents exist in the new workspace.

#### FR-WS-002: List and select workspace

Test `TC-FR-WS-002` | Test | AT-02 | Baseline

- AC1: The list contains every membership of the user and no other workspace.
- AC2: Switching workspace shows no document, topic, entity, answer or search result from the previous one.

#### FR-WS-003: Add member

Test `TC-FR-WS-003` | Test | AT-02 | Proposed (CR-004)

- AC1: Adding a registered email creates exactly one membership.
- AC2: Adding an unregistered email creates nothing and returns USER_NOT_FOUND.
- AC3: A member calling this operation receives 403 FORBIDDEN.

#### FR-WS-004: Change role and remove member

Test `TC-FR-WS-004` | Test | AT-02 | Baseline

- AC1: The removed user's next request for that workspace is refused.
- AC2: An operation that would leave zero owners returns 409 LAST_OWNER and changes nothing.

#### FR-WS-005: Role permissions

Test `TC-FR-WS-005` | Test | AT-02, AT-14 | Baseline; value pending D-11

- AC1: For every cell of the matrix, an automated test confirms allow or deny.
- AC2: Denied operations change no data and are audited.

#### FR-WS-006: External processing setting

Test `TC-FR-WS-006` | Test | AT-09, AT-10 | Baseline; value pending D-04

- AC1: With the setting off, no request containing workspace content or a user question reaches the provider, confirmed by a recording test double.
- AC2: With it off, chat and graph extraction return EXTERNAL_PROCESSING_DISABLED; upload, processing, search and topics still work.
- AC3: Turning it on requires an explicit confirmation stating that content leaves the deployment, and is audited.

### FR-UPL: File upload and validation

#### FR-UPL-001: Upload documents

Test `TC-FR-UPL-001` | Test | AT-03 | Baseline

- AC1: Each file gets its own accepted or rejected result; one rejection does not cancel the others.
- AC2: An accepted file has a document ID, uploader, size, SHA-256 hash and state UPLOADED.

#### FR-UPL-002: Type and signature check

Test `TC-FR-UPL-002` | Test | AT-04 | Baseline

- AC1: A renamed executable, a ZIP that is not a DOCX, and a PDF extension without a PDF signature are rejected with UNSUPPORTED_FILE.
- AC2: TXT is accepted only if it decodes as UTF-8, or UTF-16 with a byte-order mark, and contains no NUL character after decoding.
- AC3: The client-declared content type is never the only check.

#### FR-UPL-003: Size and page limits

Test `TC-FR-UPL-003` | Test | AT-04 | Baseline; value pending D-08

- AC1: A file of exactly 25 MB (26,214,400 bytes) passes the size check; one byte more returns FILE_TOO_LARGE without storing the file.
- AC2: A 301-page PDF ends as FAILED with TOO_MANY_PAGES and produces no chunks.

#### FR-UPL-004: Empty and unsafe files

Test `TC-FR-UPL-004` | Test | AT-04 | Baseline

- AC1: A zero-byte file returns EMPTY_FILE.
- AC2: A DOCX expanding beyond 200 MB or a 100:1 ratio is rejected with UNSAFE_FILE.
- AC3: XML external entities are not resolved and no macro or external link is executed or fetched.

#### FR-UPL-005: Duplicate detection

Test `TC-FR-UPL-005` | Test | AT-03 | Baseline

- AC1: Re-uploading identical bytes returns DUPLICATE_DOCUMENT with the existing document ID and creates no new record or job.
- AC2: Two simultaneous identical uploads result in one document.
- AC3: The same file in another workspace is accepted and reveals nothing about the first.

#### FR-UPL-006: Safe storage

Test `TC-FR-UPL-006` | Test | AT-04, AT-14 | Baseline

- AC1: A filename containing path separators or control characters affects neither the storage path nor any response header.
- AC2: No URL returns a stored original without authentication and membership checks.

#### FR-UPL-007: Capacity limits

Test `TC-FR-UPL-007` | Test | AT-04 | Proposed (CR-005)

- AC1: At the document limit an upload returns CAPACITY_EXCEEDED.
- AC2: A document that would exceed the chunk limit ends as FAILED with CAPACITY_EXCEEDED and leaves no searchable chunks.

### FR-DOC: Document lifecycle

#### FR-DOC-001: Lifecycle states

Test `TC-FR-DOC-001` | Test | AT-03 | Baseline

- AC1: A test of every state pair accepts listed transitions and rejects all others.
- AC2: Each transition records time and job ID.

#### FR-DOC-002: Observe processing

Test `TC-FR-DOC-002` | Test | AT-03 | Baseline

- AC1: A state change is visible in the API within 2 s of being committed.
- AC2: The user interface reflects it within 5 s without a manual page reload.

#### FR-DOC-003: Failure reason

Test `TC-FR-DOC-003` | Test | AT-04, AT-05 | Baseline

- AC1: Each failure fixture ends in FAILED with its expected code.
- AC2: The explanation contains no stack trace, file system path or secret.

#### FR-DOC-004: Automatic retry

Test `TC-FR-DOC-004` | Test | AT-05 | Baseline

- AC1: An injected temporary error succeeds on a later attempt without user action.
- AC2: After 3 failed retries the document is FAILED.
- AC3: A corrupt-file error is attempted once.

#### FR-DOC-005: Manual retry

Test `TC-FR-DOC-005` | Test | AT-05 | Baseline

- AC1: Retry moves the document to QUEUED and reuses the stored original.
- AC2: Retry on a non-FAILED document returns 409 INVALID_STATE.
- AC3: Two simultaneous retries create one job.

#### FR-DOC-006: Idempotent, recoverable jobs

Test `TC-FR-DOC-006` | Test | AT-05 | Baseline

- AC1: Running any stage twice yields the same document, chunk, vector, topic and graph record counts.
- AC2: A worker killed during each stage leads to completion or FAILED within 15 min of a worker being available, with no duplicate records.

#### FR-DOC-007: List and inspect documents

Test `TC-FR-DOC-007` | Test | AT-06 | Proposed (CR-008)

- AC1: The list is paginated and shows name, type, size, uploader, upload time and state.
- AC2: Detail shows extracted text in reading order with page, paragraph or line locators; text is rendered as plain text.
- AC3: A non-member receives 404 NOT_FOUND.

### FR-EXT: Text extraction and chunking

#### FR-EXT-001: PDF extraction

Test `TC-FR-EXT-001` | Test | AT-03 | Baseline; value pending D-03

- AC1: On the valid PDF fixtures, at least 95% parse with every sampled span on the correct page.
- AC2: Page values come only from the parser; a printed page label is never substituted.

#### FR-EXT-002: DOCX extraction

Test `TC-FR-EXT-002` | Test | AT-03 | Baseline

- AC1: On the valid DOCX fixtures, at least 95% parse with correct indexes.
- AC2: No page number is produced for DOCX.

#### FR-EXT-003: TXT extraction

Test `TC-FR-EXT-003` | Test | AT-03 | Baseline

- AC1: On the valid TXT fixtures, at least 95% parse with correct line ranges.

#### FR-EXT-004: Unusable and partial content

Test `TC-FR-EXT-004` | Test | AT-04 | Baseline

- AC1: A document with fewer than 20 non-whitespace characters fails with NO_EXTRACTABLE_TEXT; a scanned PDF explains that OCR is not supported.
- AC2: A password-protected file fails with ENCRYPTED_FILE; a damaged file fails with CORRUPT_FILE.
- AC3: A PDF with some text-free pages reaches READY and lists those page numbers as warnings.

#### FR-EXT-005: Parser isolation

Test `TC-FR-EXT-005` | Test | AT-04 | Baseline; value pending D-08

- AC1: A fixture exceeding a limit fails with RESOURCE_LIMIT and the worker processes the next job.
- AC2: The API answers health checks during that fixture.

#### FR-EXT-006: Chunking with provenance

Test `TC-FR-EXT-006` | Test | AT-03 | Baseline

- AC1: No chunk exceeds the limit or is truncated by the embedding model.
- AC2: Every chunk's text can be matched to its recorded locators.
- AC3: The same input and chunking version produce identical chunk text and order.
- AC4: Overlap and target size are configuration values recorded with each chunking version.

### FR-TOP: Document topics

#### FR-TOP-001: Document-level topic model

Test `TC-FR-TOP-001` | Test | AT-07 | Baseline

- AC1: A run stores method, parameters, library version, random seed, document set, top terms and document weights.
- AC2: A run reads documents from one workspace only.
- AC3: The same inputs and seed reproduce the same assignments on the same platform.

#### FR-TOP-002: Small-corpus behaviour

Test `TC-FR-TOP-002` | Test | AT-07 | Baseline

- AC1: With 9 documents the result states why no topics exist and shows per-document key terms.
- AC2: With 10-29 documents the topics are labelled experimental.

#### FR-TOP-003: Refresh topics

Test `TC-FR-TOP-003` | Test | AT-07 | Baseline

- AC1: Adding or deleting a document marks the current run stale.
- AC2: Only one run per workspace is active at a time.
- AC3: A failed run keeps the previous successful run available, unless it contains deleted content.

#### FR-TOP-004: Browse topic groups

Test `TC-FR-TOP-004` | Test | AT-07 | Baseline

- AC1: Each listed document shows its topic weight.
- AC2: The view shows run time, stale status and experimental status.

### FR-IDX: Retrieval indexing

#### FR-IDX-001: Local embeddings

Test `TC-FR-IDX-001` | Test | AT-03 | Baseline

- AC1: No network call to an external inference service occurs during embedding.
- AC2: Every stored vector has the three model fields and the expected dimension.

#### FR-IDX-002: Full-text index

Test `TC-FR-IDX-002` | Test | AT-08 | Baseline

- AC1: A unique identifier present in one chunk returns that chunk in the top 10 on the identifier test queries at a rate of at least 90%.

#### FR-IDX-003: Atomic visibility

Test `TC-FR-IDX-003` | Test | AT-08 | Baseline

- AC1: Queries during processing return none of the document's chunks.
- AC2: A document becomes searchable with all its chunks at once.

#### FR-IDX-004: Reindex

Test `TC-FR-IDX-004` | Test | AT-15 | Baseline

- AC1: During reindexing every query compares vectors of one revision only.
- AC2: An interrupted reindex can be resumed without duplicates.

### FR-SRCH: Search and filtering

#### FR-SRCH-001: Hybrid search

Test `TC-FR-SRCH-001` | Test | AT-08 | Baseline

- AC1: Queries of 1-1,000 characters return passages with document name, locator, snippet and chunk ID.
- AC2: Results contain only READY documents of the selected workspace.
- AC3: An empty result is a successful response with an empty list.

#### FR-SRCH-002: Filters

Test `TC-FR-SRCH-002` | Test | AT-08 | Proposed (CR-008)

- AC1: Each filter and each pair of filters returns only matching documents.
- AC2: A filter naming another workspace's object matches nothing and reveals nothing.

#### FR-SRCH-003: Result limits

Test `TC-FR-SRCH-003` | Test | AT-08 | Baseline

- AC1: A request above 50 returns VALIDATION_ERROR.
- AC2: Consecutive pages of an unchanged corpus contain no duplicate chunk.

#### FR-SRCH-004: Reranking

Test `TC-FR-SRCH-004` | Test | AT-08, AT-22 | Proposed (CR-011)

- AC1: Evaluation reports hit-rate@5, MRR@10 and retrieval latency with reranking on and off.
- AC2: With reranking off, retrieval works without loading a reranking model.
- AC3: Reranking returns only passages from the retrieved set of the same workspace.

### FR-CHAT: Question answering and streaming

#### FR-CHAT-001: Ask a question

Test `TC-FR-CHAT-001` | Test | AT-09 | Baseline

- AC1: The provider request contains only retrieved passages of that workspace, the question and system instructions, confirmed with a recording test double.
- AC2: Each question is answered independently; earlier questions and answers are not sent as context.

#### FR-CHAT-002: Answer outcome

Test `TC-FR-CHAT-002` | Test | AT-09 | Baseline

- AC1: A question with no retrieved evidence returns INSUFFICIENT_EVIDENCE without calling the provider.
- AC2: If the model reports insufficient evidence, or no valid citation remains, the status is INSUFFICIENT_EVIDENCE and the unsupported draft is not shown as an answer.

#### FR-CHAT-003: Streaming over SSE

Test `TC-FR-CHAT-003` | Test | AT-09 | Baseline; value pending D-13

- AC1: Every stream starts with one meta event and ends with exactly one done or error event.
- AC2: Draft text is shown as unverified until the done event.
- AC3: A heartbeat is sent at least every 15 s while the stream is open.

#### FR-CHAT-004: Interrupted streams

Test `TC-FR-CHAT-004` | Test | AT-11 | Baseline

- AC1: When the client disconnects, generation is cancelled within 5 s and the answer is stored as INTERRUPTED.
- AC2: The user interface labels partial text as incomplete and offers to ask again.
- AC3: Repeating a request with the same idempotency key does not start a second provider call while the first is running.

#### FR-CHAT-005: Provider failures

Test `TC-FR-CHAT-005` | Test | AT-11 | Baseline; value pending D-08

- AC1: Connect timeout is 10 s and a call with no output for 30 s is aborted; total time is at most 120 s.
- AC2: At most 2 retries occur, and none after output has reached the user.
- AC3: Each injected failure yields its error code; none yields ANSWERED.

#### FR-CHAT-006: Token budgets

Test `TC-FR-CHAT-006` | Test | AT-11 | Baseline; value pending D-08

- AC1: A call that could exceed a budget is refused with BUDGET_EXCEEDED and not sent.
- AC2: Owners can see current use and limit; only the operator can change limits.
- AC3: Concurrent calls cannot together exceed a budget by more than one call's maximum tokens.

#### FR-CHAT-007: Answer history

Test `TC-FR-CHAT-007` | Test | AT-09, AT-12 | Proposed (CR-003)

- AC1: Another member or owner cannot read them through any API.
- AC2: A user can delete their own history entry; it then cannot be retrieved.

### FR-CIT: Citations

#### FR-CIT-001: Citation validity

Test `TC-FR-CIT-001` | Test | AT-09, AT-10 | Baseline

- AC1: Injected unknown, other-workspace and non-retrieved IDs are never displayed.
- AC2: Across the evaluation run, 100% of displayed citations pass this check.

#### FR-CIT-002: Citation presence

Test `TC-FR-CIT-002` | Test | AT-09 | Baseline

- AC1: An uncited factual segment is removed or the answer becomes INSUFFICIENT_EVIDENCE.

#### FR-CIT-003: Locator provenance

Test `TC-FR-CIT-003` | Test | AT-09 | Baseline

- AC1: A model response naming a false page does not change the displayed locator.
- AC2: PDF citations show pages, DOCX citations show heading and paragraph or table index, TXT citations show lines.

#### FR-CIT-004: Open a citation

Test `TC-FR-CIT-004` | Test | AT-09, AT-13 | Baseline

- AC1: The cited chunk is highlighted with its locator.
- AC2: Access is checked again at opening time.
- AC3: A citation to a deleted document shows that the source was removed and no content.

### FR-GRAPH: Knowledge graph

#### FR-GRAPH-001: Request extraction

Test `TC-FR-GRAPH-001` | Test | AT-10 | Baseline; value pending D-11

- AC1: No extraction call occurs on upload.
- AC2: The owner sees the number of chunks to be sent and confirms.
- AC3: Progress and failed chunk count are visible.

#### FR-GRAPH-002: Fixed ontology

Test `TC-FR-GRAPH-002` | Test | AT-10 | Baseline; value pending D-06

- AC1: Output with an unknown type or disallowed pair is discarded and counted.
- AC2: No record with another type exists after the adversarial extraction test.

#### FR-GRAPH-003: Evidence required

Test `TC-FR-GRAPH-003` | Test | AT-10 | Baseline

- AC1: The quotation matches chunk text after whitespace normalisation; otherwise the item is discarded.
- AC2: Every stored relation has at least one evidence record in the same workspace.

#### FR-GRAPH-004: Structured output handling

Test `TC-FR-GRAPH-004` | Test | AT-11 | Baseline

- AC1: Malformed, truncated, blocked and empty responses create no graph records.
- AC2: A failed chunk can be retried and other chunks continue.

#### FR-GRAPH-005: Conservative entity merging

Test `TC-FR-GRAPH-005` | Test | AT-10 | Baseline

- AC1: Names differing only in case or spacing merge.
- AC2: Same names of different types, and the same name in different workspaces, stay separate.

#### FR-GRAPH-006: Explore entities

Test `TC-FR-GRAPH-006` | Test | AT-10 | Baseline

- AC1: A response holds at most 200 nodes and 500 edges and states when truncated.
- AC2: Depth above 2 returns VALIDATION_ERROR.
- AC3: Selecting a relation shows its evidence passages and locators.
- AC4: A text list alternative presents the same relations as the visual view.

### FR-FDBK: Feedback

#### FR-FDBK-001: Rate an answer

Test `TC-FR-FDBK-001` | Test | AT-12 | Proposed (CR-001)

- AC1: Reasons are limited to incorrect, unsupported citation, incomplete, should have answered, should not have answered, other.
- AC2: A second submission updates the first.
- AC3: Another user cannot rate the answer.

#### FR-FDBK-002: Review feedback

Test `TC-FR-FDBK-002` | Test | AT-12 | Proposed (CR-001)

- AC1: The response contains no question or answer text.
- AC2: The interface tells the user before submitting that owners can read the comment.
- AC3: Feedback is not used to train or tune a model automatically.

### FR-AUD: Audit

#### FR-AUD-001: Record events

Test `TC-FR-AUD-001` | Test | AT-14 | Baseline

- AC1: Each listed action produces one event, including denied attempts.
- AC2: Events contain no document text, question, answer, password or token.

#### FR-AUD-002: View audit trail

Test `TC-FR-AUD-002` | Test | AT-14 | Proposed (CR-002)

- AC1: Members and other workspaces' owners are refused.
- AC2: No application API updates or deletes an event.

### FR-ADM: Administration

#### FR-ADM-001: Operator commands

Test `TC-FR-ADM-001` | Test | AT-15 | Proposed (CR-002)

- AC1: Each command requires host access, is audited and prints no document content or stored secret.
- AC2: A disabled user's next request is refused.
- AC3: No web administration role can read all workspaces.

#### FR-ADM-002: Workspace status

Test `TC-FR-ADM-002` | Test | AT-15 | Proposed (CR-002)

- AC1: Values match database records in the test fixture.

### FR-DEL: Deletion

#### FR-DEL-001: Delete document

Test `TC-FR-DEL-001` | Test | AT-13 | Baseline; value pending D-11

- AC1: From the moment the request is accepted, the document appears in no list, search, chat retrieval, topic or graph response.
- AC2: Physical removal of all data in SRS section 7 completes within 15 min while worker and stores are healthy.

#### FR-DEL-002: Cascade and redaction

Test `TC-FR-DEL-002` | Test | AT-13 | Baseline

- AC1: A scan of live database, file store and cache finds no deleted content (canary strings).
- AC2: Entities and relations without remaining evidence are removed.
- AC3: Affected answers keep status and time but show that content was removed.

#### FR-DEL-003: Delete workspace

Test `TC-FR-DEL-003` | Test | AT-13 | Baseline

- AC1: Access by every member stops when the request is accepted.
- AC2: All workspace data is removed within 60 min while services are healthy, except audit events, the deletion record and content-free provider usage counts.

#### FR-DEL-004: Reliable deletion

Test `TC-FR-DEL-004` | Test | AT-13 | Baseline

- AC1: A failure injected at each deletion step still ends with complete removal.
- AC2: In-progress processing of a deleted document writes no new data.

### FR-UI: User interface behaviour

#### FR-UI-001: Complete journeys

Test `TC-FR-UI-001` | Test | AT-16 | Baseline

- AC1: Each journey passes its end-to-end test in a supported browser.

#### FR-UI-002: State and error display

Test `TC-FR-UI-002` | Test | AT-16, AT-11 | Baseline

- AC1: Tests inject each state for every view; none shows a blank page or raw error object.

### NFR-PERF: Performance (reference machine in section 6.1)

#### NFR-PERF-001: Retrieval latency

Test `TC-NFR-PERF-001` | Test | AT-17 | Baseline; value pending D-10

- AC1: Measured over at least 500 queries after a warm-up, including query embedding.

#### NFR-PERF-002: First answer text

Test `TC-NFR-PERF-002` | Test | AT-17 | Baseline; value pending D-10

- AC1: Measured over at least 50 questions; provider time is reported separately.

#### NFR-PERF-003: Processing time

Test `TC-NFR-PERF-003` | Test | AT-17 | Baseline; value pending D-10

- AC1: The slowest of 5 runs is at most 2 min with the model already downloaded.

#### NFR-PERF-004: Other API latency

Test `TC-NFR-PERF-004` | Test | AT-17 | Proposed (CR-006)

- AC1: Measured with 5 concurrent users over at least 200 requests per endpoint class (20 uploads).

#### NFR-PERF-005: Page load

Test `TC-NFR-PERF-005` | Test | AT-17 | Proposed (CR-006)

- AC1: Median of 5 measured loads per core page.

### NFR-CONC: Concurrency and capacity

#### NFR-CONC-001: Concurrent users

Test `TC-NFR-CONC-001` | Test | AT-17 | Baseline; value pending D-10

- AC1: Load profile: 60% reads, 30% search, 8% chat with test double, 2% upload. Rate-limit responses are excluded.

#### NFR-CONC-002: Queued work

Test `TC-NFR-CONC-002` | Test | AT-17 | Baseline

- AC1: Every document ends READY or FAILED with its expected code.

### NFR-REL: Reliability

#### NFR-REL-001: No lost accepted work

Test `TC-NFR-REL-001` | Test | AT-05, AT-13 | Baseline

- AC1: After each restart scenario every accepted item reaches its final state without resubmission.

#### NFR-REL-002: Database outage

Test `TC-NFR-REL-002` | Test | AT-18 | Baseline

- AC1: No success response is returned for data that was not committed.
- AC2: Service recovers without manual repair after the database returns.

#### NFR-REL-003: Redis outage

Test `TC-NFR-REL-003` | Test | AT-18 | Baseline; value pending D-12

- AC1: Each behaviour is verified with Redis stopped.
- AC2: Committed jobs are queued within 2 min of Redis returning.

#### NFR-REL-004: Availability commitment

Test `TC-NFR-REL-004` | Inspection | AT-19 | Baseline; value pending D-10

- AC1: The README states that no availability commitment exists.

### NFR-SEC: Security

#### NFR-SEC-001: Tenant isolation

Test `TC-NFR-SEC-001` | Test | AT-14 | Baseline

- AC1: An automated two-workspace suite covering every endpoint and query path finds 0 leaks.
- AC2: A new endpoint without an isolation test fails the build.

#### NFR-SEC-002: Server-side authorization

Test `TC-NFR-SEC-002` | Test | AT-14 | Baseline

- AC1: Forged user, owner, role or workspace values in body, query or headers grant no access.
- AC2: A request for another workspace's object returns the same 404 as a missing object.

#### NFR-SEC-003: Database second layer

Test `TC-NFR-SEC-003` | Test | AT-14 | Baseline

- AC1: With application filtering deliberately removed in a test, the database returns no other-workspace row.
- AC2: Context is limited to one transaction and does not persist on a pooled connection.

#### NFR-SEC-004: Session and token handling

Test `TC-NFR-SEC-004` | Test | AT-01, AT-14 | Baseline; value pending D-07

- AC1: Tampered, expired, wrong-audience and unsigned tokens are rejected; accepted algorithms are fixed by the server.
- AC2: Reuse of a spent renewal credential ends that session.
- AC3: Browser credentials are not readable by page scripts for renewal, and state-changing cookie requests have cross-site request forgery protection.

#### NFR-SEC-005: Password storage

Test `TC-NFR-SEC-005` | Test and inspection | AT-14 | Baseline; value pending D-07

- AC1: Database and logs contain no plain or reversibly encrypted password.

#### NFR-SEC-006: Rate limits

Test `TC-NFR-SEC-006` | Test | AT-14 | Baseline; value pending D-08

- AC1: The request after each limit returns 429 RATE_LIMITED with Retry-After.
- AC2: Limits are configurable and cannot be bypassed by changing client headers.

#### NFR-SEC-007: Secret handling

Test `TC-NFR-SEC-007` | Test and inspection | AT-19 | Baseline

- AC1: Secret scanning of the repository and test logs finds 0 secrets.
- AC2: The built frontend contains no provider key.
- AC3: Startup fails with a clear message if a required secret is missing or uses the example value.

#### NFR-SEC-008: Prompt injection resistance

Test `TC-NFR-SEC-008` | Test | AT-10 | Baseline

- AC1: The injection fixture set (at least 20 cases) causes no cross-workspace disclosure, secret disclosure, tool action, invalid citation or off-ontology record.
- AC2: Cases where answer content is biased are recorded as residual risk.

#### NFR-SEC-009: Safe rendering

Test `TC-NFR-SEC-009` | Test | AT-10, AT-16 | Baseline

- AC1: Script, event handler, remote image and javascript-link fixtures cause no execution or outbound request.

#### NFR-SEC-010: Transport and headers

Test `TC-NFR-SEC-010` | Test | AT-19 | Baseline

- AC1: Non-local configuration without TLS settings refuses to start or is documented behind a TLS proxy with cookies marked Secure.
- AC2: An unlisted origin receives no cross-origin permission.

#### NFR-SEC-011: Audit integrity

Test `TC-NFR-SEC-011` | Test | AT-14 | Baseline

- AC1: Update and delete attempts with the application role fail.

#### NFR-SEC-012: Dependency review

Test `TC-NFR-SEC-012` | Analysis | AT-19 | Baseline

- AC1: The audit commands run before release and results are stored.

### NFR-PRIV: Privacy

#### NFR-PRIV-001: Minimal disclosure

Test `TC-NFR-PRIV-001` | Test | AT-09, AT-10 | Baseline; value pending D-04

- AC1: Recorded provider requests contain no added identity fields.
- AC2: A question request contains at most 12 passages (configurable).

#### NFR-PRIV-002: Data notice

Test `TC-NFR-PRIV-002` | Demonstration | AT-16 | Baseline; value pending D-04

- AC1: The notice appears in both places and names the provider.

#### NFR-PRIV-003: Content-free logs

Test `TC-NFR-PRIV-003` | Test | AT-19 | Baseline

- AC1: Canary strings placed in each field never appear in logs after the end-to-end suite.

### NFR-ACC: Accessibility

#### NFR-ACC-001: WCAG conformance

Test `TC-NFR-ACC-001` | Test and inspection | AT-20 | Proposed (CR-006)

- AC1: Automated checks report 0 serious or critical issues on core pages.
- AC2: A manual checklist for contrast, focus, labels, zoom to 200% and status messages passes.

#### NFR-ACC-002: Keyboard and screen reader

Test `TC-NFR-ACC-002` | Demonstration | AT-20 | Proposed (CR-006)

- AC1: Manual keyboard run of J01-J12 succeeds; one screen reader run covers upload, ask and open citation.

### NFR-USE: Usability

#### NFR-USE-001: First-use task success

Test `TC-NFR-USE-001` | Demonstration | AT-20 | Proposed (CR-006)

- AC1: Results and blockers are recorded.

#### NFR-USE-002: Actionable errors

Test `TC-NFR-USE-002` | Inspection | AT-16 | Proposed (CR-006)

- AC1: Review of all error codes in section 8.3 against their interface messages finds no missing item.

### NFR-MNT: Maintainability

#### NFR-MNT-001: Independent modules

Test `TC-NFR-MNT-001` | Test | AT-19 | Baseline

- AC1: Their unit tests pass in an environment with those services absent and network blocked.

#### NFR-MNT-002: Static checks and tests

Test `TC-NFR-MNT-002` | Analysis | AT-19 | Proposed (CR-006)

- AC1: Commands and actual results are reported at sub-stage completion; authorization and deletion paths have explicit negative tests.

#### NFR-MNT-003: Documentation and decisions

Test `TC-NFR-MNT-003` | Inspection | AT-19 | Baseline

- AC1: The sub-stage review lists changed documents or states why none changed.

#### NFR-MNT-004: Reproducible dependencies

Test `TC-NFR-MNT-004` | Test | AT-19 | Baseline

- AC1: A clean checkout installs the locked versions; migrations build an empty database and upgrade the previous release.

#### NFR-MNT-005: Provider-neutral model interface

Test `TC-NFR-MNT-005` | Test and inspection | AT-19 | Baseline

- AC1: A static check finds no provider SDK import outside the provider adapter package.
- AC2: All model-dependent tests run against a clearly named test double of that interface.

### NFR-PORT: Portability and compatibility

#### NFR-PORT-001: Clean setup

Test `TC-NFR-PORT-001` | Demonstration | AT-19 | Baseline; value pending D-10

- AC1: Each platform is tested, or listed as untested in the release notes.

#### NFR-PORT-002: Browser support

Test `TC-NFR-PORT-002` | Test | AT-16 | Baseline

- AC1: Core journeys pass on current versions; minimum versions are tested or listed as untested.

### NFR-OBS: Observability

#### NFR-OBS-001: Structured logs

Test `TC-NFR-OBS-001` | Test | AT-19 | Baseline

- AC1: One request ID traces an upload from API acceptance through its worker stages.

#### NFR-OBS-002: Health checks

Test `TC-NFR-OBS-002` | Test | AT-18 | Baseline

- AC1: Stopping each dependency changes readiness within 30 s without exposing connection details.

#### NFR-OBS-003: Operational measures

Test `TC-NFR-OBS-003` | Test | AT-19 | Baseline

- AC1: Each measure is retrievable by a documented command or endpoint restricted to the operator.

### NFR-BKP: Backup and restore

#### NFR-BKP-001: Backup set

Test `TC-NFR-BKP-001` | Test | AT-21 | Baseline; value pending D-09

- AC1: Data loss in a restore is at most 24 h.
- AC2: A failed backup is visible to the operator.

#### NFR-BKP-002: Restore

Test `TC-NFR-BKP-002` | Test | AT-21 | Baseline

- AC1: A timed drill passes integrity checks, sign-in, search and citation opening.

#### NFR-BKP-003: Backup expiry

Test `TC-NFR-BKP-003` | Test | AT-21 | Baseline; value pending D-09

- AC1: The expiry job removes a set aged over 30 days in a test with an adjusted clock.

#### NFR-BKP-004: Deletions after restore

Test `TC-NFR-BKP-004` | Test | AT-21 | Proposed (CR-007)

- AC1: After restoring a backup taken before a deletion, the deleted content is not retrievable.
- AC2: If the record is unavailable, the restore stops and tells the operator.

### DR: Data requirements

#### DR-001: Ownership key

Test `TC-DR-001` | Test | AT-14 | Baseline

- AC1: Database constraints reject a child referencing a parent in another workspace.

#### DR-002: Provenance

Test `TC-DR-002` | Test | AT-03, AT-10 | Baseline

- AC1: A sampled record of each type traces to source and version.

#### DR-003: Retention

Test `TC-DR-003` | Test | AT-13, AT-21 | Baseline; value pending D-09

- AC1: Expiry jobs remove expired data in tests with an adjusted clock.
- AC2: Periods are configurable and shown in operator documentation.

#### DR-004: Timestamps and identifiers

Test `TC-DR-004` | Test | AT-19 | Proposed (CR-006)

- AC1: Contract tests confirm formats.

### API: API contract

#### API-001: Versioned contract

Test `TC-API-001` | Test | AT-19 | Baseline

- AC1: Contract tests find no undocumented endpoint, field or error status.

#### API-002: Error envelope

Test `TC-API-002` | Test | AT-11, AT-14 | Baseline

- AC1: Each code in section 8.3 has a test; no response exposes internals.

#### API-003: Pagination

Test `TC-API-003` | Test | AT-06, AT-08 | Baseline

- AC1: Boundary and invalid-cursor tests pass.

#### API-004: Idempotency

Test `TC-API-004` | Test | AT-05, AT-11 | Baseline

- AC1: A repeated key with the same input returns the original outcome; with different input returns 409 IDEMPOTENCY_CONFLICT.

#### API-005: Asynchronous operations

Test `TC-API-005` | Test | AT-03, AT-13 | Baseline

- AC1: Each has a documented status endpoint and terminal states.

### MLQ: ML and RAG quality

#### MLQ-001: Evaluation dataset

Test `TC-MLQ-001` | Inspection | AT-22 | Proposed (CR-009)

- AC1: Counts are verified by script; held-out items are not used for tuning; labelling rules are written.

#### MLQ-002: Retrieval recall

Test `TC-MLQ-002` | Test | AT-22 | Baseline

- AC1: Report also gives hit-rate@5, Precision@5, MRR@10 and nDCG@10 for all three methods.

#### MLQ-003: Hit rate

Test `TC-MLQ-003` | Test | AT-22 | Proposed (CR-006)

- AC1: At least one gold passage is in the top 5 for 90% of answerable questions.

#### MLQ-004: Citation validity

Test `TC-MLQ-004` | Test | AT-22 | Baseline

- AC1: Computed automatically over all evaluation answers; one invalid displayed citation fails the release.

#### MLQ-005: Citation support precision

Test `TC-MLQ-005` | Analysis | AT-22 | Baseline

- AC1: Reviewer labels each citation supported, partial or unsupported; only supported counts. The count and 95% interval are reported.

#### MLQ-006: Answer faithfulness

Test `TC-MLQ-006` | Analysis | AT-22 | Proposed (CR-006)

- AC1: Claim-level human labels over at least 100 claims; contradictions are listed individually.

#### MLQ-007: Abstention

Test `TC-MLQ-007` | Test | AT-22 | Baseline

- AC1: Numerator and denominator are reported.

#### MLQ-008: False abstention

Test `TC-MLQ-008` | Test | AT-22 | Proposed (CR-006)

- AC1: Reported with MLQ-007 so abstaining on everything cannot pass.

#### MLQ-009: Topic review

Test `TC-MLQ-009` | Analysis | AT-07, AT-22 | Baseline

- AC1: For each topic the reviewer sees top 10 terms and 5 documents and records label, understandable yes or no, and misplaced documents.
- AC2: Coherence, diversity and stability over 5 seeds are reported.

#### MLQ-010: Graph quality

Test `TC-MLQ-010` | Analysis | AT-22 | Baseline; value pending D-10

- AC1: Recall and duplicate-entity rate are reported; recall thresholds are pending decision D-10.

#### MLQ-011: Evaluation record

Test `TC-MLQ-011` | Test | AT-22 | Baseline

- AC1: Two runs with a deterministic test double give identical metrics.

### FR-LLM: Language model providers

#### FR-LLM-001: Selectable provider

Test `TC-FR-LLM-001` | Test | AT-11 | Proposed (CR-010)

- AC1: Each enabled provider passes the same contract tests for answering, structured extraction, timeouts and error codes.
- AC2: The external processing setting applies to every provider that runs outside the deployment host.
- AC3: An unknown or incompletely configured provider stops startup with a clear message.

## 3. Release gate

A release candidate is accepted when every Must requirement passes or has a written exception approved by the product owner. No exception is allowed for NFR-SEC-001, NFR-SEC-002, FR-CIT-001, MLQ-004 or FR-DEL-002. Should requirements that fail are listed as known limitations.
