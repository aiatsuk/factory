---
name: factory-small
description: "AI Factory Small Task Flow: fast path for local, low-risk tasks classified as Small — requirement note, mini tech plan, scoped implementation with tests, PR description, smoke QA, one independent review of the final diff, human approval. Use for 'factory small', small classified tasks like sort changes, visual states, lint/warning fixes, empty states, text fixes, analytics events, small bugs, or local widgets."
model: inherit
---

# factory-small - Small Task Flow

Fast path for tasks classified Small by `factory-classify`: one screen/component/module, no backend API change, no migrations, no auth/payments/privacy, simple rollback, short smoke checklist. The point of the Small flow is speed with evidence: short documents, real tests, a real smoke run, and one review of the result.

```text
Classification → Requirement note → Mini tech plan → Implementation + tests
→ PR description → Smoke QA → Independent final review → Human approval → Merge
```

The order is load-bearing only where each stage reads the previous artifact; drafting the PR description while tests run is fine. Small rarely needs helper agents except for the final review, which needs a context that did not write the change.

## Requirement note — Product Brain → `requirements.md`

- **Goal:** fix the expected behavior so the change and its tests have something exact to match.
- **Done when:** a short mini-spec lists the expected behavior as testable bullet rules; blocking questions are separated from safe assumptions, and the assumptions are written down ("use existing story.isViewed flag; no backend changes"); the task has been checked against the Medium escalation triggers in `factory-classify`.
- Blocking questions open → ask the user and stop. An escalation trigger hit → re-classify now rather than stretching the Small flow.

## Mini tech plan — Staff Engineer → `tech-plan.md`

- **Goal:** find the minimal safe change before editing, so the diff stays small and reviewable.
- **Done when:** the plan names where the logic lives, which model fields exist, 3-7 concrete implementation steps, the risks, and the minimal expected tests.
- If the plan reveals API, state, or sync work, the task is no longer Small: escalate to Medium.

## Implementation and tests — Implementation Engineer → `build-log.md`

- **Goal:** make the change the mini-spec describes, and prove it with tests.
- Work from the mini-spec and plan with explicit rules, never from the raw idea, for example:

```text
Implement viewed stories ordering and ring indication.
Rules:
- unviewed stories first;
- viewed stories last;
- unviewed stories show ring/border;
- viewed stories do not show ring/border;
- preserve stable order inside groups;
- do not change backend/API;
- add tests.
```

- **Done when:** the code change and a summary are in `build-log.md`; there is at least one automated test per mini-spec rule, covering the state after the triggering action and persistence after refresh/restart when the spec requires it; the test run output is recorded. If tests are genuinely not possible, the reason is documented.

## PR description — Implementation Engineer → `pr-description.md`

- **Done when:** PR title, summary bullets, tests list, and risks list exist (template in `factory-artifacts`).

## Smoke QA — QA Executor or human → `qa-report.md`

- **Goal:** see the change work in the running app, one check per mini-spec rule (for the viewed-stories example: open screen → verify initial state → perform action → verify transition → refresh → verify order → restart if persistence is required).
- **Done when:** the result is `passed` or `failed` with notes or screenshots. Failed → a quick triage (is the requirement, the code, or the checklist wrong?), then back to implementation or the note.

## Independent final review → `review.md`

- **Goal:** one adversarial read of the final diff before the Human Owner sees it, by a context that did not write it. Contract and output format in `factory-critic`.
- **Done when:** `review.md` holds the objection block and the verdict `approve` / `request changes` / `needs human`. Request changes → fix with a regression test, rerun the affected smoke checks, and have the reviewer check only the fixes. Needs human → the Human Owner decides on the open objection at approval.

## Human approval → Merge

- The Human Owner reviews the PR, `review.md`, and the smoke result, and approves or returns the task.
- Merge happens under the protected branch policy; agents never merge.

## Done when

Implementation completed; minimal tests added or reason documented; smoke QA passed or explicitly not required; independent final review passed; human approval received; PR merged.

Simplified statuses for tracker: `Task Classification → Ready for Implementation → In Development → Smoke QA → Review → Approved for Merge → Merged → Done`.

## Emergency / hotfix variant

For an emergency fix (production-impacting bug, broken build, P0/P1 regression), run the same flow with the planning documents collapsed and the evidence kept. Speed comes from skipping documents, not from skipping evidence, because an untested emergency fix is the most likely kind to cause the next emergency.

What changes vs. the normal Small flow:

- **No planning documents.** No `requirements.md` or `tech-plan.md`; instead, a one-paragraph triage note in the PR/ticket: the symptom (what the user sees, what is broken) and the suspected area (which layer or component, from the description alone, before reading code).
- **Tests stay.** Every fix gets a regression test that reproduces the bug — it fails without the fix and passes with it. No "obvious one-liner" exception. No tests for unrelated code.
- **The final review stays.** Emergencies are when scope creep and untested fixes do the most damage.
- **Smoke QA stays** unless persistence/UI is genuinely untouched, in which case record why it was skipped.

### Root cause before code

Find the root cause before editing: read the failing code and its immediate neighbors, settle on a single root-cause hypothesis, fix that cause rather than the symptom, and prove it with the reproducing test. If three fix attempts fail, the root cause is wrong: stop patching and re-investigate from scratch or escalate. If the root cause stays ambiguous after investigation, ask one focused question instead of guessing.

### Blast-radius escalation

Before writing the fix, outline which files and layers it touches. The work is no longer Small — re-run `factory-classify` and switch to Medium or Large — when any of these is true:

- more than 5 files;
- the change spans multiple layers (UI + state + data);
- it needs a new abstraction, a new model field, a backend/API change, or a migration.

A migration or schema/contract change always escalates: stopping the bleeding does not justify an unreviewed structural change.

### Scope and tradeoffs

- Change only what addresses the root cause. No drive-by refactors; if you touch unrelated code, stop and flag scope creep. Park out-of-scope issues with `// TODO(hotfix): <description>`.
- A hotfix may accept a lesser issue to kill a worse one (fix a P0 while accepting a P2 side effect). Document the tradeoff in a `// TODO(hotfix): <known limitation + severity>` comment and in the PR description.
- When the user asks for the commit, make it a single, cherry-pick-friendly commit (`fix:` prefix) staging only fix-related files.

### Evidence before the merge ask

A "fixed" or "done" claim comes with fresh evidence in the same message: the reproducing test run and the formatter/linter output from the latest code. A review or QA agent's "looks good" is not evidence — only actual run output is. Merge still goes through the active project's protected-branch workflow and CI after human approval; agents never merge and never bypass CI for an emergency.
