# Vision and goals

**Vision:** answers and connections from a team's own documents that can be checked against the source.

**Goals:** isolated workspaces; traceable citations; honest abstention; measured quality; a setup one developer can run.

> Section 12 below is part of the [feasibility study](../01_feasibility/feasibility-study.md). The SRS adopts these targets as provisional.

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
