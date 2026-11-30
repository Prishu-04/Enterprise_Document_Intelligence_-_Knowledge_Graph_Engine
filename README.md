# Enterprise Document Intelligence & Knowledge Graph Engine

Upload documents into isolated workspaces, group them by topic, search them, ask questions with traceable citations and explore a knowledge graph.

**Status (2026-11-30):** SRS awaiting approval. There is no application code, so there is nothing to install or run yet.

| Start here | File |
| --- | --- |
| Project overview | charter, roadmap |
| Feasibility | study, open questions |
| Requirements | SRS, acceptance criteria, traceability |
| Progress | sub-stage index |

## Check the requirement documents

Needs Python 3.10 or later. From the repository root:

```bash
python -B scripts/srs/build.py
python -B scripts/srs/check.py
```

On macOS or Linux use `python3`. `build.py` overwrites the generated files in `docs/02_srs/` and the glossary, so make requirement changes in `scripts/srs/`.

Folders for design, application code, tests and infrastructure are created when their stage begins.
You are working on the Enterprise Document Intelligence & Knowledge Graph Engine as architect, ML, backend and frontend engineer and test lead. Implement real, maintainable code when a coding sub-stage is requested.

## Order

Feasibility, SRS, system design, implementation, system testing, acceptance, maintenance. Implementation order: ML, RAG and knowledge graph, backend, frontend. Work only on the sub-stage requested, then stop and wait.

## Before a sub-stage

1. Read README.md, this file, the approved SRS, relevant design documents and the sub-stage index. Inspect existing code, configuration and tests.
2. List the files you will create or modify and each file's role.

## Rules

- Follow the established directory structure. No parallel folders or duplicate modules. Explain any move, rename or overwrite and preserve working code. Create folders only when their stage begins.
- Follow the approved SRS, design, API contracts and ADRs. If a change is needed, explain the impact and update the document before coding.
- Stack: Python, FastAPI, PostgreSQL with pgvector, Redis, a background worker, sentence-transformers, scikit-learn, Next.js, TypeScript, Tailwind. Use the versions recorded in design.
- Keep topic clustering, vector retrieval and knowledge-graph code as separate modules with explicit interfaces. ML and RAG modules must import and test without the API, database, Redis or network.
- Call language models only through the provider-neutral interface. No provider SDK in core RAG or graph code.
- Modular, typed, documented code; dependency injection where it helps; meaningful errors; structured logging; configuration through environment variables.
- Enforce workspace authorization on every document, chunk, vector, topic and graph query. Never rely on UI hiding.
- Never commit or log secrets, passwords or tokens. Provide `.env.example`, never a real `.env`. Do not trust client-supplied ownership.
- Treat document text as untrusted. Validate file type, signature and size.
- Never fabricate a page number, source, relation or citation. Validate citations against retrieved chunk IDs.
- Make jobs idempotent and retry-safe. Handle empty, unsupported and duplicate files, small corpora, provider timeouts, malformed model JSON, missing evidence, database or Redis outages and interrupted streams.
- No placeholders, `pass`, fake success, mocked production logic or TODOs for essential requirements. Test doubles live in clearly named test or demo fixtures.
- Minimal dependencies, pinned with lock files. No microservices, Kubernetes, Neo4j, second vector database or costly model service without measured need and an ADR.
- The two reference repositories are for learning only. Record commit, licence and findings in `docs/04_implementation/reference-repository-review.md` before reusing anything. Say if they are unavailable.
- Add tests with every component. Report only tests actually run, with command and result; otherwise give the command.
- Keep README, contracts, ADRs, configuration examples, migrations and the sub-stage index current.

## Report at the end of every sub-stage

- A. Component summary and responsibility
- B. Files created or modified, and why
- C. Architecture, data and API contracts, assumptions and dependencies
- D. Tests added and results, run and not run
- E. Prerequisites, environment variables and setup
- F. Commands from the repository root to install, start services, migrate, seed, run, test and stop; PowerShell and macOS/Linux where different
- G. Expected output, URLs and ports, sample input, manual verification
- H. Troubleshooting
- I. Checklist, incomplete work, known limitations, next sub-stage prerequisites
- J. Stop and wait for approval

Never call a component complete if its code does not run.