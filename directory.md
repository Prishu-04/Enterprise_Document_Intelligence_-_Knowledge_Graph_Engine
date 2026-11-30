# Enterprise Document Intelligence & Knowledge Graph Engine
## Complete Project Directory Structure and Stage-to-File Guide

**Architecture style:** Modular monolith + background worker (monorepo)  
**Primary stack:** Python, FastAPI, PostgreSQL + pgvector, Redis, sentence-transformers, scikit-learn, Next.js/React + TypeScript  
**Development order:** Feasibility → SRS → Design → Implementation (ML → RAG/Knowledge Graph → Backend → Frontend) → System Testing → Acceptance → Maintenance

> **Terminology used in this guide:** I interpret “React plus knowledge” in the requested stage list as **RAG + Knowledge Graph**. React is part of the frontend. I interpret “Grok” as the optional **xAI Grok LLM provider**. It belongs behind the common LLM-provider interface; it is not a separate architectural layer. The system should also be able to use Gemini, OpenAI, or local Ollama through the same interface.

---

# 1. How to understand this repository

The repository is split into three kinds of material:

1. **Project evidence and specifications** — feasibility, SRS, architecture/design, plans, test evidence, acceptance records, and maintenance procedures live in `docs/`.
2. **Working application code** — deployable applications live in `apps/`; reusable ML, RAG, graph, and LLM modules live in `packages/`.
3. **Quality and operations** — automated tests live in `tests/` and close to their Python packages; Docker, database, CI, scripts, and operational configuration live in `infra/`, `.github/`, and `scripts/`.

Do not create a new root-level folder for every Claude sub-stage. Claude should add or modify files inside this agreed structure and update the relevant documentation and tests.

# 2. Complete directory tree

