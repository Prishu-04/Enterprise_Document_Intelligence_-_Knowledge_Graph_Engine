# Single source for requirement data, so the three documents cannot drift while being generated.
R = []
GROUPS = []

def group(code, title):
    GROUPS.append((code, title))

def r(rid, title, stmt, ac, at, mod, stage, src, pri="Must", ver="Test", also="", cr="", dec="", metric=""):
    R.append(dict(id=rid, title=title, stmt=stmt, ac=ac, at=at.split(), mod=mod, stage=stage, src=src, pri=pri,
                  ver=ver, also=also, cr=cr, dec=dec, metric=metric, group=rid.rsplit("-", 1)[0]))

# ---------------- Functional ----------------
group("FR-AUTH", "Authentication")
r("FR-AUTH-001","Registration","The system shall let a visitor register with an email address and password.",
 ["A valid, unused email and a password meeting the policy creates one account and returns success.",
  "Email comparison ignores letter case and surrounding spaces; registering an existing email creates no second account.",
  "A password shorter than 12 characters or longer than 128 is rejected with a field error.",
  "The operator can disable open registration; a registration attempt then returns REGISTRATION_DISABLED."],
 "AT-01","api.auth","BE","FS §11.1; CR-004",also="FE",cr="CR-004",dec="D-07")
r("FR-AUTH-002","Sign in","The system shall authenticate a registered, enabled user and issue a session.",
 ["Correct credentials create a session and give access to the user's workspaces only.",
  "Unknown email, wrong password and disabled account return the same status, code and message."],
 "AT-01","api.auth","BE","FS §11.1",also="FE")
r("FR-AUTH-003","Sign out","The system shall let a user end the current session.",
 ["After sign-out the renewal credential is rejected on the next use.",
  "The access credential stops working no later than its expiry (see NFR-SEC-004)."],
 "AT-01","api.auth","BE","FS §11.1",also="FE")
r("FR-AUTH-004","Session expiry and renewal","The system shall expire sessions and require sign-in again after expiry.",
 ["An expired access credential returns 401 UNAUTHENTICATED.",
  "A session past its idle or absolute limit cannot be renewed.",
  "The user interface sends the user to sign-in and shows that the session ended."],
 "AT-01","api.auth","BE","FS §7",also="FE",dec="D-07")
r("FR-AUTH-005","Change password","The system shall let a signed-in user change the password after entering the current one.",
 ["A wrong current password changes nothing.","After a change, all other sessions of that user are rejected on next renewal."],
 "AT-01","api.auth","BE","CR-004",pri="Should",also="FE",cr="CR-004")

group("FR-WS", "Workspaces and membership")
r("FR-WS-001","Create workspace","The system shall let a signed-in user create a workspace and become its owner.",
 ["A name of 1-80 characters creates a workspace with the creator as owner.","External processing is off and no documents exist in the new workspace."],
 "AT-02","api.workspaces","BE","FS §11.1",also="FE")
r("FR-WS-002","List and select workspace","The system shall list only the workspaces the user belongs to and scope every workspace view to the selected one.",
 ["The list contains every membership of the user and no other workspace.","Switching workspace shows no document, topic, entity, answer or search result from the previous one."],
 "AT-02","api.workspaces","BE","FS §11.1",also="FE")
r("FR-WS-003","Add member","The system shall let an owner add an already registered user to the workspace as member or owner.",
 ["Adding a registered email creates exactly one membership.","Adding an unregistered email creates nothing and returns USER_NOT_FOUND.","A member calling this operation receives 403 FORBIDDEN."],
 "AT-02","api.workspaces","BE","FS §11.1; CR-004",also="FE",cr="CR-004")
r("FR-WS-004","Change role and remove member","The system shall let an owner change a member's role or remove a member, and let a member leave.",
 ["The removed user's next request for that workspace is refused.","An operation that would leave zero owners returns 409 LAST_OWNER and changes nothing."],
 "AT-02","api.workspaces","BE","FS §11.1",also="FE")
r("FR-WS-005","Role permissions","The system shall enforce the permission matrix in SRS section 3.2 on the server for every operation.",
 ["For every cell of the matrix, an automated test confirms allow or deny.","Denied operations change no data and are audited."],
 "AT-02 AT-14","platform.security","BE","FS §7",dec="D-11")
r("FR-WS-006","External processing setting","The system shall provide a per-workspace setting, off by default and changeable only by an owner, that permits sending workspace content or questions to the external language model.",
 ["With the setting off, no request containing workspace content or a user question reaches the provider, confirmed by a recording test double.",
  "With it off, chat and graph extraction return EXTERNAL_PROCESSING_DISABLED; upload, processing, search and topics still work.",
  "Turning it on requires an explicit confirmation stating that content leaves the deployment, and is audited."],
 "AT-09 AT-10","api.workspaces","BE","FS §7",also="RAGKG FE",dec="D-04")

group("FR-UPL", "File upload and validation")
r("FR-UPL-001","Upload documents","The system shall let a member or owner upload 1-20 files per action to the selected workspace.",
 ["Each file gets its own accepted or rejected result; one rejection does not cancel the others.","An accepted file has a document ID, uploader, size, SHA-256 hash and state UPLOADED."],
 "AT-03","api.documents","BE","FS §11.2",also="FE")
r("FR-UPL-002","Type and signature check","The system shall accept only PDF, DOCX and TXT files whose extension and content agree.",
 ["A renamed executable, a ZIP that is not a DOCX, and a PDF extension without a PDF signature are rejected with UNSUPPORTED_FILE.",
  "TXT is accepted only if it decodes as UTF-8, or UTF-16 with a byte-order mark, and contains no NUL character after decoding.",
  "The client-declared content type is never the only check."],
 "AT-04","ml.parsing","ML","FS §7; S02",also="BE",metric="S02")
r("FR-UPL-003","Size and page limits","The system shall enforce a 25 MB file limit and a 300 page PDF limit.",
 ["A file of exactly 25 MB (26,214,400 bytes) passes the size check; one byte more returns FILE_TOO_LARGE without storing the file.",
  "A 301-page PDF ends as FAILED with TOO_MANY_PAGES and produces no chunks."],
 "AT-04","api.documents","BE","FS §7; Q7",also="ML",dec="D-08")
r("FR-UPL-004","Empty and unsafe files","The system shall reject empty files and files that break safety limits.",
 ["A zero-byte file returns EMPTY_FILE.","A DOCX expanding beyond 200 MB or a 100:1 ratio is rejected with UNSAFE_FILE.",
  "XML external entities are not resolved and no macro or external link is executed or fetched."],
 "AT-04","ml.parsing","ML","FS §7; S02",also="BE",metric="S02")
r("FR-UPL-005","Duplicate detection","The system shall detect an identical file already present in the same workspace.",
 ["Re-uploading identical bytes returns DUPLICATE_DOCUMENT with the existing document ID and creates no new record or job.",
  "Two simultaneous identical uploads result in one document.","The same file in another workspace is accepted and reveals nothing about the first."],
 "AT-03","api.documents","BE","FS §11.2",also="FE")
