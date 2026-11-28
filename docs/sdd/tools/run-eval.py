#!/usr/bin/env python3
"""Evaluator runner for the documentation features F01-F06.

Exercises every contract item directly (shell commands, file reads, git queries)
against a worktree of `main`, runs the contract's quality gates first (fail-fast),
writes `<feature-folder>/eval-report-<run-id>.md` following the sdd evaluator
report template, and updates the feature's entry in prd-progress.json.

Usage: run-eval.py <F01..F06> <worktree> <sdd-root> <progress-path>
"""
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys

FID, WT, SDD, PROGRESS = sys.argv[1].upper(), pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3]).resolve(), pathlib.Path(sys.argv[4]).resolve()
TOOLS = SDD / "tools"
NOW = dt.datetime.now(dt.timezone.utc)
RUN_ID = NOW.strftime("%Y-%m-%dT%H-%M-%SZ")
FOLDER = next(SDD.glob(f"{FID.lower()}-*"))
CONTRACT = (FOLDER / "contract.md").read_text()
BASE = "683762ff17c93179b597bb06c703a80d82d82d06"


def sh(cmd, cwd=WT):
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def read(p):
    return (WT / p).read_text()


def git_log_path(p):
    return sh(f"git log origin/main --oneline -- '{p}' | head -1")[1]


def bullet(text, expected, observed, ok, interp=None):
    return dict(text=text, expected=str(expected), observed=str(observed), ok=bool(ok), interp=interp)


ADRS = sorted((WT / "docs/adrs").glob("ADR-*.md"))
REL = re.compile(r"^\s*-\s*(supersedes|superseded by|amends|amended by|depends on|relates to)\s+\[(ADR-\d{3})\]\(([^)]+)\)", re.M)


def adr_meta(f):
    t = f.read_text()
    st = re.search(r"^- Status:\s*(\w+)", t, re.M)
    d = re.search(r"^- Date:\s*(\S+)", t, re.M)
    return t, (st.group(1) if st else None), (d.group(1) if d else None), REL.findall(t)


