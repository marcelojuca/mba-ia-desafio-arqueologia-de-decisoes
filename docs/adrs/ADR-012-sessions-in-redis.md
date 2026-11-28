# ADR-012: Sessions in Redis

- Status: Accepted
- Date: 2021-08-10
- Deciders: Rafael Lima (CTO), Thiago Fonseca, Juliana Prado
- Relations:
  - depends on [ADR-005](ADR-005-redis-queue-with-dedicated-worker.md)
  - relates to [ADR-011](ADR-011-attachments-in-s3-with-pre-signed-urls.md)

## Context and Problem Statement

Panel sessions used Laravel's default file driver (`storage/framework/sessions`, `docs/ARQUITETURA.md`, "Autenticação"). When the second application instance went live behind the load balancer on 2021-08-09, staff were "sendo deslogada do nada". Juliana explained: "sessão também tá em arquivo... trocou de instância, perdeu a sessão". This was the same incident that exposed the attachment problem ([ADR-011](ADR-011-attachments-in-s3-with-pre-signed-urls.md)). Where should sessions be stored so that any instance can read them?

## Decision Drivers

- Any instance must accept any logged-in user.
- Reuse infrastructure already in production. Redis was already running on ElastiCache for the queue ([ADR-005](ADR-005-redis-queue-with-dedicated-worker.md)).

## Considered Options

1. Redis session driver on the existing connection.
2. Needs Input: no alternative (database sessions, sticky sessions at the load balancer) is recorded.

## Decision Outcome

Chosen option: **1, Redis**. Rafael, 2021-08-10: "no mesmo movimento a sessão vai pro Redis, que a gente já tem no ElastiCache"; "sessão é só SESSION_DRIVER=redis, usa a conexão que já existe". The same commit also set the cache to Redis. At HEAD `config/session.php` and `config/cache.php` default to `redis`.

### Consequences

#### Positive

- Users stay logged in across instances. The two instances went back into the load balancer on 2021-08-18.
- No new service, only a configuration change.

#### Negative

- Redis now holds queue, cache and sessions. An outage logs everyone out and stops reminders at the same time. This is inferred from the configuration; no incident is recorded.

## Needs Input

- Whether database-backed or sticky sessions were considered.

## Evidence

- `contexto/slack/arquitetura.md`, 2021-08-10 10:46–10:47 (problem), 11:06 and 11:13 (decision), 2021-08-18 08:50 (done).
- `4e96d46` (2021-08-17) "feat: sessões no redis": `config/session.php`, `config/cache.php`, `.env.example`.
- At HEAD: `config/session.php` (`SESSION_DRIVER` default `redis`).