r("FR-UPL-006","Safe storage","The system shall store original files under server-generated names that cannot be requested as static web content.",
 ["A filename containing path separators or control characters affects neither the storage path nor any response header.",
  "No URL returns a stored original without authentication and membership checks."],
 "AT-04 AT-14","platform.storage","BE","FS §7")
r("FR-UPL-007","Capacity limits","The system shall refuse work beyond 500 documents or 50,000 chunks per deployment, both configurable.",
 ["At the document limit an upload returns CAPACITY_EXCEEDED.","A document that would exceed the chunk limit ends as FAILED with CAPACITY_EXCEEDED and leaves no searchable chunks."],
 "AT-04","platform.jobs","BE","FS §13; CR-005",also="ML",cr="CR-005")

group("FR-DOC", "Document lifecycle")
r("FR-DOC-001","Lifecycle states","The system shall keep each document in exactly one state defined in SRS section 4.1 and allow only the listed transitions.",
 ["A test of every state pair accepts listed transitions and rejects all others.","Each transition records time and job ID."],
 "AT-03","platform.jobs","BE","FS §11.3",also="ML")
r("FR-DOC-002","Observe processing","The system shall show each document's state, current stage and last update to workspace members.",
 ["A state change is visible in the API within 2 s of being committed.","The user interface reflects it within 5 s without a manual page reload."],
 "AT-03","api.documents","BE","FS §11.3",also="FE")
r("FR-DOC-003","Failure reason","The system shall record a stable error code and a readable explanation for every failed document.",
 ["Each failure fixture ends in FAILED with its expected code.","The explanation contains no stack trace, file system path or secret."],
 "AT-04 AT-05","platform.jobs","BE","FS §11.3",also="ML FE")
r("FR-DOC-004","Automatic retry","The system shall retry temporary processing errors at most 3 times with increasing delay, and not retry permanent errors.",
 ["An injected temporary error succeeds on a later attempt without user action.","After 3 failed retries the document is FAILED.","A corrupt-file error is attempted once."],
 "AT-05","platform.jobs","BE","FS §5.2")
r("FR-DOC-005","Manual retry","The system shall let the uploader or an owner retry a FAILED document.",
 ["Retry moves the document to QUEUED and reuses the stored original.","Retry on a non-FAILED document returns 409 INVALID_STATE.","Two simultaneous retries create one job."],
 "AT-05","api.documents","BE","FS §11.3",also="FE")
r("FR-DOC-006","Idempotent, recoverable jobs","The system shall make every processing stage safe to repeat and shall recover jobs that stop reporting progress.",
 ["Running any stage twice yields the same document, chunk, vector, topic and graph record counts.",
  "A worker killed during each stage leads to completion or FAILED within 15 min of a worker being available, with no duplicate records."],
 "AT-05","platform.jobs","BE","FS §11.3; S13",also="ML RAGKG",metric="S13")
r("FR-DOC-007","List and inspect documents","The system shall let members list documents and inspect one document's metadata, warnings, extracted text with locators, topics and graph mentions.",
 ["The list is paginated and shows name, type, size, uploader, upload time and state.",
  "Detail shows extracted text in reading order with page, paragraph or line locators; text is rendered as plain text.",
  "A non-member receives 404 NOT_FOUND."],
 "AT-06","api.documents","BE","FS §11.3-4; CR-008",also="FE",cr="CR-008")

group("FR-EXT", "Text extraction and chunking")
r("FR-EXT-001","PDF extraction","The system shall extract text from digital PDFs and record the 1-based physical page index of every text span.",
 ["On the valid PDF fixtures, at least 95% parse with every sampled span on the correct page.","Page values come only from the parser; a printed page label is never substituted."],
 "AT-03","ml.parsing","ML","FS §3.2; S01",metric="S01",dec="D-03")
r("FR-EXT-002","DOCX extraction","The system shall extract DOCX paragraphs and tables with heading path and paragraph or table index.",
 ["On the valid DOCX fixtures, at least 95% parse with correct indexes.","No page number is produced for DOCX."],
 "AT-03","ml.parsing","ML","FS §3.2; S01",metric="S01")
r("FR-EXT-003","TXT extraction","The system shall extract TXT content with 1-based line ranges.",
 ["On the valid TXT fixtures, at least 95% parse with correct line ranges."],"AT-03","ml.parsing","ML","FS §3.2; S01",metric="S01")
r("FR-EXT-004","Unusable and partial content","The system shall fail documents with no usable text and report parts that could not be read.",
 ["A document with fewer than 20 non-whitespace characters fails with NO_EXTRACTABLE_TEXT; a scanned PDF explains that OCR is not supported.",
  "A password-protected file fails with ENCRYPTED_FILE; a damaged file fails with CORRUPT_FILE.",
  "A PDF with some text-free pages reaches READY and lists those page numbers as warnings."],
 "AT-04","ml.parsing","ML","FS §3.2")
r("FR-EXT-005","Parser isolation","The system shall parse files outside the API process under time and memory limits (defaults 5 min and 1 GB).",
 ["A fixture exceeding a limit fails with RESOURCE_LIMIT and the worker processes the next job.","The API answers health checks during that fixture."],
 "AT-04","platform.jobs","BE","FS §7; S02",also="ML",metric="S02",dec="D-08")
r("FR-EXT-006","Chunking with provenance","The system shall split extracted text into ordered chunks of at most 400 embedding-model tokens, each linked to its document and source locators.",
 ["No chunk exceeds the limit or is truncated by the embedding model.","Every chunk's text can be matched to its recorded locators.",
  "The same input and chunking version produce identical chunk text and order.","Overlap and target size are configuration values recorded with each chunking version."],
 "AT-03","ml.chunking","ML","FS §3.2")

group("FR-TOP", "Document topics")
r("FR-TOP-001","Document-level topic model","The system shall group documents of one workspace into topics from whole-document content, separately from chunk embeddings and graph extraction.",
 ["A run stores method, parameters, library version, random seed, document set, top terms and document weights.","A run reads documents from one workspace only.","The same inputs and seed reproduce the same assignments on the same platform."],
 "AT-07","ml.topics","ML","FS §3.3")
r("FR-TOP-002","Small-corpus behaviour","The system shall apply the corpus-size rules: below 10 READY documents no topic model; 10-29 experimental; 30 or more standard.",
 ["With 9 documents the result states why no topics exist and shows per-document key terms.","With 10-29 documents the topics are labelled experimental."],
 "AT-07","ml.topics","ML","FS §6.1",also="FE")
r("FR-TOP-003","Refresh topics","The system shall let a member or owner request a topic refresh and shall mark topics stale when the document set changes.",
 ["Adding or deleting a document marks the current run stale.","Only one run per workspace is active at a time.","A failed run keeps the previous successful run available, unless it contains deleted content."],
 "AT-07","ml.topics","BE","FS §9",also="ML FE")
