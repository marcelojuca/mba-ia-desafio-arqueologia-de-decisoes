# ADR-008: REST API versioned in the URL

- Status: Accepted
- Date: 2021-02-17
- Deciders: Rafael Lima (CTO), Beatriz Nogueira, Marcos Teixeira
- Relations:
  - relates to [ADR-001](ADR-001-server-rendered-laravel-monolith.md)

## Context and Problem Statement

In February 2021 Rafael and Beatriz scoped the first patient app: see free slots, book, list appointments and cancel. Until then everything was Blade. The app needs an API, and app-store apps cannot be forced to update, so some patients keep an old version for months. What style should the API have, and how should it evolve without breaking installed apps?

## Decision Drivers

- Installed apps stay on old versions for months, so a published contract must not break (Beatriz).
- Versions should be easy to see in logs and easy to route.
- Keep it simple, and keep the API inside the existing monolith ("a api mora no mesmo monolito, em routes/api.php", Rafael).

## Considered Options

1. REST with the version in the URL (/api/v1/...). A breaking change becomes /api/v2 while v1 stays alive.
2. REST with the version in a request header (Marcos: "versão no header não seria mais 'correto'?").

## Decision Outcome

Chosen option: **1, version in the URL**. Beatriz: "na URL é mais fácil de enxergar no log e de rotear. e no app é só a base url." Rafael: "vai de URL. simples". The final summary (10:30) was "REST, /api/v1, Sanctum com um token por dispositivo". Authentication is recorded separately in [ADR-009](ADR-009-sanctum-opaque-tokens-for-the-patient-app.md).

v1 went to production on 2021-03-24. On 2023-08-01 Beatriz recorded that app 3.0 still uses /api/v1 ("não precisou de v2"). At HEAD `routes/api.php` has only the `v1` prefix.

### Consequences

#### Positive

- Installed apps keep working across server releases. App 3.0 did not need v2, and the Laravel 10 upgrade did not change the API externally (Slack, 2023-07-05).
- The version is visible in every log line and route.

#### Negative

- Every change to v1 must stay backward compatible, for example the 2021 pagination and the 2024 rescheduling added through an optional `reagendar_de` field (`09c6423`). A real break means running v1 and v2 side by side.
- The API shares the monolith's deploy, so a panel release can break the app. In the 2022 incident, GET /api/v1/agendamentos returned 500 (`docs/postmortems/2022-04-12-deploy-travado.md`).

## Needs Input

- The 2019 architecture document planned "uma API GraphQL" for a React Native app (`docs/ARQUITETURA.md`, "Próximos passos"). No source says whether GraphQL was reconsidered in 2021 or why it was dropped.

## Evidence

- `contexto/slack/arquitetura.md`, 2021-02-17 10:00–10:30 (decision); 2021-03-24 (in production); 2023-08-01 (app 3.0 still on v1).
- `e75f608` (2021-03-04) "feat(api): login do paciente por token": `routes/api.php`, `app/Http/Controllers/Api/V1/AuthController.php`.
- `c1f87bc` (2021-03-09), `5d1b376` (2021-03-11), `b267361` (2021-03-17), `4f09b9c` (2021-03-23): the v1 endpoints and their tests.
- At HEAD: `routes/api.php` (`Route::prefix('v1')`), `app/Http/Controllers/Api/V1/AgendamentoController.php`.
