# Open Questions

Date: 2026-11-29. See [feasibility-study.md](feasibility-study.md). The default is what the SRS assumes unless you change it. Current decisions are tracked in [SRS.md](../02_srs/SRS.md) section 13.

## Blocking: decide before the SRS

| ID | Question | Proposed default | Status |
|---|---|---|---|
| Q1 | Do you approve the Conditional GO, option A and the MVP boundary (study sections 2 and 11)? | Approve | Approved (SRS request, 2026-11-29); confirm in D-01 |
| Q2 | How will the code be licensed and used? Can it meet AGPL terms for PyMuPDF? Commercial or closed-source plans? | If unsure, use pypdfium2 or pypdf behind the parser interface | Default assumed; confirm D-03 |
| Q3 | What data will be processed: public, synthetic, personal, confidential? May passages go to Gemini, and on which tier? | Public or synthetic only; external processing off by default | Default assumed; confirm D-04 |
| Q4 | Team size, weekly hours per person and deadline? | Solo, part-time, no fixed deadline | Default assumed; confirm D-05 |

## Needed during the SRS

| ID | Question | Proposed default | Status |
|---|---|---|---|
| Q5 | Who are the users and what are the three most important tasks? | Analyst: upload, ask with citations, explore entities | Proposed in SRS 2.2 and 5; D-01 |
| Q6 | Languages, document types, scanned files, expected volume? | English; digital PDF, DOCX, TXT; up to 500 documents | Proposed in SRS 2.4; D-01 |
| Q7 | File size and page limits? | 25 MB, 300 pages | Proposed in SRS; D-08 |
| Q8 | Entity and relation types for the graph? | Person, Organization, Location, Concept; relations to be listed in SRS | Proposed in SRS 4.2; D-06 |
| Q9 | Roles and sign-in method? | Owner and member; email and password | Proposed in SRS 3; D-07, D-11 |
| Q10 | Retention, backup expiry and applicable data protection law (legal check needed, not assessed)? | Delete on request; backups expire after 30 days | Proposed in SRS 7.1; D-09, D-14 |
| Q11 | Accept or change success targets S01-S15? | Accept as provisional | Proposed in SRS 6 and 10; D-10 |
| Q12 | Local only, or hosted? Budget limit per month? | Local Docker Compose; no paid spend | Local Compose assumed; token budgets D-08 |

## Needed before or during design

| ID | Question | Proposed default | Status |
|---|---|---|---|
| Q13 | URLs of the two reference repositories? | Review stays pending; no code reused | Open; D-15 |
| Q14 | Developer OS, RAM, CPU, GPU? Docker Desktop eligibility? | Windows with WSL2, 8-16 GB, no GPU | Open |
| Q15 | Pins: Python, PostgreSQL, pgvector, Redis or Valkey, Node, TypeScript, PyMuPDF line? | Python 3.12; rest verified and pinned in design | Open |
| Q16 | RQ or another queue? | RQ in a Linux container | Open |
| Q17 | Gemini model, API style and token budgets, checked against current documentation? | Configurable; chosen by evaluation | Open |
| Q18 | Streaming: show unverified text, or release validated segments? | Mark unverified until validated | Proposed in SRS 8.4; D-13 |
| Q19 | Where do evaluation documents come from and who labels them? | Public documents; labelled by the developer(s) | Open |
| Q20 | Git remote for the project? | To be created before coding | Open |
