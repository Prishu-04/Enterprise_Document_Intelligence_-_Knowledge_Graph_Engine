# Enterprise Document Intelligence & Knowledge Graph Engine

Upload documents into isolated workspaces, group them by topic, search them, ask questions with traceable citations and explore a knowledge graph.

**Status (2026-11-30):** SRS awaiting approval. There is no application code, so there is nothing to install or run yet.

| Start here | File |
|---|---|
| Rules for contributors and Claude | [CLAUDE.md](CLAUDE.md) |
| Project overview | [charter](docs/00_project_overview/project-charter.md), [roadmap](docs/00_project_overview/project-roadmap.md) |
| Feasibility | [study](docs/01_feasibility/feasibility-study.md), [open questions](docs/01_feasibility/open-questions.md) |
| Requirements | [SRS](docs/02_srs/SRS.md), [acceptance criteria](docs/02_srs/acceptance-criteria.md), [traceability](docs/02_srs/requirements-traceability-matrix.csv) |
| Progress | [sub-stage index](docs/04_implementation/substage-index.md) |

## Check the requirement documents

Needs Python 3.10 or later. From the repository root:

```bash
python -B scripts/srs/build.py
python -B scripts/srs/check.py
```

On macOS or Linux use `python3`. `build.py` overwrites the generated files in `docs/02_srs/` and the glossary, so make requirement changes in `scripts/srs/`.

Folders for design, application code, tests and infrastructure are created when their stage begins.