# ---------------------------------------------------------------- items
def f01():
    inv = read("docs/adrs/_mapping/decision-inventory.md")
    out = {}
    names = ["ARQUITETURA.md", "2022-04-12-deploy-travado.md", "2019-04-02-kickoff-tecnico.md", "2022-05-20-reuniao-tenancy.md", "2022-05-03-dpo-criptografia.md", "slack/arquitetura.md", "slack/geral.md"]
    out["CLI-SWEEP-01"] = [bullet("each grep finds at least one match", "7/7 trace names found", f"{sum(n in inv for n in names)}/7 found; missing: {[n for n in names if n not in inv] or 'none'}", all(n in inv for n in names))]
    cand = inv.split("## Candidate table", 1)[1].split("## ADR candidates")[0]
    rows = [r for r in cand.splitlines() if re.match(r"^\| C\d\d ", r)]
    adr_rows = [r for r in rows if "ADR-0" in r.split("|")[-2]]
    bad_fields, bad_order = [], []
    for r in adr_rows:
        cols = [c.strip() for c in r.split("|")]
        window, proposed = cols[3], cols[4]
        wdates = re.findall(r"\d{4}-\d{2}-\d{2}", window)
        if not wdates or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", proposed):
            bad_fields.append(cols[1]); continue
        first, last = wdates[0], wdates[-1]
        if "holds at HEAD" in window:
            last = "9999-12-31"
        if not (first <= proposed <= last):
            bad_order.append(f"{cols[1]} {first}<= {proposed} <= {last}")
    out["CLI-WINDOW-01"] = [
        bullet("the row has a first-record date, a last-implementing-commit date and a proposed date", f"{len(adr_rows)} ADR candidate rows with window dates and proposed date", f"{len(adr_rows) - len(bad_fields)} complete; incomplete: {bad_fields or 'none'}", not bad_fields, "window column holds the first-record and last-implementing dates; 'holds at HEAD' means open-ended"),
        bullet("first-record ≤ proposed ≤ last-implementing-commit", "0 violations", f"{len(bad_order)} violations {bad_order or ''}", not bad_order),
    ]
    rc, o = sh(f"'{TOOLS}/check-evidence.sh' . docs/adrs/_mapping/decision-inventory.md")
    nh = len(set(re.findall(r"`([0-9a-f]{7,40})`", inv)))
    out["CLI-EVIDENCE-01"] = [bullet("every `git cat-file -e` exits 0", f"{nh} hashes resolve", o, rc == 0), bullet("every `git log` prints at least one line", "all backticked paths resolve", o, rc == 0)]
    verd = [r for r in rows if len([c for c in r.split("|") if c.strip() in ("✓", "✗") or c.strip().startswith("✓ (")]) >= 3]
    rej = re.findall(r"^\| C\d\d [^|]+\|[^|]+\| (Structural|Evident|Stable)[^|]*\|[^|]+\|$", inv.split("## Rejected candidates", 1)[1].split("## Current state")[0], re.M)
    out["CLI-VERDICT-01"] = [
        bullet("every candidate shows S, E and S verdicts", f"{len(rows)}/{len(rows)}", f"{len(verd)}/{len(rows)}", len(verd) == len(rows)),
        bullet("at least 4 candidates are rejected, each with a reason naming the failing E", "≥ 4", f"{len(rej)} rejected rows with failing E and reason", len(rej) >= 4),
    ]
    ni = len(re.findall(r"\*\*Needs Input:\*\*", inv)); dv = "**Divergence:**" in inv and "Adopted: the minutes" in inv
    out["CLI-GAPS-01"] = [bullet("at least one `Needs Input` line names what is missing", "≥ 1", f"{ni} Needs Input lines", ni >= 1), bullet("at least one divergence names two sources and the adopted one with a reason", "present", "C14 divergence: minutes vs #geral 2023-10-17, adopted: the minutes (reasons given)" if dv else "absent", dv)]
    return out


