# Decision Inventory (working artifact)

Intermediate mapping used to write the ADRs, the index and the HLD. It is not an ADR. Every hash below exists in this repository and every path exists at HEAD or in some commit of `main`.

## Table of Contents

- [Sources read](#sources-read)
- [Method](#method)
- [Candidate table](#candidate-table)
- [ADR candidates](#adr-candidates)
- [Rejected candidates](#rejected-candidates)
- [Current state at HEAD](#current-state-at-head)

## Sources read

| Source | Kind | What it gives |
|---|---|---|
| `git log --reverse` on `main` (163 commits, 2019-04-01 → 2026-11-26) | history | what changed and when; no commit has a message body except the three reverts |
| `docs/ARQUITETURA.md` (CTO, July 2019; commits `fd9a487`, `dd800dc`) | trace | the 2019 architecture and its stated reasons |
| `docs/postmortems/2022-04-12-deploy-travado.md` | trace | the `tenants:migrate` incident; 2022 infrastructure snapshot (RDS, ElastiCache, 2 instances, Sentry) |
| `contexto/LEIA-ME.md` | trace | curator note: material incomplete, people speak from memory |
| `contexto/atas/2019-04-02-kickoff-tecnico.md` | trace | stack, tenancy and hosting decisions with alternatives |
| `contexto/atas/2022-05-20-reuniao-tenancy.md` | trace | four tenancy options, the chosen one, the encryption precondition |
| `contexto/emails/2022-05-03-dpo-criptografia.md` | trace | DPO requirements for field encryption and CPF hash |
| `contexto/slack/arquitetura.md` | trace | queue, SMS/channel interface, API, AWS end, S3 and sessions, job tuning |
| `contexto/slack/geral.md` | trace | 2022 timezone bug, Pint, Meilisearch POC, WhatsApp, the cost claim about unification |
| Code at HEAD (`683762f`) | code | `docker-compose.yml`, `config/`, `routes/`, `app/` |

[Back to Table of Contents](#table-of-contents)

## Method

- **Window** = first record in any source (discussion or commit, whichever is earlier) → last commit that implements the decision.
- **Proposed date** = date of a cited commit or trace inside the window, preferring the trace where the decision is stated as taken.
- **3 Es**: **S**tructural (changes structure, boundaries, runtime topology or a core technology), **E**vident (a source shows a deliberate choice), **S**table (governed the system for a meaningful period; a temporary experiment that was reverted and left nothing at HEAD is not stable, whatever its outcome). All three → ADR.
- Motives are copied from sources only. A motive no source gives is a `Needs Input` question.

[Back to Table of Contents](#table-of-contents)

## Candidate table

| ID | Candidate | Window | Proposed date | S | E | S | Verdict |
|---|---|---|---|---|---|---|---|
| C01 | Server-rendered Laravel monolith (Blade, no SPA) | 2019-04-01 (`c5c258b`) → 2019-04-02 kickoff; holds at HEAD | 2019-04-02 | ✓ | ✓ | ✓ | ADR-001 |
| C02 | One PostgreSQL schema per clinic | 2019-04-02 kickoff → 2019-05-17 (`47031f4`) | 2019-04-02 | ✓ | ✓ | ✓ (2019–2022) | ADR-002 |
| C03 | Production on a single VPS | 2019-04-02 kickoff → 2019-06-25 (`48fa4b5`) | 2019-04-02 | ✓ | ✓ | ✓ (2019–2021) | ADR-003 |
| C04 | Reminders sent synchronously by a scheduled command | 2019-04-02 kickoff → 2019-07-05 (`4115d91`) | 2019-06-03 | ✓ | ✓ | ✓ (2019–2020) | ADR-004 |
| C05 | Redis queue with a dedicated worker | 2020-02-11 Slack → 2020-02-27 (`8142e75`) | 2020-02-12 | ✓ | ✓ | ✓ | ADR-005 |
| C06 | `CanalLembrete` channel interface | 2020-03-10 Slack → 2020-03-10 (`850b301`) | 2020-03-10 | ✓ | ✓ | ✓ | ADR-006 |
| C07 | SMS via Twilio replaces e-mail as reminder channel | 2020-03-10 Slack → 2020-03-16 (`ecca671`) | 2020-03-10 | ✓ | ✓ | ✓ | ADR-007 |
| C08 | REST API versioned in the URL (/api/v1) | 2021-02-17 Slack → 2021-03-23 (`4f09b9c`) | 2021-02-17 | ✓ | ✓ | ✓ | ADR-008 |
| C09 | Sanctum opaque tokens, one per device | 2021-02-17 Slack → 2021-03-04 (`e75f608`) | 2021-02-17 | ✓ | ✓ | ✓ | ADR-009 |
| C10 | Move production from the VPS to AWS managed services | 2021-05-11 (`69b2887`) → 2021-06-15 (`d93c79b`) | 2021-05-11 | ✓ | ✓ | ✓ | ADR-010 |
| C11 | Attachments in S3 with pre-signed URLs | 2021-08-10 Slack → 2021-08-24 (`6ac7756`) | 2021-08-10 | ✓ | ✓ | ✓ | ADR-011 |
| C12 | Sessions in Redis | 2021-08-10 Slack → 2021-08-17 (`4e96d46`) | 2021-08-10 | ✓ | ✓ | ✓ | ADR-012 |
| C13 | Field-level encryption of CPF and clinical notes, HMAC hash for CPF search | 2022-05-03 e-mail → 2022-05-24 (`0b019de`) | 2022-05-04 | ✓ | ✓ | ✓ | ADR-013 |
| C14 | Single schema with `tenant_id` and a global scope | 2022-04-14 postmortem action → 2022-07-12 (`9356b12`) | 2022-05-20 | ✓ | ✓ | ✓ | ADR-014 |
| C15 | Patient search with Laravel Scout + Meilisearch | 2023-05-09 #geral → 2023-06-06 (`c99efbb`) | — | ✗ | ✓ | ✗ | rejected (temporary POC, reverted) |
| C16 | WhatsApp Cloud API as main channel, SMS fallback | 2023-09-05 (`174d1ba`) → 2023-09-19 (`0e38e8f`) | 2023-09-12 | ✓ | ✓ | ✓ | ADR-015 |
| C17 | PostgreSQL as the database | 2019-04-01 (`c5c258b`) | — | ✓ | ✗ | ✓ | rejected (no decision event) |
| C18 | Laravel/PHP upgrades 5.8 → 6 → 8 → 9 → 10 | 2019-12-10 (`5f57d55`) … 2023-07-11 (`40d1dc9`) | — | ✗ | ✓ | ✓ | rejected |
| C19 | php-cs-fixer → Pint | 2023-01-10 (`d179407`, `97ab0bf`) | — | ✗ | ✓ | ✓ | rejected |
| C20 | Removal of the e-mail channel class | 2023-12-05 (`5b4aca3`) | — | ✗ | ✗ | ✓ | rejected |
| C21 | Job timeout / tries / backoff tuning | 2024-03-12 (`83763e2`) | — | ✗ | ✓ | ✗ | rejected |
| C22 | Infrastructure version bumps (Postgres 13/15/16, Redis 7, fixed image tags) | `ea99585`, `3962b4f`, `c83bd4a`, `989d7cc` | — | ✗ | ✓ | ✗ | rejected |
| C23 | GraphQL API and agenda microservice ("Próximos passos" in 2019 doc) | 2019-07-03 (`dd800dc`) | — | ✓ | ✗ | ✗ | rejected |
| C24 | Domain event for appointment status change | 2022-10-04 (`8aad4ed`) → 2023-11-14 (`3f24942`) | — | ✗ | ✗ | ✓ | rejected |
| C25 | Availability extracted into a service class | 2025-01-21 (`e3b2252`) → 2025-02-18 (`8cd4f7d`) | — | ✗ | ✗ | ✓ | rejected |
| C26 | Deploy rules (no Friday deploys, after 20h, year-end freeze) | postmortem; Slack 2020-02-14, 2022-12-15; #geral 2024-12-13 | — | ✗ | ✓ | ✓ | rejected |
| C27 | Scheduler in its own container | 2021-06-15 (`d93c79b`) | — | ✗ | ✗ | ✓ | rejected (part of C10) |
| C28 | Dev entrypoint waits for Postgres and migrates | 2025-03-11 (`eff7ee9`) | — | ✗ | ✓ | ✓ | rejected |

[Back to Table of Contents](#table-of-contents)

## ADR candidates

### C01 — Server-rendered Laravel monolith

- Motives found: team knows PHP/Laravel; 3-month deadline leaves no room for a new stack nor for two projects (API + front); MVP screens are forms and lists (`contexto/atas/2019-04-02-kickoff-tecnico.md` §2).
- Alternative: Node back end + React SPA, discarded for lack of experience and deadline (kickoff §2).
- Evidence: `c5c258b` (Laravel 5.8 skeleton), `92b00f0` (removes `package.json`, `resources/js/app.js`: "vamos de blade puro"); `docs/ARQUITETURA.md` "Visão geral".
- At HEAD: still a monolith; the API lives inside it (Slack 2021-02-17 "a api mora no mesmo monolito, em routes/api.php"), `routes/api.php`, `resources/views/layouts/painel.blade.php`.

### C02 — One PostgreSQL schema per clinic

- Motives found: lawyer's LGPD guidance, a forgotten filter must not expose another clinic (kickoff §3; `docs/ARQUITETURA.md` "Banco de dados e clínicas"). The two sources agree.
- Alternative: single database with `clinica_id` column, discarded for leak risk (kickoff §3).
- Evidence: `3b304c1`, `7a4da6a` (`app/Http/Middleware/DefinirSchemaTenant.php`, `database/migrations/tenant`), `797ec44` (`app/Console/Commands/TenantsMigrate.php`), `47031f4`.
- Superseded by C14 (`827b1b7` removes `app/Http/Middleware/DefinirSchemaTenant.php` and `app/Tenancy/GerenciadorSchemas.php`).

### C03 — Single VPS

- Found: "Hospedagem: uma VPS contratada pelo Rafael; ele cuida do servidor e dos backups" (kickoff §2); `docs/ARQUITETURA.md` "Infraestrutura": nginx, PHP-FPM, PostgreSQL and cron on one VPS; deploy by `scripts/deploy.sh` (`48fa4b5`).
- **Needs Input:** why a VPS and which hosting alternatives were weighed; the kickoff records the choice without a motive.
- Superseded by C10 (`cad4e26` removes `scripts/deploy.sh`, `scripts/crontab`).

### C04 — Synchronous reminders from a scheduled command

- Found: kickoff §2 "Lembretes: comando agendado no cron"; Slack #arquitetura 2019-06-03 "por enquanto síncrono mesmo, são 3 clínicas"; `docs/ARQUITETURA.md` "Lembretes" (every 10 min, synchronous SMTP).
- Alternative: queue implied by "por enquanto"; not discussed. **Needs Input:** whether a queue was considered in 2019.
- Evidence: `2187466` (`app/Console/Commands/EnviarLembretes.php`, `app/Mail/LembreteConsulta.php`), `4115d91`.
- Superseded by C05 (`d79772d` deletes `app/Console/Commands/EnviarLembretes.php`).

### C05 — Redis queue and dedicated worker

- Motives found (Slack #arquitetura 2020-02-11/12): command took 14 min, overlapping runs sent duplicates; synchronous SMTP slow; `withoutOverlapping` alone only delays.
- Alternatives: database driver (polling/locks on an already loaded Postgres; unclear schema for `jobs`), SQS (not on AWS yet), Redis chosen.
- Evidence: `e4cf1d5` (`docker-compose.yml`, `scripts/supervisor/horalis-worker.conf`), `2fb26b9` (`app/Jobs/EnviarLembreteAgendamento.php`, `config/queue.php`), `d79772d` (`app/Console/Commands/EnfileirarLembretes.php`), `8142e75` (cache lock).

### C06 — `CanalLembrete` interface

- Motive found: "um dia vai ter WhatsApp, deixa preparado" (Helena); job must not call Twilio directly (Rafael), Slack #arquitetura 2020-03-10. Channel choice: one channel for everybody in `.env`.
- Alternatives: **Needs Input** — no other design was discussed.
- Evidence: `850b301` (`app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/EmailCanal.php`). Validated later: #geral 2023-09-12 "a interface de 2020 se pagou".

### C07 — SMS via Twilio

- Motives found: no-shows 22% at Odonto Vila Mariana, patients do not read e-mail (Helena); SMS fast, official WhatsApp bureaucratic (Juliana); external provider, simple API, Brazilian number (Rafael) — Slack #arquitetura 2020-03-10.
- Alternatives: stay on e-mail with better timing (Marcos), rejected; WhatsApp deferred.
- Evidence: `8aad430` (`app/Lembretes/Canais/SmsTwilio.php`, `config/lembretes.php`), `ecca671` (`.env.example` `LEMBRETES_CANAL=sms`, default `sms`). E-mail stays in code as a selectable but unused channel.
- **Needs Input:** which other SMS providers, if any, were compared with Twilio.

### C08 — REST /api/v1

- Motives found (Slack #arquitetura 2021-02-17): store apps cannot be forced to update; never break a contract, new major = /api/v2; version in URL easier to see in logs and route.
- Alternative: version in header (Marcos), rejected for visibility. GraphQL planned in `docs/ARQUITETURA.md` "Próximos passos" was never discussed again — **Needs Input**: why GraphQL was dropped.
- Evidence: `e75f608`, `c1f87bc`, `5d1b376`, `b267361`, `4f09b9c`; `routes/api.php`. Held: #arquitetura 2023-08-01 "o app 3.0 continua usando /api/v1".

### C09 — Sanctum tokens

- Motives found (Slack #arquitetura 2021-02-17): JWT is hard to revoke (lost phone, blocked patient); blacklist/refresh would reinvent sessions; Sanctum stores opaque tokens in the DB, revoking = deleting the row; official package.
- Alternative: JWT with the tymon jwt-auth package (Beatriz), rejected.
- 2021-02-18: tokens in the clinic schema, slug in login and `X-Clinica` header.
- Evidence: `4381c6b` (`config/sanctum.php`, `composer.json`), `e75f608` (`app/Http/Controllers/Api/V1/AuthController.php`).
- Amended by C14: `9356b12` deletes `app/Http/Middleware/IdentificarTenantPorCabecalho.php`; the tenant now comes from the token owner.

### C10 — AWS managed services

- Found: Slack #arquitetura 2021-06-07 "a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá"; postmortem "Contexto da infraestrutura" (RDS, 2 instances behind a balancer, ElastiCache, Sentry, pipeline).
- Commits: `69b2887` (`app/Http/Middleware/TrustProxies.php`, `LOG_CHANNEL=stderr`), `cad4e26` (removes `scripts/deploy.sh`), `d93c79b` (scheduler container).
- **Needs Input:** why the team left the VPS, which providers/options were considered, and when the decision was taken. 2020 Slack hints only ("não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê", 2020-02-12; disk at 85%, 2020-05-06) — not stated as motives.

### C11 — Attachments in S3

- Motives found (Slack #arquitetura 2021-08-10): with a second instance behind the balancer, uploads on one instance gave 404 on the other.
- Decision: S3, download through `temporaryUrl` expiring in minutes, never public; bucket with public access block and encryption, app role with put/get only.
- Alternatives: **Needs Input** — shared disk (e.g. EFS) or sticky sessions were not discussed; the immediate fallback was to remove the second instance.
- Evidence: `72295a3` (`docker-compose.yml`), `1eec607` (`app/Anexos/ArmazenamentoAnexos.php`, `config/filesystems.php`), `220dd2e` (`app/Console/Commands/MigrarAnexosParaS3.php`).

### C12 — Sessions in Redis

- Motive found: users logged out when switching instance, file sessions (Slack #arquitetura 2021-08-10); Redis already available in ElastiCache.
- Alternatives: **Needs Input** — database sessions or sticky sessions not discussed.
- Evidence: `4e96d46` (`config/session.php`, `config/cache.php`).

### C13 — Field-level encryption

- Motives found: DPO e-mail 2022-05-03 — unifying data removes the physical separation; disk encryption does not protect against application/query access; CPF search must keep working via keyed hash; encrypt before unifying. Rafael accepts on 2022-05-04.
- Alternative: rely on RDS encryption at rest only, rejected by the DPO (point 2).
- Evidence: `1be1d22` (`app/Models/Paciente.php`, `app/Models/Agendamento.php`), `98ff77d` (`app/Criptografia/HashCpf.php`), `1896d92` (`app/Console/Commands/CriptografarDadosPacientes.php`), `0b019de`.

### C14 — Single schema with `tenant_id`

- Motives found: `contexto/atas/2022-05-20-reuniao-tenancy.md` — migration time grows with clinics (380 now, 600+ expected) and deploys have a mixed state; triggered by `docs/postmortems/2022-04-12-deploy-travado.md` (5h30 outage).
- Alternatives: (a) parallel per-schema migrations, (b) one database per clinic, (c) Postgres RLS — all discarded with reasons in the minutes.
- **Divergence:** #geral 2023-10-17 — Helena: "a unificação do banco foi pra economizar no RDS", Thiago: "sim, a conta caiu bastante". The minutes: cost reduction "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia, porque o motivo é o deploy". Adopted: the minutes — written on the day by a participant, about the decision itself, and they explicitly reject the cost reading; the Slack lines are 17 months later, from a non-participant (Helena was not in the meeting), and Thiago confirms the effect, not the motive.
- Precondition: C13 in production first (minutes "Condição para a migração").
- Evidence: `396964c` (`app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`), `e75b0d0` (`app/Http/Middleware/IdentificarTenant.php`), `08fab1a`, `f60eb60` (`app/Console/Commands/UnificarSchemas.php`), `f61f605`, `827b1b7`, `9356b12`; Slack #arquitetura 2022-06-27 (Saturday window done).
- Code vs minutes: the minutes say jobs carry `tenant_id` in the payload; at HEAD `app/Jobs/EnviarLembreteAgendamento.php` carries only the appointment id and runs without a tenant context (HLD risk).

### C15 — Meilisearch trial (not an ADR)

- Verdict revised after course review (2026-12-02): it was first recorded as a `Rejected` ADR. A timeboxed proof of concept that was reverted in full and left nothing at HEAD is not ADR material in any status; it is now under [Rejected candidates](#rejected-candidates).

- Proposal: Scout + Meilisearch for typo/accent-tolerant patient search, two-week test (#geral 2023-05-09).
- Rejection motives (#geral 2023-06-06): one more service to maintain (index, reindex on failure, backup, alert); small gain at current volume; largest clinic ~30k patients, database search is enough. Incident 2023-05-24: index lost updates after a restart.
- Evidence: `a08461f` (`config/scout.php`), `0494bd3`, `8629f57`; reverts `a9de541`, `307e564`, `c99efbb`.

### C16 — WhatsApp Cloud API with SMS fallback

- Motives found (#geral 2023-09-12): pilot of 40 clinics, no-shows 18% → 11%; SMS expensive and read less; BSPs charge on top of Meta and are one more intermediary holding patient data; Cloud API is a template plus one HTTP call; opt-in `aceita_whatsapp` required.
- Alternatives: SMS only (rejected), BSP (rejected).
- Evidence: `174d1ba` (`app/Lembretes/Canais/WhatsAppCloud.php`), `e1dc55f` (`database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`), `16d93d2` (`app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`), `0e38e8f`.
- Amends C06 (interface gains `aceita()`, single `.env` channel replaced by an ordered chain in `config/lembretes.php`) and C07 (SMS becomes fallback).

### Supporting commits cited in ADRs

| Hash | Date | Used in | Why |
|---|---|---|---|
| `6252025` | 2020-02-19 | C05 | failed-jobs table for the new queue |
| `13eb367` | 2020-09-09 | C07 | phone normalisation needed by SMS |
| `4c4d6a8` | 2020-05-06 | C07 | tests of the reminder channels |
| `09c6423` | 2024-01-16 | C08 | rescheduling added to v1 without breaking it |
| `3f8c39d` | 2021-06-22 | C10 | health check route after the move |
| `81c9949` | 2022-11-08 | C14 | time zone bug introduced by the unification rewrite |
| `e5cb391` | 2024-09-10 | C14 | tenant middleware tests |

[Back to Table of Contents](#table-of-contents)

## Rejected candidates

| ID | Evidence | Failing E | Reason |
|---|---|---|---|
| C15 Meilisearch trial | `a08461f`, `0494bd3`, `8629f57`; reverts `a9de541`, `307e564`, `c99efbb`; `contexto/slack/geral.md` 2023-05-09 to 2023-06-06 | Stable, Structural | A temporary experiment, timeboxed from the start ("é teste. duas semanas e a gente decide"), reverted in full on 2023-06-06 and leaving nothing at HEAD: no Scout, no `config/scout.php`, no search container. A trial that was undone records no lasting decision about the system, in any status, so it is not recorded as a `Rejected` ADR either. Patient search stayed in the database (HLD, Scalability). |
| C17 PostgreSQL | kickoff §2 "Banco: Postgres (o Rafael já deixou configurado)"; `c5c258b` | Evident | No choice is recorded — the minutes register an existing setup, no options or motive; nothing to reconstruct beyond the fact, which ADR-002 and the HLD already state. |
| C18 Framework upgrades | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9`; Slack 2023-07-05 "só dependência" | Structural | Keeping Laravel current does not change structure; ADR-001 (Laravel) stays the decision. |
| C19 Pint | `d179407`, `97ab0bf`, `pint.json`; #geral 2023-01-10 | Structural | Code formatting tool; no effect on architecture. |
| C20 E-mail channel removal | `5b4aca3` (`app/Lembretes/Canais/EmailCanal.php`) | Structural, Evident | Since `ecca671` the default channel is SMS and since `16d93d2` `app/Lembretes/FabricaDeCanais.php` cannot build `email`; the class was dead code. The decisions are ADR-007 and ADR-015. |
| C21 Job tuning | `83763e2`; Slack 2024-03-12 | Structural, Stable | Parameter values (`$timeout = 30`, `$tries = 3`, backoff) for an incident; expected to change. |
| C22 Version bumps | `ea99585`, `3962b4f`, `c83bd4a`, `989d7cc` | Structural, Stable | Routine maintenance of the same technologies. |
| C23 GraphQL / microservice plan | `docs/ARQUITETURA.md` "Próximos passos", `dd800dc` | Evident, Stable | An intention in 2019, never decided nor implemented; REST was chosen in 2021 (ADR-008). |
| C24 Status-change event | `8aad4ed`, `9c5c3ab`, `3f24942` (`app/Events/AgendamentoStatusAlterado.php`) | Structural, Evident | In-process Laravel event with two synchronous listeners; no trace discusses it. |
| C25 Availability service | `e3b2252`, `8cd4f7d` (`app/Agenda/Disponibilidade.php`) | Structural, Evident | Internal refactor of code location; no trace. |
| C26 Deploy rules | postmortem actions; Slack 2020-02-14, 2022-12-15; #geral 2024-12-13 | Structural | Team process, not system architecture. |
| C27 Scheduler container | `d93c79b` | Structural, Evident | Deployment detail of the AWS move (ADR-010); no trace. |
| C28 Dev entrypoint | `eff7ee9` (`docker/entrypoint.sh`); Slack 2025-03-11 | Structural | Developer convenience in the dev environment. |

[Back to Table of Contents](#table-of-contents)

## Current state at HEAD

**Containers (`docker-compose.yml`):** `nginx` (nginx 1.27, gzip, FastCGI to `app:9000`), `app` (PHP 8.2 FPM, Laravel 10; entrypoint migrates and seeds), `worker` (`queue:work redis --queue=notificacoes,default --tries=3 --timeout=60`), `scheduler` (`schedule:work`), `postgres` (16), `redis` (7.2), `s3` (adobe/s3mock, local stand-in for AWS S3; until `23ac85a` it was MinIO).

**Production (traces, not in repo):** AWS RDS (PostgreSQL), ElastiCache (Redis), two app instances behind a load balancer, worker, S3 bucket, Sentry, deploy pipeline (postmortem; Slack 2021-06-07, 2021-08-18).

**External systems:** patient mobile app (client of /api/v1), Twilio (SMS), Meta WhatsApp Cloud API, Sentry, AWS S3.

**Application components:** panel controllers (`app/Http/Controllers/`), API v1 controllers (`app/Http/Controllers/Api/V1/`), tenancy (`app/Http/Middleware/IdentificarTenant.php`, `app/Tenancy/`), scheduling (`app/Agenda/Disponibilidade.php`), reminders (`app/Console/Commands/EnfileirarLembretes.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Lembretes/`), attachments (`app/Anexos/ArmazenamentoAnexos.php`), crypto (`app/Criptografia/HashCpf.php`), events (`app/Events/`, `app/Listeners/`), reports (`app/Console/Commands/RelatorioFaltas.php`), Eloquent models (`app/Models/`).

**Removed — must not appear as current:**

| Element | Removed by |
|---|---|
| Schema per clinic, `DefinirSchemaTenant`, `GerenciadorSchemas`, `database/migrations/tenant` | `827b1b7`, `08fab1a` |
| `tenants:migrate` (`app/Console/Commands/TenantsMigrate.php`) | `827b1b7` |
| `X-Clinica` header middleware | `9356b12` |
| File sessions | `4e96d46` |
| Local `anexos` disk | `1eec607`, `d7a7363` |
| Synchronous `lembretes:enviar` | `d79772d` |
| E-mail reminder channel | `5b4aca3` |
| MailHog | `9ca4b39` |
| Meilisearch / Scout | `307e564`, `c99efbb` |
| VPS deploy script, crontab, supervisor | `cad4e26` |
| MinIO (dev S3) | `23ac85a` |

[Back to Table of Contents](#table-of-contents)
