# Spec: F03 ADR Index

## Table of Contents

- [1. Technical Overview](#1-technical-overview)
- [2. Architecture Impact](#2-architecture-impact)
- [3. Technical Decisions](#3-technical-decisions)
- [4. Components](#4-components)
- [5. API Contracts](#5-api-contracts)
- [6. Data Model](#6-data-model)
- [7. Testing Strategy](#7-testing-strategy)

## 1. Technical Overview

**What:** `docs/adrs/README.md`, the entry point to the decisions: how to read, timeline table, Mermaid relation graph, open `Needs Input` questions, discarded candidates.

**Why:** Readers (people and agents) need one page that says which decisions are current and how they connect.

**Scope — Included:** all ADRs from F02; rejected candidates C17–C28 from F01. **Excluded:** decision content.

[Back to Table of Contents](#table-of-contents)

## 2. Architecture Impact

Repo: `mba-ia-desafio-arqueologia-de-decisoes`. New file `docs/adrs/README.md` on `feat/f03-adr-index`.

[Back to Table of Contents](#table-of-contents)

## 3. Technical Decisions

1. Mermaid `graph LR` with nodes `A001`…`A016`; one edge per related pair, labelled with the relation from the dependent side (`supersedes`, `amends`, `depends on`, `relates to`). Superseded ADRs styled grey, rejected styled red; styling via `classDef`, which GitHub renders.
2. Timeline grouped by year in one table so the number order is preserved.

[Back to Table of Contents](#table-of-contents)

## 4. Components

| File | Purpose |
|---|---|
| `docs/adrs/README.md` | index |
| `docs/sdd/tools/check-index.py` (sdd branch) | compares Mermaid edges with ADR metadata and the table with the files |

[Back to Table of Contents](#table-of-contents)

## 5. API Contracts

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 6. Data Model

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 7. Testing Strategy

`check-index.py` plus `check-evidence.sh` on the index.

[Back to Table of Contents](#table-of-contents)