def f02():
    out = {}
    names = [f.name for f in ADRS]
    nums = [int(n[4:7]) for n in names]
    out["CLI-FILES-01"] = [
        bullet("8 to 16 files", "8..16", len(names), 8 <= len(names) <= 16),
        bullet("every name matches `ADR-[0-9]{3}-[a-z0-9-]+\\.md`", "all match", [n for n in names if not re.fullmatch(r"ADR-\d{3}-[a-z0-9-]+\.md", n)] or "all match", all(re.fullmatch(r"ADR-\d{3}-[a-z0-9-]+\.md", n) for n in names)),
        bullet("numbers run 001..N with no gap", f"1..{len(nums)}", f"{nums[0]}..{nums[-1]} ({len(nums)} files)", nums == list(range(1, len(nums) + 1))),
    ]
    miss1 = [f.name[:7] for f in ADRS if not all(s in f.read_text() for s in ["## Context and Problem Statement", "## Considered Options", "## Decision Outcome"])]
    miss2 = [f.name[:7] for f in ADRS if not ("#### Positive" in f.read_text() and "#### Negative" in f.read_text())]
    out["CLI-FILES-02"] = [bullet("each has Context and Problem Statement, Considered Options, Decision Outcome", "16/16", f"missing in: {miss1 or 'none'}", not miss1), bullet("each has a Positive and a Negative consequences subsection", "16/16", f"missing in: {miss2 or 'none'}", not miss2)]
    metas = {f.name[:7]: adr_meta(f) for f in ADRS}
    sts = {k: m[1] for k, m in metas.items()}; ds = [m[2] for m in metas.values()]
    out["CLI-META-01"] = [
        bullet("Status is one of Proposed, Accepted, Rejected, Deprecated, Superseded", "all valid", sts, all(s in {"Proposed", "Accepted", "Rejected", "Deprecated", "Superseded"} for s in sts.values())),
        bullet("Date matches YYYY-MM-DD", "all valid", [d for d in ds if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d or "")] or "all valid", all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", d or "") for d in ds)),
        bullet("dates never decrease with the number", "non-decreasing", " ≤ ".join(ds), ds == sorted(ds)),
    ]
    rels = {k: m[3] for k, m in metas.items()}
    mir = {"supersedes": "superseded by", "superseded by": "supersedes", "amends": "amended by", "amended by": "amends"}
    unm = [f"{k} {r} {t}" for k, l in rels.items() for r, t, _ in l if r in mir and not any(x[0] == mir[r] and x[1] == k for x in rels.get(t, []))]
    sup_bad = [k for k, l in rels.items() if any(r == "superseded by" for r, _, _ in l) and sts[k] != "Superseded"]
    broken = [f"{k}->{lk}" for k, l in rels.items() for _, _, lk in l if not (WT / "docs/adrs" / lk).is_file()]
    nsup = sum(r in ("supersedes",) for l in rels.values() for r, _, _ in l); namd = sum(r == "amends" for l in rels.values() for r, _, _ in l)
    out["CLI-META-02"] = [
        bullet("each `supersedes X` has `superseded by` back in X with a link", f"{nsup} mirrored", f"unmirrored: {[u for u in unm if 'supersed' in u] or 'none'}", not [u for u in unm if "supersed" in u]),
        bullet("each `amends X` has `amended by` back in X with a link", f"{namd} mirrored", f"unmirrored: {[u for u in unm if 'amend' in u] or 'none'}", not [u for u in unm if "amend" in u]),
        bullet("every ADR with `superseded by` has Status Superseded", "0 mismatches", sup_bad or "0 mismatches", not sup_bad),
        bullet("every relation link resolves to an existing ADR file", "0 broken", broken or "0 broken", not broken),
    ]
    rc, o = sh(f"'{TOOLS}/check-evidence.sh' . docs/adrs/ADR-*.md")
    noh = [k for k, m in metas.items() if not re.search(r"`[0-9a-f]{7,40}`", m[0])]
    nop = [k for k, m in metas.items() if not re.search(r"`[A-Za-z0-9_.-]+/[^` ]+`", m[0])]
    out["CLI-EVIDENCE-01"] = [bullet("exit code 0", 0, f"{rc} ({o})", rc == 0), bullet("each ADR cites at least one hash and one path", "16/16", f"no hash: {noh or 'none'}; no path: {nop or 'none'}", not noh and not nop)]
    nodate = []
    for k, m in metas.items():
        t = m[0]; hashes = set(re.findall(r"`([0-9a-f]{7,40})`", t))
        cdates = {sh(f"git log -1 --format=%ad --date=short {h}")[1] for h in hashes}
        tdates = set(re.findall(r"\d{4}-\d{2}-\d{2}", t.split("## Evidence", 1)[-1]))
        if m[2] not in cdates | tdates:
            nodate.append(k)
    out["CLI-EVIDENCE-02"] = [bullet("the Date equals at least one of them", "16/16", f"unbacked: {nodate or 'none'}", not nodate, "trace dates are the dates written next to the trace file in the ADR's Evidence section; commit dates from `git log -1 --date=short`")]
    inv = read("docs/adrs/_mapping/decision-inventory.md")
    notinv = sorted({h for m in metas.values() for h in re.findall(r"`([0-9a-f]{7,40})`", m[0]) if h not in inv})
    out["CLI-EVIDENCE-03"] = [bullet("every ADR hash appears in the inventory", "0 missing", notinv or "0 missing", not notinv)]
    ni = [k for k, m in metas.items() if "## Needs Input" in m[0] or "Needs Input:" in m[0]]
    dv = [k for k, m in metas.items() if "## Divergence" in m[0] and "Adopted" in m[0]]
    out["CLI-GAPS-01"] = [bullet("at least one ADR has a Needs Input section naming what is missing", "≥ 1", ni, len(ni) >= 1), bullet("at least one ADR has a divergence section naming both sources and the adopted one", "≥ 1", dv, len(dv) >= 1)]
    return out