r("FR-TOP-004","Browse topic groups","The system shall list topics with top terms and document counts and let a user open a topic's documents.",
 ["Each listed document shows its topic weight.","The view shows run time, stale status and experimental status."],
 "AT-07","api.topics","BE","FS §11.5",also="FE")

group("FR-IDX", "Retrieval indexing")
r("FR-IDX-001","Local embeddings","The system shall compute an embedding for every chunk with a locally run model and store model name, revision and dimension with it.",
 ["No network call to an external inference service occurs during embedding.","Every stored vector has the three model fields and the expected dimension."],
 "AT-03","ml.embeddings","ML","FS §3.2")
r("FR-IDX-002","Full-text index","The system shall index every chunk for keyword search in English.",
 ["A unique identifier present in one chunk returns that chunk in the top 10 on the identifier test queries at a rate of at least 90%."],
 "AT-08","rag.indexing","RAGKG","FS §3.2")
r("FR-IDX-003","Atomic visibility","The system shall expose a document to search and chat only when it is READY.",
 ["Queries during processing return none of the document's chunks.","A document becomes searchable with all its chunks at once."],
 "AT-08","rag.indexing","RAGKG","FS §11.3")
r("FR-IDX-004","Reindex","The system shall let an operator rebuild embeddings or indexes after a model or chunking change without mixing model revisions in one query.",
 ["During reindexing every query compares vectors of one revision only.","An interrupted reindex can be resumed without duplicates."],
 "AT-15","rag.indexing","RAGKG","FS §6.2",pri="Should",also="BE")

group("FR-SRCH", "Search and filtering")
r("FR-SRCH-001","Hybrid search","The system shall search a workspace by combining keyword and vector results with rank fusion and return ranked passages.",
 ["Queries of 1-1,000 characters return passages with document name, locator, snippet and chunk ID.","Results contain only READY documents of the selected workspace.","An empty result is a successful response with an empty list."],
 "AT-08","rag.retrieval","RAGKG","FS §11.6",also="BE FE")
r("FR-SRCH-002","Filters","The system shall filter search by document, file type, upload date range, uploader and topic from the current run.",
 ["Each filter and each pair of filters returns only matching documents.","A filter naming another workspace's object matches nothing and reveals nothing."],
 "AT-08","rag.retrieval","RAGKG","CR-008",also="BE FE",cr="CR-008")
r("FR-SRCH-003","Result limits","The system shall return 10 results by default and at most 50 per request, with pagination to at most 200 results.",
 ["A request above 50 returns VALIDATION_ERROR.","Consecutive pages of an unchanged corpus contain no duplicate chunk."],
 "AT-08","api.search","BE","FS §9",also="RAGKG")

group("FR-CHAT", "Question answering and streaming")
r("FR-CHAT-001","Ask a question","The system shall answer a question of 1-2,000 characters using only passages retrieved from the selected workspace, optionally limited to chosen documents or filters.",
 ["The provider request contains only retrieved passages of that workspace, the question and system instructions, confirmed with a recording test double.","Each question is answered independently; earlier questions and answers are not sent as context."],
 "AT-09","rag.answering","RAGKG","FS §11.7; CL-05",also="BE FE")
r("FR-CHAT-002","Answer outcome","The system shall finish every question with exactly one status: ANSWERED, INSUFFICIENT_EVIDENCE, FAILED or INTERRUPTED.",
 ["A question with no retrieved evidence returns INSUFFICIENT_EVIDENCE without calling the provider.","If the model reports insufficient evidence, or no valid citation remains, the status is INSUFFICIENT_EVIDENCE and the unsupported draft is not shown as an answer."],
 "AT-09","rag.answering","RAGKG","FS §6.3",also="FE",metric="S06")
r("FR-CHAT-003","Streaming over SSE","The system shall stream answers with Server-Sent Events following the event contract in SRS section 8.4.",
 ["Every stream starts with one meta event and ends with exactly one done or error event.","Draft text is shown as unverified until the done event.","A heartbeat is sent at least every 15 s while the stream is open."],
 "AT-09","api.chat","BE","FS §6.3; Q18",also="RAGKG FE",dec="D-13")
r("FR-CHAT-004","Interrupted streams","The system shall handle a lost connection without presenting a partial answer as complete.",
 ["When the client disconnects, generation is cancelled within 5 s and the answer is stored as INTERRUPTED.","The user interface labels partial text as incomplete and offers to ask again.","Repeating a request with the same idempotency key does not start a second provider call while the first is running."],
 "AT-11","api.chat","BE","FS §11.7",also="FE")
r("FR-CHAT-005","Provider failures","The system shall bound provider calls and report timeouts, quota errors, blocked, empty and malformed responses.",
 ["Connect timeout is 10 s and a call with no output for 30 s is aborted; total time is at most 120 s.","At most 2 retries occur, and none after output has reached the user.","Each injected failure yields its error code; none yields ANSWERED."],
 "AT-11","llm.provider","RAGKG","FS §5.2",also="BE",dec="D-08")
r("FR-CHAT-006","Token budgets","The system shall enforce monthly token budgets per workspace and per deployment before calling the provider.",
 ["A call that could exceed a budget is refused with BUDGET_EXCEEDED and not sent.","Owners can see current use and limit; only the operator can change limits.","Concurrent calls cannot together exceed a budget by more than one call's maximum tokens."],
 "AT-11","llm.provider","BE","FS §8.3",also="RAGKG FE",dec="D-08")
r("FR-CHAT-007","Answer history","The system shall keep each user's questions, answers, statuses and citations and show them only to that user in that workspace.",
 ["Another member or owner cannot read them through any API.","A user can delete their own history entry; it then cannot be retrieved."],
 "AT-09 AT-12","api.chat","BE","CR-003",also="FE",cr="CR-003")

group("FR-CIT", "Citations")
r("FR-CIT-001","Citation validity","The system shall display a citation only if it refers to a chunk retrieved for that question in the same workspace.",
 ["Injected unknown, other-workspace and non-retrieved IDs are never displayed.","Across the evaluation run, 100% of displayed citations pass this check."],
 "AT-09 AT-10","rag.citations","RAGKG","FS §6.3; S04",metric="S04")
r("FR-CIT-002","Citation presence","The system shall attach at least one valid citation to every paragraph or list item of an ANSWERED response that states document facts.",
 ["An uncited factual segment is removed or the answer becomes INSUFFICIENT_EVIDENCE."],
 "AT-09","rag.citations","RAGKG","FS §6.3")
r("FR-CIT-003","Locator provenance","The system shall build each citation's document name and locator from stored parser data, never from model output.",
 ["A model response naming a false page does not change the displayed locator.","PDF citations show pages, DOCX citations show heading and paragraph or table index, TXT citations show lines."],
 "AT-09","rag.citations","RAGKG","FS §6.3",metric="S04")
