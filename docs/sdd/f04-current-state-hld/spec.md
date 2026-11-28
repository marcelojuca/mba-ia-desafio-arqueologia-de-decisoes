# Spec: F04 Current-State HLD

## Table of Contents

- [1. Technical Overview](#1-technical-overview)
- [2. Architecture Impact](#2-architecture-impact)
- [3. Technical Decisions](#3-technical-decisions)
- [4. Components](#4-components)
- [5. API Contracts](#5-api-contracts)
- [6. Data Model](#6-data-model)
- [7. Testing Strategy](#7-testing-strategy)

## 1. Technical Overview

**What:** `docs/HLD.md` describing Horalis at HEAD (`683762f` code) with the ten course sections.

**Why:** Agents and newcomers need a current picture; `docs/ARQUITETURA.md` (2019) is obsolete.

**Scope — Included:** runtime topology (dev compose + production per traces), components, request flows (panel, API, reminder), data model, interfaces, scalability, security, observability, risks. **Excluded:** LLD, C4 level 4.

[Back to Table of Contents](#table-of-contents)

## 2. Architecture Impact

Repo: `mba-ia-desafio-arqueologia-de-decisoes`. New file `docs/HLD.md` on `feat/f04-current-state-hld`.

[Back to Table of Contents](#table-of-contents)

## 3. Technical Decisions

1. Each fact cites a path at HEAD; production facts not in the repo cite the trace and say so.
2. Removed elements appear only in a short "No longer present" list with the removal commit, never in the current description.
3. Links go to Accepted ADRs; superseded ADRs appear only in the "No longer present" list.
4. Mermaid diagrams (renders on GitHub) for topology and flows.

[Back to Table of Contents](#table-of-contents)

## 4. Components

| File | Purpose |
|---|---|
| `docs/HLD.md` | the HLD |
| `docs/sdd/tools/check-hld.py` (sdd branch) | sections, compose services, removed terms, ADR links |

[Back to Table of Contents](#table-of-contents)

## 5. API Contracts

Documented inside the HLD "Public Interfaces" section from `routes/api.php`.

[Back to Table of Contents](#table-of-contents)

## 6. Data Model

Documented inside the HLD from `database/migrations/`.

[Back to Table of Contents](#table-of-contents)

## 7. Testing Strategy

`check-hld.py` and `check-evidence.sh` on `docs/HLD.md`.

[Back to Table of Contents](#table-of-contents)
