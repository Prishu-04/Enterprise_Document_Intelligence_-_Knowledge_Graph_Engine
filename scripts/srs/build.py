import csv, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reqs import R, GROUPS, AT

OUT = HERE.parents[1] / "docs" / "02_srs"
from mapping import MODULE, primary, SUPPORT

def status(x):
    if x["cr"]: return f"Proposed ({x['cr']})"
    return f"Baseline; value pending {x['dec']}" if x["dec"] else "Baseline"

def req_tables():
    out = []
    for i, (code, title) in enumerate(GROUPS, 1):
        sec = "6" if True else ""
        out.append(f"\n#### {code}: {title}\n\n| ID | Requirement | Priority | Notes |\n|---|---|---|---|")
        for x in [q for q in R if q["group"] == code]:
            notes = ", ".join(n for n in (x["cr"], x["dec"], x["metric"]) if n) or "-"
            out.append(f"| {x['id']} | **{x['title']}.** {x['stmt']} | {x['pri']} | {notes} |")
    return "\n".join(out)

def section(prefixes):
    out = []
    for code, title in GROUPS:
        if not any(code == p or code.startswith(p + "-") for p in prefixes): continue
        out.append(f"\n#### {code}: {title}\n\n| ID | Requirement | Priority | Refs |\n|---|---|---|---|")
        for x in [q for q in R if q["group"] == code]:
            refs = ", ".join(n for n in (x["cr"], x["dec"], x["metric"]) if n) or "-"
            out.append(f"| {x['id']} | **{x['title']}.** {x['stmt']} | {x['pri']} | {refs} |")
    return "\n".join(out)

srs = (HERE / "template.md").read_text()
for key, pref in [("FR", ["FR"]), ("NFR", ["NFR-PERF","NFR-CONC","NFR-REL","NFR-PRIV","NFR-ACC","NFR-USE","NFR-MNT","NFR-PORT","NFR-OBS","NFR-BKP"]),
                  ("SEC", ["NFR-SEC"]), ("DR", ["DR"]), ("API", ["API"]), ("MLQ", ["MLQ"])]:
    srs = srs.replace("{{%s}}" % key, section(pref))
counts = {p: sum(q["id"].startswith(p + "-") for q in R) for p in ["FR", "NFR", "DR", "API", "MLQ"]}
srs = srs.replace("{{COUNTS}}", f"{len(R)} requirements: {counts['FR']} functional, {counts['NFR']} non-functional (including security), {counts['DR']} data, {counts['API']} API and {counts['MLQ']} ML/RAG quality")
assert "{{" not in srs
(OUT / "SRS.md").write_text(srs)

a = ["# Acceptance Criteria", "", "Version 0.2 draft, 2026-11-30. Companion to [SRS.md](SRS.md) and [requirements-traceability-matrix.csv](requirements-traceability-matrix.csv).", "",
     "## How to read", "",
     "- A requirement passes only when **all** its criteria pass in its linked scenarios.",
     "- Test case `TC-<requirement ID>` verifies one requirement. Tests do not exist yet; none has been run.",
     "- Numbers marked by a pending decision (see SRS section 13) are provisional.",
     "- Controlled failure cases use clearly named test doubles. Demonstrations of provider behaviour use permitted public or synthetic data.",
     "- Evidence for each run: date, commit, environment, command, result and unresolved failures.",
     "", "## 1. Acceptance scenarios", ""]
for aid, title, pre, steps, exp in AT:
    ids = [x["id"] for x in R if aid in x["at"]]
    a += [f"### {aid}: {title}", "", f"**Given:** {pre}", "", "**When:**", ""] + [f"{i}. {s}" for i, s in enumerate(steps, 1)] + ["", f"**Then:** {exp}", "", f"**Covers:** {', '.join(ids)}", ""]
a += ["## 2. Criteria by requirement", ""]
for code, title in GROUPS:
    a += [f"### {code}: {title}", ""]
    for x in [q for q in R if q["group"] == code]:
        a += [f"#### {x['id']}: {x['title']}", "", f"Test `TC-{x['id']}` | {x['ver']} | {', '.join(x['at'])} | {status(x)}", ""]
        a += [f"- AC{i}: {c}" for i, c in enumerate(x["ac"], 1)] + [""]
a += ["## 3. Release gate", "",
      "A release candidate is accepted when every Must requirement passes or has a written exception approved by the product owner. No exception is allowed for NFR-SEC-001, NFR-SEC-002, FR-CIT-001, MLQ-004 or FR-DEL-002. Should requirements that fail are listed as known limitations.", ""]
(OUT / "acceptance-criteria.md").write_text("\n".join(a))

with open(OUT / "requirements-traceability-matrix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["requirement_id","title","priority","status","source","change_request","open_decision","feasibility_metric","design_path_proposed","test_case_id","acceptance_scenarios","verification_method","delivery_substage","supporting_substages","test_status"])
    for x in R:
        w.writerow([x["id"], x["title"], x["pri"], status(x), x["src"], x["cr"], x["dec"], x["metric"], MODULE[x["mod"]], "TC-" + x["id"], ";".join(x["at"]), x["ver"], primary(x), ";".join(SUPPORT[s] for s in x["also"].split()), "Not written"])
print(len(R), counts)
import views; views.write(OUT, srs)
