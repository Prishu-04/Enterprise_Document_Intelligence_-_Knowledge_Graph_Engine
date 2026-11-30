"""Writes the topic files listed in the directory guide as extracts of the SRS."""
import re

NOTE = "> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.\n"

def part(srs, start, end=None):
    i = srs.index(start)
    j = srs.index(end, i + len(start)) if end else len(srs)
    return srs[i:j].rstrip() + "\n"

STORIES = [
    ("J01", "visitor", "register and sign in", "only I can reach my workspaces"),
    ("J02", "workspace owner", "create a workspace and add members", "my team's documents stay separate"),
    ("J03", "member", "upload PDF, DOCX and TXT files", "they become searchable"),
    ("J04", "member", "watch processing progress", "I know when a document is usable"),
    ("J05", "member", "retry my failed document", "a temporary problem does not force a new upload"),
    ("J06", "analyst", "browse topic groups", "I can see what the collection covers"),
    ("J07", "analyst", "inspect and search documents", "I can check what was extracted"),
    ("J08", "analyst", "explore entities and their evidence", "I can see who and what is connected"),
    ("J09", "analyst", "ask a question", "I get an answer limited to my documents"),
    ("J10", "analyst", "open each citation", "I can verify the answer"),
    ("J11", "analyst", "rate an answer", "weak answers can be reviewed"),
    ("J12", "workspace owner", "delete a document or workspace", "its content is removed"),
]
RULES = [
    ("Every record belongs to exactly one workspace.", "DR-001, NFR-SEC-001"),
    ("A workspace always has at least one owner.", "FR-WS-004"),
    ("External processing is off until an owner enables it.", "FR-WS-006"),
    ("Identical bytes are stored once per workspace.", "FR-UPL-005"),
    ("Only READY documents can be searched or cited.", "FR-IDX-003"),
    ("Topics are never used as evidence.", "FR-TOP-001"),
    ("No topic model is built below 10 READY documents.", "FR-TOP-002"),
    ("A graph record needs evidence from a stored chunk.", "FR-GRAPH-003"),
    ("Only retrieved chunks can be cited.", "FR-CIT-001"),
    ("An answer without enough evidence is reported as such.", "FR-CHAT-002"),
    ("Question history is private to the person who asked.", "FR-CHAT-007"),
    ("Deleted content is removed from derived data and redacted from answers.", "FR-DEL-002"),
]

def write(out, srs):
    def put(name, title, *chunks):
        (out / name).write_text("\n".join(["# " + title, "", NOTE] + list(chunks)))
    put("functional-requirements.md", "Functional requirements", part(srs, "### 6.2 Functional requirements", "### 6.3 Non-functional"))
    put("non-functional-requirements.md", "Non-functional requirements", part(srs, "### 6.1 Measurement", "### 6.2 Functional"),
        part(srs, "### 6.3 Non-functional", "## 7. Data requirements"), part(srs, "## 10. ML and RAG", "## 11. Acceptance"))
    put("user-roles-and-permissions.md", "User roles and permissions", part(srs, "## 3. Roles", "## 4. Behaviour"))
    put("use-cases.md", "Use cases", part(srs, "## 5. User journeys", "## 6. Functional"))
    put("data-requirements.md", "Data requirements", part(srs, "## 7. Data requirements", "## 8. API"))
    put("external-interface-requirements.md", "External interface requirements", part(srs, "### 2.1 Product", "### 2.2 Target"),
        part(srs, "### 2.3 Operating", "### 2.4 Assumptions"), part(srs, "## 8. API", "## 9. Security"))
    put("privacy-and-security-requirements.md", "Privacy and security requirements", part(srs, "## 9. Security", "## 10. ML"),
        part(srs, "#### NFR-PRIV", "#### NFR-ACC"))
    put("user-stories.md", "User stories", "| Journey | Story |\n|---|---|\n" + "\n".join(
        f"| {j} | As a {who}, I want to {what}, so that {why}. |" for j, who, what, why in STORIES) + "\n")
    put("business-rules.md", "Business rules", "| ID | Rule | Requirements |\n|---|---|---|\n" + "\n".join(
        f"| BR-{i:02d} | {t} | {ids} |" for i, (t, ids) in enumerate(RULES, 1)) + "\n")
    glossary = part(srs, "### 1.3 Definitions", "## 2. Overall").replace("### 1.3 Definitions", "").strip()
    (out.parent / "00_project_overview" / "glossary.md").write_text(
        "# Glossary\n\n" + NOTE.replace("(SRS.md)", "(../02_srs/SRS.md)") + "\n" + glossary + "\n")