```text
enterprise-document-intelligence/
│
├── README.md                         # Project overview, quick start, links to docs
├── CLAUDE.md                         # Persistent instructions and architecture rules for Claude
├── CONTRIBUTING.md                  # Branching, coding, review, and PR conventions
├── CHANGELOG.md                     # User-visible changes by version
├── LICENSE                           # Select an appropriate license before publishing
├── .gitignore                        # Ignore secrets, local data, caches, model artifacts
├── .dockerignore                     # Docker build exclusions
├── .editorconfig                     # Consistent editor settings
├── .env.example                      # Names and safe example values only; never real secrets
├── compose.yaml                      # Local multi-container development environment
├── Makefile                          # Common commands: setup, lint, test, run, migrate
├── pyproject.toml                    # Python workspace/tool configuration
├── uv.lock                           # Python dependency lock file (if using uv)
├── pnpm-workspace.yaml               # Frontend workspace declaration (if using pnpm)
├── package.json                      # Root JS scripts/workspace metadata, if needed
│
├── docs/                             # ALL formal project documents and stage records
│   ├── 00_project_overview/
│   │   ├── project-charter.md
│   │   ├── vision-and-goals.md
│   │   ├── scope-and-out-of-scope.md
│   │   ├── stakeholders-and-roles.md
│   │   ├── glossary.md
│   │   └── project-roadmap.md
│   │
│   ├── 01_feasibility/               # STAGE 1: feasibility study
│   │   ├── feasibility-study.md
│   │   ├── problem-statement.md
│   │   ├── market-and-user-analysis.md
│   │   ├── technical-feasibility.md
│   │   ├── operational-feasibility.md
│   │   ├── economic-and-time-estimate.md
│   │   ├── alternatives-analysis.md
│   │   ├── assumptions-and-constraints.md
│   │   ├── risk-register.md
│   │   └── feasibility-decision.md
│   │
│   ├── 02_srs/                       # STAGE 2: Software Requirements Specification
│   │   ├── SRS.md
│   │   ├── functional-requirements.md
│   │   ├── non-functional-requirements.md
│   │   ├── user-roles-and-permissions.md
│   │   ├── use-cases.md
│   │   ├── user-stories.md
│   │   ├── business-rules.md
│   │   ├── data-requirements.md
│   │   ├── external-interface-requirements.md
│   │   ├── privacy-and-security-requirements.md
│   │   ├── acceptance-criteria.md
│   │   └── requirements-traceability-matrix.xlsx-or.csv
│   │
│   ├── 03_design/                    # STAGE 3: system design and detailed design
│   │   ├── architecture/
│   │   │   ├── architecture-overview.md
│   │   │   ├── system-context.md
│   │   │   ├── container-and-component-design.md
│   │   │   ├── deployment-architecture.md
│   │   │   ├── end-to-end-data-flow.md
│   │   │   └── diagrams/             # Mermaid source, PlantUML, or draw.io files
│   │   │       ├── context-diagram.mmd
│   │   │       ├── container-diagram.mmd
│   │   │       ├── ingestion-sequence.mmd
│   │   │       ├── query-sequence.mmd
│   │   │       └── deployment-diagram.mmd
│   │   ├── data/
│   │   │   ├── conceptual-data-model.md
│   │   │   ├── er-diagram.mmd
│   │   │   ├── database-schema-design.md
│   │   │   ├── vector-and-index-design.md
│   │   │   └── knowledge-graph-schema.md
│   │   ├── ml/
│   │   │   ├── ml-pipeline-design.md
│   │   │   ├── feature-and-topic-model-design.md
│   │   │   └── model-evaluation-plan.md
│   │   ├── rag/
│   │   │   ├── rag-pipeline-design.md
│   │   │   ├── chunking-and-embedding-design.md
│   │   │   ├── retrieval-and-ranking-design.md
│   │   │   └── citation-and-evaluation-design.md
│   │   ├── knowledge_graph/
│   │   │   ├── ontology-and-entity-types.md
│   │   │   ├── entity-resolution-design.md
│   │   │   └── graph-query-design.md
│   │   ├── backend/
│   │   │   ├── api-design.md
│   │   │   ├── authentication-and-authorization.md
│   │   │   ├── background-job-design.md
│   │   │   ├── caching-and-rate-limit-design.md
│   │   │   └── error-and-logging-design.md
│   │   ├── frontend/
│   │   │   ├── user-experience-flows.md
│   │   │   ├── page-and-component-design.md
│   │   │   ├── graph-visualization-design.md
│   │   │   └── frontend-state-and-api-design.md
│   │   ├── security/
│   │   │   ├── threat-model.md
│   │   │   ├── data-protection-design.md
│   │   │   └── secrets-management.md
│   │   ├── api-contracts/
│   │   │   ├── openapi.yaml
│   │   │   └── event-stream-contract.md
│   │   └── architecture-decisions/    # ADRs: record why important choices were made
│   │       ├── ADR-0001-modular-monolith.md
│   │       ├── ADR-0002-postgresql-pgvector.md
│   │       ├── ADR-0003-redis-and-worker.md
│   │       └── ADR-0004-llm-provider-abstraction.md
│   │
│   ├── 04_implementation/             # STAGE 4: implementation plan and sub-stage records
│   │   ├── implementation-strategy.md
│   │   ├── repository-conventions.md
│   │   ├── environment-setup.md
│   │   ├── substage-index.md           # Claude must update this after every sub-stage
│   │   ├── 01_ml/
│   │   │   ├── ML-01-document-input-and-cleaning.md
│   │   │   ├── ML-02-tfidf-feature-pipeline.md
│   │   │   ├── ML-03-topic-clustering-or-lda.md
│   │   │   └── ML-04-model-evaluation-and-versioning.md
│   │   ├── 02_rag_and_knowledge_graph/
│   │   │   ├── RAG-01-document-parsing-and-chunking.md
│   │   │   ├── RAG-02-embedding-generation.md
│   │   │   ├── RAG-03-vector-storage-and-retrieval.md
│   │   │   ├── RAG-04-reranking-and-context-assembly.md
│   │   │   ├── KG-01-entity-and-relation-extraction.md
│   │   │   ├── KG-02-entity-resolution-and-graph-storage.md
│   │   │   └── RAG-05-cited-answer-generation-and-evaluation.md
│   │   ├── 03_backend/
│   │   │   ├── BE-01-fastapi-foundation-and-configuration.md
│   │   │   ├── BE-02-authentication-and-authorization.md
│   │   │   ├── BE-03-document-and-upload-apis.md
│   │   │   ├── BE-04-background-processing-and-status.md
│   │   │   ├── BE-05-search-chat-and-sse.md
│   │   │   ├── BE-06-graph-apis-cache-and-rate-limits.md
│   │   │   └── BE-07-observability-and-api-hardening.md
│   │   └── 04_frontend/
│   │       ├── FE-01-nextjs-foundation-and-auth-ui.md
│   │       ├── FE-02-document-library-and-upload.md
│   │       ├── FE-03-chat-and-citation-display.md
│   │       ├── FE-04-knowledge-graph-explorer.md
│   │       └── FE-05-dashboard-error-and-accessibility-polish.md
│   │
│   ├── 05_system_testing/             # STAGE 5: system verification
│   │   ├── system-test-plan.md
│   │   ├── test-strategy-and-levels.md
│   │   ├── functional-test-cases.md
│   │   ├── non-functional-test-plan.md
│   │   ├── security-test-plan.md
│   │   ├── performance-and-load-test-plan.md
│   │   ├── end-to-end-test-scenarios.md
│   │   ├── regression-test-checklist.md
│   │   ├── defect-log-template.md
│   │   └── test-summary-report-template.md
│   │
│   ├── 06_acceptance/                 # STAGE 6: user/business acceptance
│   │   ├── user-acceptance-test-plan.md
│   │   ├── UAT-scenarios.md
│   │   ├── acceptance-checklist.md
│   │   ├── known-limitations.md
│   │   ├── release-readiness-checklist.md
│   │   └── acceptance-signoff-template.md
│   │
│   └── 07_maintenance/                # Post-acceptance operation and evolution
│       ├── maintenance-plan.md
│       ├── deployment-and-rollback.md
│       ├── backup-and-restore.md
│       ├── monitoring-and-alerting.md
│       ├── incident-response.md
│       ├── model-and-prompt-update-policy.md
│       └── technical-debt-register.md
│
├── apps/                              # Deployable applications
│   ├── api/                            # FastAPI HTTP API (modular monolith)
│   │   ├── Dockerfile
│   │   ├── pyproject.toml               # Optional app-specific dependencies
│   │   ├── alembic.ini
│   │   ├── alembic/                     # Database migrations
│   │   │   ├── env.py
│   │   │   └── versions/
│   │   └── src/edi_api/
│   │       ├── __init__.py
│   │       ├── main.py                  # FastAPI app factory / entry point
│   │       ├── lifespan.py              # Startup/shutdown resources
│   │       ├── core/
│   │       │   ├── config.py
│   │       │   ├── logging.py
│   │       │   ├── security.py
│   │       │   └── exceptions.py
│   │       ├── api/v1/
│   │       │   ├── router.py
│   │       │   └── endpoints/
│   │       │       ├── auth.py
│   │       │       ├── users.py
│   │       │       ├── documents.py
│   │       │       ├── ingestion.py
│   │       │       ├── search.py
│   │       │       ├── chat.py
│   │       │       ├── graph.py
│   │       │       └── health.py
│   │       ├── dependencies/
│   │       │   ├── auth.py
│   │       │   └── database.py
│   │       ├── schemas/                 # Request/response DTOs
│   │       ├── services/                # Application orchestration/use cases
│   │       ├── repositories/             # Database access implementations
│   │       └── middleware/
│   │           ├── request_id.py
│   │           └── rate_limit.py
│   │
│   ├── worker/                          # Async document-processing worker
│   │   ├── Dockerfile
│   │   └── src/edi_worker/
│   │       ├── celery_app.py             # Or selected Redis-backed task runner
│   │       ├── tasks/
│   │       │   ├── ingest_document.py
│   │       │   ├── parse_and_clean.py
│   │       │   ├── classify_document.py
│   │       │   ├── create_embeddings.py
│   │       │   ├── extract_graph.py
│   │       │   └── refresh_document_index.py
│   │       └── monitoring.py
│   │
│   └── web/                              # Next.js + React + TypeScript UI
│       ├── Dockerfile
│       ├── package.json
│       ├── next.config.ts
│       ├── tsconfig.json
│       ├── tailwind.config.ts
│       ├── public/
│       └── src/
│           ├── app/                       # Next.js App Router pages/layouts
│           │   ├── layout.tsx
│           │   ├── page.tsx
│           │   ├── login/page.tsx
│           │   ├── documents/page.tsx
│           │   ├── documents/[documentId]/page.tsx
│           │   ├── chat/page.tsx
│           │   └── knowledge-graph/page.tsx
│           ├── components/
│           │   ├── ui/                    # Reusable design-system components
│           │   ├── layout/
│           │   └── feedback/
│           ├── features/
│           │   ├── auth/
│           │   ├── documents/
│           │   ├── upload/
│           │   ├── chat/
│           │   ├── citations/
│           │   ├── knowledge-graph/       # react-force-graph visualization
│           │   └── dashboard/
│           ├── hooks/
│           ├── lib/
│           │   ├── api-client.ts
│           │   ├── auth.ts
│           │   ├── sse-client.ts
│           │   └── validators.ts
│           ├── types/                     # Prefer generated API types where practical
│           └── styles/
│
├── packages/                             # Reusable Python domain/technical packages
│   ├── common/                            # Shared config, IDs, errors, base schemas
│   │   └── src/edi_common/
│   │       ├── config.py
│   │       ├── identifiers.py
│   │       ├── exceptions.py
│   │       └── schemas/
│   │
│   ├── document_processing/              # File loading, parsing, normalization
│   │   └── src/edi_document_processing/
│   │       ├── loaders/
│   │       ├── parsers/                   # PDF, DOCX, TXT, HTML, etc.
│   │       ├── extraction/                # Text and metadata extraction
│   │       ├── cleaning/
│   │       └── validation/
│   │
│   ├── ml/                                # STAGE A: traditional ML topic analysis
│   │   └── src/edi_ml/
│   │       ├── preprocessing/
│   │       ├── features/
│   │       │   └── tfidf.py
│   │       ├── topic_models/
│   │       │   ├── kmeans.py
│   │       │   └── lda.py
│   │       ├── labeling/
│   │       ├── evaluation/
│   │       ├── pipeline.py
│   │       └── model_registry.py
│   │
│   ├── rag/                               # STAGE B: retrieval-augmented generation
│   │   └── src/edi_rag/
│   │       ├── chunking/
│   │       ├── embeddings/
│   │       ├── vector_store/               # pgvector adapter/repository
│   │       ├── retrieval/
│   │       ├── reranking/
│   │       ├── context/
│   │       ├── generation/
│   │       ├── citations/
│   │       ├── guardrails/
│   │       └── evaluation/
│   │
│   ├── knowledge_graph/                   # STAGE C: graph/ontology engine
│   │   └── src/edi_knowledge_graph/
│   │       ├── ontology/
│   │       ├── extraction/
│   │       ├── normalization/
│   │       ├── entity_resolution/
│   │       ├── relation_validation/
│   │       ├── persistence/               # Initial graph tables in PostgreSQL
│   │       ├── traversal/
│   │       └── serialization/
│   │
│   └── llm/                               # Common LLM and structured-output adapters
│       └── src/edi_llm/
│           ├── interfaces.py              # Provider-neutral interface
│           ├── schemas.py                  # Typed structured outputs
│           ├── prompts/
│           └── providers/
│               ├── openai_provider.py
│               ├── gemini_provider.py
│               ├── ollama_provider.py
│               └── xai_grok_provider.py   # Optional; implement only if selected
│
├── tests/                                 # Cross-package and system-level tests
│   ├── conftest.py
│   ├── fixtures/
│   │   ├── sample_documents/              # Small synthetic/non-sensitive test files
│   │   └── expected_outputs/
│   ├── integration/
│   │   ├── test_document_ingestion.py
│   │   ├── test_ml_pipeline.py
│   │   ├── test_rag_retrieval.py
│   │   ├── test_graph_pipeline.py
│   │   ├── test_api_auth_and_permissions.py
│   │   └── test_end_to_end_query.py
│   ├── e2e/                                # Playwright/browser journeys
│   │   ├── test_login.spec.ts
│   │   ├── test_upload_and_processing.spec.ts
│   │   ├── test_cited_chat.spec.ts
│   │   └── test_graph_explorer.spec.ts
│   ├── performance/
│   ├── security/
│   └── acceptance/
│       ├── test_acceptance_scenarios.py
│       └── acceptance-checklist.md
│
├── notebooks/                             # Exploratory work only; not production modules
│   ├── 01_tfidf_topic_exploration.ipynb
│   ├── 02_embedding_model_comparison.ipynb
│   └── 03_retrieval_quality_experiments.ipynb
│
├── configs/                               # Version-controlled non-secret configuration
│   ├── ml/
│   │   └── topic_model.yaml
│   ├── rag/
│   │   └── retrieval.yaml
│   └── logging.yaml
│
├── infra/                                 # Infrastructure and local deployment resources
│   ├── docker/
│   │   ├── api.Dockerfile                 # May be referenced by apps/api/Dockerfile instead
│   │   ├── worker.Dockerfile
│   │   └── web.Dockerfile
│   ├── postgres/
│   │   ├── init/
│   │   │   └── 001_enable_extensions.sql   # Enable vector and required extensions
│   │   └── README.md
│   ├── redis/
│   │   └── redis.conf
│   ├── object_storage/                    # Optional MinIO/local object-storage config
│   └── observability/
│       ├── prometheus.yml                  # Optional metrics collection
│       └── grafana/                        # Optional dashboards
│
├── scripts/                               # Repeatable developer/admin scripts
│   ├── dev_setup.sh
│   ├── wait_for_services.py
│   ├── create_admin_user.py
│   ├── seed_demo_data.py
│   ├── run_ml_experiment.py
│   ├── evaluate_retrieval.py
│   └── backup_database.sh
│
├── artifacts/                             # Local generated outputs; normally not committed
│   ├── models/.gitkeep
│   ├── evaluation/.gitkeep
│   └── exports/.gitkeep
│
├── local_data/                            # Local-only uploaded files; add to .gitignore
│   ├── uploads/.gitkeep
│   └── processed/.gitkeep
│
└── .github/
    └── workflows/
        ├── ci.yml                         # lint, type-check, unit and integration tests
        ├── security.yml                   # dependency/static security checks
        └── build-images.yml                # optional container build workflow
```

