# ADR-015: Patient search with Meilisearch

- Status: Rejected
- Date: 2023-06-06
- Deciders: Rafael Lima (CTO), Marcos Teixeira, Thiago Fonseca
- Relations: none

## Context and Problem Statement

In May 2023 the large clinics complained that patient search fails when reception types a name with a typo or without accents. Marcos and Thiago proposed a test of Laravel Scout with Meilisearch, "um buscador que entende quando a pessoa digita 'Joao Sauza' querendo dizer 'João Souza'". Rafael agreed on a two-week trial: "é teste. duas semanas e a gente decide". Should patient search move to a dedicated search engine?

## Decision Drivers

- Tolerance to typos and missing accents in name search (clinic complaints).
- Operating cost of one more stateful service.
- Actual data volume: the largest clinic has about 30 thousand patients.

## Considered Options

1. Laravel Scout + Meilisearch in its own container, indexing patients.
2. Keep searching in the PostgreSQL database, improving the name filter if needed.

## Decision Outcome

Rejected: **option 1 is not adopted**, and the system keeps searching in the database (option 2).

- The trial was built: Scout, a Meilisearch container next to the worker, and an initial index used by the panel's name search (2023-05-16 to 2023-05-18).
- On 2023-05-24 the index for Serra Azul was found stale. Meilisearch had restarted overnight and lost that hour's updates, so a new patient did not appear in search.
- On 2023-06-06 Marcos reported "não compensou": it is one more service to keep (index, reindex on failure, backup, alert), and the difference at the current volume was small. Thiago added that the current database search copes, and the name filter can be improved if needed. Rafael: "era pra isso que servia o teste. pode reverter".
- The three commits were reverted on the same day and the container was turned off on 2023-06-07.

At HEAD there is no Scout, no `config/scout.php` and no Meilisearch service. `PacienteController` searches the database.

### Consequences

#### Positive

- No extra stateful service, index synchronisation or backup to operate.
- The trial gave evidence (volume, an index-loss incident) for the decision instead of an opinion.

#### Negative

- Typo- and accent-insensitive search remains unsolved. The original complaint from the large clinics has no recorded fix.

## Evidence

- `contexto/slack/geral.md`, 2023-05-09 11:00–11:12 (proposal, two-week trial), 2023-05-18 (indexing done), 2023-05-24 (stale index), 2023-06-06 10:30–10:35 (result and revert), 2023-06-07 (container off).
- `a08461f` (2023-05-16) "feat: busca de pacientes com scout (poc)": `config/scout.php`, `app/Models/Paciente.php`.
- `0494bd3` (2023-05-16) "chore: meilisearch no compose": `docker-compose.yml`.
- `8629f57` (2023-05-18) "feat: indexa pacientes no meilisearch": `app/Http/Controllers/PacienteController.php`.
- Reverts on 2023-06-06: `a9de541`, `307e564`, `c99efbb`.
