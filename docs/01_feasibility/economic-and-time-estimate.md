# Economic and time estimate

> Part of the [feasibility study](feasibility-study.md). Section numbers are those of the study.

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

## Effect of proposed changes

The SRS change requests CR-001 to CR-011 add an estimated 83-171 hours if all are accepted, for about 523-1,011 hours. The tables above do not include them. The milestone table predates the directory guide; see the [roadmap](../00_project_overview/project-roadmap.md).
