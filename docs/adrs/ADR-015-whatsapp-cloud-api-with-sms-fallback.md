# ADR-015: WhatsApp Cloud API as main reminder channel with SMS fallback

- Status: Accepted
- Date: 2023-09-12
- Deciders: Rafael Lima (CTO), Marcos Teixeira, Juliana Prado, Beatriz Nogueira
- Relations:
  - amends [ADR-006](ADR-006-reminder-channel-interface.md)
  - amends [ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md)

## Context and Problem Statement

Since 2020 reminders went by SMS through Twilio to every clinic ([ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md)), with one channel configured globally ([ADR-006](ADR-006-reminder-channel-interface.md)). Clinics had asked for WhatsApp since 2020 (Helena: "eu peço isso desde 2020"). In July and August 2023 a pilot with 40 clinics sent reminders over WhatsApp. Should WhatsApp become the reminder channel, through which integration, and what happens when it cannot be used?

## Decision Drivers

- No-shows: 18% with SMS against 11% with WhatsApp in the pilot.
- SMS is expensive per message, and patients read it much less than WhatsApp (Rafael).
- Patient consent: WhatsApp only for patients with `aceita_whatsapp`.
- Avoid one more intermediary holding patient data (Juliana).

## Considered Options

1. Stay on SMS only.
2. WhatsApp through a Business Solution Provider (BSP).
3. WhatsApp directly through Meta's Cloud API, with SMS as the fallback.

## Decision Outcome

Chosen option: **3**. Announced by Rafael on 2023-09-12: "a partir de hoje o WhatsApp é o canal principal dos lembretes em todas as clínicas. SMS fica de fallback." WhatsApp goes only to patients with `aceita_whatsapp`. Without consent, or if the message fails, SMS goes out as before.

- **Option 1** was rejected because SMS "é o 18% do piloto" and is expensive.
- **Option 2** was rejected because the team looked at two BSPs. They charge per message on top of Meta's price and would be one more intermediary storing patient data (Juliana).
- **For option 3:** the direct Cloud API "ficou simples": a template approved in Meta's manager and one HTTP call per reminder.

Implementation, as described by Marcos ("mais uma implementação do `CanalLembrete`, com uma cadeia que tenta o whatsapp e cai pro sms. quase não mexemos no job"):

- `WhatsAppCloud` is a new channel.
- The interface gains `aceita()`.
- `CanalComFallback` tries the channels in the order of `config/lembretes.php` (`whatsapp`, `sms`).
- `FabricaDeCanais` builds the chain.
- Consent is a patient field edited in the panel; in the app it came "na próxima versão" (Beatriz).

This amends [ADR-006](ADR-006-reminder-channel-interface.md), where a single global channel becomes an ordered chain with per-patient eligibility, and [ADR-007](ADR-007-sms-via-twilio-as-reminder-channel.md), where SMS becomes the fallback.

### Consequences

#### Positive

- Lower no-show rates in the pilot clinics (18% → 11%), announced to clients as "nas clínicas do piloto".
- No BSP fee and no extra processor of patient data.
- A failure on one channel falls through to the next, and only fails the job when every channel fails (`FalhaNoEnvioDoLembrete`).

#### Negative

- Dependency on Meta templates and their approval, plus a second provider (Twilio) kept for the fallback.
- Patients without consent still receive SMS at SMS cost.
- The e-mail channel no longer fits in the chain: `FabricaDeCanais` cannot build `email`. The class was deleted as dead code in `5b4aca3` (2023-12-05). No separate decision is recorded for that.

## Evidence

- `contexto/slack/geral.md`, 2023-09-12 10:00–10:32: announcement, pilot figures, design, rejected alternatives (SMS only, BSP).
- `174d1ba` (2023-09-05) "feat: canal de whatsapp pela cloud api": `app/Lembretes/Canais/WhatsAppCloud.php`, `config/lembretes.php`.
- `e1dc55f` (2023-09-06) opt-in: `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`.
- `16d93d2` (2023-09-12) "feat: whatsapp como canal principal com fallback para sms": `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `app/Lembretes/CanalLembrete.php`.
- `0e38e8f` (2023-09-19) tests of the fallback; at HEAD `tests/Unit/CanalComFallbackTest.php`.
