# Spec: F05 C4 Diagrams

## Table of Contents

- [1. Technical Overview](#1-technical-overview)
- [2. Architecture Impact](#2-architecture-impact)
- [3. Technical Decisions](#3-technical-decisions)
- [4. Components](#4-components)
- [5. API Contracts](#5-api-contracts)
- [6. Data Model](#6-data-model)
- [7. Testing Strategy](#7-testing-strategy)

## 1. Technical Overview

**What:** Three PlantUML files, C1 context, C2 containers and C3 components of the Laravel application, all for the current system in `docs/HLD.md`.

**Why:** The brief asks for C4 levels 1–3. The professor's generator expects an FDD that does not exist, so the HLD (F04) is the input instead.

**Scope — Included:** levels 1–3. **Excluded:** level 4.

[Back to Table of Contents](#table-of-contents)

## 2. Architecture Impact

Repo: `mba-ia-desafio-arqueologia-de-decisoes`. New folder `docs/c4/` on `feat/f05-c4-diagrams`.

[Back to Table of Contents](#table-of-contents)

## 3. Technical Decisions

1. The standard library includes `!include <C4/C4_Context>`, `<C4/C4_Container>` and `<C4/C4_Component>`, which work offline and are what `-checkonly` resolves.
2. The patient mobile app is an external system (not in the repo). Sentry, Meta WhatsApp Cloud API and Twilio are external systems. RDS, ElastiCache, the S3 bucket and the load balancer are containers of Horalis.
3. Element names match the HLD tables.

[Back to Table of Contents](#table-of-contents)

## 4. Components

`docs/c4/horalis-c1.puml`, `docs/c4/horalis-c2.puml`, `docs/c4/horalis-c3.puml`.

[Back to Table of Contents](#table-of-contents)

## 5. API Contracts

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 6. Data Model

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 7. Testing Strategy

`plantuml -checkonly "docs/c4/*.puml"`, plus a scan that every `Rel(` in C2 has a technology argument and no removed term appears.

[Back to Table of Contents](#table-of-contents)
