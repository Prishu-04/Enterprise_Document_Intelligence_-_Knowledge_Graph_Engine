# Non-functional requirements

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

### 6.1 Measurement conditions
**Reference machine (proposed, D-10):** 8 logical CPU cores, 16 GB RAM, SSD, no GPU, all services on one host, external provider time reported separately. Performance data set: 50,000 chunks from permitted or synthetic text, spread over 3 workspaces with one holding at least 80%.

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
