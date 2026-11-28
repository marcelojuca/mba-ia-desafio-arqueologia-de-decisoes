# Horalis Decision Archaeology

Tracker: none
Repository: marcelojuca/mba-ia-desafio-arqueologia-de-decisoes (fork, single-repo mode)
Base commit: 683762ff17c93179b597bb06c703a80d82d82d06
SDD docs: `docs/sdd/` on branch `sdd` only (never merged to `main`)
Deliverable language: English (MADR status, relation terms and `Needs Input` verbatim)

## Table of Contents

- [1. Executive Summary](#1-executive-summary)
- [2. Problem and Opportunity](#2-problem-and-opportunity)
- [3. Target Audience](#3-target-audience)
- [4. Objectives](#4-objectives)
- [5. [needs] Feature and User Stories](#5-needs-feature-and-user-stories)
- [6. [behaviour] Functionalities](#6-behaviour-functionalities)
- [7. Out of Scope](#7-out-of-scope)
- [8. Dependency Graph](#8-dependency-graph)
- [9. Acceptance Criteria](#9-acceptance-criteria)

## 1. Executive Summary

Horalis Decision Archaeology is the documentation set that reconstructs, from code, git history and incomplete traces, the architectural decisions taken in the Horalis scheduling SaaS between 2019 and 2025, and describes the system as it exists at HEAD. It lives in the public fork of the course base repository and is graded by a fixed evaluator flow.

It serves the Horalis tech lead and the AI agents her team now uses on the codebase: each new agent session starts with no project knowledge, and today it treats superseded designs (schema per clinic, email reminders, VPS deploy) as current. The core value is trustworthy context: every claim cites a commit hash, a repository path or a trace file, and anything the sources do not answer is marked `Needs Input` instead of being guessed.

The set has five parts: MADR ADRs in `docs/adrs/`, an ADR index with timeline, Mermaid relation graph and discarded candidates, an HLD of HEAD in `docs/HLD.md`, C4 C1–C3 PlantUML diagrams in `docs/c4/`, and a root `README.md` telling how AI was driven. A decision inventory is built first and feeds all of them.

[Back to Table of Contents](#table-of-contents)

## 2. Problem and Opportunity

### The Problem

**Undocumented decisions**

- 163 commits over 6.5 years by 6 authors; zero decisions recorded as decisions.
- The two people who took most decisions (founding CTO, first developer) left in 2023–2024.
- Several decisions were reversed years later (tenancy model 2019 → 2022, reminder channel email → SMS → WhatsApp) and nothing marks the old one as dead.

**Stale architecture doc**

- `docs/ARQUITETURA.md` (July 2019) still describes schema per clinic, file sessions, local-disk attachments, email via synchronous cron and a single VPS — all gone at HEAD.
- Its "next steps" (GraphQL API, agenda microservice) never happened.

**Incomplete and conflicting traces**

- `contexto/` holds 2 minutes, 1 email and 2 Slack channels; the curator states many discussions happened in calls or DMs and are lost.
- Sources disagree: the 2022 tenancy minutes say cost saving was explicitly not a reason for unification; a 2023 #geral thread says it was.

**AI fills gaps with plausible text**

- An agent asked "why" answers with a reasonable-sounding motive even when no source supports it.
- One invented hash or path fails the whole evidence criterion.

### The Opportunity

- Undocumented decisions → MADR ADRs with lifecycle status and supersedes/amends/depends links (F02), navigable through an index and graph (F03).
- Stale architecture doc → an HLD and C4 set verified against HEAD that never shows removed parts as current (F04, F05).
- Conflicting traces → an inventory that records every source per decision and the adopted one with a reason (F01), carried into each ADR (F02).
- AI gap filling → mechanical checks on every hash, path, number and diagram (all contracts) plus a README that documents the AI errors caught (F06).

[Back to Table of Contents](#table-of-contents)

## 3. Target Audience

### Personas

**Tech lead (Camila Rocha)**

- Joined in 2024, after most decisions were taken; needs the "why" without the people who knew it.
- Will hand the docs to AI agents as context; needs every claim traceable.
- Needs to know which questions are still open (`Needs Input`) to ask the right people.

**AI coding agent session**

- Starts with zero project knowledge every session.
- Reads `docs/adrs/README.md` and `docs/HLD.md` first; must learn what is current and what is superseded.
- Cannot tell proven from plausible unless the docs say so explicitly.

**Course evaluator**

- Follows a fixed 8-step flow with shell commands (`git cat-file -e`, `git log main -- <path>`, `plantuml -checkonly`, `git diff --stat`).
- Compares the ADR set and the HLD against a private list of decisions and current-state facts.
- Reads the docs on GitHub, so Mermaid must render there.

### Behavioral Profile

All three read the index first and follow links; none will trust a statement without a citation; all need superseded material clearly marked as such.

[Back to Table of Contents](#table-of-contents)

## 4. Objectives

### Product Objectives

1. **Reconstruct** the architectural decisions of 2019–2025 as 8–16 single-decision MADR ADRs.
2. **Prove** every ADR claim with a commit hash and a repository path that exist in the fork.
3. **Describe** the system at HEAD in an HLD and C4 C1–C3 with nothing removed shown as current and no current container missing.
4. **Expose** judgment: discarded candidates, `Needs Input` gaps and source divergences are explicit.
5. **Preserve** the base: no file outside the four allowed paths changes and the base history stays an ancestor of `main`.

### Success Metrics

- Objective 1: 8 ≤ ADR count ≤ 16, numbered 001..N with no gaps, in date order; each covers one decision.
- Objective 2: 100% of cited hashes pass `git cat-file -e`; 100% of cited paths return a non-empty `git log main --oneline -- <path>`.
- Objective 3: `java -jar plantuml.jar -checkonly "docs/c4/*.puml"` exits 0; 0 removed components (schema per clinic, `tenants:migrate`, file sessions, local `anexos` disk, email channel, MailHog, Meilisearch, VPS deploy script) appear as current in HLD or C4.
- Objective 4: ≥ 4 discarded candidates with evidence and 3 Es reasoning; ≥ 1 `Needs Input`; ≥ 1 recorded divergence.
- Objective 5: `git merge-base --is-ancestor 683762f main` exits 0 and the restricted `git diff --stat` lists 0 files.

[Back to Table of Contents](#table-of-contents)

## 5. [needs] Feature and User Stories

### F01. Decision Inventory

- **F01.1 Source sweep** -> As the documenter, I want every commit, trace and relevant code path reviewed once, so that no decision is missed.
- **F01.2 Candidate windows** -> As the documenter, I want each candidate decision with its first record and last implementing commit, so that ADR dates fall in the right window.
- **F01.3 3 Es verdict** -> As the documenter, I want each candidate judged structural, evident and stable, so that only ADR-worthy decisions become ADRs.
- **F01.4 Source conflicts** -> As the documenter, I want missing and conflicting motives flagged per candidate, so that ADRs mark `Needs Input` and divergences.

### F02. Reconstructed ADRs

- **F02.1 One decision files** -> As a reader, I want one MADR file per decision named `ADR-NNN-kebab-title.md`, so that each decision is addressable.
- **F02.2 Lifecycle metadata** -> As a reader, I want status, date and typed links in each ADR, so that I know what is current and what replaced it.
- **F02.3 Cited evidence** -> As the evaluator, I want each ADR to cite real hashes, paths and traces, so that every claim is verifiable.
- **F02.4 Honest gaps** -> As the tech lead, I want unknown motives marked `Needs Input` and divergences explained, so that I know what to ask.

### F03. ADR Index

- **F03.1 Timeline** -> As a reader, I want all ADRs in order with number, title, status, date and link, so that I see the history at a glance.
- **F03.2 Relation graph** -> As a reader, I want a Mermaid graph of ADR relations, so that I see supersessions and dependencies.
- **F03.3 Discarded candidates** -> As the evaluator, I want the candidates that did not become ADRs with evidence and 3 Es reasoning, so that the judgment is visible.

### F04. Current-State HLD

- **F04.1 Ten sections** -> As an agent, I want an HLD with the ten course sections, so that I get the whole system in one read.
- **F04.2 HEAD only** -> As an agent, I want the HLD to describe only what exists at HEAD, so that I do not act on removed designs.
- **F04.3 ADR links** -> As a reader, I want each choice with a current ADR to link it, so that I can follow the why.

### F05. C4 Diagrams

- **F05.1 Three levels** -> As a reader, I want C1, C2 and C3 PlantUML files using the C4 library, so that I see context, containers and app components.
- **F05.2 Compiles** -> As the evaluator, I want the three files to pass `plantuml -checkonly`, so that they render.
- **F05.3 Same system** -> As a reader, I want the diagrams to match the HLD at HEAD with technology on every C2 relation, so that the views agree.

### F06. Process README

- **F06.1 Tools and order** -> As the evaluator, I want the AI tools, their roles and the work order, so that I see how the work was conducted.
- **F06.2 Prompts and errors** -> As the evaluator, I want at least 2 prompts and 2 caught AI errors with evidence, so that I see the human checks.
- **F06.3 Navigation** -> As a reader, I want where each part lives and a reading order, so that I can find my way.

[Back to Table of Contents](#table-of-contents)

## 6. [behaviour] Functionalities

All deliverables are written in English on `main` of the fork. Sources are the code at HEAD, the git history (`683762f` and ancestors), and the traces `docs/ARQUITETURA.md`, `docs/postmortems/` and `contexto/`. No source file is ever edited.

### F01. Decision Inventory

**Provides:**

- Candidate list with id, one-line decision, decision date, window (first record → last implementing commit), evidence hashes, evidence paths, trace citations, 3 Es verdict, `Needs Input` questions, divergences and the adopted source, relations to other candidates (used by F02, F03)
- Current-state facts: containers, external systems, components and removed elements with the commit that removed them (used by F04, F05)

**Capabilities:**

- **F01.1** Sweep all 163 commits (`git log --reverse`), all 7 trace files and the code paths each candidate touches; record the result in `docs/adrs/_mapping/decision-inventory.md`.
- **F01.2** Each candidate records its window: first mention in any source and the last commit implementing it; the proposed ADR date is a date of a cited commit or trace inside that window.
- **F01.3** Each candidate gets a verdict on Structural, Evident and Stable, with one line of reasoning per E; routine upgrades, formatting, tuning, bug fixes and team process are judged and listed even when rejected.
- **F01.4** Each ADR candidate lists, separately, motives found (with source) and motives missing (`Needs Input` question); when two sources give different motives, both are quoted with the adopted one and the reason.
- **F01.4** A current-state block lists what exists at HEAD (from `docker-compose.yml`, `config/`, `routes/`, `app/`) and each removed element with its removal commit.

**Experience:** The inventory is a Markdown table plus one section per ADR candidate; it is an intermediate artifact allowed by the brief inside `docs/adrs/`, in a subfolder so that it never matches the ADR file pattern.

### F02. Reconstructed ADRs

**Consumes:**

- F01: candidate list with decision date, evidence hashes, evidence paths, trace citations, `Needs Input` questions, divergences, adopted source and relations

**Capabilities:**

- **F02.1** 8 to 16 files directly in `docs/adrs/`, named `ADR-NNN-title-in-kebab-case.md`, numbered from 001 with no gaps, ordered by decision date (same-day decisions in any order).
- **F02.1** Each file covers exactly one decision; MADR sections: Context and Problem Statement, Considered Options, Decision Outcome, Consequences (Positive and Negative), plus Evidence.
- **F02.2** Metadata block at the top: `Status` one of `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded`; `Date` as `YYYY-MM-DD`; relations with the terms `supersedes`, `superseded by`, `amends`, `amended by`, `depends on`, `relates to`, each with a relative Markdown link.
- **F02.2** Supersession and amendment appear in both ADRs of the pair; a superseded ADR has status `Superseded`.
- **F02.3** Evidence section cites ≥ 1 commit hash (≥ 7 hex chars) and ≥ 1 repository path, plus trace files when they carry the why; the date matches a cited commit or trace date.
- **F02.4** Every motive, alternative and consequence has a source; what the sources do not answer is written as `Needs Input: <what is missing>`; divergences name both sources, quote them and justify the adopted one.
- **F02.4** No ADR records a new decision or an opinion; risks the author sees go to the HLD.

**Experience:** A reader opens any ADR, sees status and links in the first lines, reads the context in the original actors' terms, and finds the commit and file that prove it at the bottom.

**Error Handling:**

- Cited hash not in the fork → the check script fails the ADR; replace with an existing hash from the inventory.
- Cited path never existed on `main` → the check fails; use the path as it existed in the cited commit.
- Date outside every cited source date → the check fails; pick the date of a cited commit or trace.
- Relation missing on one side → the graph check fails; add the reverse relation.

### F03. ADR Index

**Consumes:**

- F02: ADR number, title, status, date, file name and relations
- F01: rejected candidates with evidence and 3 Es verdict

**Capabilities:**

- **F03.1** `docs/adrs/README.md` table with every ADR in number order: number, title, status, date, link.
- **F03.2** One `mermaid` `graph` block; one edge per related pair declared in ADR metadata, labelled with the relation; no edge without metadata.
- **F03.3** ≥ 4 discarded candidates, each with evidence (hash or trace) and the 3 Es reason it is not an ADR.

**Experience:** The index is the entry point: a short "how to read" paragraph, the timeline, the graph, open `Needs Input` questions, and the discarded list.

### F04. Current-State HLD

**Consumes:**

- F01: current-state facts and removed elements
- F02: ADR file names and status for linking

**Capabilities:**

- **F04.1** `docs/HLD.md` sections: Technical Objective, General Architecture, Components, Request Flow, Data Model, Public Interfaces, Scalability, Security, Observability, Risks.
- **F04.2** Every mechanism, component and technology described is verified at HEAD with a path; every container in `docker-compose.yml` plus the production services named in traces appears; removed elements appear only under an explicit "no longer present" note or not at all.
- **F04.3** Each choice that has an `Accepted` ADR links it; superseded ADRs are linked only as history.
- **F04.1** Risks section holds the author's observed risks (e.g. global scope bypass, single RDS instance), each with evidence.

**Experience:** An agent reading top to bottom learns the runtime topology, then one panel request and one API request end to end, then the data model, interfaces and operational concerns.

### F05. C4 Diagrams

**Consumes:**

- F04: containers, external systems, components and relations with technology

**Capabilities:**

- **F05.1** `docs/c4/horalis-c1.puml`, `horalis-c2.puml`, `horalis-c3.puml`, each including the C4-PlantUML standard library (`!include <C4/C4_Context>`, `<C4/C4_Container>`, `<C4/C4_Component>`).
- **F05.2** `plantuml -checkonly "docs/c4/*.puml"` exits 0.
- **F05.3** C1: people and external systems of today; C2: every container of today, every `Rel` with a technology/protocol argument; C3: components of the Laravel application container; no removed element in any level.

**Experience:** Diagram labels match HLD names so a reader can map one to the other.

### F06. Process README

**Consumes:**

- F01, F02, F03, F04, F05: paths of each deliverable and the AI errors found during their production

**Capabilities:**

- **F06.1** Lists each AI tool with its role, and the order of investigation and production.
- **F06.2** ≥ 2 prompts in fenced code blocks; ≥ 2 concrete AI errors, each with the evidence that exposed it and the correction.
- **F06.3** Map of the delivery with paths and a suggested reading order; link to the original brief upstream.

**Experience:** Replaces the brief in the root `README.md`; the original statement is linked at the base commit.

[Back to Table of Contents](#table-of-contents)

## 7. Out of Scope

**Documents:** PRD, RFC, FDD, LLD as deliverables; C4 level 4; engineering guidelines.

**Code:** any change to code, config, tests, traces or history; fixing bugs or refactoring; running the app is optional.

**Automation:** any mechanism to keep docs updated automatically.

**Mobile app:** internals of the patient app, which appears only as an API client.

**Tools:** the course professor's ADR and C4 plugins are not used.

[Back to Table of Contents](#table-of-contents)

## 8. Dependency Graph

| #   | Feature              | Priority | Dependencies           |
| --- | -------------------- | -------- | ---------------------- |
| F01 | Decision Inventory   | 1        | None                   |
| F02 | Reconstructed ADRs   | 1        | F01                    |
| F03 | ADR Index            | 1        | F01, F02               |
| F04 | Current-State HLD    | 1        | F01, F02               |
| F05 | C4 Diagrams          | 1        | F04                    |
| F06 | Process README       | 1        | F01, F02, F03, F04, F05 |

### Execution Waves

Features within the same wave can be built in parallel. A wave starts only after every feature in earlier waves is complete.

- **Wave 1**: F01
- **Wave 2**: F02
- **Wave 3**: F03, F04
- **Wave 4**: F05
- **Wave 5**: F06

### Priority levels

- **1** = Essential — product does not work without it
- **2** = Important — significant value addition
- **3** = Desirable — incremental improvement

```mermaid
graph TD
  F01[Inventory] --> F02[ADRs]
  F01 --> F03[Index]
  F02 --> F03
  F01 --> F04[HLD]
  F02 --> F04
  F04 --> F05[C4]
  F01 --> F06[README]
  F02 --> F06
  F03 --> F06
  F04 --> F06
  F05 --> F06
```

[Back to Table of Contents](#table-of-contents)

## 9. Acceptance Criteria

### F01. Decision Inventory

- **AC1** (F01.1) `docs/adrs/_mapping/decision-inventory.md` exists and references all 7 trace files.
- **AC2** (F01.2) Every ADR candidate has a window and a proposed date that equals a cited commit or trace date inside it.
- **AC3** (F01.3) Every candidate has a verdict per E; at least 4 are rejected with reasons.
- **AC4** (F01.4) At least 1 candidate has a `Needs Input` question and at least 1 has a recorded divergence with the adopted source.

### F02. Reconstructed ADRs

- **AC5** (F02.1) `ls docs/adrs/ADR-*.md` returns 8–16 files matching `ADR-[0-9]{3}-[a-z0-9-]+\.md`, numbered 001..N without gaps.
- **AC6** (F02.1) Each ADR has the sections Context, Considered Options, Decision Outcome, Positive and Negative Consequences.
- **AC7** (F02.2) Each ADR has a course status and a `YYYY-MM-DD` date; dates are non-decreasing with the number.
- **AC8** (F02.2) Every supersedes/amends relation is mirrored in the other ADR with a link, and every superseded ADR has status `Superseded`.
- **AC9** (F02.3) Every hash cited in an ADR passes `git cat-file -e`; every path cited returns non-empty `git log main --oneline -- <path>`; each ADR cites ≥ 1 of each.
- **AC10** (F02.3) Each ADR date equals the date of a commit or trace cited in that ADR.
- **AC11** (F02.4) At least 1 ADR contains `Needs Input` and at least 1 records a divergence between sources with the adopted one justified.

### F03. ADR Index

- **AC12** (F03.1) `docs/adrs/README.md` lists every ADR file in order with number, title, status, date and a working link.
- **AC13** (F03.2) The set of related ADR pairs in the Mermaid block equals the set of pairs declared in ADR metadata.
- **AC14** (F03.3) At least 4 discarded candidates each have a hash or trace and a 3 Es justification.

### F04. Current-State HLD

- **AC15** (F04.1) `docs/HLD.md` has the 10 required sections.
- **AC16** (F04.2) No removed element is described as current, and every service in `docker-compose.yml` at HEAD appears.
- **AC17** (F04.3) The HLD links every `Accepted` ADR whose choice it describes, and every link resolves to an existing file.

### F05. C4 Diagrams

- **AC18** (F05.1) Three files `docs/c4/horalis-c1.puml`, `-c2.puml`, `-c3.puml` include the C4-PlantUML library.
- **AC19** (F05.2) `plantuml -checkonly "docs/c4/*.puml"` exits 0.
- **AC20** (F05.3) Every `Rel` in C2 has a technology argument; no removed element appears in any level; C2 containers equal the HLD containers.

### F06. Process README

- **AC21** (F06.1) Root `README.md` lists AI tools with roles and the work order.
- **AC22** (F06.2) It has ≥ 2 fenced prompts and ≥ 2 AI errors with evidence and correction.
- **AC23** (F06.3) It maps every deliverable path and gives a reading order.

### Cross-Feature Integration

Each criterion is owned by the feature it starts with (the one consuming the data). That feature addresses it and verifies it in its own contract.

- **AC24** F02 uses only hashes, paths and dates recorded in the F01 inventory.
- **AC25** F03 lists exactly the ADR files produced by F02 and the rejected candidates from F01.
- **AC26** F04 describes only the current-state facts from F01 and links ADR files from F02.
- **AC27** F05 shows the containers and components described by F04.
- **AC28** F06 links every deliverable from F01–F05 and the restricted `git diff --stat 683762f main` lists 0 files.

[Back to Table of Contents](#table-of-contents)
