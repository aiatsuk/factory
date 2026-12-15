---
name: factory-medium
description: "AI Factory Medium Feature Flow: standard path for features classified Medium — product clarification, final requirements, UX behavior spec, technical plan, decomposition into child tasks, implementation with tests, emulator QA loop with triage, one independent review of the final diff, release dossier, human approval. Use for 'factory medium', features touching several modules, client state, small APIs, backend+client integration, edge cases, or anything needing emulator QA but no heavyweight release process."
model: inherit
---

# factory-medium - Medium Feature Flow

Standard path for features classified Medium by `factory-classify`: several modules, possible client state and small API changes, real edge cases, emulator QA required — but no high-risk zone (payments, auth/security, big migrations, complex rollout).

```text
Classification → Requirements (+ UX behavior spec) → Technical plan + decomposition
→ Implementation + developer tests → PR description → QA loop (factory-qa-loop)
→ Independent final review (factory-critic) → Release (factory-release) → Merge
```

The order is load-bearing: each stage works from the artifacts of the one before, so a later stage does not start on a guess about an earlier one. Within a stage, how the work is split, and whether parts run as helpers or in parallel, is your call (see `ai-factory` for the isolation rules).

There are no review gates between stages. Each stage owner finishes against the done criteria below; the QA loop and one independent review of the final diff check the result.

## Requirements — Product Brain → `requirements.md`, `ux-spec.md`

- **Goal:** turn the idea into rules exact enough that the tech plan, the tests, and the QA plan can all be derived from them without product interpretation.
- Close the product questions first: exact behaviors, limits, MVP cuts, flag usage (example shape: "5 fixed reactions; one per user per post; repeated tap removes; selecting another replaces; aggregated counters; no user list in MVP; no notifications in MVP; feature flag on"). Record the decisions in `transcript.md`. Blocking questions are the user's to answer: while any is open, stop here.
- **Done when:** `requirements.md` (template in `factory-artifacts`) has goal, user story, MVP scope, business rules, acceptance criteria, non-goals, analytics, and error/offline/unauthorized behavior, with open questions `None`; and `ux-spec.md` covers normal/selected/loading/error/offline/empty states, dark mode and small-screen notes, visual feedback, and behavior after refresh/restart. This is the Requirement Gate in `factory-gates`.

## Technical plan and decomposition — Staff Engineer → `tech-plan.md`, `decomposition.md`

- **Goal:** choose the simplest approach that meets every requirement and split it into child tasks an implementer can finish against explicit rules.
- **Done when:**
  - `tech-plan.md` (template in `factory-artifacts`) names the affected systems, backend and client changes, API contract, state model, cache behavior, error handling, analytics, feature flag, risks with mitigations, and expected tests;
  - the plan meets the Technical Gate in `factory-gates`: it adds no complexity a reviewer could not justify against a stated requirement, follows the project's own conventions, fits one reviewable PR (if not, propose a split and let the Human Owner decide), and touches no protected or high-risk area (a Large hard-trigger area in `factory-classify`, or a path the project's own guidance marks as protected) without the Human Owner's approval;
  - `decomposition.md` lists child tasks with title, area, scope, expected output, expected tests, dependencies, risk, and definition of done, and marks which are independent (no shared files or symbols, no dependency edges).
- A Large hard trigger surfacing here (new domain model, migration, staged rollout, privacy/security) → escalate via `factory-classify`.

## Implementation, tests, PR description — Implementation Engineer → `build-log.md`, `pr-description.md`

- **Goal:** implement the child tasks, never the raw feature, and prove each with tests.
- **Done when:** every child task meets its definition of done; unit/widget/API tests for the requirements and risks pass, with the run output in `build-log.md` (or failures documented with reasons); `pr-description.md` has summary, tests, and risks.
- Independent child tasks can run in parallel in isolated worktrees, merged in dependency order; tasks sharing files run one after another.

## QA loop

Run `factory-qa-loop`: QA execution plan → emulator QA → QA report → triage of each finding → fix / requirements / test-plan / environment loops → retest → final QA report. A failed scenario goes through triage before anyone fixes it.

## Independent final review → `review.md`

Run `factory-critic` once on the final diff, after the QA loop, by a context that did not write the change. Verdict `approve` / `request changes` / `needs human`. BLOCKING or MAJOR findings with a concrete failing case are fixed with a regression test and the affected scenarios are retested; the reviewer then checks only the fixes. A BLOCKING or MAJOR objection without a failing case goes to the Human Owner at approval (`needs human`).

## Release

Run `factory-release`: release dossier → human approval → merge gate. The Medium dossier may be compact, but the Merge Gate requires one. The factory run ends at `Approved for Merge`; the merge happens under the protected branch policy; agents never merge.

## Done when

Requirements and UX behavior fixed; technical plan and decomposition ready; child tasks implemented with passing developer tests; QA plan executed, findings triaged, blockers fixed and retested, final QA status recorded; independent final review passed; release dossier ready; human approval received; PR merged.
