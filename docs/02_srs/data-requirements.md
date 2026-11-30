# Data requirements

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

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