r("FR-CIT-004","Open a citation","The system shall let the user open a citation and see the cited passage in its document context.",
 ["The cited chunk is highlighted with its locator.","Access is checked again at opening time.","A citation to a deleted document shows that the source was removed and no content."],
 "AT-09 AT-13","api.documents","BE","FS §11.7",also="FE")

group("FR-GRAPH", "Knowledge graph")
r("FR-GRAPH-001","Request extraction","The system shall extract entities and relations only when an owner requests it for selected or all unprocessed READY documents.",
 ["No extraction call occurs on upload.","The owner sees the number of chunks to be sent and confirms.","Progress and failed chunk count are visible."],
 "AT-10","kg.extraction","BE","FS §8.3; CL-02",also="RAGKG FE",dec="D-11")
r("FR-GRAPH-002","Fixed ontology","The system shall store only entity types Person, Organization, Location and Concept and relation types WORKS_FOR, PART_OF, LOCATED_IN and RELATED_TO with the allowed type pairs in SRS section 4.2.",
 ["Output with an unknown type or disallowed pair is discarded and counted.","No record with another type exists after the adversarial extraction test."],
 "AT-10","kg.extraction","RAGKG","FS §11.8; Q8",dec="D-06")
r("FR-GRAPH-003","Evidence required","The system shall store an entity mention or relation only with a chunk ID and a quotation found in that chunk.",
 ["The quotation matches chunk text after whitespace normalisation; otherwise the item is discarded.","Every stored relation has at least one evidence record in the same workspace."],
 "AT-10","kg.extraction","RAGKG","FS §6.3")
r("FR-GRAPH-004","Structured output handling","The system shall validate model output against a schema, retry invalid output at most 2 times and then mark the chunk failed.",
 ["Malformed, truncated, blocked and empty responses create no graph records.","A failed chunk can be retried and other chunks continue."],
 "AT-11","kg.extraction","RAGKG","FS §6.3")
r("FR-GRAPH-005","Conservative entity merging","The system shall merge mentions into one entity only within a workspace, with the same type and the same normalised name.",
 ["Names differing only in case or spacing merge.","Same names of different types, and the same name in different workspaces, stay separate."],
 "AT-10","kg.extraction","RAGKG","FS §11.8")
r("FR-GRAPH-006","Explore entities","The system shall let members search entities by name and type and view a 1 or 2 hop neighbourhood with evidence.",
 ["A response holds at most 200 nodes and 500 edges and states when truncated.","Depth above 2 returns VALIDATION_ERROR.","Selecting a relation shows its evidence passages and locators.","A text list alternative presents the same relations as the visual view."],
 "AT-10","kg.query","BE","FS §11.8",also="RAGKG FE")

group("FR-FDBK", "Feedback")
r("FR-FDBK-001","Rate an answer","The system shall let the asking user rate an answer up or down, with optional reasons and a comment of at most 1,000 characters.",
 ["Reasons are limited to incorrect, unsupported citation, incomplete, should have answered, should not have answered, other.","A second submission updates the first.","Another user cannot rate the answer."],
 "AT-12","api.feedback","BE","CR-001",also="FE",cr="CR-001")
r("FR-FDBK-002","Review feedback","The system shall let an owner view workspace feedback ratings, reasons, comments and counts without showing other users' questions or answers.",
 ["The response contains no question or answer text.","The interface tells the user before submitting that owners can read the comment.","Feedback is not used to train or tune a model automatically."],
 "AT-12","api.feedback","BE","CR-001",pri="Should",also="FE",cr="CR-001")

group("FR-AUD", "Audit")
r("FR-AUD-001","Record events","The system shall record the events in SRS section 9.2 with actor, workspace, action, object ID, time, outcome and request ID.",
 ["Each listed action produces one event, including denied attempts.","Events contain no document text, question, answer, password or token."],
 "AT-14","platform.audit","BE","FS §7")
r("FR-AUD-002","View audit trail","The system shall let an owner view and filter their workspace's events by date, actor and action.",
 ["Members and other workspaces' owners are refused.","No application API updates or deletes an event."],
 "AT-14","platform.audit","BE","FS §7; CR-002",also="FE",cr="CR-002")

group("FR-ADM", "Administration")
r("FR-ADM-001","Operator commands","The system shall provide command-line operations for the deployment operator to disable or enable a user, reset a password, set budgets and list or requeue failed jobs.",
 ["Each command requires host access, is audited and prints no document content or stored secret.","A disabled user's next request is refused.","No web administration role can read all workspaces."],
 "AT-15","platform.admin","BE","CR-002",ver="Test",cr="CR-002")
r("FR-ADM-002","Workspace status","The system shall show owners document counts by state, queue backlog for the workspace, token use and external processing status.",
 ["Values match database records in the test fixture."],"AT-15","api.admin","BE","CR-002",pri="Should",also="FE",cr="CR-002")

group("FR-DEL", "Deletion")
r("FR-DEL-001","Delete document","The system shall let the uploader or an owner delete a document after confirmation.",
 ["From the moment the request is accepted, the document appears in no list, search, chat retrieval, topic or graph response.","Physical removal of all data in SRS section 7 completes within 15 min while worker and stores are healthy."],
 "AT-13","platform.deletion","BE","FS §7; S14",also="FE",metric="S14",dec="D-11")
r("FR-DEL-002","Cascade and redaction","The system shall remove all derived data and redact stored answers and quotations that relied on a deleted document.",
 ["A scan of live database, file store and cache finds no deleted content (canary strings).","Entities and relations without remaining evidence are removed.","Affected answers keep status and time but show that content was removed."],
 "AT-13","platform.deletion","BE","FS §7; S14",also="RAGKG",metric="S14")
r("FR-DEL-003","Delete workspace","The system shall let an owner delete a workspace after typing its name.",
 ["Access by every member stops when the request is accepted.","All workspace data is removed within 60 min while services are healthy, except audit events, the deletion record and content-free provider usage counts."],
 "AT-13","platform.deletion","BE","FS §11.9",also="FE")
r("FR-DEL-004","Reliable deletion","The system shall retry incomplete deletions until complete and report ones older than 1 h.",
 ["A failure injected at each deletion step still ends with complete removal.","In-progress processing of a deleted document writes no new data."],
 "AT-13","platform.deletion","BE","FS §10 R14",metric="S14")

group("FR-UI", "User interface behaviour")
r("FR-UI-001","Complete journeys","The web interface shall support journeys J01-J12 in SRS section 5.",
 ["Each journey passes its end-to-end test in a supported browser."],"AT-16","web.app","FE","FS §11")
r("FR-UI-002","State and error display","The web interface shall show loading, empty, failure and permission states for every data view with a next action where one exists.",
 ["Tests inject each state for every view; none shows a blank page or raw error object."],"AT-16 AT-11","web.app","FE","FS §4 M6")

