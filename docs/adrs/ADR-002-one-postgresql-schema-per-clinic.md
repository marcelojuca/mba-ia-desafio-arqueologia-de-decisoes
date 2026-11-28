# ADR-002: One PostgreSQL schema per clinic

- Status: Superseded
- Date: 2019-04-02
- Deciders: Helena Duarte (CEO), Rafael Lima (CTO), Juliana Prado (developer)
- Relations:
  - superseded by [ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md)

## Context and Problem Statement

Horalis stores health data about patients of several clinics. The LGPD treats that as sensitive data. The company's lawyer recommended that each clinic's data be isolated from the others "in the strongest viable way", so that a programming error could not expose one clinic's patients to another. How should the data of different clinics be separated in the database?

## Decision Drivers

- The lawyer's LGPD guidance, as brought to the kickoff by the CEO.
- A forgotten filter in a query must not be able to show another clinic's patient.

## Considered Options

1. One PostgreSQL schema per clinic (`clinica_<slug>`) with the same tables, chosen per request from the logged-in user.
2. A single database with a `clinica_id` column on every table, filtered in each query.

## Decision Outcome

Chosen option: **1, one schema per clinic**. Option 2 was discarded because of the risk of leaking data between clinics: a single query without the filter would show another clinic's data, while a separate schema cannot see another clinic.

As implemented:

- The `public` schema holds `tenants` and `users`.
- A middleware sets `search_path` to `clinica_<slug>, public` on each request.
- Clinic tables have their own migration folder, run in every schema by `php artisan tenants:migrate`.
- `tenants:criar` creates a new clinic, its schema and its admin user.

The 2019 architecture document repeats the same motive. Its "Banco de dados e clínicas" section attributes the isolation to the LGPD and "a orientação do advogado da empresa".

### Consequences

#### Positive

- A query that forgets a tenant filter cannot reach another clinic's rows, which was the stated goal (kickoff, section 3).
- Each clinic's tables are physically separate inside the same database.

#### Negative

- Every clinic-table migration has to run once per schema. Rafael anticipated this at the kickoff ("vai ser preciso um jeito de rodar as migrations em todos os schemas").
- A migration placed in the normal folder silently creates the table only in `public` and breaks the screens (`docs/ARQUITETURA.md`).
- Deploy time grows with the number of clinics. On 2022-04-12, `tenants:migrate` took about 5h30 over 380 schemas, and clinics not yet migrated returned HTTP 500 for the whole window (`docs/postmortems/2022-04-12-deploy-travado.md`). This led to [ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md).

## Evidence

- `contexto/atas/2019-04-02-kickoff-tecnico.md`, section 3 "Dados das clínicas e LGPD" (2019-04-02): decision, motive and the discarded alternative.
- `docs/ARQUITETURA.md`, "Banco de dados e clínicas".
- `3b304c1` (2019-05-06) "wip tenancy"; `7a4da6a` (2019-05-08) adds `app/Http/Middleware/DefinirSchemaTenant.php` and moves the clinic migrations to `database/migrations/tenant`.
- `797ec44` (2019-05-10) adds `app/Console/Commands/TenantsMigrate.php`; `47031f4` (2019-05-17) adds the `tenants:criar` command.
- Superseded by `827b1b7` (2022-06-28) "refactor: remove schema por clínica", which deletes `app/Http/Middleware/DefinirSchemaTenant.php` and `app/Tenancy/GerenciadorSchemas.php`.
- `docs/postmortems/2022-04-12-deploy-travado.md` (2022-04-14): the consequence in production.
