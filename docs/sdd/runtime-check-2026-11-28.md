# Runtime check of the HLD against the running app — 2026-11-28

Brought up with `cp .env.example .env && docker compose up -d --build` on `main` @ `315d384`; seed test accounts only, localhost only. Each line is an observed result.

## Topology (HLD §2)

- `docker compose ps`: nginx, app (healthy), worker, scheduler, postgres 16.15 (healthy), redis 7.2.16 (healthy), s3 (adobe/s3mock 4.7.0) — the 7 services of the HLD table.
- `GET /health` → 200 `{"status":"ok"}`.

## Data model and security (HLD §5, §8)

- Schemas: only `public`; `tenants` has no `schema` column.
- `tenant_id` on agendamentos, anexos, bloqueios, disponibilidades, lista_espera, pacientes, profissionais, servicos, users; nullable = YES (HLD risk confirmed).
- `pacientes.cpf` and `agendamentos.notas_clinicas` stored as Laravel ciphertext (`eyJpdiI6…`); `cpf_hash` length 64 (HMAC-SHA256 hex).
- Times stored as clinic-local wall clock: reminder marked 08:11 while DB `now()` was 11:11 UTC.

## Panel and tenancy (HLD §4, §8, §10)

- Staff login → 302 to `/agenda`; `/agenda` 200.
- Sessions in Redis db0 (one key per session); `storage/framework/sessions` empty.
- Own-clinic patient page 200; other clinic's patient page **404**; other clinic's patient absent from the list.
- Professional role reaches `/agenda`, `/pacientes`, `/profissionais`, `/lista-espera`, `/agendamentos/novo` (all 200) — HLD risk "roles stored but not enforced" confirmed.

## Patient API (HLD §6)

- `POST /api/v1/auth/token` → 201 `{paciente, tipo, token}`; wrong clinic slug → 422; no token → 401.
- `GET /api/v1/agendamentos` → 200, paginated (`data`, `links`, `meta`), `X-RateLimit-Limit: 60`.
- `GET /api/v1/horarios` weekday → 200 with slots; past date → 422.
- New token row `expires_at = NULL` — HLD risk "tokens never expire" confirmed.

## Reminders (HLD §4)

- 5 appointments due; `lembretes:enfileirar` → "5 lembrete(s) enfileirado(s)"; worker ran 5 `EnviarLembreteAgendamento` jobs.
- Patient with `aceita_whatsapp` → "Lembrete enviado por whatsapp (driver log)"; patient without consent → "… por sms (driver log)" (fallback chain).
- 5 rows got `lembrete_enviado_em`; second run → "0 lembrete(s) enfileirado(s)".

## Attachments (HLD §4, §8)

- Panel upload → 302; key `tenants/1/agendamentos/1/<uuid>.txt` in bucket `horalis-anexos`.
- `GET /anexos/1` → redirect to pre-signed URL with `X-Amz-Expires=600` (10 min); download 200 with the file content.
- Other clinic's staff `GET /anexos/1` → 404.
- Note: the dev stand-in s3mock also serves the object without a signature (200). It does not enforce auth; the production bucket blocks public access (Slack #arquitetura 2021-08-10). Recorded afterwards as a low-impact risk in the HLD (PR #4).

## C4 / PlantUML

- Official `plantuml.jar` v1.2026.10 (latest release): `-checkonly "docs/c4/*.puml"` exit 0.
- C1, C2, C3 rendered and inspected: no overlap, only current elements.
- Mermaid on GitHub: ADR graph and the three HLD diagrams (topology, sequence, ER) render.
