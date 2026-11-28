# ADR-003: Host production on a single VPS

- Status: Superseded
- Date: 2019-04-02
- Deciders: Rafael Lima (CTO), per the kickoff minutes
- Relations:
  - superseded by [ADR-010](ADR-010-move-production-to-aws-managed-services.md)

## Context and Problem Statement

The MVP needed a production environment by July 2019 for three clinics. Where should it run, and who would operate it?

## Decision Drivers

- Needs Input: the sources record the choice but give no driver for it (see below).

## Considered Options

1. A single VPS contracted by the CTO, running nginx, PHP-FPM, PostgreSQL and cron on the same server.
2. Needs Input: no other hosting option is recorded.

## Decision Outcome

Chosen option: **1, one VPS**. The kickoff minutes list it under "Outros pontos de stack": "Hospedagem: uma VPS contratada pelo Rafael; ele cuida do servidor e dos backups." Under "Infraestrutura", the 2019 architecture document describes:

- nginx, PHP-FPM, PostgreSQL and cron on one server;
- a daily database backup made by the provider;
- e-mail sent through the provider's SMTP;
- deploys with `scripts/deploy.sh`.

### Consequences

#### Positive

- One machine operated by one person, with no extra services to pay for or learn. This is inferred from the setup, not stated as a motive.

#### Negative

- Everything shares one server's resources. In 2020 the team reported Postgres "já fica apertado na VPS de tarde" (Slack #arquitetura, 2020-02-12) and the disk reached 85% (2020-05-06).
- Running more than one application instance was not possible without changing where files and sessions live (see [ADR-011](ADR-011-attachments-in-s3-with-pre-signed-urls.md) and [ADR-012](ADR-012-sessions-in-redis.md)).
- Operations and backups depended on the CTO personally (kickoff minutes).

## Needs Input

- Why a VPS was chosen, and whether a cloud provider or a managed platform was considered in 2019.
- The provider and machine size. The sources only say "uma VPS contratada pelo Rafael".

## Evidence

- `contexto/atas/2019-04-02-kickoff-tecnico.md`, section 2, "Hospedagem" (2019-04-02).
- `docs/ARQUITETURA.md`, "Infraestrutura".
- `48fa4b5` (2019-06-25) "script de deploy na vps": adds `scripts/deploy.sh` and `scripts/crontab`.
- `e4cf1d5` (2020-02-12) adds `scripts/supervisor/horalis-worker.conf` for the worker on the VPS.
- Superseded by `cad4e26` (2021-06-08) "chore: remove script de deploy da vps", which deletes `scripts/deploy.sh`.
