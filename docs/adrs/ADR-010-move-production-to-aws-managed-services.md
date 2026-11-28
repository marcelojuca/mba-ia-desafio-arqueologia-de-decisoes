# ADR-010: Move production to AWS managed services

- Status: Accepted
- Date: 2021-05-11
- Deciders: Needs Input (Rafael Lima announced the result)
- Relations:
  - supersedes [ADR-003](ADR-003-host-production-on-a-single-vps.md)

## Context and Problem Statement

From 2019 production ran on one VPS ([ADR-003](ADR-003-host-production-on-a-single-vps.md)). By June 2021 it ran on AWS. On 2021-06-07 Rafael wrote: "a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá. a VPS desliga dia 30". The postmortem of April 2022 describes the resulting setup: managed PostgreSQL on RDS (one instance), two application instances behind a load balancer, a worker container, managed Redis on ElastiCache, Sentry, and a deploy pipeline. The sources record the move only after it happened. The discussion that led to it is not in the exported material.

## Decision Drivers

- Needs Input: no source states why the team left the VPS.

## Considered Options

1. Stay on the VPS.
2. Move to AWS managed services (RDS, ElastiCache, application and worker on AWS, a load balancer).
3. Needs Input: no other provider or option is recorded.

## Decision Outcome

Chosen option: **2, AWS managed services**. The evidence of the move in the repository:

- `69b2887` (2021-05-11) configures the app to run behind a load balancer: `TrustProxies` trusts all proxies, and logs go to stderr instead of a daily file.
- `cad4e26` (2021-06-08) removes the VPS deploy script, crontab and supervisor configuration.
- `d93c79b` (2021-06-15) gives the scheduler its own container.

The motive and the alternatives are not answered by the sources (see Needs Input). Earlier messages show only context. In 2020 Rafael refused SQS: "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê" ([ADR-005](ADR-005-redis-queue-with-dedicated-worker.md)). The VPS was tight on CPU and disk ("o Postgres, que já fica apertado na VPS de tarde", 2020-02-12; disk at 85%, 2020-05-06). Neither is stated as the reason for the move.

### Consequences

#### Positive

- Managed database and Redis, with disk encryption at rest on the database (mentioned by the DPO, `contexto/emails/2022-05-03-dpo-criptografia.md`).
- Horizontal scaling became possible. A second instance was added in August 2021, once attachments and sessions stopped depending on the local disk ([ADR-011](ADR-011-attachments-in-s3-with-pre-signed-urls.md), [ADR-012](ADR-012-sessions-in-redis.md)).
- Deploys go through a pipeline instead of `scripts/deploy.sh`.

#### Negative

- Running several instances exposed state kept on the local disk. On 2021-08-10 attachments returned 404 and users were logged out until the second instance was removed (Slack #arquitetura).
- RDS connection limits became a constraint ("o limite de conexões do RDS já é uma preocupação hoje", `contexto/atas/2022-05-20-reuniao-tenancy.md`, option b).
- One RDS instance remains a single database for all clinics (postmortem, "Contexto da infraestrutura").

## Needs Input

- Why production left the VPS, and who decided it.
- When the decision was taken. The date above is the earliest commit of the move (`69b2887`), not a recorded decision.
- Which alternatives were considered (another VPS, other clouds, a PaaS) and why AWS was chosen.
- Whether the cost of the move was weighed and against what.

## Evidence

- `contexto/slack/arquitetura.md`, 2021-06-07 09:35: migration finished, RDS, ElastiCache, application and worker on AWS, VPS off on the 30th.
- `docs/postmortems/2022-04-12-deploy-travado.md`, "Contexto da infraestrutura" (2022-04-14).
- `69b2887` (2021-05-11) "chore: configuração para rodar atrás do load balancer": `app/Http/Middleware/TrustProxies.php`, `.env.example`.
- `cad4e26` (2021-06-08) "chore: remove script de deploy da vps": removes `scripts/deploy.sh` and `scripts/supervisor/horalis-worker.conf`.
- `d93c79b` (2021-06-15) "feat(infra): scheduler em contêiner próprio": `docker-compose.yml`.
- `3f8c39d` (2021-06-22) adds a health check route in `routes/web.php`.
