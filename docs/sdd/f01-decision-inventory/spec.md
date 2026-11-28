# Spec: F01 Decision Inventory

## Table of Contents

- [1. Technical Overview](#1-technical-overview)
- [2. Architecture Impact](#2-architecture-impact)
- [3. Technical Decisions](#3-technical-decisions)
- [4. Components](#4-components)
- [5. API Contracts](#5-api-contracts)
- [6. Data Model](#6-data-model)
- [7. Testing Strategy](#7-testing-strategy)

## 1. Technical Overview

**What:** One Markdown file, `docs/adrs/_mapping/decision-inventory.md`, that lists every candidate architectural decision found in the Horalis sources, with evidence, decision window, 3 Es verdict, missing motives and source divergences, plus a current-state block describing HEAD.

**Why:** F02–F05 must only state what this inventory proves. Building it first separates the investigation (what the sources say) from the writing (how the ADR reads), and gives every later artifact one checked list of hashes, paths and dates.

**Scope — Included:**

- Sweep of `git log --reverse` on `main` (163 commits up to `683762f`), the 7 trace files, and the code paths each candidate touches.
- Output contract (Provides): candidate table + per-candidate section; current-state block with removed elements and their removal commits.

**Scope — Excluded:** writing ADR prose (F02); HLD/C4 prose (F04/F05).

[Back to Table of Contents](#table-of-contents)

## 2. Architecture Impact

Repo: `mba-ia-desafio-arqueologia-de-decisoes` (single-repo). Only new file: `docs/adrs/_mapping/decision-inventory.md` on a feature branch from `origin/main`.

```mermaid
graph LR
  G["git log / git show"] --> I["decision-inventory.md"]
  T["traces: docs/ARQUITETURA.md, docs/postmortems/, contexto/"] --> I
  C["code at HEAD: docker-compose.yml, config/, routes/, app/"] --> I
  I --> F02["F02 ADRs"]
  I --> F03["F03 Index"]
  I --> F04["F04 HLD"]
```

[Back to Table of Contents](#table-of-contents)

## 3. Technical Decisions

1. **Location `docs/adrs/_mapping/`.** The brief allows intermediate artifacts in `docs/adrs/`; a subfolder keeps them from matching `docs/adrs/ADR-*.md`.
2. **Short hashes of 7 characters** as printed by `git log --oneline`; each is unique in the repo, so `git cat-file -e` resolves it.
3. **Decision date rule.** The date is the earliest cited source that records the decision being taken (meeting minute, Slack decision message, or first implementing commit when no discussion exists). It must lie in the window [first record, last implementing commit].
4. **3 Es.** Structural (changes structure/boundaries/technology of the system), Evident (sources show it was a deliberate choice), Stable (still governs or governed the system for a meaningful period; a rejected experiment is stable as a rejection). A candidate needs all three to become an ADR.

**Assumptions (Auto-Accept):** no quality gates exist in the repo for docs; verification uses shell commands in the contract.

[Back to Table of Contents](#table-of-contents)

## 4. Components

| File | Purpose |
|---|---|
| `docs/adrs/_mapping/decision-inventory.md` | Sources read, candidate table, per-candidate detail, current-state block |

Sections of the file: Sources read; Candidate table (`ID`, decision, date, window, verdict, proposed ADR); ADR candidates (motives found with source, `Needs Input`, divergences, relations, hashes, paths); Rejected candidates (evidence, 3 Es); Current state at HEAD (containers, external systems, components, removed elements with removal commit).

[Back to Table of Contents](#table-of-contents)

## 5. API Contracts

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 6. Data Model

Not applicable (no schema; no migrations).

[Back to Table of Contents](#table-of-contents)

## 7. Testing Strategy

Shell checks: every 7-hex token in the file passes `git cat-file -e`; every backticked path containing `/` returns non-empty `git log main --oneline -- <path>`; trace file names all present.

[Back to Table of Contents](#table-of-contents)