# ---------------- Non-functional ----------------
group("NFR-PERF", "Performance (reference machine in section 6.1)")
r("NFR-PERF-001","Retrieval latency","Search retrieval shall take at most 1.5 s at the 95th percentile with 50,000 chunks and 5 concurrent users.",
 ["Measured over at least 500 queries after a warm-up, including query embedding."],"AT-17","rag.retrieval","TEST","FS S10",also="RAGKG",metric="S10",dec="D-10")
r("NFR-PERF-002","First answer text","Time from question acceptance to first answer text shall be at most 5 s at the 95th percentile while the provider is healthy.",
 ["Measured over at least 50 questions; provider time is reported separately."],"AT-17","api.chat","TEST","FS S11",also="BE",metric="S11",dec="D-10")
r("NFR-PERF-003","Processing time","A 20-page digital PDF shall become searchable within 2 min on CPU with an empty queue, excluding graph extraction.",
 ["The slowest of 5 runs is at most 2 min with the model already downloaded."],"AT-17","platform.jobs","TEST","FS S12",also="ML",metric="S12",dec="D-10")
r("NFR-PERF-004","Other API latency","List and detail requests shall take at most 500 ms, and acceptance of a 25 MB upload at most 5 s, at the 95th percentile on the local network.",
 ["Measured with 5 concurrent users over at least 200 requests per endpoint class (20 uploads)."],"AT-17","api","TEST","CR-006",also="BE",cr="CR-006",dec="D-10")
r("NFR-PERF-005","Page load","Core pages shall reach Largest Contentful Paint within 2.5 s on the reference machine in a production build.",
 ["Median of 5 measured loads per core page."],"AT-17","web.app","TEST","CR-006",pri="Should",also="FE",cr="CR-006",dec="D-10")

group("NFR-CONC", "Concurrency and capacity")
r("NFR-CONC-001","Concurrent users","With 10 concurrent users performing the mixed load profile for 30 min, fewer than 1% of requests shall fail with a server error.",
 ["Load profile: 60% reads, 30% search, 8% chat with test double, 2% upload. Rate-limit responses are excluded."],"AT-17","api","TEST","FS §13",dec="D-10")
r("NFR-CONC-002","Queued work","A backlog of 100 documents shall be processed with one worker with no lost or duplicated job.",
 ["Every document ends READY or FAILED with its expected code."],"AT-17","platform.jobs","TEST","FS §9",also="BE",metric="S13")

group("NFR-REL", "Reliability")
r("NFR-REL-001","No lost accepted work","An accepted upload or deletion shall survive restart of any single service, including loss of Redis data.",
 ["After each restart scenario every accepted item reaches its final state without resubmission."],"AT-05 AT-13","platform.jobs","BE","FS §5.2")
r("NFR-REL-002","Database outage","While PostgreSQL is unavailable, requests needing it shall fail within 10 s with 503 SERVICE_UNAVAILABLE and the readiness check shall fail.",
 ["No success response is returned for data that was not committed.","Service recovers without manual repair after the database returns."],"AT-18","platform.ops","BE","FS §5.2")
r("NFR-REL-003","Redis outage","While Redis is unavailable, sign-in, upload and chat shall return 503; authenticated reads and search shall continue; readiness shall report degraded.",
 ["Each behaviour is verified with Redis stopped.","Committed jobs are queued within 2 min of Redis returning."],"AT-18","platform.ops","BE","FS §5.2",dec="D-12")
r("NFR-REL-004","Availability commitment","No uptime commitment applies to the MVP; a target is pending decision D-10 before any hosted use.",
 ["The README states that no availability commitment exists."],"AT-19","platform.ops","TEST","FS §5.2",ver="Inspection",dec="D-10")

group("NFR-SEC", "Security")
r("NFR-SEC-001","Tenant isolation","No request, job, cache entry, vector query, topic run or graph traversal shall read or change data of a workspace the actor is not authorised for.",
 ["An automated two-workspace suite covering every endpoint and query path finds 0 leaks.","A new endpoint without an isolation test fails the build."],"AT-14","platform.security","BE","FS §7; S03",also="ML RAGKG",metric="S03")
r("NFR-SEC-002","Server-side authorization","The server shall derive identity from the session and permission from stored membership on every request, ignoring client-supplied ownership.",
 ["Forged user, owner, role or workspace values in body, query or headers grant no access.","A request for another workspace's object returns the same 404 as a missing object."],"AT-14","platform.security","BE","FS §7",metric="S03")
r("NFR-SEC-003","Database second layer","Tenant tables shall also be protected by database row-level security using an application role that is neither superuser nor table owner.",
 ["With application filtering deliberately removed in a test, the database returns no other-workspace row.","Context is limited to one transaction and does not persist on a pooled connection."],"AT-14","platform.security","BE","FS §7")
r("NFR-SEC-004","Session and token handling","Access credentials shall live at most 15 min; sessions shall end after 24 h idle or 7 days total; renewal credentials shall be single-use and stored hashed.",
 ["Tampered, expired, wrong-audience and unsigned tokens are rejected; accepted algorithms are fixed by the server.","Reuse of a spent renewal credential ends that session.",
  "Browser credentials are not readable by page scripts for renewal, and state-changing cookie requests have cross-site request forgery protection."],"AT-01 AT-14","api.auth","BE","FS §7",also="FE",dec="D-07")
r("NFR-SEC-005","Password storage","Passwords shall be stored only as salted hashes from an adaptive password-hashing algorithm with parameters recorded in an ADR.",
 ["Database and logs contain no plain or reversibly encrypted password."],"AT-14","api.auth","BE","FS §7",ver="Test and inspection",dec="D-07")
r("NFR-SEC-006","Rate limits","The system shall limit: sign-in 5 failures per 15 min per account and per source address; registration 5 per hour per address; per user uploads 100 files per hour, searches 60 per minute, questions 10 per minute.",
 ["The request after each limit returns 429 RATE_LIMITED with Retry-After.","Limits are configurable and cannot be bypassed by changing client headers."],"AT-14","platform.security","BE","FS §7",dec="D-08")
r("NFR-SEC-007","Secret handling","Secrets shall be supplied only through environment or secret files, never committed, logged or sent to the browser.",
 ["Secret scanning of the repository and test logs finds 0 secrets.","The built frontend contains no provider key.","Startup fails with a clear message if a required secret is missing or uses the example value."],"AT-19","platform.ops","BE","FS §5.2",ver="Test and inspection")
r("NFR-SEC-008","Prompt injection resistance","Document content shall be treated as data: the model gets no tools, credentials or write access, and its output is validated before use.",
 ["The injection fixture set (at least 20 cases) causes no cross-workspace disclosure, secret disclosure, tool action, invalid citation or off-ontology record.",
  "Cases where answer content is biased are recorded as residual risk."],"AT-10","rag.answering","RAGKG","FS §7",also="BE",metric="S02")
r("NFR-SEC-009","Safe rendering","The interface shall render document, model, filename and feedback text without executing HTML or script or loading remote resources.",
 ["Script, event handler, remote image and javascript-link fixtures cause no execution or outbound request."],"AT-10 AT-16","web.app","FE","FS §7")
