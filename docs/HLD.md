# Horalis — High Level Design (current state)

This describes Horalis as it is at the HEAD of this repository, checked against the code. Production facts that are not in the repository (AWS services, number of instances) come from the traces and are marked as such. The why behind each choice is in the linked ADRs ([index](adrs/README.md)). `docs/ARQUITETURA.md` describes the 2019 system and is obsolete in most of its sections.

## Table of Contents

- [1. Technical Objective](#1-technical-objective)
- [2. General Architecture](#2-general-architecture)
- [3. Components](#3-components)
- [4. Request Flow](#4-request-flow)
- [5. Data Model](#5-data-model)
- [6. Public Interfaces](#6-public-interfaces)
- [7. Scalability](#7-scalability)
- [8. Security](#8-security)
- [9. Observability](#9-observability)
- [10. Risks](#10-risks)

## 1. Technical Objective

Horalis is a multi-tenant appointment scheduling SaaS for clinics, serving 900 active clinics as of February 2025 (`contexto/slack/geral.md`, 2025-02-03). It must:

- Let each clinic's staff (admin, reception, professional) manage professionals, services, availability, blocks, patients, appointments, attachments and a waitlist through a web panel.
- Let patients see free slots, book, reschedule, list and cancel appointments from a mobile app through a stable, versioned API.
- Send each patient a reminder about 24 hours before the appointment, through WhatsApp when the patient consented and through SMS otherwise or on failure.
- Keep every clinic's data invisible to the others, and keep CPF and clinical notes unreadable outside the application.

[Back to Table of Contents](#table-of-contents)

## 2. General Architecture

A single Laravel 10 / PHP 8.2 application ([ADR-001](adrs/ADR-001-server-rendered-laravel-monolith.md)) runs as three processes from the same image:

1. **Web**: PHP-FPM behind nginx, serving the Blade panel and the REST API.
2. **Worker**: Laravel queue worker on Redis ([ADR-005](adrs/ADR-005-redis-queue-with-dedicated-worker.md)).
3. **Scheduler**: Laravel scheduler, which enqueues reminders every 10 minutes.

They share one PostgreSQL database with a single schema and a `tenant_id` column ([ADR-014](adrs/ADR-014-single-schema-with-tenant-id-and-global-scope.md)), one Redis for queue, cache and sessions ([ADR-012](adrs/ADR-012-sessions-in-redis.md)), and an S3 bucket for attachments ([ADR-011](adrs/ADR-011-attachments-in-s3-with-pre-signed-urls.md)).

**Development topology** (`docker-compose.yml`, 7 services):

| Service | Image / command | Role |
|---|---|---|
| `nginx` | nginx 1.27.5-alpine, port 8080 | serves `public/`, gzip, FastCGI to `app:9000` (`docker/nginx/default.conf`) |
| `app` | built from `docker/Dockerfile` (php 8.2 FPM) | web process. `docker/entrypoint.sh` waits for Postgres, runs migrations and seed, then signals healthy |
| `worker` | same image, `php artisan queue:work redis --queue=notificacoes,default --tries=3 --timeout=60` | queue consumer |
| `scheduler` | same image, `php artisan schedule:work` | runs `lembretes:enfileirar` every 10 minutes |
| `postgres` | postgres 16.15-alpine | database (`horalis`, and `horalis_test` created by `docker/postgres/criar-banco-testes.sql`) |
| `redis` | redis 7.2.16-alpine | queue, cache, sessions |
| `s3` | adobe/s3mock 4.7.0, port 9090, bucket `horalis-anexos` | local stand-in for AWS S3 |

**Production topology** ([ADR-010](adrs/ADR-010-move-production-to-aws-managed-services.md)). This comes from traces, not from the repository: the postmortem's "Contexto da infraestrutura" and Slack #arquitetura of 2021-06-07 and 2021-08-18.

- Two application instances behind a load balancer.
- A worker container.
- PostgreSQL on AWS RDS (one instance).
- Redis on AWS ElastiCache.
- An S3 bucket with public access blocked and encryption.
- Sentry for errors.
- Deploys through a pipeline.

The repository has no production infrastructure as code.

```mermaid
graph LR
  Staff["Clinic staff (browser)"] -->|HTTPS| LB["Load balancer"]
  App["Patient mobile app"] -->|HTTPS JSON /api/v1| LB
  LB --> Web["nginx + PHP-FPM (Laravel)"]
  Web -->|SQL| PG[("PostgreSQL (RDS)")]
  Web -->|sessions, cache| R[("Redis (ElastiCache)")]
  Web -->|put, presign| S3[("S3 bucket")]
  Staff -.->|pre-signed GET| S3
  Sched["Scheduler"] -->|enqueue| R
  Sched -->|SQL| PG
  Worker["Queue worker"] -->|pop| R
  Worker -->|SQL| PG
  Worker -->|HTTPS| WA["Meta WhatsApp Cloud API"]
  Worker -->|HTTPS| TW["Twilio SMS"]
  Web -->|errors| Sentry["Sentry"]
  Worker -->|errors| Sentry
```

[Back to Table of Contents](#table-of-contents)

## 3. Components

Components of the Laravel application (the C3 diagram, [horalis-c3.puml](c4/horalis-c3.puml), shows the same set):

| Component | Code | Responsibility |
|---|---|---|
| Panel controllers | `app/Http/Controllers/AgendaController.php`, `app/Http/Controllers/AgendamentoController.php`, `app/Http/Controllers/PacienteController.php`, `app/Http/Controllers/ProfissionalController.php`, `app/Http/Controllers/ListaEsperaController.php`, `app/Http/Controllers/AnexoController.php`, `app/Http/Controllers/Auth/LoginController.php`; views in `resources/views/` | staff screens (Blade) |
| API v1 controllers | `app/Http/Controllers/Api/V1/` (`AuthController`, `HorarioController`, `AgendamentoController`), `app/Http/Resources/AgendamentoResource.php` | patient app endpoints ([ADR-008](adrs/ADR-008-rest-api-versioned-in-the-url.md)) |
| Authentication | session guard (panel); Sanctum tokens (API, [ADR-009](adrs/ADR-009-sanctum-opaque-tokens-for-the-patient-app.md)) | identify the user or patient |
| Tenancy | `app/Http/Middleware/IdentificarTenant.php`, `app/Tenancy/TenantContext.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/BelongsToTenant.php` | set the current clinic from the authenticated user or token owner, filter and fill `tenant_id` ([ADR-014](adrs/ADR-014-single-schema-with-tenant-id-and-global-scope.md)) |
| Availability | `app/Agenda/Disponibilidade.php` | free slots from availability, blocks, holidays (`config/feriados.php`) and existing appointments; used by panel and API |
| Reminders | `app/Console/Commands/EnfileirarLembretes.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Lembretes/` | select, enqueue and send reminders ([ADR-005](adrs/ADR-005-redis-queue-with-dedicated-worker.md)) |
| Reminder channels | `app/Lembretes/CanalLembrete.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/Canais/SmsTwilio.php`, `app/Lembretes/Canais/LogCanal.php`; `config/lembretes.php` | ordered chain whatsapp → sms; `log` driver in development ([ADR-006](adrs/ADR-006-reminder-channel-interface.md), [ADR-007](adrs/ADR-007-sms-via-twilio-as-reminder-channel.md), [ADR-015](adrs/ADR-015-whatsapp-cloud-api-with-sms-fallback.md)) |
| Attachments | `app/Anexos/ArmazenamentoAnexos.php` | upload to S3, 10-minute pre-signed URLs ([ADR-011](adrs/ADR-011-attachments-in-s3-with-pre-signed-urls.md)) |
| Field crypto | `encrypted` casts in `app/Models/Paciente.php` and `app/Models/Agendamento.php`; `app/Criptografia/HashCpf.php` | encrypt CPF and clinical notes; HMAC-SHA256 hash for CPF search ([ADR-013](adrs/ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md)) |
| Domain events | `app/Events/AgendamentoStatusAlterado.php`, `app/Listeners/RegistrarMudancaDeStatus.php`, `app/Listeners/AvisarListaEspera.php` | on status change: structured log line; on cancellation: mark matching waitlist entries as notified |
| Reports and maintenance commands | `app/Console/Commands/RelatorioFaltas.php` (`relatorios:faltas`), `app/Console/Commands/CriptografarDadosPacientes.php` (`pacientes:criptografar`) | no-show report per clinic; one-off conversion kept in the code |
| Models | `app/Models/` | Eloquent models; all clinic models use `BelongsToTenant` |

[Back to Table of Contents](#table-of-contents)

## 4. Request Flow

**Panel request** (for example `GET /agenda`):

1. nginx passes the request to PHP-FPM. `TrustProxies` trusts the load balancer headers.
2. The `web` group starts the session from Redis and checks CSRF on writes.
3. `auth` checks the staff user. `tenant` (`IdentificarTenant`) loads the user's `Tenant` and stores it in `TenantContext`. With no user it aborts with 401, with no tenant 403.
4. The controller queries models. `TenantScope` adds `where tenant_id = <current>` to every query on clinic models, and `BelongsToTenant` fills `tenant_id` on create.
5. A Blade view is rendered.

**API request** (for example `POST /api/v1/agendamentos`):

1. The app first obtains a token with `POST /api/v1/auth/token`, sending email, senha, clinica (the clinic slug) and an optional dispositivo. A Sanctum token is created for that patient.
2. Each request sends `Authorization: Bearer <token>`. The `api` group applies rate limiting (`throttle:api`).
3. `auth:sanctum` resolves the patient from the token. `tenant` then takes the clinic from the patient's `tenant_id` ([ADR-014](adrs/ADR-014-single-schema-with-tenant-id-and-global-scope.md)).
4. `AgendamentoController@store` checks the slot with `Disponibilidade` inside a transaction. It returns 409 if the slot was taken, and with `reagendar_de` it cancels the previous appointment. The response is JSON through `AgendamentoResource`.

**Reminder flow**:

```mermaid
sequenceDiagram
  participant S as scheduler
  participant DB as PostgreSQL
  participant R as Redis
  participant W as worker
  participant WA as WhatsApp Cloud API
  participant SMS as Twilio
  S->>DB: every 10 min, per tenant: appointments agendado/confirmado, no reminder, start within 24h (clinic time zone)
  S->>R: Cache::add lock per appointment, dispatch EnviarLembreteAgendamento on "notificacoes"
  W->>R: pop job
  W->>DB: load appointment, skip if cancelled or already reminded
  W->>WA: if patient aceita_whatsapp
  alt WhatsApp fails or no consent
    W->>SMS: send SMS
  end
  W->>DB: set lembrete_enviado_em
```

The job has `tries = 3`, `timeout = 30` and `backoff = [30, 120, 300]`. The worker runs with `--tries=3 --timeout=60`, and the Redis connection's `retry_after` is 90 (`config/queue.php`). If every channel fails, the job throws `FalhaNoEnvioDoLembrete` and is retried, then lands in `failed_jobs`.

**Attachment download**: `GET /anexos/{id}` finds the attachment within the current tenant and redirects to a pre-signed S3 URL valid for 10 minutes. The file never passes through the application on download.

[Back to Table of Contents](#table-of-contents)

## 5. Data Model

One PostgreSQL database with one schema (`database/migrations/`). `tenants` is the root, and every clinic table has `tenant_id` (foreign key, indexed) added by `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`.

```mermaid
erDiagram
  tenants ||--o{ users : has
  tenants ||--o{ profissionais : has
  tenants ||--o{ servicos : has
  tenants ||--o{ pacientes : has
  profissionais ||--o{ disponibilidades : has
  profissionais ||--o{ bloqueios : has
  pacientes ||--o{ agendamentos : books
  profissionais ||--o{ agendamentos : attends
  servicos ||--o{ agendamentos : of
  agendamentos ||--o{ anexos : has
  pacientes ||--o{ lista_espera : waits
  pacientes ||--o{ personal_access_tokens : owns
```

| Table | Key content |
|---|---|
| `tenants` | name, slug (unique), timezone (default America/Sao_Paulo) |
| `users` | staff login, `papel` (admin, recepcao, profissional), `tenant_id` |
| `profissionais`, `servicos` | professionals (active flag), services (duration) |
| `disponibilidades`, `bloqueios` | weekly availability ranges; blocks with start and end date (whole clinic or one professional) |
| `pacientes` | name, e-mail (unique per tenant), `cpf` (encrypted text), `cpf_hash` (HMAC), app password, `aceita_whatsapp` |
| `agendamentos` | patient, professional, service, start, end, status (agendado, confirmado, cancelado, faltou, realizado), `notas_clinicas` (encrypted), `convenio`, `link_teleconsulta`, `lembrete_enviado_em` |
| `anexos` | S3 key, original name, type, size |
| `lista_espera` | desired date, optional professional, `avisado_em` |
| `personal_access_tokens` | Sanctum tokens (`expires_at` column, no expiration configured) |
| `failed_jobs` | failed queue jobs (uuid) |

Times are stored as clinic-local wall-clock times. "Now" is computed per clinic with `Tenant::agora()` (`app/Models/Tenant.php`), and the application time zone is America/Sao_Paulo (`config/app.php`).

[Back to Table of Contents](#table-of-contents)

## 6. Public Interfaces

**Patient API** (`routes/api.php`), JSON over HTTPS, versioned in the URL ([ADR-008](adrs/ADR-008-rest-api-versioned-in-the-url.md)). Bearer tokens from Sanctum ([ADR-009](adrs/ADR-009-sanctum-opaque-tokens-for-the-patient-app.md)).

| Method and path | Auth | Purpose |
|---|---|---|
| POST /api/v1/auth/token | none | email, senha, clinica (slug), dispositivo → 201 with token, or 422 |
| GET /api/v1/horarios | token | free slots for `profissional_id`, `servico_id`, `data` (not in the past) |
| GET /api/v1/agendamentos | token | the patient's appointments, paginated |
| POST /api/v1/agendamentos | token | book; optional `reagendar_de` reschedules; 409 if the slot is taken |
| DELETE /api/v1/agendamentos/{id} | token | cancel own appointment; 404 for another patient's |

**Web panel** (`routes/web.php`), HTML, session cookie:

- /login, /logout
- /agenda
- /agendamentos/novo, /agendamentos, /agendamentos/{id}/status
- /agendamentos/{id}/anexos, /anexos/{id}
- /pacientes, /pacientes/busca (by CPF hash), /pacientes/{id}
- /profissionais, /lista-espera

**Operational**: GET /health returns `{"status":"ok"}`. Artisan commands: `lembretes:enfileirar` (scheduled), `relatorios:faltas {clinica} --mes=`, `pacientes:criptografar`.

**Outbound integrations**:

- Meta WhatsApp Cloud API: HTTPS, an approved template (`WHATSAPP_TEMPLATE`).
- Twilio SMS: HTTPS (`TWILIO_*`).
- AWS S3: S3 API.
- Sentry: SDK over HTTPS.

All are configured in `.env.example`.

[Back to Table of Contents](#table-of-contents)

## 7. Scalability

- **Web is stateless.** Sessions and cache are in Redis and files are in S3, so web instances scale horizontally behind the load balancer. Production ran two instances as of 2022 (postmortem).
- **Migrations run once per deploy**, independent of the number of clinics ([ADR-014](adrs/ADR-014-single-schema-with-tenant-id-and-global-scope.md)).
- **Reminders scale through the queue.** The scheduler only selects and enqueues; workers can be added. `withoutOverlapping` and a per-appointment cache lock prevent duplicate enqueues.
- **Limits:**
  - A single RDS instance holds every clinic.
  - RDS connection limits were already a concern in 2022 (`contexto/atas/2022-05-20-reuniao-tenancy.md`).
  - The selection command walks tenants sequentially every 10 minutes.
  - Patient search is a database `ilike` on name. A dedicated search engine was trialled for two weeks in 2023 and reverted as not worth a new service at the current volume (`contexto/slack/geral.md`, 2023-06-06; see [No longer present](#no-longer-present)).

[Back to Table of Contents](#table-of-contents)

## 8. Security

- **Tenant isolation in the application**: global scope plus middleware ([ADR-014](adrs/ADR-014-single-schema-with-tenant-id-and-global-scope.md)). It is covered by `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php` and `tests/Feature/Tenancy/IdentificarTenantTest.php`.
- **Sensitive fields**: CPF and clinical notes are encrypted with Laravel's `encrypted` cast (`APP_KEY`). The CPF is searchable only through an HMAC-SHA256 hash with a separate key (`CPF_HASH_KEY`) ([ADR-013](adrs/ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md)). Database disk encryption at rest is on in RDS, according to the DPO e-mail.
- **Authentication**:
  - Panel: e-mail and password with a session in Redis, CSRF on forms.
  - API: Sanctum opaque tokens, revocable by deleting the row, one per device.
  - Passwords are hashed by Laravel (`config/hashing.php`).
- **Attachments**: downloads use 10-minute pre-signed URLs, issued only after a tenant-scoped lookup ([ADR-011](adrs/ADR-011-attachments-in-s3-with-pre-signed-urls.md)). In production the bucket blocks public access and the application role can only put and get. That comes from the traces (Slack #arquitetura, 2021-08-10), not from this repository. The development stand-in (`s3` service, adobe/s3mock) does not enforce either (see [Risks](#10-risks)).
- **API rate limiting** through `throttle:api`.
- **Patient consent** for WhatsApp (`aceita_whatsapp`) ([ADR-015](adrs/ADR-015-whatsapp-cloud-api-with-sms-fallback.md)).
- **Secrets** come from the environment (`.env.example` lists the keys).

[Back to Table of Contents](#table-of-contents)

## 9. Observability

- **Errors**: Sentry through the sentry-laravel 4 SDK (`config/sentry.php`, `app/Exceptions/Handler.php`). The postmortem credits Sentry with detecting the 2022 incident in two minutes.
- **Logs**: `LOG_CHANNEL=stderr`, so container logs are collected by the platform. Structured log lines exist for:
  - every appointment status change (`RegistrarMudancaDeStatus`);
  - each failed channel attempt (`CanalComFallback`);
  - development reminders, through the `log` channel driver.
- **Health**: GET /health for the load balancer (`tests/Feature/HealthTest.php`). The `app` container healthcheck waits for a readiness file written by the entrypoint.
- **Queue**: failed jobs in `failed_jobs`, retried with `queue:retry` (postmortem).
- **Not present**: no metrics, tracing (`SENTRY_TRACES_SAMPLE_RATE=0` in `.env.example`) or dashboards are configured in the repository.

[Back to Table of Contents](#table-of-contents)

## 10. Risks

Risks observed while writing this document, each with its evidence. They are observations, not decisions.

| Risk | Evidence | Impact |
|---|---|---|
| Tenant scope is inactive outside HTTP requests. `TenantScope` filters only when `TenantContext` is set, and the worker job loads the appointment without a context. The 2022 minutes said jobs would carry `tenant_id` in the payload; the job carries only the appointment id. | `app/Tenancy/TenantScope.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `contexto/atas/2022-05-20-reuniao-tenancy.md` | Any future job or command that queries clinic models without setting a tenant sees all clinics. |
| Scope bypass through `DB::table` or raw SQL, the risk accepted in ADR-014. `pacientes:criptografar` still uses `DB::table` on all patients. | `app/Console/Commands/CriptografarDadosPacientes.php` | Running it, or copying its pattern, crosses tenants. |
| `tenant_id` is nullable on clinic tables. | `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php` (`nullable()`) | A row created without a context has no clinic and escapes isolation checks. |
| Staff roles are stored but not enforced. `papel` is only displayed, and no gate or policy exists. | `app/Models/User.php`, `app/Providers/AuthServiceProvider.php`, `resources/views/layouts/painel.blade.php` | A professional can do everything an admin can. |
| API tokens never expire. | `config/sanctum.php` (`'expiration' => null`) | A stolen token is valid until someone deletes it. |
| A single RDS instance and a single Redis carry every clinic and every concern (queue, cache, sessions). | postmortem "Contexto da infraestrutura"; `config/session.php`, `config/cache.php`, `config/queue.php` | An outage of either stops panel, API and reminders together. |
| No key rotation procedure for `APP_KEY` or `CPF_HASH_KEY`. | `config/app.php`, `app/Criptografia/HashCpf.php` | Rotating either makes data unreadable or the CPF search wrong. |
| The production topology is documented only in chat and a postmortem, and no infrastructure code exists. Why production moved to AWS is unknown. | [ADR-010](adrs/ADR-010-move-production-to-aws-managed-services.md) Needs Input | Changes to production rely on memory. |
| Typo- and accent-tolerant patient search is still unsolved. | `contexto/slack/geral.md` 2023-05-09 and 2023-06-06; `app/Http/Controllers/PacienteController.php` (`ilike`) | The large clinics' original complaint persists. |
| The development S3 stand-in does not enforce access control. A 2026-11-28 run of `docker compose` served an attachment both through its pre-signed URL and through the same URL without a signature. Bucket privacy exists only in the production configuration, which is not in the repository. | `docker-compose.yml` (`s3`: adobe/s3mock), `app/Anexos/ArmazenamentoAnexos.php` | A change that exposed attachments publicly could not be caught locally or by the test suite. ADR-011's "never public" guarantee can only be checked in production. Low impact, development only. |
| The 2019 architecture document is obsolete but still in the repository with no warning. | `docs/ARQUITETURA.md` | Agents or newcomers may take schema per clinic, file sessions or e-mail reminders as current. |

### No longer present

These elements appear in older sources and are **not** part of the current system:

| Element | Replaced by | Removed in |
|---|---|---|
| One schema per clinic, `DefinirSchemaTenant` middleware setting `search_path`, `tenants:migrate`, `database/migrations/tenant` | single schema + `tenant_id` | `827b1b7`, `08fab1a` ([ADR-002](adrs/ADR-002-one-postgresql-schema-per-clinic.md) superseded) |
| X-Clinica header identifying the clinic in the API | token owner's `tenant_id` | `9356b12` |
| Single VPS, `scripts/deploy.sh`, cron, supervisor | AWS managed services | `cad4e26` ([ADR-003](adrs/ADR-003-host-production-on-a-single-vps.md) superseded) |
| Synchronous `lembretes:enviar` | queue + worker | `d79772d` ([ADR-004](adrs/ADR-004-send-reminders-synchronously-from-a-scheduled-command.md) superseded) |
| E-mail reminders (`EmailCanal`) and MailHog in dev | WhatsApp + SMS | `5b4aca3`, `9ca4b39` |
| File sessions, local attachment disk | Redis sessions, S3 | `4e96d46`, `1eec607` |
| Meilisearch / Scout trial | database search | `307e564`, `c99efbb` (trial reverted; listed as a discarded candidate in the [ADR index](adrs/README.md#discarded-candidates)) |
| MinIO as dev S3 | s3mock | `23ac85a` |

[Back to Table of Contents](#table-of-contents)
