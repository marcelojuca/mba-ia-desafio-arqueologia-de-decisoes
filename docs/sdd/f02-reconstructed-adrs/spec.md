# Spec: F02 Reconstructed ADRs

## Table of Contents

- [1. Technical Overview](#1-technical-overview)
- [2. Architecture Impact](#2-architecture-impact)
- [3. Technical Decisions](#3-technical-decisions)
- [4. Components](#4-components)
- [5. API Contracts](#5-api-contracts)
- [6. Data Model](#6-data-model)
- [7. Testing Strategy](#7-testing-strategy)

## 1. Technical Overview

**What:** 15 MADR files in `docs/adrs/`, one per ADR candidate of the F01 inventory (C01–C14, C16). C15, the 2023 Meilisearch trial, was first an ADR with status `Rejected`; after the course review of 2026-12-02 it is a discarded candidate (a reverted, timeboxed experiment is not ADR material in any status).

**Why:** The inventory proves each decision; the ADRs present it in the course format with lifecycle and links.

**Scope — Included:** ADR-001..ADR-015; relations mirrored; `Needs Input` and divergences carried from the inventory. **Excluded:** index (F03), HLD (F04).

[Back to Table of Contents](#table-of-contents)

## 2. Architecture Impact

Repo: `mba-ia-desafio-arqueologia-de-decisoes`. New files `docs/adrs/ADR-NNN-*.md` on `feat/f02-reconstructed-adrs` from local `main` (which already has F01).

```mermaid
graph LR
  I["_mapping/decision-inventory.md"] --> A["ADR-001..016"]
```

[Back to Table of Contents](#table-of-contents)

## 3. Technical Decisions

1. **Template (MADR, English section names):** title `# ADR-NNN: <Title>`; metadata bullets `Status`, `Date`, `Deciders`, `Relations`; sections `Context and Problem Statement`, `Decision Drivers`, `Considered Options`, `Decision Outcome`, `Consequences` (with `Positive` and `Negative` subsections), optional `Divergence Between Sources`, optional `Needs Input`, `Evidence`.
2. **Relations** written as `- supersedes [ADR-002](ADR-002-....md)`; supersedes/amends mirrored; `depends on` and `relates to` declared on the dependent side only.
3. **Evidence** lists commits as `` `hash` (YYYY-MM-DD) message `` and paths in backticks; routes and package names are never backticked so a path check never sees them.
4. **Numbering** by date (inventory "Proposed date"); same-day ADRs follow inventory order.

**Assumptions (Auto-Accept):** Deciders taken from trace participants; when unknown, written `Needs Input`.

[Back to Table of Contents](#table-of-contents)

## 4. Components

| File | Candidate | Status |
|---|---|---|
| `ADR-001-server-rendered-laravel-monolith.md` | C01 | Accepted |
| `ADR-002-one-postgresql-schema-per-clinic.md` | C02 | Superseded |
| `ADR-003-host-production-on-a-single-vps.md` | C03 | Superseded |
| `ADR-004-send-reminders-synchronously-from-a-scheduled-command.md` | C04 | Superseded |
| `ADR-005-redis-queue-with-dedicated-worker.md` | C05 | Accepted |
| `ADR-006-reminder-channel-interface.md` | C06 | Accepted |
| `ADR-007-sms-via-twilio-as-reminder-channel.md` | C07 | Accepted |
| `ADR-008-rest-api-versioned-in-the-url.md` | C08 | Accepted |
| `ADR-009-sanctum-opaque-tokens-for-the-patient-app.md` | C09 | Accepted |
| `ADR-010-move-production-to-aws-managed-services.md` | C10 | Accepted |
| `ADR-011-attachments-in-s3-with-pre-signed-urls.md` | C11 | Accepted |
| `ADR-012-sessions-in-redis.md` | C12 | Accepted |
| `ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md` | C13 | Accepted |
| `ADR-014-single-schema-with-tenant-id-and-global-scope.md` | C14 | Accepted |
| `ADR-015-whatsapp-cloud-api-with-sms-fallback.md` | C16 | Accepted |

[Back to Table of Contents](#table-of-contents)

## 5. API Contracts

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 6. Data Model

Not applicable.

[Back to Table of Contents](#table-of-contents)

## 7. Testing Strategy

`docs/sdd/tools/check-evidence.sh` (hashes, paths) and `docs/sdd/tools/check-adrs.py` (names, numbering, dates, status, sections, relations, date-in-cited-sources) run against the worktree.

[Back to Table of Contents](#table-of-contents)