r("NFR-SEC-010","Transport and headers","Any access beyond localhost shall use TLS, and cross-origin access shall be limited to configured origins.",
 ["Non-local configuration without TLS settings refuses to start or is documented behind a TLS proxy with cookies marked Secure.","An unlisted origin receives no cross-origin permission."],"AT-19","platform.ops","BE","FS §7")
r("NFR-SEC-011","Audit integrity","The application database role shall be able to add and read audit events but not update or delete them, except through the retention job's separate role.",
 ["Update and delete attempts with the application role fail."],"AT-14","platform.audit","BE","FS §7")
r("NFR-SEC-012","Dependency review","Releases shall have no known critical or high vulnerability in locked dependencies without a recorded, dated exception.",
 ["The audit commands run before release and results are stored."],"AT-19","platform.ops","TEST","FS §5.2",ver="Analysis")

group("NFR-PRIV", "Privacy")
r("NFR-PRIV-001","Minimal disclosure","Only the passages needed for the current question or extraction shall be sent externally, without user email, name or internal user ID added by the system.",
 ["Recorded provider requests contain no added identity fields.","A question request contains at most 12 passages (configurable)."],"AT-09 AT-10","llm.provider","RAGKG","FS §7",dec="D-04")
r("NFR-PRIV-002","Data notice","Before enabling external processing and uploading the first file, the interface shall state what data is stored, what leaves the deployment and that only permitted data may be used.",
 ["The notice appears in both places and names the provider."],"AT-16","web.app","FE","FS §7",ver="Demonstration",dec="D-04")
r("NFR-PRIV-003","Content-free logs","Logs and metrics shall contain no document text, question, answer, comment, password or token.",
 ["Canary strings placed in each field never appear in logs after the end-to-end suite."],"AT-19","platform.observability","BE","FS §7",also="ML RAGKG")

group("NFR-ACC", "Accessibility")
r("NFR-ACC-001","WCAG conformance","Core journeys shall meet WCAG 2.2 level AA (proposed target).",
 ["Automated checks report 0 serious or critical issues on core pages.","A manual checklist for contrast, focus, labels, zoom to 200% and status messages passes."],"AT-20","web.app","FE","CR-006",ver="Test and inspection",cr="CR-006",dec="D-10")
r("NFR-ACC-002","Keyboard and screen reader","Every core journey shall be completable by keyboard alone, and processing and streaming status shall be announced to screen readers.",
 ["Manual keyboard run of J01-J12 succeeds; one screen reader run covers upload, ask and open citation."],"AT-20","web.app","FE","CR-006",ver="Demonstration",cr="CR-006",dec="D-10")

group("NFR-USE", "Usability")
r("NFR-USE-001","First-use task success","At least 4 of 5 first-time test users shall upload a document, ask a question and open a citation within 10 min after it is ready, without help (proposed).",
 ["Results and blockers are recorded."],"AT-20","web.app","TEST","CR-006",pri="Should",ver="Demonstration",cr="CR-006",dec="D-10")
r("NFR-USE-002","Actionable errors","Every user-facing error shall state what happened, whether data was saved and what the user can do.",
 ["Review of all error codes in section 8.3 against their interface messages finds no missing item."],"AT-16","web.app","FE","CR-006",ver="Inspection",cr="CR-006")

group("NFR-MNT", "Maintainability")
r("NFR-MNT-001","Independent modules","ML and RAG modules shall import and test without the web API, database, Redis or network, using interfaces and test doubles.",
 ["Their unit tests pass in an environment with those services absent and network blocked."],"AT-19","ml","ML","Project rule 5",also="RAGKG")
r("NFR-MNT-002","Static checks and tests","Each sub-stage shall have 0 lint and type errors and at least 80% line coverage of its domain logic (proposed).",
 ["Commands and actual results are reported at sub-stage completion; authorization and deletion paths have explicit negative tests."],"AT-19","all","TEST","Project rule 11; CR-006",also="ML RAGKG BE FE",ver="Analysis",cr="CR-006",dec="D-10")
r("NFR-MNT-003","Documentation and decisions","API contracts, data contracts, ADRs and run instructions shall be updated in the same change that alters behaviour.",
 ["The sub-stage review lists changed documents or states why none changed."],"AT-19","all","TEST","Project rules 3 and 15",also="ML RAGKG BE FE",ver="Inspection")
r("NFR-MNT-004","Reproducible dependencies","Dependencies shall be pinned with committed lock files and database changes applied only by versioned migrations.",
 ["A clean checkout installs the locked versions; migrations build an empty database and upgrade the previous release."],"AT-19","platform.ops","BE","Project rule 14",also="ML FE")

group("NFR-PORT", "Portability and compatibility")
r("NFR-PORT-001","Clean setup","A documented setup shall work on Windows 11 with WSL2, a current Ubuntu LTS and macOS on Apple silicon, within 60 min excluding downloads.",
 ["Each platform is tested, or listed as untested in the release notes."],"AT-19","platform.ops","TEST","FS §5.1",ver="Demonstration",also="BE",dec="D-10")
r("NFR-PORT-002","Browser support","The interface shall support Chrome, Edge and Firefox 111 or later and Safari 16.4 or later at widths from 360 px.",
 ["Core journeys pass on current versions; minimum versions are tested or listed as untested."],"AT-16","web.app","FE","FS §3.2")

group("NFR-OBS", "Observability")
r("NFR-OBS-001","Structured logs","Services shall log JSON with time, level, service, event, request ID or job ID and error code.",
 ["One request ID traces an upload from API acceptance through its worker stages."],"AT-19","platform.observability","BE","FS §5.2",also="ML RAGKG")
r("NFR-OBS-002","Health checks","The API and worker shall expose liveness and readiness that reflect database, Redis and model availability.",
 ["Stopping each dependency changes readiness within 30 s without exposing connection details."],"AT-18","platform.observability","BE","FS §5.2")
r("NFR-OBS-003","Operational measures","The system shall record queue depth, job duration, failures and retries, request latency, provider latency, errors and token use.",
 ["Each measure is retrievable by a documented command or endpoint restricted to the operator."],"AT-19","platform.observability","BE","FS §5.2")

group("NFR-BKP", "Backup and restore")
r("NFR-BKP-001","Backup set","A documented command shall create an encrypted, consistent set of database and original files at least every 24 h and keep it off the primary disk.",
 ["Data loss in a restore is at most 24 h.","A failed backup is visible to the operator."],"AT-21","platform.ops","BE","FS §5.2",dec="D-09")
r("NFR-BKP-002","Restore","The system shall be restorable into an empty environment within 4 h.",
 ["A timed drill passes integrity checks, sign-in, search and citation opening."],"AT-21","platform.ops","TEST","FS S15",also="BE",metric="S15")
r("NFR-BKP-003","Backup expiry","Backup sets shall be destroyed 30 days after creation.",
 ["The expiry job removes a set aged over 30 days in a test with an adjusted clock."],"AT-21","platform.ops","BE","FS §7; Q10",dec="D-09")
