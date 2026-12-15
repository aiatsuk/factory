---
name: factory-gates
description: "AI Factory reference: gate rules (requirement, technical, PR review, QA, merge) as the done criteria at each hand-off, Definition of Ready and Done per flow size, tracker status sets with transition rules, and the post-QA decision catalogue. Use when checking whether a factory task may pass to the next stage, when wiring factory statuses into Linear/GitHub Issues/Jira/Tracker, or when deciding what counts as Ready or Done for Small, Medium, or Large tasks."
model: inherit
---

# factory-gates - gates, DoR/DoD, statuses

Reference skill. A gate is the set of done criteria a stage's artifacts meet before the next stage starts. The stage owner checks them while finishing the stage; a gate is not a separate review pass. Human decisions sit at three gates: requirements approval in the Large flow, approval to touch protected or high-risk areas (Technical Gate), and the merge approval in every flow. The result is reviewed once, at the end, by the independent final review (`factory-critic`).

A task that does not meet a gate goes back, not forward.

## Gate rules

**Requirement Gate** — the next stage may start only if: goal clear; user story clear; business rules fixed; acceptance criteria exist; non-goals exist; blocking questions closed; behavior verifiable. In the Large flow this gate is the Human Owner's approval: `Requirements Approved` or `Needs Clarification`.

**Technical Gate** — implementation may start only if: affected systems understood; approach chosen; risks described; child tasks small enough; expected tests defined; no protected or high-risk area (a Large hard-trigger area in `factory-classify`, or a path the project's own guidance marks as protected) touched without approval; the plan is simple, follows the project's conventions, and fits one PR (below).

**QA Gate** — the task may go to the final review only if: QA plan executed; failed scenarios resolved through triage; blockers fixed; retest done; final QA report ready.

**PR Review Gate** — the PR may go to release approval only if: the independent final review (`factory-critic`) has no open BLOCKING or MAJOR objections other than those marked `needs human`, which go to the Human Owner with the release decision; the PR is linked to the task; scope did not grow; CI/tests green or reasons documented; known risks recorded.

**Merge Gate** — merge allowed only if: PR approved; CI green; final QA passed or accepted with explicit non-blocking issues; release dossier ready for Medium/Large; human approval received; rollback understood where needed.

## Definition of Ready / Done

| Flow | Ready | Done |
|---|---|---|
| Small | requirement note done; no blocking product questions; affected area known; behavior testable with a short checklist | implementation done; minimal tests added or reason documented; smoke QA passed; independent final review passed; human approval received |
| Medium | product rules fixed; final requirements exist; UX behavior spec exists; technical plan exists; QA plan derivable | implementation done; developer tests passed or documented; emulator QA completed; findings triaged; retest passed if needed; independent final review passed; human approval received |
| Large | product discovery completed; requirements approved by the Human Owner; UX spec exists; technical design completed; decomposition exists; rollout/rollback expectations known | all child tasks completed; tests completed; QA execution plan completed; emulator QA and retest completed; final QA report exists; independent final review passed; release dossier exists; human approval received; merge completed under protected branch policy |

## Tracker statuses

Full set (Medium/Large):

```text
New Idea → Task Classification → Needs Product Clarification → Ready for Requirements
→ Requirements Approved → Ready for Technical Discovery → Technical Plan Ready
→ Ready for Decomposition → Ready for Engineering → In Development → Developer Tests
→ PR Preparation → Ready for QA → QA In Progress
→ (QA Failed → QA Triage → Needs Code Fix / Needs Requirements Update / Needs Test Plan Update → Ready for Retest)
→ Final QA Passed → PR Review → (Needs Code Fix → Ready for Retest) → Ready for Release Approval
→ Approved for Merge → Merged → Rollout Monitoring → Done
```

Simplified set (Small):

```text
Task Classification → Ready for Implementation → In Development → Smoke QA
→ Review → Approved for Merge → Merged → Done
```

Transition rules:

```text
Needs Product Clarification → must not pass to Technical Discovery.
Ready for Engineering → only after clear requirements and technical plan.
Ready for QA → only after developer tests pass or failures are documented.
PR Review → only after final QA (smoke QA for Small).
Ready for Release Approval → only after QA triage of all findings and the final review.
Approved for Merge → only after human approval and green CI.
```

## Post-QA decision catalogue

| Decision | When | Then |
|---|---|---|
| Needs Code Fix | code violates requirements | fix with a regression test → retest (the final review covers the fix) |
| Needs Requirements Update | requirements incomplete/contested | update requirements → impact check → update plan/implementation → retest |
| Needs Test Plan Update | expected behavior in QA plan wrong | update QA plan → retest scenario |
| Environment Issue | fixtures/staging/test data broken | fix setup → rerun |
| Create Follow-up | real but non-blocking | linked ticket |
| No Action | behavior matches requirements | record rationale |
| Block Merge | high severity / data/security/crash/core flow | fix before merge |
| Needs Human Decision | product vs technical conflict | Human Owner decides |

## Technical Gate: simplicity, conventions, PR size

For Medium and Large, the technical plan meets three criteria before engineering starts. The Staff Engineer checks them while writing the plan, as part of its done criteria — not as a separate review pass. A gap is either fixed or recorded as accepted.

1. **Simplicity** — the plan is the most straightforward design that still meets every requirement: no speculative abstractions, no layers added "for later", no new infrastructure where existing patterns suffice.
2. **Convention adherence** — the plan follows the active project's architecture, layering, naming, state-management, localization, repository, and CI conventions, or names an approved deviation. Project-specific conventions live in that project's own engineering guidance; this portable plugin does not duplicate them.
3. **PR size** — the plan lands as one reviewable PR. If it does not, propose a split (below).

A plan that misses one of these is not Ready and returns to technical discovery, not forward to `In Development`.

### Plan too large → part-N plans (human-approved)

When the plan does not fit one PR, propose a split instead of forcing an oversized PR through. The split is the Human Owner's decision:

1. **Propose, then wait.** Present the parts, their boundaries, and the merge order, and get explicit approval before generating anything. Keeping the plan as a single PR is always a valid choice.
2. **One standalone plan per part.** Each part is a complete plan at the same template and detail level as the original — title, type, acceptance criteria, tasks, and file references — so it can be built and reviewed on its own.
3. **Explicit Dependencies section.** Every part names which prior part(s) must merge first in a `## Dependencies` section, which is what makes the split safe to land incrementally under the Merge Gate.
4. **Mark the original.** Annotate the original plan as split and point to the parts, so no one builds from the superseded whole.

Each part re-enters the gates on its own: every `part-N` plan meets the Technical Gate and DoR before its engineering, and parts merge in dependency order — a later part is not Ready for merge until the parts it depends on have merged and passed their Merge Gate.