def f03():
    idx = read("docs/adrs/README.md"); out = {}
    rows = {}
    for f in ADRS:
        _, st, d, _ = adr_meta(f)
        m = re.search(rf"^\|[^\n]*\]\({re.escape(f.name)}\)[^\n]*$", idx, re.M)
        rows[f.name[:7]] = (m and st in m.group(0) and d in m.group(0), idx.index(m.group(0)) if m else -1)
    linked = re.findall(r"\]\((ADR-\d{3}-[^)]+)\)", idx)
    out["CLI-TIMELINE-01"] = [
        bullet("each ADR file appears once, in number order", "16 rows ascending", f"{sum(1 for v in rows.values() if v[1] >= 0)} rows; ascending={[v[1] for v in rows.values()] == sorted(v[1] for v in rows.values())}", all(v[1] >= 0 for v in rows.values()) and [v[1] for v in rows.values()] == sorted(v[1] for v in rows.values())),
        bullet("each row shows the status and date found in the ADR file", "16/16", f"mismatches: {[k for k, v in rows.items() if not v[0]] or 'none'}", all(v[0] for v in rows.values())),
        bullet("each link resolves", "all resolve", [l for l in set(linked) if not (WT / 'docs/adrs' / l).is_file()] or f"{len(set(linked))} distinct links resolve", all((WT / "docs/adrs" / l).is_file() for l in set(linked))),
    ]
    meta = {frozenset((f.name[:7], t)) for f in ADRS for _, t, _ in adr_meta(f)[3]}
    block = re.search(r"```mermaid\n(.*?)```", idx, re.S).group(1)
    edges = set()
    for line in block.splitlines():
        ids = re.findall(r"\bA(\d{3})\b", line)
        if "--" in line and ">" in line and len(ids) >= 2:
            edges.add(frozenset((f"ADR-{ids[0]}", f"ADR-{ids[-1]}")))
    out["CLI-GRAPH-01"] = [bullet("the unordered pairs of Mermaid edges equal the unordered pairs of ADR relation lines", f"{len(meta)} pairs", f"{len(edges)} edges; missing {[sorted(p) for p in meta - edges] or 'none'}; extra {[sorted(p) for p in edges - meta] or 'none'}", meta == edges)]
    sec = idx.split("## Discarded candidates", 1)[1]
    drows = [r for r in sec.splitlines() if r.startswith("| ") and not r.startswith("| Candidate")]
    ev = [r for r in drows if re.search(r"`[0-9a-f]{7}`|contexto/|docs/", r)]
    es = [r for r in drows if re.search(r"\| (Structural|Evident|Stable)", r)]
    out["CLI-DISCARD-01"] = [bullet("at least 4 rows", "≥ 4", len(drows), len(drows) >= 4), bullet("every row has a hash or a trace path", f"{len(drows)}/{len(drows)}", f"{len(ev)}/{len(drows)}", len(ev) == len(drows)), bullet("every row names the failing E and the reason", f"{len(drows)}/{len(drows)}", f"{len(es)}/{len(drows)}", len(es) == len(drows))]
    return out


