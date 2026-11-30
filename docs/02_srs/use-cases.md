# Use cases

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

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
