import re, csv, pathlib, collections
D = pathlib.Path(__file__).resolve().parents[2] / "docs" / "02_srs"
srs = (D/"SRS.md").read_text(); ac = (D/"acceptance-criteria.md").read_text()
rows = list(csv.DictReader(open(D/"requirements-traceability-matrix.csv", encoding="utf-8")))
ids = [r["requirement_id"] for r in rows]
fail = []
def check(name, bad):
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else f": {bad}"))
    if bad: fail.append(name)
pat = r"(?:FR-[A-Z]+|NFR-[A-Z]+|DR|API|MLQ)-\d{3}"
check("unique IDs", [i for i,c in collections.Counter(ids).items() if c>1])
check("ID format", [i for i in ids if not re.fullmatch(pat,i)])
srs_def = re.findall(rf"^\| ({pat}) \|", srs, re.M)
ac_def = re.findall(rf"^#### ({pat}):", ac, re.M)
check("SRS definitions == CSV (each once)", sorted(set(srs_def)^set(ids)) + [i for i,c in collections.Counter(srs_def).items() if c>1])
check("criteria headings == CSV", sorted(set(ac_def)^set(ids)))
check("numbering contiguous", [g for g,n in collections.Counter(i.rsplit('-',1)[0] for i in ids).items() if sorted(int(i[-3:]) for i in ids if i.rsplit('-',1)[0]==g)!=list(range(1,n+1))])
blocks = re.split(r"^#### ", ac, flags=re.M)[1:]
check("every requirement has a criterion", [b.split(":")[0] for b in blocks if "- AC1:" not in b])
check("no empty CSV mandatory cells", [r["requirement_id"] for r in rows if any(not r[k] for k in ["title","priority","status","source","design_path_proposed","test_case_id","acceptance_scenarios","verification_method","delivery_substage","test_status"])])
refs = set(re.findall(pat, srs+ac))
check("no reference to an undefined ID", sorted(refs-set(ids)))
# journey ranges
bad=[]
for g,a,b in re.findall(r"((?:FR-[A-Z]+))-(\d{3}) to (\d{3})", srs):
    bad += [f"{g}-{n:03d}" for n in range(int(a),int(b)+1) if f"{g}-{n:03d}" not in ids]
check("ID ranges resolve", bad)
ats = set(re.findall(r"^### (AT-\d\d):", ac, re.M))
used = {a for r in rows for a in r["acceptance_scenarios"].split(";")}
check("scenarios defined and used", sorted(ats^used))
for pre, n, w in [("CR",11,3),("D",15,2)]:
    allr = set(re.findall(rf"\b{pre}-\d{{{w}}}\b", srs+ac+open(D/"requirements-traceability-matrix.csv").read()))
    exp = {f"{pre}-{i:0{w}d}" for i in range(1,n+1)}
    check(f"{pre} references defined", sorted(allr-exp))
check("every CR has a requirement", [f"CR-{i:03d}" for i in range(1,12) if not any(r["change_request"]==f"CR-{i:03d}" for r in rows)])
check("CR source implies Proposed status", [r["requirement_id"] for r in rows if r["change_request"] and not r["status"].startswith("Proposed")])
check("S01-S15 covered", [f"S{i:02d}" for i in range(1,16) if not any(r["feasibility_metric"]==f"S{i:02d}" for r in rows)])
bad=[]
for s, cell in re.findall(r"\| (S\d\d) \| ([^|]+?) (?=\|)", srs):
    want=set()
    for part in cell.split(", "):
        m=re.fullmatch(rf"(FR-[A-Z]+)-(\d{{3}}) to (\d{{3}})",part)
        want |= {f"{m[1]}-{n:03d}" for n in range(int(m[2]),int(m[3])+1)} if m else {part}
    have={r["requirement_id"] for r in rows if r["feasibility_metric"]==s}
    if not want<=have: bad.append((s,sorted(want-have)))
check("SRS metric table agrees with CSV", bad)
journeyed=set()
for line in re.findall(r"^\| J\d\d \|.*$", srs, re.M):
    cell=line.split("|")[-2]
    check_ids = re.findall(r"(FR-[A-Z]+)-(\d{3})(?: to (\d{3}))?", cell)
    for g,a,b in check_ids: journeyed |= {f"{g}-{n:03d}" for n in range(int(a),int(b or a)+1)}
print("INFO FR not named in a journey:", sorted(i for i in ids if i.startswith("FR-") and i not in journeyed))
# error codes
table = srs.split("### 8.3")[1].split("### 8.4")[0] + srs.split("### 8.4")[1].split("## 9.")[0]
codes = set(re.findall(r"\b[A-Z]+(?:_[A-Z]+)+\b", ac)) - {"WORKS_FOR","PART_OF","LOCATED_IN","RELATED_TO"}
check("error codes in criteria are listed in API section", sorted(c for c in codes if c not in table))
vague = r"\b(fast|quickly|secure|securely|scalable|robust|user-friendly|efficient|efficiently|appropriate|reasonable|adequate|sufficiently|seamless|intuitive|etc)\b"
hits=[]
for name, text in [("SRS",srs),("AC",ac)]:
    for n,l in enumerate(text.split("\n"),1):
        if re.search(vague,l,re.I): hits.append((name,n,re.search(vague,l,re.I)[0]))
print("INFO vague-word hits:", hits)
bad=[]
for name,text in [("SRS",srs),("AC",ac)]:
    n=None
    for i,l in enumerate(text.split("\n"),1):
        if l.startswith("|"):
            c=l.count("|")
            if n is None: n=c
            elif c!=n: bad.append((name,i))
        else: n=None
check("markdown tables consistent", bad)
check("relative links resolve", [m for m in re.findall(r"\]\(((?!http)[^)]+)\)", srs+ac) if not (D/m).exists()])
for k in ["delivery_substage","priority","status"]:
    print("INFO", k, dict(collections.Counter(r[k].split(";")[0] if k!="status" else r[k].split(" ")[0] for r in rows)))
print("rows", len(rows), "| failures", len(fail))
raise SystemExit(1 if fail else 0)
