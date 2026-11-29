# Feasibility Study: Enterprise Document Intelligence & Knowledge Graph Engine

| Field | Value |
|---|---|
| Lifecycle stage | 1 of 6: Feasibility |
| Date | 2026-11-29 |
| Status | Draft, awaiting approval |
| Companion | [open-questions.md](open-questions.md) |

**Evidence labels.** *Verified* means checked in this session against a package registry, a dependency resolver or a retrieved web page. *Estimate* means engineering judgement that has not been measured. *Not verified* means it must be checked before it is relied on. No runtime, performance or accuracy test was run, and no application code was written.

## 1. Executive decision

**CONDITIONAL GO** for a single-deployment MVP: a modular FastAPI application plus one background worker, PostgreSQL with pgvector, Redis, local embeddings, a Gemini adapter and a Next.js UI, run with Docker Compose.

The Python dependency set resolves, and no part of the design needs research-grade work. The main uncertainties are quality (topics, extraction, citations), effort, a PDF parser licence and the handling of confidential data by an external LLM.

| # | Condition before the SRS is baselined | Recommendation |
|---|---|---|
| C1 | PDF parser licence | Use PyMuPDF behind a parser interface only if the project can meet AGPL terms. Otherwise use pypdfium2 or pypdf. |
| C2 | External LLM data policy | Unpaid Gemini quota for public or synthetic data only. Confidential data needs reviewed paid terms, or external calls stay disabled. |
| C3 | MVP boundary | Approve section 11. |
| C4 | Team and deadline | Confirm that section 4 fits. If not, cut scope before design. |

The decision becomes **NO-GO** for the stated scope if confidential documents must be processed with no permitted LLM (retrieval-only is then the fallback product), or if the deadline is shorter than the optimistic estimate of the reduced scope.

## 2. Options considered

### 2.1 Architecture

| Option | Benefit | Cost | Verdict |
|---|---|---|---|
| A. Modular monolith + worker; PostgreSQL holds relational data, vectors, text index and graph | One durable store, transactional deletion, simple tenancy | Search and OLTP share resources | **Recommended** |
| B. Microservices | Independent scaling | Deployment, tracing and consistency work with no measured need | Rejected |
| C. Dedicated vector database + graph database | Specialised search and traversal | Three stores to secure, back up and keep consistent | Deferred (section 9) |
| D. All embeddings and generation by external API | Light local machine | All content leaves the host; cost and outage exposure | Rejected for embeddings |
| E. Fully local generation | No data leaves the host | Needs stronger hardware; quality unknown | Deferred; the provider interface allows it |

### 2.2 Component choices to confirm in design

| Need | Proposed | Alternatives | Reason |
|---|---|---|---|
| PDF text | PyMuPDF pinned to 1.28.2, subject to C1 | pypdfium2, pypdf (BSD/Apache family), pdfplumber (MIT) | See 3.2 |
| Queue | RQ | Celery, Dramatiq, PostgreSQL `SKIP LOCKED` | Small surface; Redis is already planned |
| Topics | TF-IDF + NMF baseline | KMeans or HDBSCAN on document vectors; LDA | Explainable top terms |
| Embeddings | `BAAI/bge-small-en-v1.5` | `all-MiniLM-L6-v2` or a multilingual model (neither verified here) | Small, 384 dimensions, English |
| Result fusion | Reciprocal rank fusion | Weighted scores; cross-encoder reranker | Needs no score calibration |

## 3. Technical feasibility

### 3.1 Dependency resolution (verified)

`uv pip compile` with wheels only resolved this set for **Python 3.12 and 3.13** on Linux x86-64, Windows x86-64 and macOS arm64: scikit-learn, PyMuPDF, python-docx, sentence-transformers, torch, pgvector, psycopg, SQLAlchemy, Alembic, FastAPI, Uvicorn, redis, RQ, Celery, google-genai. Python 3.14 also resolved, with older macOS versions of some packages. Resolution shows that versions can be installed together. It does not show that they work together at runtime.