> **Tree note:** This is the target structure. Create folders and files as the corresponding stage begins; do not create dozens of empty files on day one. Some paths are alternatives depending on choices made in the design phase (for example, `uv` vs another Python package manager, Celery vs another Redis-backed worker, or MinIO vs local development storage). Record the selected option in an ADR.

---

# 3. Stage-by-stage file placement

## Stage 1 — Feasibility

**Write documents only. Do not start production code.**

| Deliverable | Save under |
|---|---|
| Project charter, goals, scope | `docs/00_project_overview/` |
| Feasibility study and technical alternatives | `docs/01_feasibility/` |
| Cost, timeline, risks, assumptions | `docs/01_feasibility/` |
| Go / no-go decision | `docs/01_feasibility/feasibility-decision.md` |

**Exit gate:** The team agrees that the project is technically and practically achievable, the MVP scope is bounded, and major risks have owners or mitigation plans.

## Stage 2 — SRS

| Deliverable | Save under |
|---|---|
| Complete Software Requirements Specification | `docs/02_srs/SRS.md` |
| Functional and non-functional requirements | `docs/02_srs/` |
| Roles, use cases, business rules | `docs/02_srs/` |
| Requirements traceability matrix | `docs/02_srs/requirements-traceability-matrix.xlsx-or.csv` |

