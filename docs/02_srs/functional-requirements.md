# Functional requirements

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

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
