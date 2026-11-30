# Alternatives analysis

> Part of the [feasibility study](feasibility-study.md). Section numbers are those of the study.

## 2. Options considered

### 2.1 Architecture

| Option | Benefit | Cost | Verdict |
|---|---|---|---|
| A. Modular monolith + worker; PostgreSQL holds relational data, vectors, text index and graph | One durable store, transactional deletion, simple tenancy | Search and OLTP share resources | **Recommended** |
| B. Microservices | Independent scaling | Deployment, tracing and consistency work with no measured need | Rejected |
| C. Dedicated vector database + graph database | Specialised search and traversal | Three stores to secure, back up and keep consistent | Deferred (section 9) |
| D. All embeddings and generation by external API | Light local machine | All content leaves the host; cost and outage exposure | Rejected for embeddings |
| E. Fully local generation | No data leaves the host | Needs stronger hardware; quality unknown | Deferred; the provider interface allows it |

### 2.2 Component choices to confirm in design

| Need | Proposed | Alternatives | Reason |
|---|---|---|---|
| PDF text | PyMuPDF pinned to 1.28.2, subject to C1 | pypdfium2, pypdf (BSD/Apache family), pdfplumber (MIT) | See 3.2 |
| Queue | RQ | Celery, Dramatiq, PostgreSQL `SKIP LOCKED` | Small surface; Redis is already planned |
| Topics | TF-IDF features; compare K-Means and LDA (LDA on term counts) | NMF, HDBSCAN on document vectors | Named in the directory guide; explainable top terms |
| Embeddings | `BAAI/bge-small-en-v1.5` | `all-MiniLM-L6-v2` or a multilingual model (neither verified here) | Small, 384 dimensions, English |
| Result fusion | Reciprocal rank fusion | Weighted scores; cross-encoder reranker | Needs no score calibration |
