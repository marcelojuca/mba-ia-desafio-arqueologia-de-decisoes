# Spec: F06 Process README

## Table of Contents

- [1. Technical Overview](#1-technical-overview)
- [2. Architecture Impact](#2-architecture-impact)
- [3. Technical Decisions](#3-technical-decisions)
- [4. Components](#4-components)
- [5. API Contracts](#5-api-contracts)
- [6. Data Model](#6-data-model)
- [7. Testing Strategy](#7-testing-strategy)

## 1. Technical Overview

**What:** Replace the root `README.md` (the brief) with the story of the work: tools and roles, order, prompts, AI errors caught, and how to navigate the delivery.

**Scope — Included:** links to every deliverable; links to the exercise and to the original brief at `683762f`.

[Back to Table of Contents](#table-of-contents)

## 2. Architecture Impact

Repo: `mba-ia-desafio-arqueologia-de-decisoes`. Rewrites `README.md` on `feat/f06-process-readme`.

[Back to Table of Contents](#table-of-contents)

## 3. Technical Decisions

1. Prompts are the ones actually used in the session, quoted verbatim or as passed to the SDD skills.
2. AI errors are taken from checker failures and source cross-checks that happened during F01–F05, each with the command or source that exposed it.

[Back to Table of Contents](#table-of-contents)

## 4. Components

`README.md`.

[Back to Table of Contents](#table-of-contents)

## 5. API Contracts

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 6. Data Model

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 7. Testing Strategy

Grep for the required sections, fenced prompt blocks and deliverable links; final grader-equivalent run over `main`.

[Back to Table of Contents](#table-of-contents)
