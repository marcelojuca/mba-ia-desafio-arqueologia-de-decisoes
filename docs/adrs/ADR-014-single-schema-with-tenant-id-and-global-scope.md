# ADR-014: Single schema with tenant_id and a global scope

- Status: Accepted
- Date: 2022-05-20
- Deciders: Rafael Lima (CTO), Juliana Prado, Marcos Teixeira, Thiago Fonseca, Beatriz Nogueira
- Relations:
  - supersedes [ADR-002](ADR-002-one-postgresql-schema-per-clinic.md)
  - amends [ADR-009](ADR-009-sanctum-opaque-tokens-for-the-patient-app.md)
  - depends on [ADR-013](ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md)

## Context and Problem Statement

On 2022-04-12 a release added the column `convenio` to `agendamentos`. `tenants:migrate` walks the 380 clinic schemas one by one ([ADR-002](ADR-002-one-postgresql-schema-per-clinic.md)), at about 50 seconds each, so the migration took about 5h30. All clinics hit HTTP 500 for some period, because the new code was live before their schema was migrated. About 300 reminders were never sent. The postmortem assigned Rafael the action "Avaliar o modelo de multi-tenancy". The meeting of 2022-05-20 named two problems any option had to solve:

1. Migration time grows with the number of clinics: 380 at the time, over 600 forecast by the end of 2023.
2. A deploy has a mixed state, with some clinics on the new schema and some on the old.

## Decision Drivers

- Migration time independent of the number of clinics.
- No mixed state during deploys.
- Keep a clinic from seeing another clinic's data (the original goal of [ADR-002](ADR-002-one-postgresql-schema-per-clinic.md)).
- Something the team can operate safely now.
- The DPO's condition: encryption first ([ADR-013](ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md)).

## Considered Options

1. (a) Keep one schema per clinic and run migrations in parallel per schema.
2. (b) One database per clinic.
3. (c) A single schema with PostgreSQL Row Level Security.
4. (d) A single schema with a `tenant_id` column and a global scope in the application.

## Decision Outcome

Chosen option: **(d)**. The migration runs once regardless of the number of clinics, and a deploy has no mixed state: "ou a tabela tem a coluna nova para todo mundo, ou não tem para ninguém".

Why the other options were discarded, per the minutes:

- **(a)** Juliana's prototype would cut 5h30 to about 50 minutes with 8 processes. It only reduces the time: the time still grows with clinics, the mixed state remains, and parallel index builds on large tables could degrade the database for everyone (Thiago).
- **(b)** It makes migration worse (380 databases with separate connections) and complicates cost and connection management, given that "o limite de conexões do RDS já é uma preocupação hoje".
- **(c)** It conflicts with connection pooling: a session variable per request or transaction might leak to the next request on a reused connection and show another clinic's data. Jobs would need the same care. Nobody on the team masters RLS. Rafael noted it could be revisited later.

As implemented:

- All clinic tables have `tenant_id`.
- The trait `BelongsToTenant` adds `TenantScope` and fills `tenant_id` on create.
- The middleware `IdentificarTenant` sets the current tenant from the logged-in user, or from the token owner in the API, which amends [ADR-009](ADR-009-sanctum-opaque-tokens-for-the-patient-app.md).
- `tenants:migrate` was removed; plain `php artisan migrate` is used.
- The data was copied from all `clinica_<slug>` schemas with per-table count checks.

The production migration ran in a Saturday window, and on 2022-06-27 Thiago reported counts matching in every table.

Risks accepted in the minutes:

- A query that escapes the global scope (raw SQL, `DB::table`, `withoutGlobalScopes`) can return another clinic's data. Mitigation: isolation tests and mandatory review of those calls.
- Losing the physical separation increases the weight of sensitive plaintext data. Mitigation: [ADR-013](ADR-013-field-level-encryption-of-cpf-and-clinical-notes.md).

### Consequences

#### Positive

- One migration run per deploy. The `tenants:migrate` command and its per-schema timing are gone.
- Fewer connections and less metadata. Thiago expected a smaller RDS instance to be possible afterwards. This is a side effect, see the divergence below.
- Isolation is covered by tests that create two clinics and check that no route, query or job of one sees the other (`f61f605`; middleware tests added in `e5cb391`).

#### Negative

- Isolation now depends on application code. Any query outside Eloquent's global scope can leak data (the risk accepted above).
- The minutes say jobs carry `tenant_id` in their payload. At HEAD `app/Jobs/EnviarLembreteAgendamento.php` carries only the appointment id and loads it without a tenant context. This is recorded as a risk in the HLD.
- The rewrite of the reminder command during unification introduced a time zone bug (reminders three hours early) that was found in November 2022 (`contexto/slack/geral.md`, 2022-11-08; `81c9949`).

## Divergence Between Sources

The sources disagree on **why** the schemas were unified.

- **The minutes of 2022-05-20** (`contexto/atas/2022-05-20-reuniao-tenancy.md`): the reason is the deploy, meaning migration time and the mixed state. The smaller-RDS saving cited by Thiago "**Não foi motivo da escolha**; Rafael pediu para não vender a mudança internamente como economia, porque o motivo é o deploy."
- **Slack #geral, 2023-10-17** (`contexto/slack/geral.md`): Helena, preparing a board presentation: "a unificação do banco foi pra economizar no RDS"; Thiago: "sim, a conta caiu bastante depois disso".

**Adopted: the minutes.**

- They were written on the day of the decision by a participant (Marcos), and they record the reasoning of all five decision makers.
- They anticipate this exact reading and reject it explicitly.
- The Slack exchange comes 17 months later, from someone who was not in the meeting (Helena is not among the participants).
- Thiago's reply confirms the effect (the bill fell), not the motive.
- The curator warns that chat messages are written "no calor do momento e nem sempre [são] precisa[s]" (`contexto/LEIA-ME.md`).

The cost reduction is therefore recorded as a positive consequence, not as a driver.

## Evidence

- `contexto/atas/2022-05-20-reuniao-tenancy.md` (2022-05-20): problems, four options, decision, risks, precondition, owners.
- `docs/postmortems/2022-04-12-deploy-travado.md` (2022-04-14): the incident and the action that triggered the evaluation.
- `contexto/slack/arquitetura.md`, 2022-05-20 12:30 (minutes published) and 2022-06-27 09:10 (migration window done).
- `contexto/slack/geral.md`, 2023-10-17 15:00–15:05 (divergent motive).
- `396964c` (2022-06-07) "feat: escopo global de tenant nos models": `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/TenantContext.php`.
- `e75b0d0` (2022-06-08) "feat: middleware IdentificarTenant": `app/Http/Middleware/IdentificarTenant.php`.
- `08fab1a` (2022-06-09) clinic tables in `public` with `tenant_id`: `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`.
- `f60eb60` (2022-06-14) adds `app/Console/Commands/UnificarSchemas.php`; `f61f605` (2022-06-21) isolation tests.
- `827b1b7` (2022-06-28) "refactor: remove schema por clínica"; `9356b12` (2022-07-12) tenant from the token owner; `d7a7363` (2022-08-09) removes the one-off commands.