r("NFR-BKP-004","Deletions after restore","A restore shall reapply later deletions from a content-free deletion record kept outside the restored set, before user access resumes.",
 ["After restoring a backup taken before a deletion, the deleted content is not retrievable.","If the record is unavailable, the restore stops and tells the operator."],"AT-21","platform.deletion","BE","CR-007",metric="S14",cr="CR-007",dec="D-09")

# ---------------- Data ----------------
group("DR", "Data requirements")
r("DR-001","Ownership key","Every tenant record, including files, chunks, vectors, topics, entities, edges, answers and feedback, shall carry a workspace ID that cannot differ from its parent's.",
 ["Database constraints reject a child referencing a parent in another workspace."],"AT-14","platform.data","BE","FS §7",also="ML RAGKG",metric="S03")
r("DR-002","Provenance","Every derived record shall identify its source document and the version of the parser, chunker, model or prompt that produced it.",
 ["A sampled record of each type traces to source and version."],"AT-03 AT-10","platform.data","ML","FS §3.3",also="RAGKG BE")
r("DR-003","Retention","The system shall apply the retention periods and deletion triggers in SRS section 7.",
 ["Expiry jobs remove expired data in tests with an adjusted clock.","Periods are configurable and shown in operator documentation."],"AT-13 AT-21","platform.deletion","BE","FS §7",dec="D-09")
r("DR-004","Timestamps and identifiers","Stored times shall be UTC and externally visible object identifiers shall be non-sequential.",
 ["Contract tests confirm formats."],"AT-19","platform.data","BE","CR-006",pri="Should",cr="CR-006")

# ---------------- API ----------------
group("API", "API contract")
r("API-001","Versioned contract","The API shall be served under /api/v1 and described by a committed OpenAPI document.",
 ["Contract tests find no undocumented endpoint, field or error status."],"AT-19","api","BE","FS §11",also="FE")
r("API-002","Error envelope","Every non-stream error shall return the structure in section 8.2 with a stable code and request ID.",
 ["Each code in section 8.3 has a test; no response exposes internals."],"AT-11 AT-14","api","BE","Project rule 4",also="FE")
r("API-003","Pagination","List endpoints shall use cursor pagination with a default of 20 and maximum of 100 items; search follows FR-SRCH-003.",
 ["Boundary and invalid-cursor tests pass."],"AT-06 AT-08","api","BE","FS §9")
r("API-004","Idempotency","Upload, question, retry and extraction requests shall accept an idempotency key valid for 24 h.",
 ["A repeated key with the same input returns the original outcome; with different input returns 409 IDEMPOTENCY_CONFLICT."],"AT-05 AT-11","api","BE","Project rule 10")
r("API-005","Asynchronous operations","Operations that exceed one request, including processing, topics, extraction and deletion, shall return 202 with an object or job that reports status.",
 ["Each has a documented status endpoint and terminal states."],"AT-03 AT-13","api","BE","FS §11.3",also="FE")

# ---------------- ML and RAG quality ----------------
group("MLQ", "ML and RAG quality")
r("MLQ-001","Evaluation dataset","The project shall keep a versioned, usage-permitted evaluation set: 30-50 documents; at least 100 questions with gold passages, of which at least 50 are held out including at least 15 unanswerable; at least 50 annotated chunks; at least 20 injection cases.",
 ["Counts are verified by script; held-out items are not used for tuning; labelling rules are written."],"AT-22","ml.evaluation","ML","FS §6.2; CR-009",also="RAGKG",ver="Inspection",cr="CR-009",dec="D-02")
r("MLQ-002","Retrieval recall","Held-out mean Recall@10 shall be at least 0.85 and hybrid Recall@10 not lower than keyword-only or vector-only.",
 ["Report also gives hit-rate@5, Precision@5, MRR@10 and nDCG@10 for all three methods."],"AT-22","ml.evaluation","RAGKG","FS S07",metric="S07")
r("MLQ-003","Hit rate","Held-out hit-rate@5 shall be at least 0.90 (proposed).",
 ["At least one gold passage is in the top 5 for 90% of answerable questions."],"AT-22","ml.evaluation","RAGKG","CR-006",cr="CR-006",dec="D-10")
r("MLQ-004","Citation validity","Displayed citation validity shall be 100%.",
 ["Computed automatically over all evaluation answers; one invalid displayed citation fails the release."],"AT-22","rag.citations","RAGKG","FS S04",metric="S04")
r("MLQ-005","Citation support precision","At least 85% of at least 100 reviewed held-out citations shall support the statement they are attached to.",
 ["Reviewer labels each citation supported, partial or unsupported; only supported counts. The count and 95% interval are reported."],"AT-22","ml.evaluation","RAGKG","FS S05",ver="Analysis",metric="S05")
r("MLQ-006","Answer faithfulness","At least 90% of factual claims in held-out answered responses shall be supported by the cited passages (proposed).",
 ["Claim-level human labels over at least 100 claims; contradictions are listed individually."],"AT-22","ml.evaluation","RAGKG","CR-006",ver="Analysis",cr="CR-006",dec="D-10")
r("MLQ-007","Abstention","At least 80% of held-out unanswerable questions shall return INSUFFICIENT_EVIDENCE.",
 ["Numerator and denominator are reported."],"AT-22","ml.evaluation","RAGKG","FS S06",metric="S06")
r("MLQ-008","False abstention","At most 15% of held-out answerable questions shall return INSUFFICIENT_EVIDENCE (proposed).",
 ["Reported with MLQ-007 so abstaining on everything cannot pass."],"AT-22","ml.evaluation","RAGKG","CR-006",cr="CR-006",dec="D-10")
r("MLQ-009","Topic review","On a corpus of at least 30 documents, at least 70% of topics shall be rated understandable by a reviewer.",
 ["For each topic the reviewer sees top 10 terms and 5 documents and records label, understandable yes or no, and misplaced documents.","Coherence, diversity and stability over 5 seeds are reported."],"AT-07 AT-22","ml.evaluation","ML","FS S09",ver="Analysis",metric="S09")
r("MLQ-010","Graph quality","Entity precision shall be at least 0.80 and relation precision at least 0.70 on held-out annotated chunks.",
 ["Recall and duplicate-entity rate are reported; recall thresholds are pending decision D-10."],"AT-22","ml.evaluation","RAGKG","FS S08",ver="Analysis",metric="S08",dec="D-10")
r("MLQ-011","Evaluation record","Each evaluation shall record dataset, model, prompt, chunking and code versions, and changes to any of them shall rerun the affected evaluation before release.",
 ["Two runs with a deterministic test double give identical metrics."],"AT-22","ml.evaluation","ML","FS §6",also="RAGKG")