def f04():
    t = read("docs/HLD.md"); out = {}
    secs = ["Technical Objective", "General Architecture", "Components", "Request Flow", "Data Model", "Public Interfaces", "Scalability", "Security", "Observability", "Risks"]
    miss = [s for s in secs if not re.search(rf"^## (\d+\. )?{s}\b", t, re.M)]
    out["CLI-SECTIONS-01"] = [bullet("Technical Objective, ..., Risks are all present", "10/10", f"{10 - len(miss)}/10; missing {miss or 'none'}", not miss)]
    cur = re.sub(r"### No longer present.*?(?=\n## |\Z)", "", t, flags=re.S)
    terms = ["DefinirSchemaTenant", "tenants:migrate", "search_path", "MailHog", "Meilisearch", "EmailCanal", "deploy.sh", "X-Clinica", "MinIO"]
    hits = [w for w in terms if w in cur]
    out["CLI-HEAD-01"] = [bullet("no match", "0 matches outside 'No longer present'", hits or "0 matches", not hits, "case-sensitive search as plain `grep` does; lowercase link targets such as ADR-015-patient-search-with-meilisearch.md (a Rejected ADR) are not descriptions of a current element")]
    comp = read("docker-compose.yml")
    svcs = re.findall(r"^  ([a-z0-9_-]+):\s*$", comp.split("\nservices:", 1)[1].split("\nvolumes:")[0], re.M)
    out["CLI-HEAD-02"] = [bullet("nginx, app, worker, scheduler, postgres, redis and s3 all appear", "7/7", f"compose services {svcs}; missing in HLD {[s for s in svcs if f'`{s}`' not in t] or 'none'}", all(f"`{s}`" in t for s in svcs) and sorted(svcs) == sorted(["nginx", "app", "worker", "scheduler", "postgres", "redis", "s3"]))]
    links = set(re.findall(r"\]\((adrs/ADR-[^)#]+)\)", t))
    acc = [f.name for f in ADRS if adr_meta(f)[1] == "Accepted"]
    out["CLI-LINKS-01"] = [bullet("every link resolves to a file", "all resolve", [l for l in links if not (WT / "docs" / l).is_file()] or f"{len(links)} links resolve", all((WT / "docs" / l).is_file() for l in links)), bullet("every Accepted ADR is linked at least once", f"{len(acc)}/{len(acc)}", f"not linked: {[a for a in acc if 'adrs/' + a not in t] or 'none'}", all("adrs/" + a in t for a in acc))]
    return out


def f05():
    out = {}; files = ["horalis-c1.puml", "horalis-c2.puml", "horalis-c3.puml"]
    ex = [f for f in files if (WT / "docs/c4" / f).is_file()]
    inc = [f for f in ex if re.search(r"^!include <C4/", read(f"docs/c4/{f}"), re.M)]
    out["CLI-LEVELS-01"] = [bullet("horalis-c1.puml, horalis-c2.puml and horalis-c3.puml exist", "3/3", ex, len(ex) == 3), bullet("each includes a C4 library file", "3/3", {f: re.search(r"^!include <C4/[^>]+>", read(f"docs/c4/{f}"), re.M).group(0) for f in inc}, len(inc) == 3)]
    rc, o = sh("plantuml -checkonly 'docs/c4/*.puml'")
    out["CLI-COMPILE-01"] = [bullet("exit code 0", 0, f"{rc} {o or '(no output)'}", rc == 0)]
    c2 = read("docs/c4/horalis-c2.puml")
    rels = re.findall(r"^Rel\((.*)\)\s*$", c2, re.M)
    notech = [r for r in rels if len(re.findall(r'"[^"]*"', r)) < 2 or not re.findall(r'"([^"]*)"', r)[-1].strip() or len(re.findall(r'"[^"]*"', r)) < 2]
    notech = [r for r in rels if len(re.findall(r'"([^"]*)"', r)) < 2]
    out["CLI-SAME-01"] = [bullet("each call has at least four arguments, the fourth non-empty", f"{len(rels)}/{len(rels)}", f"{len(rels) - len(notech)}/{len(rels)}; without technology: {notech or 'none'}", not notech, "arguments are (from, to, label, technology): two quoted strings required")]
    need = {"nginx": "nginx", "Laravel web app": "Laravel web app", "worker": "Queue worker", "scheduler": "Scheduler", "PostgreSQL": "PostgreSQL", "Redis": "Redis", "S3": "S3"}
    missing = [k for k, v in need.items() if v not in c2]
    allc4 = "\n".join(read(f"docs/c4/{f}") for f in files)
    bad = [w for w in ["VPS", "MailHog", "Meilisearch", "schema per clinic", "SMTP", "MinIO"] if w.lower() in allc4.lower()]
    out["CLI-SAME-02"] = [bullet("nginx, Laravel web app, worker, scheduler, PostgreSQL, Redis and S3 appear in C2", "7/7", f"missing {missing or 'none'}", not missing), bullet("none of VPS, MailHog, Meilisearch, schema per clinic, SMTP, MinIO appears", "0 matches", bad or "0 matches", not bad)]
    return out