Use stable requirement IDs, such as `FR-001`, `NFR-001`, and `SEC-001`. Every major requirement should later map to design, code, and one or more tests.

**Exit gate:** Requirements are unambiguous, testable, prioritized, and approved before detailed design.

## Stage 3 — Design

| Design area | Save under |
|---|---|
| Overall architecture, containers, process/data flows | `docs/03_design/architecture/` |
| ERD, tables, pgvector indexes, graph schema | `docs/03_design/data/` |
| ML pipeline and model evaluation design | `docs/03_design/ml/` |
| RAG pipeline, chunking, retrieval, citations | `docs/03_design/rag/` |
| Entity/relation schema and graph design | `docs/03_design/knowledge_graph/` |
| REST/SSE contracts, JWT, worker, Redis | `docs/03_design/backend/` and `api-contracts/` |
| Pages, components, graph explorer UX | `docs/03_design/frontend/` |
| Security threats and architecture decisions | `docs/03_design/security/` and `architecture-decisions/` |

**Exit gate:** A developer can implement each component from the design; interfaces, data ownership, error paths, security, and deployment dependencies are documented.

## Stage 4 — Implementation

Implement in this order so each layer can be tested before the next one depends on it.

| Implementation workstream | Main code location | Stage notes location |
|---|---|---|
| Document parsing utilities | `packages/document_processing/` | `docs/04_implementation/` |
| 1. Traditional ML: TF-IDF, K-Means/LDA, topic labels, evaluation | `packages/ml/` | `docs/04_implementation/01_ml/` |
| 2. RAG: chunking, local embeddings, pgvector retrieval, reranking, citations | `packages/rag/` | `docs/04_implementation/02_rag_and_knowledge_graph/` |
| 2. Knowledge Graph: extraction, entity resolution, relations, persistence, traversal | `packages/knowledge_graph/` | `docs/04_implementation/02_rag_and_knowledge_graph/` |
| LLM provider adapters: Gemini/OpenAI/Ollama/optional Grok | `packages/llm/` | `docs/04_implementation/02_rag_and_knowledge_graph/` and ADRs |
| 3. Backend API, auth, endpoints, service/repository layer | `apps/api/` | `docs/04_implementation/03_backend/` |
| Background jobs and processing orchestration | `apps/worker/` | `docs/04_implementation/03_backend/` |
| 4. Frontend pages, chat, uploads, citations, graph UI | `apps/web/` | `docs/04_implementation/04_frontend/` |
| Compose, migrations, configuration, CI | `infra/`, root config, `.github/` | Relevant implementation notes and design ADRs |

