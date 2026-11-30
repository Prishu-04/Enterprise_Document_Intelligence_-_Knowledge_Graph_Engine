# Feasibility decision

> Part of the [feasibility study](feasibility-study.md). Section numbers are those of the study.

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

## 14. Recommendation

**Conditional GO.** Approve option A and the MVP boundary, resolve C1-C4, then start the SRS. Revisit this decision after M3 (measured parsing, throughput, retrieval baseline) and after M4 (citation and graph quality). If M4 misses the graph targets, ship the graph as experimental or defer it.
