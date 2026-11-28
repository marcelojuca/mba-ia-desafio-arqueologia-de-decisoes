# ADR-013: Field-level encryption of CPF and clinical notes

- Status: Accepted
- Date: 2022-05-04
- Deciders: Rafael Lima (CTO), Helena Duarte (CEO), on the recommendation of Paula Mendes (external DPO)
- Relations: none

## Context and Problem Statement

After the April 2022 migration incident, the team was evaluating whether to stop separating each clinic in its own schema and keep all clinics' data together ([ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md)). Rafael and Helena consulted the DPO. Her written answer of 2022-05-03 says unification is not forbidden by the LGPD, but "muda o nível de proteção que hoje vem 'de graça' pela separação". How should sensitive patient data be protected if the physical separation goes away?

## Decision Drivers

- Clinical notes are health data, which is sensitive, and CPF identifies the patient. Both must be unreadable to anyone looking directly at the table (DPO, point 1).
- RDS disk encryption protects against a stolen disk or backup, not against application access or a badly written query that returns another clinic's rows (DPO, point 2).
- Reception searches patients by CPF all the time, so search must keep working (DPO, point 3).
- The encryption key and the hash key must be kept apart from the database (DPO, point 3).

## Considered Options

1. Rely on the database's encryption at rest only.
2. Encrypt `cpf` and `notas_clinicas` field by field in the application, and store a keyed hash of the CPF next to it for search.

## Decision Outcome

Chosen option: **2**. The DPO rejected option 1 explicitly ("A criptografia em repouso do banco gerenciado não basta"). She recommended encrypting in the application and adding a CPF "impressão digital": a keyed hash that always gives the same value for the same CPF but cannot be reversed. She also required that unification happen only after encryption is in production and the existing data converted. Rafael accepted on 2022-05-04: "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o hash para a busca por CPF do jeito que você descreveu."

As implemented and recorded in the tenancy minutes ("Condição para a migração"):

- Laravel's `encrypted` cast on `Paciente.cpf` and `Agendamento.notas_clinicas`.
- A `cpf_hash` column computed with HMAC-SHA256 under its own key (`CPF_HASH_KEY`), used by the CPF search.
- A command to convert the existing data in all schemas.

[ADR-014](ADR-014-single-schema-with-tenant-id-and-global-scope.md) depends on this decision.

### Consequences

#### Positive

- Reading the `pacientes` or `agendamentos` table directly shows ciphertext for CPF and notes, which was the DPO's goal.
- CPF search keeps working through `cpf_hash`.
- It made the move to a single schema acceptable to the DPO.

#### Negative

- CPF and notes cannot be filtered, sorted or partially matched in SQL. Only exact CPF match through the hash works.
- Losing or rotating `APP_KEY` or `CPF_HASH_KEY` makes the data unreadable or the hashes stale. No rotation procedure is recorded.
- Existing rows needed a one-off conversion (`1896d92`), and the minutes flagged a pending confirmation that it ran in every schema.

## Evidence

- `contexto/emails/2022-05-03-dpo-criptografia.md`: DPO e-mail of 2022-05-03 17:42, and Rafael's reply of 2022-05-04 09:15 (decision) forwarded to the team at 09:21.
- `contexto/atas/2022-05-20-reuniao-tenancy.md`, "Condição para a migração".
- `1be1d22` (2022-05-10) "feat: criptografia de cpf e notas clínicas": `app/Models/Paciente.php`, `app/Models/Agendamento.php`.
- `98ff77d` (2022-05-12) "feat: busca de paciente por cpf com hash": `app/Criptografia/HashCpf.php`, `config/app.php`.
- `1896d92` (2022-05-17) adds `app/Console/Commands/CriptografarDadosPacientes.php`; `0b019de` (2022-05-24) tests.