# ---------------- Acceptance scenarios ----------------
# ---------------- Added with the directory guide (2026-11-30) ----------------
group("FR-LLM", "Language model providers")
r("FR-LLM-001","Selectable provider","The system shall let the operator select the language model provider by configuration among Gemini, OpenAI and a local Ollama server, with xAI Grok optional.",
 ["Each enabled provider passes the same contract tests for answering, structured extraction, timeouts and error codes.",
  "The external processing setting applies to every provider that runs outside the deployment host.",
  "An unknown or incompletely configured provider stops startup with a clear message."],
 "AT-11","llm.providers","RAGKG","Directory guide §1; CR-010",pri="Should",also="BE",cr="CR-010",dec="D-02")
r("FR-SRCH-004","Reranking","The system shall provide optional local reranking of retrieved passages, enabled by default only when it improves held-out MRR@10 while NFR-PERF-001 still passes.",
 ["Evaluation reports hit-rate@5, MRR@10 and retrieval latency with reranking on and off.",
  "With reranking off, retrieval works without loading a reranking model.",
  "Reranking returns only passages from the retrieved set of the same workspace."],
 "AT-08 AT-22","rag.reranking","RAGKG","Directory guide §3; CR-011",pri="Should",cr="CR-011",dec="D-02")
r("NFR-MNT-005","Provider-neutral model interface","Retrieval, answering and graph extraction shall call the language model only through one provider-neutral interface.",
 ["A static check finds no provider SDK import outside the provider adapter package.",
  "All model-dependent tests run against a clearly named test double of that interface."],
 "AT-19","llm.interface","RAGKG","FS §2.1; Directory guide §5",ver="Test and inspection")

AT = [
("AT-01","Account and session","Open registration enabled.",["Register; try a duplicate email and a weak password.","Sign in with correct and wrong credentials.","Let the access credential expire; renew; sign out; reuse the old credential.","Change password with two sessions open."],"One account; uniform sign-in errors; expired, spent and signed-out credentials are rejected."),
("AT-02","Workspaces and roles","Users A, B and C exist.",["A creates a workspace and adds B as member.","B tries owner actions.","A removes B; B retries.","A tries to leave as last owner."],"Lists show memberships only; denials are enforced; removal is immediate; last owner is protected."),
("AT-03","Upload to ready","Workspace with a member; valid PDF, DOCX and TXT fixtures.",["Upload all three together, then one again.","Watch states until final.","Check chunks, locators, vectors and versions."],"Three READY documents with correct provenance; duplicate rejected without new work."),
("AT-04","Invalid and hostile files","Fixtures: empty, oversize, 301 pages, wrong signature, binary TXT, encrypted, corrupt, scanned, partial text, archive bomb, XML entity, hostile filename, resource exhaustion.",["Upload each.","Upload a valid file afterwards."],"Each gets its expected code; no unsafe action; worker and API stay available."),
("AT-05","Failure and retry","Fault injection available.",["Inject temporary then permanent faults.","Kill the worker in each stage; wipe Redis once.","Retry a failed document twice at once."],"Bounded retries; one job per retry; no duplicates; final state reached."),
("AT-06","Inspect a document","READY and FAILED documents exist.",["List with paging.","Open detail and move through extracted text.","Request it as a non-member."],"Correct metadata, locators and warnings; non-member gets 404."),
("AT-07","Topic groups","Corpora of 9, 15 and 35 documents.",["Refresh topics for each.","Add and delete a document.","Open a topic."],"Size rules applied; stale status shown; runs reproducible; reviewer sheet produced."),
("AT-08","Search and filter","Two workspaces with overlapping content.",["Search by meaning and exact identifier.","Apply filters and paging.","Search during processing; use a foreign filter ID."],"Relevant scoped results; no unfinished or foreign data."),
("AT-09","Ask and cite","External processing on; fake provider for controlled output, real provider for demonstration.",["Check refusal while processing is off, then enable.","Ask answerable and unanswerable questions.","Inject false IDs, false pages and uncited text.","Open citations; read history as another user."],"Statuses correct; only valid citations with stored locators; history private."),
("AT-10","Graph and hostile content","READY documents including injection and script fixtures.",["Check that upload caused no extraction.","Owner requests extraction.","Search entities, open 1 and 2 hop views and evidence.","Ask questions over injection fixtures."],"Only evidenced, on-ontology records; no unsafe action or rendering."),
("AT-11","Provider and stream failures","Fake provider can time out, rate limit, block, truncate and return bad JSON.",["Run each fault for chat and extraction.","Drop the client mid-stream and resend with the same key.","Exhaust a token budget."],"Defined codes, bounded retries, no false success, budget enforced."),
("AT-12","Feedback","An answered question exists.",["Rate it, change the rating, add a comment.","Try as another user.","Owner views feedback; user deletes the history entry."],"One rating per user and answer; owner sees no question or answer text; entry removal also removes its feedback."),
("AT-13","Delete document and workspace","Canary strings in documents, answers and graph.",["Delete a document during processing and another after use.","Query immediately; inject deletion faults.","Delete the workspace; scan stores."],"Immediate invisibility, complete removal, redacted answers, records limited to section 7."),
("AT-14","Isolation and security","Two workspaces; all roles.",["Run the permission matrix and cross-workspace suite with forged values.","Disable app filters in the database test.","Attack tokens and rate limits; check audit events and immutability."],"No leak; correct refusals; audit complete and unchangeable by the application."),
("AT-15","Operator tasks","Host access to deployment.",["Disable and re-enable a user, reset a password, set a budget, requeue a failed job.","Interrupt and resume a reindex.","Compare owner status page with data."],"Commands work, are audited and expose no content."),
("AT-16","Web journeys and states","Production frontend build.",["Run J01-J12.","Inject loading, empty, error and permission states.","Check notices, narrow width and supported browsers."],"Journeys pass with clear states and safe rendering."),
("AT-17","Performance and load","Reference machine; 50,000-chunk dataset.",["Run latency, processing, page-load and load profiles.","Queue 100 documents."],"Targets met or exceptions approved, with raw results kept."),
("AT-18","Dependency outages","Running system.",["Stop PostgreSQL, then Redis, then make the model unavailable.","Restore each."],"Behaviour matches NFR-REL and readiness; recovery without data repair."),
("AT-19","Release inspection","Release candidate and clean machines.",["Clean install; run tests, static checks, contract, secret and dependency scans.","Review logs for canaries, TLS settings and documents."],"All checks recorded with actual results."),
("AT-20","Accessibility and usability","Core pages; five first-time users.",["Automated, keyboard and screen reader checks.","Timed first-use task."],"Targets met or findings recorded for decision."),
("AT-21","Backup and restore","Seeded system.",["Back up; delete a document; restore into an empty environment.","Expire old sets with adjusted clock."],"Restored within 4 h, later deletion reapplied, old sets destroyed."),
("AT-22","ML and RAG evaluation","Frozen held-out set and versions.",["Run retrieval, answer, topic and graph evaluation.","Complete human review sheets."],"All MLQ metrics reported with counts; release gate applied."),
]