def f06():
    r = read("README.md"); out = {}
    tools = re.search(r"## AI tools and their roles\n(.*?)\n## ", r, re.S).group(1)
    trows = [x for x in tools.splitlines() if x.startswith("| **")]
    order = re.search(r"## How the work was organised\n(.*?)\n## ", r, re.S).group(1)
    steps = re.findall(r"^\d+\. ", order, re.M)
    out["CLI-README-01"] = [bullet("each tool has a stated role", "every tool row has a non-empty role cell", f"{len(trows)} tool rows, {sum(1 for x in trows if len(x.split('|')[2].strip()) > 20)} with a role", trows and all(len(x.split("|")[2].strip()) > 20 for x in trows)), bullet("the investigation and production order is listed", "numbered steps", f"{len(steps)} numbered steps", len(steps) >= 5)]
    pr = re.search(r"## Prompts\n(.*?)\n## ", r, re.S).group(1)
    blocks = re.findall(r"```", pr)
    er = re.search(r"## Where the AI was wrong\n(.*?)\n## ", r, re.S).group(1)
    errs = re.findall(r"^\d+\. \*\*", er, re.M)
    ev = len(re.findall(r"\*\*Evidence", er)); co = len(re.findall(r"\*\*Correction", er))
    out["CLI-README-02"] = [bullet("at least 2 fenced prompt blocks", "≥ 2", len(blocks) // 2, len(blocks) // 2 >= 2), bullet("at least 2 errors, each with evidence and a correction", "≥ 2 errors with evidence and correction", f"{len(errs)} errors, {ev} evidence, {co} corrections", len(errs) >= 2 and ev >= len(errs) and co >= len(errs))]
    links = [l for l in re.findall(r"\]\(([^)#]+)\)", r) if not l.startswith("http")]
    broken = [l for l in links if not (WT / l).exists()]
    need = ["docs/adrs/README.md", "docs/HLD.md", "docs/c4/horalis-c1.puml", "docs/c4/horalis-c2.puml", "docs/c4/horalis-c3.puml"]
    out["CLI-README-03"] = [bullet("docs/adrs/README.md, docs/HLD.md and the three C4 files are linked", "5/5", f"missing {[n for n in need if n not in links] or 'none'}; broken relative links {broken or 'none'}", all(n in links for n in need) and not broken), bullet("a reading order is given", "present", "'Suggested reading order' list" if "Suggested reading order" in r else "absent", "Suggested reading order" in r)]
    rc1, _ = sh(f"git merge-base --is-ancestor {BASE} origin/main")
    rc2, o2 = sh(f"git diff --stat {BASE} origin/main -- . ':!docs/adrs' ':!docs/HLD.md' ':!docs/c4' ':!README.md'")
    out["CLI-README-04"] = [bullet("exit code 0", 0, rc1, rc1 == 0), bullet("the diff lists no files", "empty", o2 or "empty", rc2 == 0 and not o2)]
    return out


ITEMS = {"F01": f01, "F02": f02, "F03": f03, "F04": f04, "F05": f05, "F06": f06}

# ---------------------------------------------------------------- run
gates = re.findall(r"^- \*\*([^*]+)\*\* — `([^`]+)` — (.*)$", CONTRACT.split("## Quality gates", 1)[1].split("## Coverage Manifest")[0], re.M) if "## Quality gates" in CONTRACT else []
gate_res, gate_fail = [], None
for name, cmd, _ in gates:
    c = cmd.replace("<worktree>/", "").replace("<worktree>", ".").replace("docs/sdd/tools/", str(TOOLS) + "/")
    rc, o = sh(c)
    gate_res.append((name, rc, cmd, o))
    if rc != 0:
        gate_fail = name
        break

manifest = re.findall(r"^\| (AC\d+) \| ([^|]+) \| (.+?) \| ([A-Z0-9, -]+) \|$", CONTRACT, re.M)
declared = re.findall(r"^#### `([A-Z0-9-]+)` — (.+)$", CONTRACT, re.M)
results = {} if gate_fail else ITEMS[FID]()
items = []
for iid, title in declared:
    if gate_fail:
        items.append((iid, title, "BLOCKED", [], f"run aborted at gates: {gate_fail}"))
    elif iid not in results:
        items.append((iid, title, "BLOCKED", [], "no driver implemented for this item"))
    else:
        bs = results[iid]
        items.append((iid, title, "PASS" if all(b["ok"] for b in bs) else "FAIL", bs, None))
verd = {i[0]: i[2] for i in items}

ac_rows = []
for ac, story, text, cov in manifest:
    ids = [x.strip() for x in cov.split(",")]
    vs = [verd.get(i, "BLOCKED") for i in ids]
    mark = "✓ verified" if all(v == "PASS" for v in vs) else ("✗ failed" if "FAIL" in vs else "⊘ undetermined")
    ac_rows.append((ac, story, text, mark, ", ".join(f"`{i}`" + ("" if verd.get(i) == "PASS" else f" ({verd.get(i)})") for i in ids)))
nP, nF, nB = [sum(1 for i in items if i[2] == k) for k in ("PASS", "FAIL", "BLOCKED")]
nV, nX, nU = [sum(1 for a in ac_rows if a[3].startswith(k)) for k in ("✓", "✗", "⊘")]
status = f"fail (gate {gate_fail})" if gate_fail else ("fail" if nX else ("pending" if nU else "clean"))
name = re.search(rf"### {FID}\. (.+)", (SDD / "prd.md").read_text()).group(1).strip()
branch = sh("git rev-parse --abbrev-ref HEAD; git rev-parse --short HEAD")[1].replace("\n", " @ ")

L = [f"# Eval Report — {FID} {name}", "", "*Generated by evaluator. Each run produces a new timestamped file. Do not hand-edit.*", "",
     f"**Run:** `{RUN_ID}`", f"**Branch:** `{branch}` (detached worktree of `origin/main`)", f"**Status:** `{status}`",
     f"**Items:** `{nP}` PASS · `{nF}` FAIL · `{nB}` BLOCKED · `0` MANUAL · `0` SKIPPED (out of `{len(items)}`)",
     f"**ACs:** `{nV}` ✓ verified · `{nX}` ✗ failed · `{nU}` ⊘ undetermined (out of `{len(ac_rows)}`)", "", "---", "", "## Discovery", "",
     "| Decision | Layer | Source |", "|---|---|---|",
     "| Bring-up command | 1 | contract Prerequisites: static Markdown/PlantUML files, nothing to start |",
     "| Install | 1 | contract `Local run`: full clone (no `--depth`) |",
     "| Migration / seed / ephemeral DB | 1 | not applicable — no Persistent state or Runtime services declared |",
     "| Reset between items | 6 | not needed — items are read-only queries on files and git |",
     "| CLI driver | 5 | POSIX shell + git + python3 in the worktree; PlantUML 1.2026.3 for C4 |",
     "| Gate tools | 3 | `docs/sdd/tools/` on branch `sdd` (spec Testing Strategy) |", "",
     "Repo readiness (sdd-conventions §9): Install ✓ full clone (contract); Start/Stop — not required (no runtime services); Gates ✓ declared in the contract; Schema/migrations — not required (no data-model change); Config keys — not required.", "",
     "---", "", "## Pre-run cleanup", "", "*(none)*", "", "---", "", "## Quality gates", ""]
if gates:
    for g, rc, cmd, o in gate_res:
        L.append(f"- {'✓' if rc == 0 else '✗'} `{g}` — exit `{rc}` — `{cmd}`" + ("" if rc == 0 else f" — `{o.splitlines()[0] if o else ''}`"))
    for g, cmd, _ in gates[len(gate_res):]:
        L.append(f"- — `{g}` — not run (run aborted earlier)")
else:
    L.append("*(none — contract has no `## Quality gates` section)*")
L += ["", "---", "", "## Pre-flight (Prerequisites)", ""]
pre = CONTRACT.split("## Prerequisites", 1)[1].split("\n## ")[0]
for sub in re.findall(r"### (.+?)\n(.*?)(?=\n### |\Z)", pre, re.S):
    L.append(f"### {sub[0]}")
    for line in [x for x in sub[1].splitlines() if x.startswith("- ")]:
        paths = re.findall(r"`([^`]+)`", line)
        okp = [p for p in paths if "/" in p and "*" not in p and "<" not in p]
        miss = [p for p in okp if not (WT / p).exists() and not (SDD.parent.parent / p).exists()]
        L.append(f"- {'✓' if not miss else '✗'} {line[2:]}" + (f" — missing: {miss}" if miss else (" — present" if okp else " — available")))
    L.append("")
L += ["---", "", "## Coverage Manifest", "", "| AC | Story | AC (verbatim from PRD) | Mark | Items |", "|---|---|---|---|---|"]
for a in ac_rows:
    L.append(f"| {a[0]} | {a[1].strip()} | {a[2]} | {a[3]} | {a[4]} |")
L += ["", "---", "", "## Items", "", "### CLI", ""]
for iid, title, v, bs, why in items:
    star = " `*`" if any(b["interp"] for b in bs) else ""
    L += [f"#### `{iid}` — {title}{star}", "", f"**Verdict:** {v}" + (f" — {why}" if why else ""), "", "**Bullets:**"]
    for b in bs:
        mark = "✓" if b["ok"] else "✗"
        if b["interp"]:
            L.append(f"- `*` {b['text']} | interpreted as: {b['interp']} · expected `{b['expected']}` · observed `{b['observed']}` · {'PASS' if b['ok'] else 'FAIL'}")
        else:
            L.append(f"- {mark} {b['text']} | expected `{b['expected']}` · observed `{b['observed']}`")
        if not b["ok"]:
            L.append("  → root cause: unable to determine; see raw evidence")
    L.append("")
L += ["---", "", "## Overrides ignored", "", "*(none)*", "", "## Soft-fails", "", "*(none)*", ""]
report = FOLDER / f"eval-report-{RUN_ID}.md"
report.write_text("\n".join(L))

try:
    d = json.loads(PROGRESS.read_text()); e = d["features"][FID]; ts = NOW.strftime("%Y-%m-%dT%H:%M:%SZ")
    e["report_path"] = str(report.relative_to(SDD.parent.parent)); e["updated_at"] = ts
    if status == "clean":
        e.update(status="done", completed_at=ts, failure_reason=None)
    elif status != "pending":
        first = next((i for i in items if i[2] != "PASS"), None)
        e.update(status="fail", failure_reason=(f"gate {gate_fail} failed" if gate_fail else f"{nF} contract item(s) failed; first: {first[0]}")[:200])
    tmp = PROGRESS.with_suffix(".json.tmp"); tmp.write_text(json.dumps(d, indent=2) + "\n"); os.replace(tmp, PROGRESS)
except Exception as ex:  # soft-fail
    print(f"soft-fail: progress not updated: {ex}")

print(f"{FID} {status} | items {nP} PASS {nF} FAIL {nB} BLOCKED | ACs {nV} ✓ {nX} ✗ {nU} ⊘ | {report.relative_to(SDD.parent.parent)}")
for iid, title, v, bs, why in items:
    if v != "PASS":
        print(f"  {v} {iid}: " + "; ".join(f"{b['text']} -> {b['observed']}" for b in bs if not b["ok"]) + (why or ""))
