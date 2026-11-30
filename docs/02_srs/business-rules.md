# Business rules

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

| ID | Rule | Requirements |
|---|---|---|
| BR-01 | Every record belongs to exactly one workspace. | DR-001, NFR-SEC-001 |
| BR-02 | A workspace always has at least one owner. | FR-WS-004 |
| BR-03 | External processing is off until an owner enables it. | FR-WS-006 |
| BR-04 | Identical bytes are stored once per workspace. | FR-UPL-005 |
| BR-05 | Only READY documents can be searched or cited. | FR-IDX-003 |
| BR-06 | Topics are never used as evidence. | FR-TOP-001 |
| BR-07 | No topic model is built below 10 READY documents. | FR-TOP-002 |
| BR-08 | A graph record needs evidence from a stored chunk. | FR-GRAPH-003 |
| BR-09 | Only retrieved chunks can be cited. | FR-CIT-001 |
| BR-10 | An answer without enough evidence is reported as such. | FR-CHAT-002 |
| BR-11 | Question history is private to the person who asked. | FR-CHAT-007 |
| BR-12 | Deleted content is removed from derived data and redacted from answers. | FR-DEL-002 |