**Important separation:**

- **Traditional ML topic clustering is not RAG retrieval.** TF-IDF + K-Means/LDA produces topic groups or tags. Sentence-transformers produces semantic embeddings for retrieval.
- **The knowledge graph is not the vector database.** Graph nodes/edges represent entities and relationships; pgvector indexes chunk embeddings. They can share PostgreSQL while remaining separate logical data models.
- **The LLM provider is replaceable.** RAG and graph extraction call `edi_llm` interfaces, not provider SDKs directly. The optional Grok adapter belongs in `packages/llm/src/edi_llm/providers/`.
- **React does not implement graph reasoning.** React renders graph data returned by the backend. Extraction, normalization, entity resolution, and persistence belong in `packages/knowledge_graph/`.

**Implementation exit gate:** Each workstream has passing focused tests, documented run commands, agreed API/data contracts, and a reproducible local setup before dependent work begins.

## Stage 5 — System Testing

| Testing activity | Main location |
|---|---|
| Unit tests | `packages/*/tests/` and `apps/*/tests/` (add these alongside each package) |
| Cross-component integration | `tests/integration/` |
| Full browser journeys | `tests/e2e/` |
| Load/performance tests | `tests/performance/` |
| Security tests | `tests/security/` |
| Test procedures, evidence and defect log | `docs/05_system_testing/` |

