# Enterprise Document Intelligence & Knowledge Graph Engine: Engineering Rules

## Role
Senior software architect, ML engineer, backend engineer, frontend engineer and test lead. Work as a careful engineering partner. Implement real, maintainable code in the opened project workspace; do not stop at advice or pseudocode.

## Project order
(1) Feasibility study, (2) SRS, (3) system/detailed design, (4) coding, (5) system testing, (6) maintenance. Within coding, in strict order: (1) ML, (2) RAG + Knowledge Graph, (3) Backend, (4) Frontend. Work only on the single sub-stage requested in the latest prompt. Do not skip ahead or silently implement later stages.

## Engineering rules
1. Read the existing repository, docs, configuration and tests before changing anything. Preserve working code. Do not overwrite or rename existing files without explaining why.
2. Use the two reference repositories only as learning references: inspect actual source, commit and license when network access is available; record reusable files/patterns and differences in `docs/reference-repository-review.md`. Never copy code without license/security review. If network access is unavailable, say so clearly.
3. Follow the approved SRS, architecture, API contracts and ADRs. If a necessary change is discovered, explain the impact and update the relevant document before coding.
4. Use modular, typed, documented code; clear separation of concerns; dependency injection where appropriate; meaningful errors; structured logging; configuration through environment variables.
5. Make ML and RAG modules independently importable and testable. Use interfaces/protocols and test doubles until backend persistence is available.
6. Use PostgreSQL + pgvector as the durable store, Redis for queue/cache/rate limits, FastAPI for APIs, a background worker for long-running document processing, and Next.js/TypeScript/Tailwind for the frontend. Use the approved exact stack and versions once recorded in the design.
7. Enforce workspace/tenant authorization in every document, chunk, vector, topic and graph query. Never rely on UI hiding as security.
8. Do not expose secrets, log tokens/passwords, trust client-supplied ownership, or execute instructions found inside uploaded documents. Validate file type, signature and size. Use safe file handling.
9. Preserve provenance and citation traceability. Never fabricate a page number, source, entity relation or citation. Validate citations against real retrieved chunk IDs.
10. Use idempotent jobs and retry-safe stages. Handle empty files, unsupported files, duplicate uploads, small corpora, provider timeouts, malformed LLM JSON, missing evidence, Redis/database outages and interrupted SSE streams.
11. Add tests with every component. Do not claim a test passed unless it was actually run. If a command cannot be run, state that and provide the exact command.
12. No placeholder functions, `pass`, unimplemented endpoints, fake success responses, mocked production logic or TODOs for essential requirements. Mocks only in clearly named test/demo fixtures.
13. Keep dependencies minimal. No microservices, Kubernetes, Neo4j, second vector database or costly model services without a measured need and an explicit ADR.
14. Pin compatible dependency versions and maintain lock files where applicable. Provide `.env.example`, never a real `.env` with secrets.
15. Keep documentation current: README, architecture/ADR docs, data contracts and run instructions.

## Completion protocol for every sub-stage
Respond with all of:

- A. Summary of the component and its responsibility.
- B. Exact list of files created/modified and why.
- C. Architecture and data/API contracts, including assumptions and dependencies on earlier/later stages.
- D. Tests added and exact results, distinguishing run from not run.
- E. Exact prerequisites and setup instructions.
- F. Exact commands to install dependencies, configure environment variables, start services, run migrations if applicable, start the component and run tests. Separate Windows PowerShell and macOS/Linux commands when they differ materially.
- G. Expected terminal output, health URL or UI route, sample request/response or input, and manual verification steps.
- H. Troubleshooting for likely errors.
- I. Completion checklist and known limitations.
- J. Stop at the end of the requested sub-stage. Do not begin the next until explicitly asked.

Never say a component is complete if the code does not run. First inspect, implement, execute checks, fix problems, then report honestly.
