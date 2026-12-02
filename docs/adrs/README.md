# Horalis Architecture Decision Records

Architectural decisions of Horalis from 2019 to 2025. They were reconstructed in 2026 from the code, the git history and the traces the tech lead exported (`contexto/`, `docs/ARQUITETURA.md`, `docs/postmortems/`). None of them was written down as a decision at the time.

## Table of Contents

- [How to read these ADRs](#how-to-read-these-adrs)
- [Timeline](#timeline)
- [Relations](#relations)
- [What is current](#what-is-current)
- [Open questions (Needs Input)](#open-questions-needs-input)
- [Discarded candidates](#discarded-candidates)

## How to read these ADRs

- Each ADR records **one** decision in MADR format: context, drivers, options, outcome, positive and negative consequences, and evidence.
- **Status** follows the course lifecycle. `Accepted` means it governs the system at HEAD. `Superseded` means it was replaced by the linked ADR and must not be taken as current. The course lifecycle also has `Proposed`, `Rejected` and `Deprecated`; no reconstructed decision is in those states.
- **Date** is the date of the decision, backed by a commit or trace cited in the ADR.
- Motives, alternatives and consequences come only from the sources. Where the sources do not answer, the ADR says **Needs Input** instead of guessing. Where sources disagree, the ADR records the divergence and says which source it adopts and why.
- The working map that fed these ADRs is in [decision inventory](_mapping/decision-inventory.md).

[Back to Table of Contents](#table-of-contents)

## Timeline

| # | Title | Status | Date |
|---|---|---|---|
| 001 | [Server-rendered Laravel monolith](ADR-001-server-rendered-laravel-monolith.md) | Accepted | 2019-04-02 |
| 002 | [One PostgreSQL schema per clinic](ADR-002-one-postgresql-schema-per-clinic.md) | Superseded | 2019-04-02 |
| 003 | [Host production on a single VPS](ADR-003-host-production-on-a-single-vps.md) | Superseded | 2019-04-02 |
| 004 | [Send reminders synchronously from a scheduled command](ADR-004-send-reminders-synchronously-from-a-scheduled-command.md) | Superseded | 2019-06-03 |
| 005 | [Redis queue with a dedicated worker](ADR-005-redis-queue-with-dedicated-worker.md) | Accepted | 2020-02-12 |
| 006 | [Reminder channel interface](ADR-006-reminder-channel-interface.md) | Accepted | 2020-03-10 |
| 007 | [SMS via Twilio as the reminder channel](ADR-007-sms-via-twilio-as-reminder-channel.md) | Accepted | 2020-03-10 |
| 008 | [REST API versioned in the URL](ADR-008-rest-api-versioned-in-the-url.md) | Accepted | 2021-02-17 |
| 009 | [Sanctum opaque tokens for the patient app](ADR-009-sanctum-opaque-tokens-for-the-patient-app.md) | Accepted | 2021-02-17 |
| 010 | [Move production to AWS managed services](ADR-010-move-production-to-aws-managed-services.md) | Accepted | 2021-05-11 |
| 011 | [Attachments in S3 with pre-signed URLs](ADR-011-attachments-in-s3-with-pre-signed-urls.md) | Accepted | 2021-08-10 |
| 012 | [Sessions in Redis](ADR-012-sessions-in-redis.md) | Accepted | 2021-08-10 |
| 013 | [Field-level encryption of CPF and clinical notes](ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md) | Accepted | 2022-05-04 |
| 014 | [Single schema with tenant_id and a global scope](ADR-014-single-schema-with-tenant-id-and-global-scope.md) | Accepted | 2022-05-20 |
| 015 | [WhatsApp Cloud API as main reminder channel with SMS fallback](ADR-015-whatsapp-cloud-api-with-sms-fallback.md) | Accepted | 2023-09-12 |

By period:

- **2019, MVP:** monolith (001), tenancy by schema (002), VPS (003), cron reminders (004).
- **2020, growth:** queue (005), channel abstraction (006), SMS (007).
- **2021, patient app and cloud:** REST v1 (008), Sanctum (009), AWS (010), S3 (011), Redis sessions (012).
- **2022, after the deploy incident:** encryption (013), single schema (014).
- **2023:** WhatsApp (015). A search-engine trial in May was reverted and is listed under [Discarded candidates](#discarded-candidates).
- **2024–2025:** no new architectural decision. The commits are maintenance, fixes and refactors (see [Discarded candidates](#discarded-candidates)).

[Back to Table of Contents](#table-of-contents)

## Relations

An arrow goes from the ADR that declares the relation to the ADR it refers to. Every edge matches the relation lines in the ADR metadata, and every relation in the metadata appears here once.

```mermaid
graph LR
  A001["ADR-001 Laravel monolith"]
  A002["ADR-002 Schema per clinic"]
  A003["ADR-003 Single VPS"]
  A004["ADR-004 Sync reminders"]
  A005["ADR-005 Redis queue + worker"]
  A006["ADR-006 Channel interface"]
  A007["ADR-007 SMS via Twilio"]
  A008["ADR-008 REST /api/v1"]
  A009["ADR-009 Sanctum tokens"]
  A010["ADR-010 AWS managed services"]
  A011["ADR-011 Attachments in S3"]
  A012["ADR-012 Sessions in Redis"]
  A013["ADR-013 Field encryption"]
  A014["ADR-014 Single schema + tenant_id"]
  A015["ADR-015 WhatsApp + SMS fallback"]

  A014 -->|supersedes| A002
  A010 -->|supersedes| A003
  A005 -->|supersedes| A004
  A015 -->|amends| A006
  A015 -->|amends| A007
  A014 -->|amends| A009
  A007 -->|depends on| A006
  A011 -->|depends on| A010
  A012 -->|depends on| A005
  A014 -->|depends on| A013
  A008 -->|relates to| A001
  A009 -->|relates to| A008
  A012 -->|relates to| A011

  classDef superseded fill:#e5e5e5,stroke:#888,color:#555
  class A002,A003,A004 superseded
```

Legend: grey = Superseded, white = Accepted.

[Back to Table of Contents](#table-of-contents)

## What is current

For an agent or a newcomer, these are the decisions that hold at HEAD:

| Concern | Current decision | Replaced |
|---|---|---|
| Application shape | [ADR-001](ADR-001-server-rendered-laravel-monolith.md) | — |
| Tenant isolation | [ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md) + [ADR-013](ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md) | [ADR-002](ADR-002-one-postgresql-schema-per-clinic.md) |
| Hosting | [ADR-010](ADR-010-move-production-to-aws-managed-services.md) | [ADR-003](ADR-003-host-production-on-a-single-vps.md) |
| Reminder execution | [ADR-005](ADR-005-redis-queue-with-dedicated-worker.md) | [ADR-004](ADR-004-send-reminders-synchronously-from-a-scheduled-command.md) |
| Reminder channels | [ADR-015](ADR-015-whatsapp-cloud-api-with-sms-fallback.md), amending [ADR-006](ADR-006-reminder-channel-interface.md) and [ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md) | e-mail channel |
| Patient API | [ADR-008](ADR-008-rest-api-versioned-in-the-url.md) + [ADR-009](ADR-009-sanctum-opaque-tokens-for-the-patient-app.md) (amended by ADR-014) | — |
| Files and sessions | [ADR-011](ADR-011-attachments-in-s3-with-pre-signed-urls.md), [ADR-012](ADR-012-sessions-in-redis.md) | local disk, file sessions |
| Patient search | database search; a search-engine trial (2023) was reverted, see [Discarded candidates](#discarded-candidates) | — |

The system as a whole is described in [HLD](../HLD.md).

[Back to Table of Contents](#table-of-contents)

## Open questions (Needs Input)

Questions the sources do not answer. Each is detailed in its ADR.

- [ADR-003](ADR-003-host-production-on-a-single-vps.md): why a VPS in 2019 and whether other hosting was considered.
- [ADR-004](ADR-004-send-reminders-synchronously-from-a-scheduled-command.md): whether asynchronous sending was considered in 2019.
- [ADR-006](ADR-006-reminder-channel-interface.md): whether any design other than a custom interface was considered.
- [ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md): whether other SMS providers were compared with Twilio.
- [ADR-008](ADR-008-rest-api-versioned-in-the-url.md): why the GraphQL API planned in 2019 was dropped.
- [ADR-010](ADR-010-move-production-to-aws-managed-services.md): why, when and by whom the move to AWS was decided, and against what alternatives.
- [ADR-011](ADR-011-attachments-in-s3-with-pre-signed-urls.md), [ADR-012](ADR-012-sessions-in-redis.md): whether shared disks or sticky sessions were considered.

Recorded divergence between sources: [ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md), on whether the 2022 unification was about deploy time (the minutes, adopted) or RDS cost (Slack, 2023).

[Back to Table of Contents](#table-of-contents)

## Discarded candidates

Candidates evaluated and **not** recorded as ADRs. The rule of the three Es: a decision needs to be **Structural** (it changes the structure, boundaries, runtime topology or a core technology of the system), **Evident** (the sources show a deliberate choice) and **Stable** (it governs the system for a meaningful period). Failing any one is enough to leave it out.

| Candidate | Evidence | Failing E | Why it is not an ADR |
|---|---|---|---|
| PostgreSQL as the database | `c5c258b`; `contexto/atas/2019-04-02-kickoff-tecnico.md` ("Banco: Postgres (o Rafael já deixou configurado)") | Evident | The minutes register an existing setup, with no options, motive or moment of choice to reconstruct. The database is stated as context in ADR-002 and the HLD. |
| Laravel/PHP upgrades (5.8 → 6 → 8 → 9 → 10) | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9`; `contexto/slack/arquitetura.md` 2023-07-05 ("só dependência") | Structural | Keeping the framework current changes no boundary or technology. The Laravel decision is ADR-001. |
| php-cs-fixer replaced by Pint | `d179407`, `97ab0bf`; `contexto/slack/geral.md` 2023-01-10 | Structural | A code formatter. Deliberate and stable, but with no effect on the system's architecture. |
| Removal of the e-mail reminder channel | `5b4aca3`; `ecca671`, `16d93d2` | Structural, Evident | The class had been unreachable since `16d93d2` (the channel factory only builds `whatsapp` and `sms`), and e-mail stopped being the configured channel in 2020. Deleting dead code records no new choice. The decisions are ADR-007 and ADR-015. |
| Job timeout, tries and backoff tuning | `83763e2`; `contexto/slack/arquitetura.md` 2024-03-12 | Structural, Stable | Parameter values adjusted after an incident, and expected to change again. The queue decision is ADR-005. |
| Infrastructure version bumps (Postgres 13/15/16, Redis 7, fixed image tags) | `ea99585`, `3962b4f`, `c83bd4a`, `989d7cc` | Structural, Stable | Routine maintenance of the same technologies. |
| GraphQL API and agenda microservice | `docs/ARQUITETURA.md` "Próximos passos"; `dd800dc` | Evident, Stable | A 2019 intention, never decided nor implemented. REST was decided in 2021 (ADR-008), and the "why not GraphQL" is a Needs Input there. |
| Patient search with Laravel Scout + Meilisearch (May 2023 proof of concept) | `a08461f`, `0494bd3`, `8629f57`; reverts `a9de541`, `307e564`, `c99efbb`; `contexto/slack/geral.md` 2023-05-09 to 2023-06-06 | Stable, Structural | A temporary experiment, timeboxed from the start ("é teste. duas semanas e a gente decide"), reverted in full on 2023-06-06 and leaving nothing at HEAD: no Scout, no `config/scout.php`, no search container. A trial that was undone records no lasting decision about the system, in any status, so it is not recorded as a `Rejected` ADR either. Patient search stayed in the database (HLD, Scalability). |
| Domain event for appointment status change | `8aad4ed`, `9c5c3ab`, `3f24942` | Structural, Evident | An in-process Laravel event with synchronous listeners (log, waitlist). No trace discusses it, and it changes no boundary or runtime topology. |
| Availability logic extracted into a service class | `e3b2252`, `8cd4f7d` | Structural, Evident | An internal refactor of where code lives, with no trace. |
| Deploy rules (no Friday deploys, after 20h for large migrations, year-end freeze) | `docs/postmortems/2022-04-12-deploy-travado.md`; `contexto/slack/arquitetura.md` 2020-02-14 and 2022-12-15; `contexto/slack/geral.md` 2024-12-13 | Structural | Team process, not system architecture. |
| Scheduler in its own container | `d93c79b` | Structural, Evident | A deployment detail of the move to AWS (ADR-010), with no trace of its own. |
| Dev entrypoint waits for Postgres and runs migrations | `eff7ee9`; `contexto/slack/arquitetura.md` 2025-03-11 | Structural | A developer convenience in the local environment. |

[Back to Table of Contents](#table-of-contents)