| Package | Latest seen | Licence | Note |
|---|---|---|---|
| [scikit-learn](https://pypi.org/project/scikit-learn/) | 1.9.1 | BSD-3-Clause | Python 3.11+ |
| [PyMuPDF](https://pypi.org/pypi/pymupdf) | 2.2 | AGPL-3.0 or commercial | New major line since 2026-10 |
| [python-docx](https://pypi.org/project/python-docx/) | 1.2.0 | MIT | |
| [sentence-transformers](https://pypi.org/project/sentence-transformers/) | 6.3.0 | Apache-2.0 | Recent major version |
| [torch](https://pypi.org/project/torch/) | 2.15.0 | BSD-style and others | macOS arm64 resolved to 2.11.0 |
| [pgvector (Python)](https://pypi.org/project/pgvector/) | 0.5.1 | MIT | The server extension is versioned separately |
| [FastAPI](https://pypi.org/project/fastapi/) | 0.165.0 | MIT | |
| [RQ](https://pypi.org/pypi/rq) | 3.0.1 | BSD-2-Clause | Recent major version |
| [Celery](https://pypi.org/project/celery/) | 5.7.0 | BSD-3-Clause | |
| [google-genai](https://pypi.org/project/google-genai/) | 3.6.1 | Apache-2.0 | |
| [psycopg](https://pypi.org/project/psycopg/) | 3.3.9 | LGPL-3.0-only | |
| numpy (transitive) | 2.5.5 | BSD and others | This version needs Python 3.12+ |

Recommended baseline: **Python 3.12**. Exact pins and lock files are set in design.

Install size (wheel download, Python 3.12): about **325 MB on Windows** and about **3.2 GB on Linux with default indexes**, of which about 2.2 GB is NVIDIA/CUDA packages. Linux and Docker builds should use the CPU-only PyTorch index unless a GPU is used.

### 3.2 Component assessment

| Component | Verdict | Findings and constraints |
|---|---|---|
| **PDF parsing (PyMuPDF)** | Feasible, licence gate | Offered under [AGPL or a commercial licence](https://pymupdf.readthedocs.io/en/latest/about.html). Version 2.2 pulls in `pymupdf-layout`, `pymupdf4llm`, `onnxruntime` and others; 1.28.2 declares no dependencies. The registry metadata for the two PyMuPDF add-ons declares no licence (*not verified*). OCR needs a [separate Tesseract install](https://pypi.org/pypi/pymupdf) and is out of MVP. |
| **DOCX ([python-docx](https://python-docx.readthedocs.io/), link not retrieved)** | Feasible with limits | *Not verified here:* DOCX has no fixed page layout, so no reliable page numbers. Cite heading path and paragraph or table index. Text boxes, footnotes and tracked changes need fixtures. |
| **TXT** | Feasible | No file signature. Check decoding and reject binary content. Cite line ranges. |
| **Topic modelling (scikit-learn)** | Feasible, quality uncertain | scikit-learn documents [text clustering and its evaluation](https://scikit-learn.org/stable/auto_examples/text/plot_document_clustering.html). Usefulness depends on corpus size (section 6). |
| **Embeddings ([sentence-transformers](https://sbert.net/), link not retrieved)** | Feasible | The proposed model outputs [384 dimensions from at most 512 tokens](https://developers.cloudflare.com/workers-ai/models/bge-small-en-v1.5/), is [MIT licensed with a 133 MB safetensors file](https://huggingface.co/BAAI/bge-small-en-v1.5/tree/refs%2Fpr%2F17). Chunk by model tokens with headroom (start at 300-400). Pin the model revision. Load safetensors, not pickle weights. |
| **pgvector** | Feasible | 384 dimensions is well under the [2,000-dimension HNSW limit for `vector`](https://clickhouse.com/resources/engineering/scale-vector-search-postgres) (secondary source). [Filtering with approximate indexes can return too few rows](https://pgxn.org/dist/vector); [iterative index scans from 0.8.0](https://docs.pgedge.com/pgvector/v0-8-5/iterative-index-scans/) (documentation mirror) reduce this. Start with exact search filtered by workspace. |
| **PostgreSQL full-text search** | Feasible | Provides [query parsing and ranking functions](https://www.postgresql.org/docs/current/interactive/textsearch-controls.html) such as `websearch_to_tsquery` and `ts_rank_cd`. It is not BM25. Language configuration affects recall; identifiers and codes need tests. |
| **Gemini adapter** | Feasible, external risk | [JSON Schema structured output](https://ai.google.dev/gemini-api/docs/generate-content/structured-output) is documented. [Rate limits are per project and depend on model and tier](https://ai.google.dev/gemini-api/docs/rate-limits). The documentation shows several model generations and two API styles, so model ID and API style stay inside the adapter and configuration. |
| **Relational knowledge graph** | Feasible for shallow queries | Entity, relation and evidence tables with recursive SQL cover 1-2 hops. Entity resolution is the hard part, not storage. |
| **FastAPI** | Feasible | Use it for the API and SSE. Do not run document processing in [in-process background tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/) (link not retrieved): they are not a durable queue. |
| **Redis** | Feasible | Redis 8 is offered under [RSALv2, SSPLv1 or AGPLv3](https://redis.io/legal/licenses/). Record the chosen version. Valkey is an alternative (compatibility to be tested). |
| **Background worker** | Feasible, platform note | RQ's `Worker` and `SpawnWorker` [run each job in a separate process](https://pypi.org/pypi/rq); the default worker forks and Windows testing [needs a workaround](https://python-rq.org/docs/testing). Celery states it [does not support Windows](https://docs.celeryq.dev/en/v5.6.0/_sources/getting-started/introduction.rst.txt). Run the worker in a Linux container or WSL2. |
| **Next.js / TypeScript / Tailwind** | Feasible | Next.js needs [Node.js 20.9 or later](https://nextjs.org/docs/app/getting-started/installation.md). Registry: next 16.4.6, react 19.3.1, tailwindcss 4.3.5, typescript 7.0.2. TypeScript 7 compatibility with the toolchain is *not verified*; pin an older major unless tests pass. |
| **[Docker Compose](https://docs.docker.com/compose/)** (link not retrieved) | Feasible for local and single host | Docker Desktop is [free for personal use, education and small businesses, paid for larger organisations and government](https://docs.docker.com/subscription-billing/desktop-license/). Compose is not a high-availability platform. |

**Not verified at runtime:** the PostgreSQL major version and pgvector image combination, model loading on each OS, and the new major versions above. The first coding stage must include a smoke test.

### 3.3 Three different things that must not be confused

| | Document-level topic clustering | Chunk-level semantic embeddings | Graph entity and relation extraction |
|---|---|---|---|
| Unit | Whole document | Passage (about 300-400 tokens) | Mentions inside a passage |
| Method | TF-IDF + NMF (baseline) | Sentence-transformer vector | Gemini structured output + validation |
| Purpose | Browse and summarise a corpus | Retrieve evidence for a question | Explore who and what is connected |
| Stored as | Topic, top terms, document weights, model run ID | Vector, model name and revision, chunk ID | Entity, relation, evidence chunk ID and span |
| Changes when | Corpus changes (refit) | Model or chunking changes (re-embed) | Prompt, schema or model changes (re-extract) |
| External API | No | No | Yes |
| Evaluated by | Coherence and human review | Recall@k, MRR | Precision and recall on annotated chunks |
| Must not | Be used as retrieval evidence | Be presented as topics | Create a fact without evidence |

Topic IDs from separate runs are not comparable unless an explicit matching step maps them.

## 4. Schedule feasibility

All figures are **estimates**, not guarantees.

| Work package (lifecycle order) | Effort, hours |
|---|---|
| SRS | 15-30 |
| System and detailed design | 25-45 |
| Coding 1: ML (parsing, chunking, topics, evaluation) | 50-90 |
| Coding 2: RAG + knowledge graph | 80-140 |
| Coding 3: Backend | 80-130 |
| Coding 4: Frontend | 60-110 |
| System testing | 40-70 |
| Release documentation and handover | 15-30 |
| **Subtotal** | **365-645** |
| **With 20% (low) and 30% (high) contingency** | **about 440-840** |

| Team | Hours per person per week | Calendar weeks |
|---|---|---|
| Solo, part-time | 10-15 | 29-84 |
| Solo, full-time | 30-35 | 13-28 |
| Two people, part-time | 10-15 | 18-65 |
| Two people, full-time | 30-35 | 8-22 |

The low end uses the higher weekly hours and the high end the lower. A pair is counted as 1.3-1.6 times one person because the strict track order limits parallel work. Within a stage, one can build while the other writes tests, fixtures and evaluation data. Maintenance is ongoing and excluded.

**Assumptions:** the developers know Python and TypeScript basics; reviews and approvals take under a week; no OCR; one LLM provider; no production hosting or compliance certification.

**Dependencies:** approved SRS and design; Gemini key and quota; legally usable evaluation documents; reference repository URLs; a machine meeting section 5.

**Reduced scope** (no graph extraction, no topic screens) removes an estimated 60-110 hours, giving about 366-696 hours with contingency. It is a fallback and changes the product's name promise.

### Rough delivery plan

| Milestone | Exit gate |
|---|---|
| M0 Feasibility | Decisions C1-C4 recorded |
| M1 SRS | Numbered, testable requirements approved |
| M2 Design | API and data contracts, threat model, ADRs, pinned versions |
| M3 ML | Parsers keep provenance; evaluation set v1; smoke test on target OS |
| M4 RAG + KG | Retrieval and citation targets measured against the baseline |
| M5 Backend | Tenancy and deletion tests pass; jobs survive restarts |
| M6 Frontend | End-to-end journey works, including failure states |
| M7 System test | Section 12 criteria met or exceptions approved |
| M8 Maintenance | Restore drill done; update routine documented |

## 5. Operational feasibility

### 5.1 Developer machine (estimates, to be benchmarked in M3)

| Resource | Minimum | Comfortable |
|---|---|---|
| CPU | 4 cores | 8 cores |
| RAM | 8 GB, running services selectively | 16 GB |
| Free disk | 20 GB | 40 GB |
| GPU | Not required | Optional, for bulk re-embedding |
| OS | Windows with WSL2, macOS or Linux | Same |

- **CPU:** the small embedding model is expected to be adequate for MVP volumes. Throughput was not measured. Topic fitting at hundreds of documents should be light.
- **Models:** about 133 MB of weights for the proposed model plus tokenizer files. Download once, cache in a volume, pin the revision, support offline start.
- **Concurrency:** start with one worker process; each additional one may load its own model copy.

### 5.2 Operations

| Area | MVP approach |
|---|---|
| External API | Timeouts, bounded retries with jitter, circuit breaker, cached extraction results. Without the LLM, upload, search and topics still work; answering and extraction show a clear unavailable or pending state. |
| Secrets | Environment variables; `.env.example` only in git; secret scanning; log redaction; separate keys per environment; documented rotation. Key stays server-side. |
| Backup | `pg_dump` plus a copy of the file volume taken as one set, encrypted, kept off the host. Redis is not the source of truth: job state lives in PostgreSQL and lost jobs are re-queued. Models are re-downloadable. |
| Restore | Scripted restore into an empty environment, rehearsed before release. Proposed targets: lose at most 24 h of data, restore within 4 h. |
| Monitoring | JSON logs with request and job IDs, liveness and readiness endpoints, queue depth, job failure and retry counts, LLM latency, errors and token use. No separate metrics stack in MVP. |
| Support | Best effort by the maintainers. No uptime commitment. Monthly dependency and security update pass. |

## 6. ML and RAG feasibility

### 6.1 Corpus size (proposed starting thresholds, to be validated)

| Documents in a workspace | Topic behaviour |
|---|---|
| Fewer than 10 | No topic model; show per-document key terms and say why |
| 10-29 | Few topics, labelled experimental |
| 30-199 | NMF with a bounded range of topic counts, chosen by coherence, stability and review |
| 200 or more | Also compare clustering on document vectors |

Very long, very short, near-duplicate and mixed-language documents distort topics. Document vectors must be built from all chunks (for example a pooled mean), not from one truncated 512-token input. Silhouette score alone does not show that topics are meaningful.

### 6.2 Evaluation

| Part | Measures |
|---|---|
| Topics | Coherence (for example NPMI), topic diversity, stability across seeds, human rating of top terms |
| Embedding and retrieval | Recall@10, MRR, nDCG; keyword-only, vector-only and hybrid compared |
| Answers | Citation ID validity, citation support precision, answer correctness, abstention on unanswerable questions |
| Graph | Entity and relation precision and recall; duplicate entity rate |

**Dataset needed:** 30-50 non-confidential or synthetic documents across the three formats; 60-100 questions with gold passages, including 15-20 unanswerable and some exact-identifier queries; about 50 annotated chunks for entities and relations; adversarial and corrupt files. Keep a development split and a held-out split. Hand labelling is part of the estimate in section 4 and is easy to underrate.

Embedding quality on the user's domain is unknown until measured. Public benchmark rank is not enough. Store model name, revision and dimension with every vector so a model can be replaced by re-embedding.

### 6.3 Citations and structured output

- The server gives the model only retrieved chunks with opaque IDs. Any cited ID outside that set is rejected. Page or paragraph locators come from stored parser metadata, never from model text.
- A valid ID does not prove that the passage supports the claim. Support precision needs sampled human review.
- With weak evidence the system abstains.
- Streaming conflicts with validation: tokens appear before citations are checked. The design must either mark text as unverified until final validation or release validated segments.
- Schema-conforming JSON can still be factually wrong. Parse with Pydantic, allow only known entity and relation types, require an evidence quote that matches the chunk text, retry a bounded number of times, then record the chunk as failed. Handle truncated, blocked and empty responses.

## 7. Data, privacy and security feasibility

Feasible for an MVP if the following are requirements from the start. This is not a legal or compliance assessment.

| Area | Required control |
|---|---|
| Multi-tenancy | `workspace_id` on every tenant row, vector and graph edge; derived from the authenticated membership, never from the client alone; composite foreign keys; scoped repository layer. Add [PostgreSQL row-level security](https://www.postgresql.org/docs/18/ddl-rowsecurity.html) as a second layer, with an application role that is not owner or superuser (those can bypass it), `FORCE ROW LEVEL SECURITY` and transaction-local context. Cache keys include the workspace. Topics and entities are never merged across workspaces. |
| File handling | Extension, signature and size allow-list; proposed limits 25 MB and 300 pages; DOCX expansion and XML entity limits; no macros or external links followed; random storage names outside the web root; parsing in the worker with time and memory limits; encrypted or corrupt files rejected clearly. Malware scanning is deferred and listed as a limitation. |
| Prompt injection | Document text is untrusted data. [OWASP notes that retrieval does not fully remove the risk](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). The model gets no tools, secrets or write access; output is validated; rendered answers allow no raw HTML or remote images; injected-instruction fixtures are tested. Residual risk remains: a hostile document can still bias an answer. |
| External processing | In the retrieved [Gemini API terms](https://ai.google.dev/gemini-api/terms-archive/terms_10_07_25?authuser=2) (version effective 2025-10-07), content sent to unpaid services is used to improve Google products, and paid services are treated differently; regional rules also apply. The [earlier archived version](https://ai.google.dev/gemini-api/terms-archive/terms_09_25_25?authuser=3) says not to submit sensitive, confidential or personal data to unpaid services. **Check the current terms.** Provide a per-workspace switch for external processing, off by default, and send only the passages needed. |
| Retention and deletion | Deletion removes file, chunks, vectors, graph evidence, orphaned entities and relations, topic assignments, cached answers and queued jobs, idempotently. Topic models are refitted. Backups expire on a schedule (proposed 30 days). Data already sent to a provider follows the provider's retention. |
| Auditability | Append-only audit table: actor, workspace, action, object ID, time, outcome. Cover login, upload, access, query, delete, membership change. No document text, tokens or passwords. Tamper-proof storage is deferred. |
| Authentication | Salted adaptive password hashing, expiring sessions or tokens, rate limits, TLS outside localhost. Mechanism chosen in design. |

## 8. Economic feasibility

No vendor prices are stated here.

### 8.1 Cost drivers

| Driver | Local development | Hosted use | Check on official pages |
|---|---|---|---|
| LLM extraction and answers | Free quota where permitted | Likely the largest variable cost | [Pricing](https://ai.google.dev/gemini-api/docs/pricing) (link not retrieved), [limits](https://ai.google.dev/gemini-api/docs/rate-limits), terms, model retirement |
| Embeddings and topics | Local | CPU and RAM | Host compute price |
| Database and file storage | Local containers | Disk, backups, managed service | Host price; pgvector support and version |
| Redis | Local container | Memory | Host price; licence |
| App, worker, frontend | Local | Always-on compute | Host price and free-tier limits |
| Network, domain, TLS | None | Small | Egress and domain price |
| Tooling | Open source | Possible Docker or PyMuPDF licences | Docker and Artifex terms |
| People | Largest real cost | Maintenance time | Section 4 |

### 8.2 Usage formula and illustration

`LLM cost = (input tokens × input price) + (output tokens × output price)`, per model, from current official prices.

Illustration with **assumed** sizes:

| Workload | Assumption | Tokens |
|---|---|---|
| Extraction input | 100 documents × 20 pages × 600 tokens, plus 30% prompt overhead | about 1.56 million |
| Extraction output | about 25% of input | about 0.39 million |
| 1,000 questions, input | 3,500 each | 3.5 million |
| 1,000 questions, output | 500 each | 0.5 million |

The same corpus gives roughly 4,000 chunks. One call per chunk could exceed free daily request limits, so batch several chunks per call if evaluation shows no quality loss.

### 8.3 Cost controls

Cache by content hash, model and prompt version; deduplicate uploads; per-workspace and global token budgets with a hard stop; cap context size, output length and retries; extraction on demand; smallest model that meets the targets; fake provider in tests; billing alerts.

**Free path:** Docker Engine or eligible Docker Desktop, local PostgreSQL and Redis, local embeddings and topics, Gemini unpaid quota with public or synthetic data. It is free of service fees, subject to eligibility and limits, and not suitable for confidential data.

## 9. Scalability

Thresholds are **proposed review triggers**, not measured capacities.

| Bottleneck | First response | Move further when |
|---|---|---|
| Parsing and embedding backlog | Batch embeddings; tune worker count | **Separate worker pools** when p95 queue wait exceeds 5 min for a week, or bulk work delays interactive jobs |
| Vector search | Exact search with workspace filter | **HNSW** when p95 retrieval exceeds 1.5 s and profiling blames vector scan (expect to review near 50,000-100,000 vectors per search scope). Re-measure filtered recall. |
| Index memory and writes | Tune; partition | Dedicated vector store only if tuned pgvector misses targets |
| Local file volume | Storage interface from day one | **Object storage** when more than one host needs files, or backups no longer fit the window |
| Graph traversal | Indexes, depth and result caps | **Graph database** when required 3+ hop or path queries miss targets after tuning, with an ADR |
| LLM quota | Queue, cache, budgets | Higher tier or second provider |
| Single deployment | Scale API and worker processes | **Service decomposition** only when parts need different release cycles, isolation or hardware, and a team can run them |
| Topic refits | Debounce and schedule | Incremental method when refit time becomes disruptive |

Raw size of 384-dimension vectors is 1,544 bytes each (4 × 384 + 8): about 154 MB per 100,000 and 1.5 GB per million, before table and index overhead.

## 10. Risk register

P = probability, I = impact (L, M, H). Owners: **PO** product owner (approver), **ML** ML/RAG developer, **BE** backend and operations, **FE** frontend. A solo developer holds all roles.

| ID | Risk | P | I | Mitigation | Owner | Review trigger |
|---|---|---|---|---|---|---|
| R01 | Effort exceeds time available | H | H | MVP boundary, milestone gates, reduced-scope fallback | PO | Any milestone more than 25% over |
| R02 | AGPL conflicts with intended use | M | H | Decide C1; parser interface; licence record | PO | Before M3; any commercial or closed release |
| R03 | Confidential data sent under unsuitable terms | M | H | External processing off by default; data classes; terms review | PO, BE | Before any real data; terms change |
| R04 | Cross-workspace data leak | M | H | Scoped repository, RLS, negative tests on every query path | BE | Any new query or cache |
| R05 | Prompt injection alters answers or extraction | H | M | No tools, validation, safe rendering, adversarial tests | ML | New capability given to the model |
| R06 | Citations valid but unsupportive | M | H | Evidence-bound prompts, abstention, sampled review | ML | Support precision below target |
| R07 | Poor topics on small or mixed corpora | H | M | Thresholds, experimental label, key-term fallback | ML | Human rating below target |
| R08 | Noisy graph and duplicate entities | H | M | Small ontology, evidence checks, conservative merging | ML | Precision below target |
| R09 | Provider outage, quota, price or model change | M | H | Adapter, configurable model, degraded mode, budgets | BE | Retirement notice; error or spend alert |
| R10 | Breaking changes in recent major versions | M | M | Pin, lock, smoke test, upgrade deliberately | BE | Upgrade or install failure |
| R11 | Malicious or heavy file exhausts or exploits parser | M | H | Limits, isolated process, patching, corrupt-file tests | BE | Parser advisory; worker crash |
| R12 | Worker behaves differently on Windows | M | M | Linux container or WSL2; test in target environment | BE | First native Windows failure |
| R13 | Filtered vector search loses recall | M | M | Exact search first; iterative scans; recall tests | ML | HNSW introduced; large tenant skew |
| R14 | Incomplete deletion leaves derived data | M | H | Deletion map and tests; reconciliation job | BE | New derived store |
| R15 | Backups cannot be restored | M | H | Scripted restore drill | BE | Before release; schema change |
| R16 | Evaluation data too small or leaked into tuning | H | M | Build early; held-out split | ML | Start of M3 |
| R17 | Developer hardware too weak | L | M | Benchmark early; CPU builds; selective services | ML | Targets missed in M3 |
| R18 | Single-person dependency or lost environment | M | M | Git remote, docs, reproducible setup | PO | Before coding starts |

## 11. MVP boundary

### In scope

1. Sign-in, workspaces, owner and member roles, server-side authorization.
2. Upload of digital PDF, DOCX and TXT within limits; duplicate detection by hash per workspace.
3. Idempotent background processing with visible status, retry and failure reason.
4. Parsing and chunking with provenance (page, paragraph or line).
5. Local chunk embeddings; document topics with small-corpus fallback.
6. Hybrid search (full-text + vector, rank fusion).
7. Question answering with validated citations, abstention and SSE streaming.
8. Knowledge graph with a small fixed ontology, evidence links, entity search and 1-2 hop view.
9. Document and workspace deletion, audit log, rate limits, token budgets.
10. Docker Compose setup, backup and restore scripts, health checks.

### Deferred

OCR and scanned documents; XLSX, PPTX, HTML, email and image inputs; table and figure understanding; non-English content; connectors; SSO and fine-grained permissions; reranker and fine-tuning; advanced entity resolution and manual graph editing; deep graph analytics; local LLM; malware scanning service; collaboration, billing and mobile apps; high availability, autoscaling, Kubernetes, Neo4j, second vector database, microservices; compliance certification.

## 12. Success criteria (proposed, approve or change in the SRS)

| ID | Measure | Target |
|---|---|---|
| S01 | Valid fixture files parsed with correct locators | at least 95% |
| S02 | Invalid or hostile fixtures rejected or contained without worker loss | 100% |
| S03 | Cross-workspace access tests that leak data | 0 |
| S04 | Displayed citations that map to a retrieved chunk in the same workspace | 100% |
| S05 | Citation support precision on reviewed held-out answers (at least 100 citations) | at least 85% |
| S06 | Abstention on unanswerable questions | at least 80% |
| S07 | Recall@10 on held-out questions; hybrid compared with each single method | at least 0.85; hybrid not worse than the best single method |
| S08 | Entity precision / relation precision on annotated chunks | at least 0.80 / 0.70 |
| S09 | Topics rated understandable by a reviewer (corpus of 30+) | at least 70% |
| S10 | p95 retrieval time, 50,000 chunks, reference machine, 5 concurrent users | at most 1.5 s |
| S11 | p95 time to first answer token with provider healthy | at most 5 s |
| S12 | 20-page digital PDF to searchable, CPU, excluding extraction, empty queue | at most 2 min |
| S13 | Re-run or interrupted job creates duplicate records | 0 |
| S14 | Deleted content found in live stores afterwards | 0 |
| S15 | Restore drill from backup | succeeds within 4 h |

All S-targets are goals, not predictions. Zero observed leaks in tests does not prove that none exist.

## 13. Assumptions, constraints, dependencies

**Assumptions:** one or two developers; English documents; up to about 500 documents and 50,000 chunks per deployment; fewer than 10 concurrent users; single host; Gemini access is available to the user; no regulated data in the MVP.

**Constraints:** lifecycle and coding order as in the project rules; planned stack; no Kubernetes, Neo4j or second vector database without an ADR; no secrets in the repository; minimal paid services.

**Dependencies:** decisions in [open-questions.md](open-questions.md); two reference repositories (**not supplied, review pending**, so nothing here is based on them); evaluation documents with usage rights; package, container and model downloads; Gemini service.

## 14. Recommendation

**Conditional GO.** Approve option A and the MVP boundary, resolve C1-C4, then start the SRS. Revisit this decision after M3 (measured parsing, throughput, retrieval baseline) and after M4 (citation and graph quality). If M4 misses the graph targets, ship the graph as experimental or defer it.

## 15. Source notes

Links are placed next to the claims they support. Package versions and licences come from PyPI and npm registry queries on 2026-11-29. Links marked *not retrieved* are official locations that were not opened in this session. Secondary sources and mirrors are labelled. Vendor terms, limits, prices, model names and versions change and must be rechecked in design.
