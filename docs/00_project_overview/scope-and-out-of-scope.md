# Scope and out of scope

> Part of the [feasibility study](../01_feasibility/feasibility-study.md). Section numbers are those of the study.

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

OCR and scanned documents; XLSX, PPTX, HTML, email and image inputs; table and figure understanding; non-English content; connectors; SSO and fine-grained permissions; reranker (now proposed as CR-011) and fine-tuning; advanced entity resolution and manual graph editing; deep graph analytics; local LLM (now proposed as CR-010); malware scanning service; collaboration, billing and mobile apps; high availability, autoscaling, Kubernetes, Neo4j, second vector database, microservices; compliance certification.

The detailed list is in [SRS section 2.7](../02_srs/SRS.md).
