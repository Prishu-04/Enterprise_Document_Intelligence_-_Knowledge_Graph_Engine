# Sub-stage index

Updated 2026-11-30. Update after every sub-stage. No implementation has started.

**Primary** counts requirements first verified in full in that sub-stage, from the [traceability matrix](../02_srs/requirements-traceability-matrix.csv). Zero means it supports requirements verified later. LLM provider adapters have no sub-stage ID in the guide and are recorded with RAG-05.

| Order | ID | Sub-stage | Primary | Status |
|---|---|---|---|---|
| 1 | ML-01 | Document input and cleaning | 8 | Not started |
| 2 | ML-02 | TF-IDF feature pipeline | 0 | Not started |
| 3 | ML-03 | Topic clustering: K-Means and LDA | 2 | Not started |
| 4 | ML-04 | Model evaluation and versioning | 3 | Not started |
| 5 | RAG-01 | Document parsing and chunking | 1 | Not started |
| 6 | RAG-02 | Embedding generation | 1 | Not started |
| 7 | RAG-03 | Vector storage and retrieval | 7 | Not started |
| 8 | RAG-04 | Reranking and context assembly | 1 | Not started |
| 9 | KG-01 | Entity and relation extraction | 3 | Not started |
| 10 | KG-02 | Entity resolution and graph storage | 2 | Not started |
| 11 | RAG-05 | Cited answer generation and evaluation | 15 | Not started |
| 12 | BE-01 | FastAPI foundation and configuration | 9 | Not started |
| 13 | BE-02 | Authentication and authorization | 16 | Not started |
| 14 | BE-03 | Document and upload APIs | 9 | Not started |
| 15 | BE-04 | Background processing and status | 14 | Not started |
| 16 | BE-05 | Search, chat and SSE | 6 | Not started |
| 17 | BE-06 | Graph APIs, cache and rate limits | 4 | Not started |
| 18 | BE-07 | Observability and API hardening | 14 | Not started |
| 19 | FE-01 | Next.js foundation and authentication UI | 0 | Not started |
| 20 | FE-02 | Document library and upload | 1 | Not started |
| 21 | FE-03 | Chat and citation display | 1 | Not started |
| 22 | FE-04 | Knowledge graph explorer | 0 | Not started |
| 23 | FE-05 | Dashboard, errors and accessibility | 6 | Not started |
| 24 | System testing | System testing | 14 | Not started |

## Points for design

- Delivery order puts KG-01 and KG-02 before RAG-05, as the guide lists them.
- ML-01 and RAG-01 both mention parsing: parsers are built in ML-01 and reused (SRS CL-09).
- ML and RAG modules are tested with test doubles until backend persistence exists.
