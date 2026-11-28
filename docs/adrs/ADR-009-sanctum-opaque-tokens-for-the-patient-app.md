# ADR-009: Sanctum opaque tokens for the patient app

- Status: Accepted
- Date: 2021-02-17
- Deciders: Rafael Lima (CTO), Beatriz Nogueira, Juliana Prado
- Relations:
  - relates to [ADR-008](ADR-008-rest-api-versioned-in-the-url.md)
  - amended by [ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md)

## Context and Problem Statement

The patient app ([ADR-008](ADR-008-rest-api-versioned-in-the-url.md)) needs patients to authenticate against the API from their phones. The panel uses Laravel's session login for clinic staff, which does not serve a mobile client. How should the app authenticate, given that a clinic must be able to cut off a patient or a lost phone?

## Decision Drivers

- Tokens must be revocable when a patient loses the phone or the clinic blocks the patient (Juliana).
- Avoid rebuilding sessions on top of another mechanism (Rafael).
- Prefer an official Laravel package, "menos uma dependência de terceiro" (Beatriz).

## Considered Options

1. JWT with the tymon jwt-auth package, which Beatriz had used in her previous job, plus a cache blacklist or short tokens with refresh for revocation.
2. Laravel Sanctum: opaque tokens stored in the database.

## Decision Outcome

Chosen option: **2, Sanctum with one token per device**.

- **Against option 1:** Juliana pointed out that stateless JWT is hard to revoke. Beatriz's mitigations (blacklist or refresh) were answered by Rafael: "aí a gente reinventa sessão em cima de jwt".
- **For option 2:** "o Sanctum resolve: token opaco guardado no banco, revogar é apagar a linha". Beatriz agreed.

On 2021-02-18 Rafael decided where tokens live under [ADR-002](ADR-002-one-postgresql-schema-per-clinic.md): `personal_access_tokens` in the clinic schema, with the app sending the clinic slug at login and in an `X-Clinica` header so the middleware could set `search_path` before Sanctum ran.

[ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md) amended that part. With a single schema, the token's owner (the patient, who has a `tenant_id`) identifies the clinic. The header middleware was deleted in `9356b12`, in line with the 2022 minutes' action "Ajustar API /api/v1 e jobs para carregar o tenant (token e payload)". At HEAD the login (POST /api/v1/auth/token) still receives the clinic slug, and protected routes use `auth:sanctum` followed by the `tenant` middleware.

### Consequences

#### Positive

- Revoking access means deleting the token row.
- One token per device, named from the optional `dispositivo` field (`app/Http/Controllers/Api/V1/AuthController.php`).
- No third-party auth dependency.

#### Negative

- Every authenticated request reads the token table.
- Until 2022, token lookup depended on the client sending the right `X-Clinica` header (see the amendment above).

## Evidence

- `contexto/slack/arquitetura.md`, 2021-02-17 10:20–10:30 (decision) and 2021-02-18 15:12–15:20 (token location under schema-per-clinic).
- `4381c6b` (2021-03-02) "feat(api): instala sanctum": `config/sanctum.php`, `composer.json`.
- `e75f608` (2021-03-04) "feat(api): login do paciente por token": `app/Http/Controllers/Api/V1/AuthController.php`, `app/Models/Paciente.php`.
- `9356b12` (2022-07-12) "fix(api): tenant identificado pelo dono do token": deletes `app/Http/Middleware/IdentificarTenantPorCabecalho.php`.
- `contexto/atas/2022-05-20-reuniao-tenancy.md`, "Responsáveis e próximos passos".
- At HEAD: `routes/api.php`, `app/Http/Middleware/IdentificarTenant.php`.
