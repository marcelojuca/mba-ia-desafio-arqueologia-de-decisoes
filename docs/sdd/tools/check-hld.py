#!/usr/bin/env python3
"""Check docs/HLD.md. Usage: check-hld.py <repo-dir>"""
import pathlib, re, sys
repo = pathlib.Path(sys.argv[1]); t = (repo / "docs" / "HLD.md").read_text(); errors = []
for s in ["Technical Objective", "General Architecture", "Components", "Request Flow", "Data Model", "Public Interfaces", "Scalability", "Security", "Observability", "Risks"]:
    if not re.search(rf"^## (\d+\. )?{s}\b", t, re.M): errors.append(f"missing section {s}")
current = re.sub(r"### No longer present.*?(?=\n## |\Z)", "", t, flags=re.S)
for w in ["DefinirSchemaTenant", "tenants:migrate", "search_path", "MailHog", "mailhog", "Meilisearch", "EmailCanal", "deploy.sh", "X-Clinica", "MinIO", "minio"]:
    if w in current: errors.append(f"removed element '{w}' outside the 'No longer present' list")
compose = (repo / "docker-compose.yml").read_text()
svcs = re.findall(r"^  ([a-z0-9_-]+):\s*$", compose.split("\nservices:", 1)[1].split("\nvolumes:")[0], re.M)
for s in svcs:
    if not re.search(rf"`{s}`", t): errors.append(f"compose service {s} not mentioned")
for l in set(re.findall(r"\]\((adrs/ADR-[^)#]+)", t)):
    if not (repo / "docs" / l).is_file(): errors.append(f"broken link {l}")
for f in (repo / "docs" / "adrs").glob("ADR-*.md"):
    if re.search(r"^- Status:\s*Accepted", f.read_text(), re.M) and f"adrs/{f.name}" not in t: errors.append(f"Accepted {f.name} not linked")
print("\n".join(errors) if errors else f"hld OK (services: {', '.join(svcs)})"); sys.exit(1 if errors else 0)
