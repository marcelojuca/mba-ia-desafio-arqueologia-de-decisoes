# ADR-007: SMS via Twilio as the reminder channel

- Status: Accepted
- Date: 2020-03-10
- Deciders: Rafael Lima (CTO), Helena Duarte (CEO), Marcos Teixeira, Juliana Prado
- Relations:
  - depends on [ADR-006](ADR-006-reminder-channel-interface.md)
  - amended by [ADR-016](ADR-016-whatsapp-cloud-api-with-sms-fallback.md)

## Context and Problem Statement

In March 2020 Helena reported that the six clinics she had talked to all said the same thing: patients do not read e-mail. Odonto Vila Mariana measured no-shows of 22% in February. Reminders went out only by e-mail. Which channel should reminders use?

## Decision Drivers

- Reduce no-shows. Patients do not open e-mail, "não é questão de horário" (Helena).
- Deliver quickly. The official WhatsApp integration was "bem burocrático" at the time, SMS "dá pra fazer rápido" (Juliana).
- Use an external provider rather than building anything in-house (Rafael).

## Considered Options

1. Keep e-mail only and improve the text and timing, for example 24 hours and again 2 hours before (Marcos).
2. SMS through an external provider.
3. WhatsApp.

## Decision Outcome

Chosen option: **2, SMS through Twilio**.

- **Option 1** was rejected. Rafael: "ficar só no e-mail não resolve as faltas".
- **Option 3** was postponed as more complicated and bureaucratic. Rafael kept the door open through [ADR-006](ADR-006-reminder-channel-interface.md).
- **Twilio** was picked because it has a simple API and a Brazilian number (Rafael, 2020-03-10 10:18).

SMS went to production for the three partner clinics first on 2020-03-16, with the rest the following week if no problem appeared. The same day the default of `LEMBRETES_CANAL` became `sms` (`ecca671`), one channel for everyone. From then on the e-mail implementation stayed in the code but was no longer the configured channel.

### Consequences

#### Positive

- Reminders reach patients who do not read e-mail. This is the stated purpose. No before-and-after figure is recorded for 2020.
- Delivered in six days because it was plugged into the existing interface and queue ([ADR-005](ADR-005-redis-queue-with-dedicated-worker.md)).

#### Negative

- Cost per message ("uns centavos", Slack 2020-03-11). In 2023 SMS was described as "caro por mensagem e paciente lê muito menos que whatsapp" (`contexto/slack/geral.md`, 2023-09-12).
- Dependency on an external provider. Twilio instability on 2024-03-11 caused stuck and repeated jobs (Slack #arquitetura, 2024-03-12).
- Phone number normalisation becomes necessary (`13eb367`, numbers without area code).

## Needs Input

- Whether other SMS providers were compared with Twilio, and the cost figures in Marcos's spreadsheet (mentioned 2020-03-11, not exported).

## Evidence

- `contexto/slack/arquitetura.md`, 2020-03-10 10:02–10:31 (problem, options, decision); 2020-03-16 11:45 (rollout).
- `8aad430` (2020-03-12) "canal de sms (twilio)": `app/Lembretes/Canais/SmsTwilio.php`, `config/lembretes.php`, `composer.json`.
- `ecca671` (2020-03-16) "config dos lembretes no env": `config/lembretes.php` default `sms`, `.env.example`.
- `4c4d6a8` (2020-05-06) tests of the channels.
- At HEAD: `app/Lembretes/Canais/SmsTwilio.php`, now the fallback channel in `config/lembretes.php`.