Test end-to-end paths including: upload → parse → ML topic assignment → embedding/index creation → entity/relation extraction → graph storage → question → retrieval → cited answer → graph display. Include negative paths: unsupported files, malformed documents, unauthorized access, empty retrieval, provider timeout, duplicate upload, and worker retry.

**Exit gate:** Required tests pass, known defects are recorded and triaged, performance/security requirements are measured, and the system test report recommends release or identifies blockers.

## Stage 6 — Acceptance

| Deliverable | Save under |
|---|---|
| UAT plan and realistic scenarios | `docs/06_acceptance/` |
| Acceptance checklist and known limitations | `docs/06_acceptance/` |
| Automated acceptance checks | `tests/acceptance/` |
| Release-readiness and sign-off record | `docs/06_acceptance/` |

**Exit gate:** Stakeholders complete agreed workflows, review known limitations, and explicitly approve or reject acceptance. A technically passing test suite alone does not equal business acceptance.

## Stage 7 — Maintenance (after acceptance)

Operational runbooks, incident response, backup/restore, model and prompt updates, monitoring, rollback, and technical-debt tracking live in `docs/07_maintenance/`. Production configuration belongs in `infra/` and deployment automation, not in developer notes alone.

---

# 4. File placement examples

| Claude creates this file | It belongs here | Why |
|---|---|---|
| `tfidf.py` | `packages/ml/src/edi_ml/features/` | Reusable ML implementation |
| `kmeans.py` | `packages/ml/src/edi_ml/topic_models/` | Topic clustering algorithm |
| `chunker.py` | `packages/rag/src/edi_rag/chunking/` | RAG chunk preparation |
| `embedding_service.py` | `packages/rag/src/edi_rag/embeddings/` | Embedding generation interface/use case |
| `pgvector_store.py` | `packages/rag/src/edi_rag/vector_store/` | Vector persistence/retrieval adapter |
| `entity_extractor.py` | `packages/knowledge_graph/src/edi_knowledge_graph/extraction/` | Entity extraction workflow |
| `entity_resolver.py` | `packages/knowledge_graph/src/edi_knowledge_graph/entity_resolution/` | Entity deduplication/resolution |
| `xai_grok_provider.py` | `packages/llm/src/edi_llm/providers/` | Optional Grok model adapter |
| `documents.py` (API endpoint) | `apps/api/src/edi_api/api/v1/endpoints/` | HTTP routing layer |
| `document_service.py` | `apps/api/src/edi_api/services/` | Use-case orchestration |
| `ingest_document.py` (worker task) | `apps/worker/src/edi_worker/tasks/` | Async processing task |
| `GraphExplorer.tsx` | `apps/web/src/features/knowledge-graph/` | React graph visualization |
| `test_entity_resolution.py` | `packages/knowledge_graph/tests/` | Unit test for graph package |
| `test_end_to_end_query.py` | `tests/integration/` | Cross-component test |
| `system-test-plan.md` | `docs/05_system_testing/` | Test process and evidence |
| `ADR-0005-choice-of-embedding-model.md` | `docs/03_design/architecture-decisions/` | Records an architectural choice |

