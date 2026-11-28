# ADR-001: Server-rendered Laravel monolith

- Status: Accepted
- Date: 2019-04-02
- Deciders: Helena Duarte (CEO), Rafael Lima (CTO), Juliana Prado (developer)
- Relations: none

## Context and Problem Statement

Horalis started as a three-month MVP for three partner clinics (Clínica Movimento, Odonto Vila Mariana, Clínica Integrar), with production use due in early July 2019. The CEO called the deadline non-negotiable because the partners' first monthly fee started in July. The team was two developers. What stack and application shape should the MVP use?

## Decision Drivers

- A three-month deadline with no room to learn a new stack.
- No capacity to maintain two projects (an API plus a separate front end).
- The MVP screens are forms and lists that need no very dynamic interface.
- The team's existing experience with PHP and Laravel.

## Considered Options

1. A PHP monolith on Laravel with server-side Blade views and no separate front end.
2. A Node back end with a React SPA.

## Decision Outcome

Chosen option: **1, a Laravel monolith rendering Blade views**. The kickoff minutes say the team (Rafael and Juliana) masters PHP and Laravel and had already shipped projects like this. Option 2 was discarded because nobody on the team had real experience with that combination and the MVP deadline could not absorb the learning curve. Rafael noted it might be worth revisiting if a patient app or a richer front end came along, "but not now".

On the first day the default JavaScript front-end scaffolding was deleted from the skeleton ("vamos de blade puro"). The patient API added in 2021 was placed inside the same monolith (see [ADR-008](ADR-008-rest-api-versioned-in-the-url.md)). At HEAD the application is still this single Laravel project.

### Consequences

#### Positive

- No JavaScript build and no second project to deploy. Each screen is a Blade view with a plain CSS file (`docs/ARQUITETURA.md`, "Visão geral").
- The team worked in its known stack and met the July 2019 launch (Slack #arquitetura, 2019-07-01: "MVP no ar pras três parceiras").
- The 2021 API could reuse the same models, tenancy and deployment.

#### Negative

- Every later surface (panel, API, workers, scheduler) ships as one deployable. Migrations and releases affect all of them at once, which is how the 2022 migration incident reached panel, API and reminders together (`docs/postmortems/2022-04-12-deploy-travado.md`).
- Interface richness is limited to server-rendered pages. The kickoff minutes accepted this explicitly for the MVP.

## Evidence

- `contexto/atas/2019-04-02-kickoff-tecnico.md`, section 2 "Stack e forma de construir o sistema" (2019-04-02): decision, motives and the discarded alternative.
- `docs/ARQUITETURA.md`, "Visão geral": monolith, Blade, no front-end build.
- `c5c258b` (2019-04-01) "projeto inicial (laravel 5.8)": `composer.json`, `app/Console/Kernel.php`.
- `92b00f0` (2019-04-01) "remove frontend do skeleton, vamos de blade puro": deletes `package.json` and `resources/js/app.js`.
- At HEAD: `routes/web.php`, `resources/views/layouts/painel.blade.php`, `routes/api.php`.
