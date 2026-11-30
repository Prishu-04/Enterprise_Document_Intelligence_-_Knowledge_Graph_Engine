# Privacy and security requirements

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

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

#### NFR-PRIV: Privacy

| ID | Requirement | Priority | Refs |
|---|---|---|---|
| NFR-PRIV-001 | **Minimal disclosure.** Only the passages needed for the current question or extraction shall be sent externally, without user email, name or internal user ID added by the system. | Must | D-04 |
| NFR-PRIV-002 | **Data notice.** Before enabling external processing and uploading the first file, the interface shall state what data is stored, what leaves the deployment and that only permitted data may be used. | Must | D-04 |
| NFR-PRIV-003 | **Content-free logs.** Logs and metrics shall contain no document text, question, answer, comment, password or token. | Must | - |
