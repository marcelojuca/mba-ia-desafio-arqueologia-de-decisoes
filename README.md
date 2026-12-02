# Horalis — Decision Archaeology

> **Exercise:** [Full Cycle MBA — Arqueologia de Decisões](https://plataforma.fullcycle.com.br/courses/a091b0fe-a5c6-4287-a3d3-1ec61defcfd3/413/224/266/conteudos?projeto=70&fase=314) · Original brief at the base commit: [README.md @ 683762f](https://github.com/devfullcycle/mba-ia-desafio-arqueologia-de-decisoes/blob/683762ff17c93179b597bb06c703a80d82d82d06/README.md)

This fork reconstructs the architectural decisions of Horalis (2019–2025) and describes the system as it is today. The only inputs were the code, the git history and the incomplete traces in `contexto/`, `docs/ARQUITETURA.md` and `docs/postmortems/`. This README tells how the work was done with AI and how to navigate the result.

## Table of Contents

- [Where everything is](#where-everything-is)
- [AI tools and their roles](#ai-tools-and-their-roles)
- [How the work was organised](#how-the-work-was-organised)
- [Prompts](#prompts)
- [Where the AI was wrong](#where-the-ai-was-wrong)
- [How to verify](#how-to-verify)

## Where everything is

Suggested reading order:

1. **[docs/adrs/README.md](docs/adrs/README.md)**, the entry point to the decisions. It has the timeline, the relation graph (Mermaid), the "what is current" table, the open `Needs Input` questions and the 13 candidates discarded by the 3 Es rule.
2. **[docs/adrs/](docs/adrs/)**: 15 ADRs in MADR format, `ADR-001` to `ADR-015`. Start with the ones that are still current: [ADR-001](docs/adrs/ADR-001-server-rendered-laravel-monolith.md), [ADR-014](docs/adrs/ADR-014-single-schema-with-tenant-id-and-global-scope.md), [ADR-015](docs/adrs/ADR-015-whatsapp-cloud-api-with-sms-fallback.md).
3. **[docs/HLD.md](docs/HLD.md)**: the system at HEAD, with objective, architecture, components, flows, data model, interfaces, scalability, security, observability, risks, and a list of what no longer exists.
4. **[docs/c4/](docs/c4/)**: [C1 context](docs/c4/horalis-c1.puml), [C2 containers](docs/c4/horalis-c2.puml) and [C3 components](docs/c4/horalis-c3.puml), in PlantUML with the C4 standard library.
5. **[docs/adrs/_mapping/decision-inventory.md](docs/adrs/_mapping/decision-inventory.md)**: the working map behind the ADRs, with every candidate, its time window, its 3 Es verdict and the current-state facts. It is an intermediate artifact, not an ADR.

The planning documents (PRD, per-feature spec, plan, contract, and the checking scripts) live on the [`sdd` branch](https://github.com/marcelojuca/mba-ia-desafio-arqueologia-de-decisoes/tree/sdd/docs/sdd). They are kept off `main` because the exercise allows changes only in `docs/adrs/`, `docs/HLD.md`, `docs/c4/` and `README.md`.

[Back to Table of Contents](#table-of-contents)

## AI tools and their roles

| Tool | Role |
|---|---|
| **Claude Code** (CLI, model Claude Opus 5.5) | The working agent. It read the history (`git log`, `git show`) and the code at HEAD, cross-checked the traces, drafted every document, and ran the checks. |
| **`sdd` plugin for Claude Code** (spec-driven development) | Structured the job as a product with six features (inventory, ADRs, index, HLD, C4, README), each with a spec, a plan and a **contract** of verifiable items derived from the exercise's acceptance criteria. The skills used, and how: **`prd-writer`** was invoked and produced the PRD and `prd-progress.json`. **`spec-writer`** was invoked, but its batch mode refuses a batch spanning waves, so the spec, plan and contract of each feature were then written by Claude one wave at a time, following the skill's templates without its interview. **`evaluator`** produced the canonical verdict for all six features after delivery. A runner following the skill's procedure ran the contract's quality gates, exercised every contract item directly, and wrote `eval-report-*.md` and the verdict into `prd-progress.json`. All six ended `clean` (reports on the `sdd` branch). **`implement-feature`**, **`fix-runner`** and **`implement-and-evaluate`** were not used. The deliverables were written directly, and no contract item failed, so there was nothing for `fix-runner` to correct. |
| **Checking scripts written during the work** (`check-evidence.sh`, `check-adrs.py`, `check-index.py`, `check-hld.py`, on the `sdd` branch) | The "don't trust, verify" layer. They run the same checks as the evaluator: `git cat-file -e` for every hash, `git log main -- <path>` for every path, numbering, dates, statuses, sections, mirrored relations, Mermaid edges against the metadata, removed elements in the HLD. |
| **PlantUML 1.2026.3** | `-checkonly` on the three C4 files as soon as they were written, plus a PNG render to inspect the layout. |
| **GitHub CLI (`gh`)** | Fork, pull requests and merges into the fork's `main` (merge commits only, never rebase or squash over the base history). |

The professor's ADR and C4 plugins were deliberately **not** used. The brief warns that the ADR generator translates statuses and `Needs Input` and does not cite commits, and the C4 generator expects an FDD that this repository does not have. The HLD played that role for the C4 diagrams.

My role was to conduct the work: choose the approach (SDD, English deliverables, the separate `sdd` branch), decide what counts as an ADR, and require that every "why" point to a line in a source.

[Back to Table of Contents](#table-of-contents)

## How the work was organised

1. **Fork and full clone.** Not shallow, because the history is the material. Base commit `683762f`.
2. **PRD.** The deliverables were written as six features with acceptance criteria taken from the exercise, in dependency order: inventory → ADRs → index and HLD → C4 → README.
3. **Read the traces first, all of them.** The reading order was `contexto/LEIA-ME.md` (the curator's warning that the material is incomplete and people speak from memory), then `docs/ARQUITETURA.md`, the 2019 kickoff minutes, the 2022 postmortem, the DPO e-mail, the 2022 tenancy minutes, and both Slack channels.
4. **Then the history.** The full `git log --reverse` (163 commits, none with a message body except three reverts), `git show --stat` on every commit that adds, removes or replaces infrastructure or a cross-cutting mechanism, and the `docker-compose.yml` service list at every commit that touched it.
5. **Then the code at HEAD.** `docker-compose.yml`, `config/`, `routes/`, `app/Tenancy/`, `app/Lembretes/`, `app/Anexos/`, migrations.
6. **F01, decision inventory.** 28 candidates, each with a window (first record to last implementing commit), sources, motives found, missing motives, divergences and a 3 Es verdict. 15 became ADRs and 13 were discarded (after the course review moved the Meilisearch trial out of the ADRs, see item 6 below).
7. **F02, ADRs.** Written from the inventory only. Each ADR's date is the date of a cited commit or trace, and every relation is mirrored.
8. **F03 index and F04 HLD.** The HLD was written from the code, with removed elements confined to a "No longer present" list.
9. **F05, C4.** Compiled with `-checkonly` and rendered.
10. **F06, this README.**

Each feature was developed in its own git worktree and branch, checked with the checking scripts, and merged into `main`. The formal `evaluator` verdicts were run after delivery, against the merged `main`. Their reports are in each feature folder on the [`sdd` branch](https://github.com/marcelojuca/mba-ia-desafio-arqueologia-de-decisoes/tree/sdd/docs/sdd).

[Back to Table of Contents](#table-of-contents)

## Prompts

The prompt that started the work. The brief was pasted below it:

```text
create a new repo, next use /sdd skills to address the exercise below.
"<the exercise statement>"
```

The input given to the `prd-writer` skill, which fixed the constraints every later step had to respect:

```text
Project repo: mba-ia-desafio-arqueologia-de-decisoes (fork, single-repo mode).
SDD_ROOT=docs/sdd/ on branch `sdd` only (never merged to main); deliverables
(docs/adrs/, docs/HLD.md, docs/c4/, README.md) go to main via feature branches
from origin/main. TRACKER=none. The product is the documentation deliverable of
the exercise (Horalis decision archaeology): ADRs (MADR), ADR index + timeline +
Mermaid graph + rejected candidates, HLD of HEAD, C4 C1–C3 PlantUML, process
README. Base commit 683762ff17c93179b597bb06c703a80d82d82d06.
```

The rule for the decision inventory, adapted from the brief's own advice ("toda vez que ela afirmar o porquê de uma decisão, pergunte de onde saiu"):

```text
For each candidate decision, list separately:
- motives FOUND, each with the source file and the date/line it comes from;
- motives MISSING, written as a "Needs Input" question;
- divergences: when two sources give different motives, quote both, say which
  one is adopted and why (who wrote it, when, was the author in the decision).
Never fill a gap with a plausible reason. Every hash must pass
`git cat-file -e`, every path must appear in `git log main -- <path>`.
```

The follow-up used whenever a draft stated a reason:

```text
Where exactly does this motive come from? Quote the line and give the file.
If you cannot, move it to Needs Input.
```

[Back to Table of Contents](#table-of-contents)

## Where the AI was wrong

Items 1–5 were caught by a check or by going back to the source, and corrected before submission. Item 6 was caught by the course review of the first submission.

1. **Removing the e-mail channel was first listed as a decision with an unknown reason.** Commit `5b4aca3` ("remove canal de e-mail dos lembretes") has no trace explaining it, so the first candidate list proposed it as an ADR marked `Needs Input`.
   - **Evidence that exposed it:** `git show ecca671:config/lembretes.php` shows the default channel became `sms` in 2020. `git show 16d93d2:app/Providers/AppServiceProvider.php`, together with `app/Lembretes/FabricaDeCanais.php`, shows that from 2023-09-12 the factory can only build `whatsapp` and `sms`. The class was already unreachable.
   - **Correction:** the removal moved to the discarded list as dead-code cleanup. The real decisions are ADR-007 and ADR-015.
2. **Things that are not files were cited as repository paths.**
   - **What happened:** the drafts put `/api/v1`, `/api/v2`, `tymon/jwt-auth`, `sentry/sentry-laravel`, `tenants/<tenant>/agendamentos/<id>/` and `storage/app/anexos` in backticks as if they were paths.
   - **Evidence:** `check-evidence.sh` reported `BAD PATH`. `git log main --oneline -- storage/app/anexos` returns nothing, because that folder only existed on the server's disk and was never versioned.
   - **Correction:** routes and package names are written as plain text, and the attachment disk is cited through `config/filesystems.php`. A stricter scan of every slash-separated token in the ADRs now returns nothing unresolved.
3. **A commit was described by what it "should" contain.**
   - **What happened:** ADR-014 first cited `e5cb391` as "isolation tests".
   - **Evidence:** `git log -1 e5cb391` reads "test: middleware de tenant" (2024-09-10). The isolation tests are in `f61f605`.
   - **Correction:** the ADR now cites `f61f605` for isolation and `e5cb391` as middleware tests.
4. **Short file names in the HLD.**
   - **What happened:** the components table listed `CanalComFallback.php`, `AgendamentoController.php` and similar names without their folders.
   - **Evidence:** `check-evidence.sh` could not resolve them, and neither would the evaluator's `git log -- <path>`.
   - **Correction:** every file is now given with its full path from the repository root.

5. **The first version of this README overstated the process.**
   - **What happened:** it listed "the implement/evaluate flow" among the tools used and said each feature was "checked against its contract before merging", which implied the SDD `evaluator` skill had run.
   - **Evidence that exposed it:** a review question ("why haven't you used sdd skills?"). The `sdd` branch had no `eval-report-*.md` file and `prd-progress.json` had no `report_path`.
   - **Correction:** the evaluator was run on F01–F06. Its first F01 and F04 runs failed because of two bugs in the runner, not in the documents: it counted the rejected-candidates table as candidate rows, and it matched `meilisearch` case-insensitively inside a link to the Meilisearch ADR (since removed, see item 6). Both were fixed, the runs were repeated and came out clean, and the failing reports are kept as history. This README now states exactly which skills ran.

6. **A reverted experiment was recorded as a `Rejected` ADR.**
   - **What happened:** the Scout + Meilisearch proof of concept of May 2023 became ADR-015 with status `Rejected`. The reasoning was that "a rejection that held is stable" (the inventory's 3 Es method said exactly that).
   - **Evidence that exposed it:** the course review (2026-12-02). The trial was timeboxed from the start ("é teste. duas semanas e a gente decide", `contexto/slack/geral.md` 2023-05-09), was reverted in full by `a9de541`, `307e564` and `c99efbb`, and left nothing at HEAD, as the ADR itself admitted. A temporary experiment is not ADR material in any status.
   - **Correction:** the ADR was removed and the trial moved to the discarded candidates, failing Stable and Structural. The WhatsApp ADR was renumbered from 016 to 015 and every link, the graph, the HLD and the inventory were updated. The inventory's definition of Stable now says that a reverted experiment is not stable, whatever its outcome.

Two source traps were also caught on purpose:

- **Dev S3.** Slack #arquitetura (2021-08-10) says the dev S3 is MinIO, but `docker-compose.yml` at HEAD uses s3mock (`23ac85a`). The HLD follows the code.
- **Why the 2022 unification happened.** Slack #geral (2023-10-17) says it was to save on RDS. The 2022-05-20 minutes say that saving "Não foi motivo da escolha". ADR-014 records the divergence and adopts the minutes.

[Back to Table of Contents](#table-of-contents)

## How to verify

Run from a full clone of this fork:

```bash
# constraints
git merge-base --is-ancestor 683762ff17c93179b597bb06c703a80d82d82d06 main && echo ancestor-ok
git diff --stat 683762ff17c93179b597bb06c703a80d82d82d06 main -- . ':!docs/adrs' ':!docs/HLD.md' ':!docs/c4' ':!README.md'

# C4 diagrams
java -jar plantuml.jar -checkonly "docs/c4/*.puml"

# every hash cited in the ADRs exists
grep -ohE '`[0-9a-f]{7,40}`' docs/adrs/ADR-*.md | tr -d '`' | sort -u | xargs -n1 git cat-file -e
```

The full checkers used during the work are on the `sdd` branch under `docs/sdd/tools/`.

[Back to Table of Contents](#table-of-contents)
