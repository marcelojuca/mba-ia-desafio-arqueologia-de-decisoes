#!/usr/bin/env python3
"""Check docs/adrs/README.md against the ADR files. Usage: check-index.py <repo-dir>"""
import pathlib
import re
import sys

repo = pathlib.Path(sys.argv[1])
d = repo / "docs" / "adrs"
idx = (d / "README.md").read_text()
errors = []
REL = re.compile(r"^\s*-\s*(supersedes|superseded by|amends|amended by|depends on|relates to)\s+\[(ADR-\d{3})\]", re.M)

meta_pairs = set()
order = []
for f in sorted(d.glob("ADR-*.md")):
    key = f.name[:7]
    t = f.read_text()
    status = re.search(r"^- Status:\s*(\w+)", t, re.M).group(1)
    date = re.search(r"^- Date:\s*(\S+)", t, re.M).group(1)
    row = re.search(rf"^\|[^\n]*\]\({re.escape(f.name)}\)[^\n]*$", idx, re.M)
    if not row:
        errors.append(f"{key}: no row linking {f.name}")
    else:
        if status not in row.group(0) or date not in row.group(0):
            errors.append(f"{key}: row lacks status {status} or date {date}")
        order.append(idx.index(row.group(0)))
    for _, target in REL.findall(t):
        meta_pairs.add(frozenset((key, target)))
if order != sorted(order):
    errors.append("timeline rows not in number order")

m = re.search(r"```mermaid\n(.*?)```", idx, re.S)
if not m:
    errors.append("no mermaid block")
else:
    edges = set()
    for line in m.group(1).splitlines():
        if "--" in line and ">" in line:
            ids = re.findall(r"\bA(\d{3})\b", line)
            if len(ids) >= 2:
                edges.add(frozenset((f"ADR-{ids[0]}", f"ADR-{ids[-1]}")))
    for p in meta_pairs - edges:
        errors.append(f"metadata pair missing in graph: {sorted(p)}")
    for p in edges - meta_pairs:
        errors.append(f"graph edge without metadata: {sorted(p)}")

disc = idx.split("## Discarded candidates", 1)
rows = [r for r in disc[1].splitlines() if r.startswith("| ") and not r.startswith("| Candidate") and not r.startswith("|---")] if len(disc) == 2 else []
if len(rows) < 4:
    errors.append(f"only {len(rows)} discarded rows")
for r in rows:
    if not re.search(r"`[0-9a-f]{7}`|contexto/|docs/", r):
        errors.append(f"discarded row without evidence: {r[:60]}")

print("\n".join(errors) if errors else f"index OK ({len(meta_pairs)} relation pairs, {len(rows)} discarded)")
sys.exit(1 if errors else 0)
