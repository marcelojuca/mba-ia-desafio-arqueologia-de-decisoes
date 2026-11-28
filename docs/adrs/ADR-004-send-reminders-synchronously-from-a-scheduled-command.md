# ADR-004: Send reminders synchronously from a scheduled command

- Status: Superseded
- Date: 2019-06-03
- Deciders: Juliana Prado (developer), Rafael Lima (CTO)
- Relations:
  - superseded by [ADR-005](ADR-005-redis-queue-with-dedicated-worker.md)

## Context and Problem Statement

The MVP scope included a reminder to the patient before the appointment, sent by e-mail (kickoff minutes, section 1). The kickoff fixed the mechanism only loosely: "Lembretes: comando agendado no cron (detalhes com a Juliana)". How should reminders be produced and sent?

## Decision Drivers

- Three clinics at launch. Rafael: "por enquanto síncrono mesmo, são 3 clínicas".
- Keep the MVP simple, with no extra infrastructure.

## Considered Options

1. An Artisan command, scheduled every 10 minutes, that selects appointments in the next 24 hours and sends each e-mail inline (synchronously) through SMTP.
2. Needs Input: whether a queue was considered in 2019 is not recorded. "por enquanto" implies the synchronous approach was known to be temporary.

## Decision Outcome

Chosen option: **1**. As described in `docs/ARQUITETURA.md`, "Lembretes":

- `php artisan lembretes:enviar` is scheduled in `app/Console/Kernel.php` every 10 minutes, and the server cron calls `schedule:run` every minute.
- The command loops over all clinics, sends the e-mail through the SMTP configured in `.env`, and records `lembrete_enviado_em`.

### Consequences

#### Positive

- No queue, worker or extra service. It ran in about 20 seconds for three clinics (Slack #arquitetura, 2020-02-11).

#### Negative

- The run time grows with the number of reminders and with SMTP latency (one SMTP connection per e-mail). By February 2020 one run took 14 minutes, so the next run started before the previous one ended. Both picked up the same appointments and patients got the reminder two or three times (Slack #arquitetura, 2020-02-11). This led to [ADR-005](ADR-005-redis-queue-with-dedicated-worker.md).

## Needs Input

- Whether asynchronous sending was discussed in 2019 and why it was postponed beyond "são 3 clínicas".

## Evidence

- `contexto/slack/arquitetura.md`, 2019-06-03 15:40 and 15:42: the command is ready, "por enquanto síncrono mesmo, são 3 clínicas".
- `contexto/atas/2019-04-02-kickoff-tecnico.md`, section 2: "Lembretes: comando agendado no cron".
- `docs/ARQUITETURA.md`, "Lembretes".
- `2187466` (2019-06-04) "lembrete de consulta por email": adds `app/Console/Commands/EnviarLembretes.php` and `app/Mail/LembreteConsulta.php`.
- `4115d91` (2019-07-05) "nao mandar lembrete pra agendamento cancelado".
- Superseded by `d79772d` (2020-02-17) "lembretes:enviar vira lembretes:enfileirar", which deletes `app/Console/Commands/EnviarLembretes.php`.
