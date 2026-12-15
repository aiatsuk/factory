---
name: factory-large
description: "AI Factory Large Feature Flow: full process for big or high-risk initiatives classified Large — product discovery, human-approved requirements, UX spec, technical discovery and architecture, decomposition, implementation, QA test design, emulator QA loop with product+technical triage, one independent review of the final diff, release dossier, human approval, merge, rollout monitoring. Use for 'factory large', new domain models, migrations, payments/auth/privacy work, staged rollouts, multi-repo changes, or anything hitting a Large hard trigger."
model: inherit
effort: high
---

# factory-large - Large Feature Flow

Full process for initiatives classified Large by `factory-classify`: new product capability, several screens plus backend, new domain model, migrations, user data impact, feature flag / staged rollout, security/payment/auth/privacy risks. These changes are expensive to undo, so the flow spends its effort on getting the requirements and design right up front and on proving the result at the end — not on reviewing each intermediate document.

```text
Classification → Product discovery → Requirements approval (Human Owner)
→ Requirements + UX spec → Technical design + decomposition
→ Implementation + developer tests → PR description
→ QA test design → QA loop (factory-qa-loop)
→ Independent final review (factory-critic)
→ Release dossier → Human approval → Merge → Rollout monitoring
```

The order of the phases is load-bearing: each works from the artifacts of the one before, and the two Human Owner decisions (requirements, then release) are barriers nothing crosses early. Inside a phase, how the work is split and whether parts run as helpers or in parallel is your call (see `ai-factory` for the isolation rules).

## Product discovery — Product Brain → `transcript.md`

- **Goal:** understand why the feature exists, for whom, and what value it brings, and close every question that would change acceptance criteria, QA, or API/state behavior.
- Start from whatever arrived (idea, ticket, screenshot, competitor example, user request): draft title, goal, initial scope, initial risks; then MVP scope, non-goals, open questions. A question that affects acceptance criteria, QA, or API/state behavior is blocking.
- **Done when:** the discovery notes are in `transcript.md` and no blocking question is left unanswered by the user.

## Requirements approval — Human Owner

The Requirement Gate is a human decision in this flow, because a wrong requirement on a Large change is the most expensive mistake it can make. Present the draft requirements and get the verdict `Requirements Approved` or `Needs Clarification`. The draft is ready to present when it has a clear goal, a user story, business rules, acceptance criteria, non-goals, defined error/offline/unauthorized behavior, a way to verify the feature in QA, and no unresolved blocking questions. Nothing technical starts before `Requirements Approved`.

## Requirements and UX spec — Product Brain → `requirements.md`, `ux-spec.md`

- **Done when:** `requirements.md` (template in `factory-artifacts`) is the approved spec, including analytics requirements and rollout assumptions, with open questions `None`; `ux-spec.md` covers UI states, transitions, and error/offline behavior.

## Technical design and decomposition — Staff Engineer → `tech-plan.md`, `decomposition.md`

- **Goal:** a design that meets every requirement with the least risk, and child tasks small enough to implement without product interpretation.
- **Done when:**
  - `tech-plan.md` records the discovery (affected systems, data model, API contract, client state model, cache strategy, migration strategy, compatibility, performance, security/privacy, observability, risks and mitigations) and the architectural decision, with the alternatives rejected and why;
  - the design meets the Technical Gate in `factory-gates`: it adds no complexity a reviewer could not justify against a stated requirement, follows the project's own conventions, fits one reviewable PR (or a split into parts has been proposed and the Human Owner has decided), and touches no protected or high-risk area (a Large hard-trigger area in `factory-classify`, or a path the project's own guidance marks as protected) without the Human Owner's approval;
  - `decomposition.md` has the parent task and child tasks, each with title, area, scope, expected output, expected tests, dependencies, risk, and definition of done, and marks which are independent.
- Discovery across several systems or repositories is a natural place for parallel read-only helpers; whether to use them is your call.

## Implementation, tests, PR description — Implementation Engineer → `build-log.md`, `pr-description.md`

- **Goal:** implement the child tasks against their definitions of done, never the raw feature, and prove them with tests for the requirements and the risks.
- **Done when:** every child task is complete; developer tests pass, with the run output in `build-log.md` (or failures documented with reasons); `pr-description.md` has title, summary, tests, risks, and checklist.
- Independent child tasks can run in parallel in isolated worktrees, merged in dependency order; dependent or file-sharing tasks run one after another.

## QA test design and QA loop

- **QA test design** — Staff Engineer derives the full test-case set with edge cases from the requirements, UX spec, and technical design → `qa-test-design.md`. Done when every acceptance criterion and every named risk has at least one test case.
- **QA loop** — run `factory-qa-loop`: QA execution plan → emulator QA → QA report → triage of each finding → fix / requirements / test-plan / environment loops → retest → final QA report. It ends when final QA is `passed` or explicitly `blocked`.

## Independent final review → `review.md`

Run `factory-critic` once on the final diff, after the QA loop, by a context that did not write the change. Verdict `approve` / `request changes` / `needs human`. BLOCKING or MAJOR findings with a concrete failing case are fixed with a regression test and the affected scenarios are retested; the reviewer then checks only the fixes. A BLOCKING or MAJOR objection without a failing case goes to the Human Owner at approval (`needs human`).

## Release

Run `factory-release`: release dossier → human approval → merge gate → rollout monitoring. The Human Owner makes the final call; the merge happens only under the protected branch policy, and agents never merge; monitor the rollout and open follow-ups or incident loops.

## Done when

Product discovery completed; requirements approved by the Human Owner; UX spec ready; technical design recorded; feature decomposed and all child tasks completed with passing tests; QA test design and execution plan completed; emulator QA and retest completed with evidence; findings triaged; final QA passed; independent final review passed; release dossier ready; rollout/rollback/monitoring plan known; human approval received; PR merged; rollout monitored.
