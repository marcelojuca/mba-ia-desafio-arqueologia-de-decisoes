# ADR-006: Reminder channel interface

- Status: Accepted
- Date: 2020-03-10
- Deciders: Rafael Lima (CTO), Helena Duarte (CEO), Marcos Teixeira, Juliana Prado
- Relations:
  - amended by [ADR-016](ADR-016-whatsapp-cloud-api-with-sms-fallback.md)

## Context and Problem Statement

On 2020-03-10 the team decided to add SMS reminders ([ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md)). Helena asked to "deixa preparado" for WhatsApp, which clinics were also requesting. At that point the reminder job built and sent an e-mail directly. How should the job send reminders so that the channel can change and new channels can be added?

## Decision Drivers

- SMS now; WhatsApp expected "um dia" (Helena, Slack #arquitetura, 2020-03-10).
- The job should not call the SMS provider directly (Rafael).

## Considered Options

1. An interface `CanalLembrete` with `enviar($paciente, $mensagem)`. E-mail and SMS become implementations, WhatsApp later another one, and the job depends only on the interface.
2. Call each provider directly from the job.

Needs Input: no other design (for example Laravel Notifications channels) is recorded as discussed. Option 2 is the status quo that Rafael ruled out ("o job não chama o Twilio direto").

## Decision Outcome

Chosen option: **1, the `CanalLembrete` interface**. Rafael, 2020-03-10 10:24: "cria uma interface `CanalLembrete` com `enviar($paciente, $mensagem)`, e o e-mail vira só uma implementação dela. o SMS é outra implementação. quando vier whatsapp é só mais uma." Channel selection was kept simple: "um canal pra todo mundo, configurado no .env".

The interface was implemented the same day. The existing e-mail became `EmailCanal`, bound in the service container.

### Consequences

#### Positive

- Adding SMS two days later meant plugging in a new class (`8aad430`).
- In 2023 WhatsApp entered as another implementation plus a fallback chain "quase não mexemos no job". Juliana: "a interface de 2020 se pagou" (`contexto/slack/geral.md`, 2023-09-12).

#### Negative

- With one global channel in `.env`, a clinic cannot choose its channel, and a failed send does not try another channel. This was changed by [ADR-016](ADR-016-whatsapp-cloud-api-with-sms-fallback.md), which added `aceita()` to the interface and an ordered chain of channels.

## Evidence

- `contexto/slack/arquitetura.md`, 2020-03-10 10:22–10:30.
- `850b301` (2020-03-10) "interface de canal pros lembretes": adds `app/Lembretes/CanalLembrete.php` and `app/Lembretes/Canais/EmailCanal.php`, and updates `app/Jobs/EnviarLembreteAgendamento.php`.
- `contexto/slack/geral.md`, 2023-09-12 10:05–10:06: the interface reused for WhatsApp.
- At HEAD: `app/Lembretes/CanalLembrete.php`.