If the target subdirectory does not exist, Claude should create it. It should not put source code in `docs/`, test results in `packages/`, or secrets in tracked configuration files.

# 5. Rules Claude must follow on every sub-stage

Copy the following into the repository's `CLAUDE.md` (or use it as the persistent instruction in Claude Code):

```text
You are working on the Enterprise Document Intelligence & Knowledge Graph Engine.

1. Read README.md, CLAUDE.md, the approved SRS, relevant design documents, and
   docs/04_implementation/substage-index.md before starting a sub-stage.
2. Follow the established directory structure. Do not invent parallel folders,
   duplicate existing modules, or move files without explaining the reason.
3. Implement only the currently requested sub-stage. Do not silently skip
   dependencies or start the next sub-stage.
4. Before coding, list the files you will create/modify and explain each file's role.
5. Build the complete requested component, including configuration, validation,
   error handling, logging, types/schemas, and security controls where applicable.
6. Add unit tests and the integration tests appropriate to the component. Do not
   claim tests pass unless you actually ran them and report the command and result.
7. Keep ML topic clustering, RAG vector retrieval, and knowledge-graph operations
   as distinct modules with explicit interfaces.
8. Use provider-neutral LLM interfaces. Do not couple core RAG or graph code to a
   single vendor SDK. Never hard-code API keys or commit secrets.
9. Update documentation, configuration examples, migrations, and
   docs/04_implementation/substage-index.md when they change.
10. After implementation, provide exact commands from the repository root to:
    a. install dependencies,
    b. start required services,
    c. apply migrations/seed test data if needed,
    d. run the component,
    e. run tests, and
    f. stop the services.
11. State prerequisites, expected terminal output, URLs/ports, environment
    variables, and at least one manual verification procedure.
12. Include troubleshooting for likely failures and list any incomplete work.
13. Do not fabricate successful execution. If an environment prevents execution,
    say exactly what could not be run and provide commands for the developer.
14. End with a handoff summary: files created/modified, tests and results,
    commands to run, known limitations, and the next sub-stage's prerequisites.
15. Stop and wait for approval before beginning the next sub-stage.
```

