# Risk register

> Part of the [feasibility study](feasibility-study.md). Section numbers are those of the study.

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
| R19 | Extra providers and reranking widen testing and delay the MVP | M | M | Gemini and baseline retrieval first; CR-010 and CR-011 as Should | PO | Before RAG-04 and any second provider |
