# Glossary

> Generated extract of [SRS.md](../02_srs/SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

| Term | Meaning |
|---|---|
| Workspace | Isolation boundary (tenant) for documents and everything derived from them |
| Document | One uploaded file and its derived data |
| Chunk | Ordered passage of at most 400 embedding-model tokens |
| Locator | Source position: PDF page index; DOCX heading path and paragraph or table index; TXT line range |
| Topic | Group derived from whole-document content; never used as evidence |
| Embedding | Vector for a chunk, used for retrieval |
| Entity, relation | Graph item extracted from a chunk and backed by evidence |
| Hybrid retrieval | Fusion of keyword and vector rankings |
| Citation | Link from an answer statement to a retrieved chunk and its locator |
| Abstention | Reply that the available evidence is insufficient |
| External processing | Sending questions or passages to the language model provider |
| SSE | Server-Sent Events, a one-way HTTP stream |
| p95 | 95th percentile |
| Core journeys | J01-J12; core pages are the pages they use |
| Must, Should | Must is required for release; Should may be deferred with a recorded limitation |