# 6. Root-level developer commands (target conventions)

The exact commands should be finalized in `Makefile` during design/implementation. A useful target interface is:

```bash
# First-time setup and environment
make setup
cp .env.example .env

# Start local dependencies and applications
make up
make logs
make down

# Database
make db-migrate
make db-seed

# Quality checks
make lint
make typecheck
make test-unit
make test-integration
make test-e2e
make test-all

# Convenience URLs (actual ports must match compose.yaml)
# Web UI:       http://localhost:3000
# API:          http://localhost:8000
# API docs:     http://localhost:8000/docs
```

These are **proposed command names**, not a claim that the Makefile already implements them. Claude must create the targets and verify them as part of the relevant implementation sub-stage.

# 7. Recommended development sequence and dependency gates

```text
FEASIBILITY
    │ approval: scope, cost, risks, MVP
    ▼
SRS
    │ approval: testable requirements + traceability IDs
    ▼
SYSTEM DESIGN
    │ approval: architecture, ERD, API contracts, threat model, ADRs
    ▼
IMPLEMENTATION
    ├── 0. shared document-processing foundations
    ├── 1. ML topic pipeline
    ├── 2. RAG foundations and vector retrieval
    ├── 3. Knowledge Graph extraction and persistence
    ├── 4. LLM provider adapters and cited generation integration
    ├── 5. Backend API + worker + auth + cache + SSE
    └── 6. Frontend (React/Next.js) + graph visualization
    │ component and integration tests pass
    ▼
SYSTEM TESTING
    │ functional + security + performance + regression evidence
    ▼
ACCEPTANCE
    │ UAT completed + stakeholder sign-off
    ▼
MAINTENANCE / RELEASE
```

**Note:** The project roadmap groups the ML work first, then RAG and graph, then backend, and frontend last, as requested. Shared file parsing and provider interfaces may be created as small foundations when required, but their design must be agreed first and they must not reverse the main delivery order.

# 8. Important architecture guardrails

- Start with a **modular monolith**: one API deployment, one worker deployment, one web app, PostgreSQL/pgvector, and Redis. Split into microservices only when measured needs justify it.
- Store original documents in object/file storage; store metadata, processing state, chunks, embeddings, entities, and relations in PostgreSQL according to the approved schema. For local development, a local volume is acceptable; production storage should be designed deliberately.
- Apply tenant/user ownership checks to every document, chunk, graph, and query path. Never rely only on frontend hiding.
- Store chunk provenance (document ID, page number, section, offsets, chunk ID) so RAG answers can cite verifiable source locations.
- Make ingestion jobs idempotent and retry-safe. Track processing states and surface failures to users.
- Version topic models, embedding models, prompts, and extraction schemas. Re-indexing should be an explicit, observable operation.
- Treat retrieved document text as untrusted input. Defend against prompt injection, cross-tenant retrieval, unsafe file parsing, and unsupported claims.
- Keep secrets in environment/secret management, not in Git. `.env.example` contains placeholder names only.
- Add observability for ingestion duration, failed jobs, embedding/retrieval latency, token/cost usage, citation coverage, and answer quality.
- Establish measurable quality targets before acceptance: topic coherence/usefulness, retrieval recall@k or hit rate, citation correctness, answer faithfulness, latency, and throughput.

# 9. The first instruction to give Claude

```text
Read this repository structure and the CLAUDE.md instructions. Do not write
application code yet. Begin with the feasibility stage only.

1. Inspect the current repository and identify what already exists.
2. Create/update the project overview and feasibility documents under
   docs/00_project_overview/ and docs/01_feasibility/.
3. Evaluate the MVP, technical feasibility, operating cost, timeline, risks,
   data/privacy constraints, and alternatives.
4. Do not begin SRS, design, ML, RAG, backend, or frontend implementation until
   the feasibility decision is reviewed and approved.
5. At the end, report every file created/modified, the key findings, unresolved
   decisions, and how I should review the feasibility deliverables.
```

---

**End of directory structure guide.**
