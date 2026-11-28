# Plan: F01 Decision Inventory

## Table of Contents

- [Prerequisites](#prerequisites)
- [Phase 1: Investigate and write the inventory](#phase-1-investigate-and-write-the-inventory)

## Prerequisites

Full clone of the fork (not shallow); worktree `.claude/worktrees/f01-decision-inventory` on `feat/f01-decision-inventory` from `origin/main`.

[Back to Table of Contents](#table-of-contents)

## Phase 1: Investigate and write the inventory

Repo: mba-ia-desafio-arqueologia-de-decisoes

1. **Source sweep** - Read all 7 trace files and the full commit list; open the diff of every commit that adds, removes or replaces infrastructure, a dependency or a cross-cutting mechanism.
2. **Candidates** - Group commits and trace passages into candidate decisions with window, date, evidence and relations.
3. **Verdicts and gaps** - Apply the 3 Es to each candidate; record missing motives as `Needs Input` and conflicting motives as divergences with the adopted source.
4. **Current state** - Record containers, external systems, components and removed elements as seen at HEAD.

[Back to Table of Contents](#table-of-contents)
