# ADR-005: Redis queue with a dedicated worker

- Status: Accepted
- Date: 2020-02-12
- Deciders: Rafael Lima (CTO), Marcos Teixeira, Juliana Prado
- Relations:
  - supersedes [ADR-004](ADR-004-send-reminders-synchronously-from-a-scheduled-command.md)

## Context and Problem Statement

On 2020-02-11 Clínica Movimento complained that patients were getting the same reminder two or three times. The synchronous `lembretes:enviar` had taken 14 minutes the day before. Because cron starts it every 10 minutes, a new run began before the previous one finished, and both sent the same appointments. Sending was synchronous, with one SMTP connection per e-mail, and the VPS's SMTP got slow in the afternoon. Adding `withoutOverlapping` would stop the duplicates, but the next run would be skipped and reminders would arrive late. How do we take sending out of the command?

## Decision Drivers

- Stop duplicate reminders.
- Keep the selection run short, independent of SMTP latency.
- Do not add load to the PostgreSQL server, which was already tight on the VPS in the afternoon.
- Do not adopt a cloud provider just for a queue.

## Considered Options

1. Laravel queue on the **database** driver (`jobs` table).
2. Laravel queue on **Redis**, with a worker in its own container.
3. Laravel queue on **Amazon SQS**.

## Decision Outcome

Chosen option: **2, Redis plus a dedicated worker**. The reasons for discarding the others come from Slack #arquitetura, 2020-02-12:

- **Database driver.** Rafael did not want it: the worker polls and locks the `jobs` table all the time, which would weigh on Postgres, and it was unclear in which schema that table would live. Marcos had pointed out it was the easiest, needing no new service.
- **SQS.** "a gente nem tá na aws" (Juliana). Rafael: "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê."
- **Redis.** It is light, runs in a container on the VPS, and the worker runs in a separate container.

Shape agreed on the same day:

- The command becomes `lembretes:enfileirar`. It only selects what must be sent and dispatches one `EnviarLembreteAgendamento` job per reminder on the `notificacoes` queue, kept apart from `default` "pq vai ter outras coisas lá".
- `withoutOverlapping` is added to the schedule as well.
- A cache lock per appointment prevents dispatching the same reminder twice if the worker falls behind (Juliana's point, implemented in `8142e75`).

At HEAD the worker is still `queue:work redis --queue=notificacoes,default` (`docker-compose.yml`).

### Consequences

#### Positive

- The selection command went from minutes to about 3 seconds (Slack, 2020-02-17). The day after the deploy there were no more complaints of duplicates (2020-02-18).
- Failed jobs stay in Redis and can be retried. During the 2022 incident they were reprocessed with `queue:retry` (`docs/postmortems/2022-04-12-deploy-travado.md`).
- The same queue later carried the SMS and WhatsApp channels ([ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md), [ADR-015](ADR-015-whatsapp-cloud-api-with-sms-fallback.md)).

#### Negative

- Redis and a worker process become production dependencies to run and monitor (supervisor on the VPS, later its own container).
- Timeouts of job, worker and `retry_after` must be kept consistent. In 2024 a job timeout above the worker timeout led to stuck and repeated SMS (Slack #arquitetura, 2024-03-12; `83763e2`).

## Evidence

- `contexto/slack/arquitetura.md`, 2020-02-11 09:14–11:02 (problem) and 2020-02-12 10:10–10:29 (options and decision); 2020-02-17 (deployed, 3 s); 2020-02-18 (no duplicates).
- `e4cf1d5` (2020-02-12) "redis e worker no docker-compose": `docker-compose.yml`, `scripts/supervisor/horalis-worker.conf`.
- `2fb26b9` (2020-02-13) "job de envio do lembrete": `app/Jobs/EnviarLembreteAgendamento.php`, `config/queue.php`.
- `d79772d` (2020-02-17) adds `app/Console/Commands/EnfileirarLembretes.php`; `6252025` (2020-02-19) failed-jobs table; `8142e75` (2020-02-27) "evita lembrete duplicado na fila".
- At HEAD: `app/Console/Kernel.php` (`everyTenMinutes()->withoutOverlapping()`), `docker-compose.yml` service `worker`.
