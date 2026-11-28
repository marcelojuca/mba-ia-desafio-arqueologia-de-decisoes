#!/usr/bin/env python3
"""Structural checks on docs/adrs/ADR-*.md, mirroring the course grader.

Usage: check-adrs.py <repo-dir> [--inventory]
"""
import pathlib
import re
import subprocess
import sys

repo = pathlib.Path(sys.argv[1])
adr_dir = repo / "docs" / "adrs"
errors = []
STATUSES = {"Proposed", "Accepted", "Rejected", "Deprecated", "Superseded"}
REL = re.compile(r"^\s*-\s*(supersedes|superseded by|amends|amended by|depends on|relates to)\s+\[(ADR-\d{3})\]\(([^)]+)\)", re.M)
MIRROR = {"supersedes": "superseded by", "superseded by": "supersedes", "amends": "amended by", "amended by": "amends"}

files = sorted(adr_dir.glob("ADR-*.md"))
if not 8 <= len(files) <= 16:
    errors.append(f"count {len(files)} not in 8..16")
nums = []
adrs = {}
for f in files:
    m = re.fullmatch(r"ADR-(\d{3})-[a-z0-9]+(-[a-z0-9]+)*\.md", f.name)
    if not m:
        errors.append(f"bad name {f.name}")
        continue
    nums.append(int(m.group(1)))
    adrs[f"ADR-{m.group(1)}"] = (f, f.read_text())
if nums != list(range(1, len(nums) + 1)):
    errors.append(f"numbering gap: {nums}")


def git_date(h):
    r = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%ad", "--date=short", h], capture_output=True, text=True)
    return r.stdout.strip()


prev = ""
rels = {}
for key, (f, t) in adrs.items():
    st = re.search(r"^- Status:\s*(\w+)", t, re.M)
    dt = re.search(r"^- Date:\s*(\d{4}-\d{2}-\d{2})\s*$", t, re.M)
    if not st or st.group(1) not in STATUSES:
        errors.append(f"{key}: bad status")
    if not dt:
        errors.append(f"{key}: bad date")
        continue
    d = dt.group(1)
    if d < prev:
        errors.append(f"{key}: date {d} before previous {prev}")
    prev = d
    for sec in ["## Context and Problem Statement", "## Considered Options", "## Decision Outcome", "### Positive", "### Negative"]:
        if sec not in t:
            errors.append(f"{key}: missing section '{sec}'")
    hashes = set(re.findall(r"`([0-9a-f]{7,40})`", t))
    if not hashes:
        errors.append(f"{key}: no commit hash")
    if not re.search(r"`[^` ]*/[^` ]*`|`[^` ]+\.(php|md|yml|json)`", t):
        errors.append(f"{key}: no path")
    source_dates = {git_date(h) for h in hashes} | set(re.findall(r"\b(\d{4}-\d{2}-\d{2})\b", t.split("## Evidence", 1)[-1]))
    if d not in source_dates:
        errors.append(f"{key}: date {d} not among cited source dates")
    rels[key] = [(r, target, link) for r, target, link in REL.findall(t)]
    for r, target, link in rels[key]:
        if not (adr_dir / link).is_file():
            errors.append(f"{key}: broken link {link}")
    if any(r == "superseded by" for r, _, _ in rels[key]) and st and st.group(1) != "Superseded":
        errors.append(f"{key}: superseded by another ADR but status {st.group(1)}")
    if "--inventory" in sys.argv:
        inv = (adr_dir / "_mapping" / "decision-inventory.md").read_text()
        for h in hashes:
            if h not in inv:
                errors.append(f"{key}: hash {h} not in inventory")

for key, lst in rels.items():
    for r, target, _ in lst:
        if r in MIRROR:
            back = [x for x in rels.get(target, []) if x[0] == MIRROR[r] and x[1] == key]
            if not back:
                errors.append(f"{key} {r} {target} but {target} lacks '{MIRROR[r]} {key}'")

if not any("## Needs Input" in t for _, t in adrs.values()):
    errors.append("no ADR with Needs Input")
if not any("## Divergence" in t for _, t in adrs.values()):
    errors.append("no ADR with a divergence")

print("\n".join(errors) if errors else f"adrs OK ({len(files)} files)")
sys.exit(1 if errors else 0)
