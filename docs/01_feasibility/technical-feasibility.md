# Technical feasibility

> Part of the [feasibility study](feasibility-study.md). Section numbers are those of the study.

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
| **Topic modelling (scikit-learn: K-Means, LDA)** | Feasible, quality uncertain | scikit-learn documents [text clustering and its evaluation](https://scikit-learn.org/stable/auto_examples/text/plot_document_clustering.html). Usefulness depends on corpus size (section 6). |
| **Embeddings ([sentence-transformers](https://sbert.net/), link not retrieved)** | Feasible | The proposed model outputs [384 dimensions from at most 512 tokens](https://developers.cloudflare.com/workers-ai/models/bge-small-en-v1.5/), is [MIT licensed with a 133 MB safetensors file](https://huggingface.co/BAAI/bge-small-en-v1.5/tree/refs%2Fpr%2F17). Chunk by model tokens with headroom (start at 300-400). Pin the model revision. Load safetensors, not pickle weights. |
| **pgvector** | Feasible | 384 dimensions is well under the [2,000-dimension HNSW limit for `vector`](https://clickhouse.com/resources/engineering/scale-vector-search-postgres) (secondary source). [Filtering with approximate indexes can return too few rows](https://pgxn.org/dist/vector); [iterative index scans from 0.8.0](https://docs.pgedge.com/pgvector/v0-8-5/iterative-index-scans/) (documentation mirror) reduce this. Start with exact search filtered by workspace. |
| **PostgreSQL full-text search** | Feasible | Provides [query parsing and ranking functions](https://www.postgresql.org/docs/current/interactive/textsearch-controls.html) such as `websearch_to_tsquery` and `ts_rank_cd`. It is not BM25. Language configuration affects recall; identifiers and codes need tests. |
| **Gemini adapter** (default provider; OpenAI, Ollama and Grok were not assessed) | Feasible, external risk | [JSON Schema structured output](https://ai.google.dev/gemini-api/docs/generate-content/structured-output) is documented. [Rate limits are per project and depend on model and tier](https://ai.google.dev/gemini-api/docs/rate-limits). The documentation shows several model generations and two API styles, so model ID and API style stay inside the adapter and configuration. |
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
| Method | TF-IDF + K-Means, compared with LDA | Sentence-transformer vector | Gemini structured output + validation |
| Purpose | Browse and summarise a corpus | Retrieve evidence for a question | Explore who and what is connected |
| Stored as | Topic, top terms, document weights, model run ID | Vector, model name and revision, chunk ID | Entity, relation, evidence chunk ID and span |
| Changes when | Corpus changes (refit) | Model or chunking changes (re-embed) | Prompt, schema or model changes (re-extract) |
| External API | No | No | Yes |
| Evaluated by | Coherence and human review | Recall@k, MRR | Precision and recall on annotated chunks |
| Must not | Be used as retrieval evidence | Be presented as topics | Create a fact without evidence |

Topic IDs from separate runs are not comparable unless an explicit matching step maps them.

## 6. ML and RAG feasibility

### 6.1 Corpus size (proposed starting thresholds, to be validated)

| Documents in a workspace | Topic behaviour |
|---|---|
| Fewer than 10 | No topic model; show per-document key terms and say why |
| 10-29 | Few topics, labelled experimental |
| 30-199 | K-Means and LDA over a bounded range of topic counts, chosen by coherence, stability and review |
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
