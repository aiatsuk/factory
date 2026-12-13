---
name: ai-factory
description: "AI Factory plugin entrypoint: route any raw idea, task, ticket, bug, or feature request through mandatory Task Classification and then the matching Small / Medium / Large delivery flow with QA loop, triage, one independent final review, and human-approved merge. Use when the user asks for AI Factory, factory delivery, risk-proportional task processing, task classification, or says phrases like 'прогони через фабрику', 'классифицируй задачу', 'factory classify', 'factory flow', or gives a raw idea and asks which process it needs."
model: inherit
effort: high
---

# ai-factory - risk-proportional delivery factory

Use this skill when the user wants the whole AI Factory lifecycle, gives a raw idea without saying which process it needs, or is unsure which factory stage to run.

## Core idea

```text
First classify the task.
Then pick the right flow.
Then use each role in its strong zone.
```

Process is proportional to risk, because heavy process on a small change wastes the owner's time and light process on a risky change ships bugs:

- Small tasks move fast.
- Medium features get real requirements, a tech plan, and emulator QA.
- Large features get product discovery, human-approved requirements, a technical design, the QA loop, and a release dossier.

Every flow ends the same way: the QA loop (or smoke QA for Small) proves the behavior, one independent review checks the final diff, and the Human Owner approves the merge. There are no review or critic passes between stages: each stage owner finishes its artifact against that stage's done criteria, and quality is checked once, on the final result. Reviewing every intermediate step nearly doubles the cost without catching more.

## Roles

Stages are executed by roles, not by named models. The factory pins no model: every stage inherits the model of the invoking context. A role is a perspective and an output contract.

| Role | Responsibility |
|---|---|
| **Product Brain** | product framing, requirements, UX behavior, business rules, product triage, release summaries |
| **Staff Engineer** | technical plans, architecture, decomposition, edge cases, QA planning, technical triage |
| **Implementation Engineer** | scoped implementation, tests, fixes, mass edits, PR descriptions |
| **QA Executor** | smoke QA, emulator runs, screenshots, logs, actual vs expected |
| **Reviewer** | the one independent review of the final diff — contract in `factory-critic` |
| **Human Owner** | product decisions, requirements approval, final release decision, merge approval |

The Implementation Engineer works from small verifiable tasks with explicit rules, scope, and expected tests, not from raw ideas ("make reactions"): a raw idea leaves product decisions to the implementer, and those decisions then go unreviewed.

The Reviewer must be a context that did not write the change, since a model grading its own work finds little. Use a fresh helper agent for it where the runtime has one, and give it `high` effort where the runtime lets you set one: a helper started without an effort level runs at the session's. Where the runtime has no such context, say so in `review.md` so the Human Owner weighs the review accordingly.

All roles are defined inside this plugin. AI Factory has no dependencies on other plugins.

## Orchestration

The session running this skill is the orchestrator: it routes stages, keeps the hand-off artifacts, and stops at the points where the Human Owner decides.

Whether a role runs as a helper agent, inline, or in parallel with other work is your call. These facts should shape it:

- Helpers that return conclusions instead of raw file dumps keep the orchestrator's context lean, which matters on long runs.
- Concurrent writers need isolation: child tasks that change files run in parallel only in separate worktrees (or equivalent), merged in dependency order. Independence is semantic, not just file paths — tasks sharing symbols, registries, DI containers, generated files, or lockfiles are not independent. On a merge conflict, re-run the later task against the merged base; if it still conflicts, take it to the Staff Engineer rather than force-resolving.
- A human decision point is a barrier: nothing behind it starts before the Human Owner answers, including optimistic work while waiting.
- Long operations (emulator boot, builds, installs, dependency fetches, long test suites) can start early in the background. A stage that consumes one waits for it and checks its actual result.
- One emulator is a serial resource; QA runs in parallel only across several devices.
- Failures are reported, not faked. Diagnose a failed helper, build, test, or background job first: an ordinary obstacle (a timeout, a device still booting or busy, a flaky install or fetch, a wrong command or path) is worked through with the access you have (wait and retry, fix the command, use another route) rather than reported as a blocker. A failure that remains after that diagnosis and one retry with a sharper prompt or fix becomes a blocker: an unresolved build or test failure reopens the tech plan or goes to the Human Owner, and a PR never goes forward with undocumented red tests. Something a person deliberately withheld or marked off-limits is not worked around; name it as the blocker.

## Stages

- `factory-classify` - first stage for any idea: scorecard, hard triggers, blocking questions, flow recommendation, escalation/downgrade rules.
- `factory-small` - Small Task Flow: requirement note, mini tech plan, implementation with tests, PR description, smoke QA, independent final review, human approval.
- `factory-medium` - Medium Feature Flow: requirements, UX behavior spec, technical plan, decomposition, implementation, QA loop, independent final review, release dossier, human approval.
- `factory-large` - Large Feature Flow: product discovery, human-approved requirements, UX spec, technical design, decomposition, implementation, QA test design, QA loop, independent final review, release dossier, human approval, rollout monitoring.
- `factory-qa-loop` - QA execution plan, emulator QA, QA report, triage of findings, fix loops, retest, final QA report.
- `factory-critic` - contract for the one independent review of the final diff (objections with severities, simpler alternative, gate question).
- `factory-release` - release dossier, human approval, merge gate, rollout monitoring.
- `factory-gates` - gate rules as done criteria, Definition of Ready/Done per flow, tracker statuses, post-QA decision types (reference).
- `factory-artifacts` - artifact templates: classification, requirements, tech plan, PR description, QA plan, QA report, triage decision, release dossier (reference).

## Routing

- Raw idea, ticket, bug, or feature request with no classification yet: run `factory-classify` first. Always.
- Classification says Small: run `factory-small`.
- Classification says Medium: run `factory-medium`.
- Classification says Large: run `factory-large`.
- User asks only to classify: run `factory-classify` and stop.
- Build exists and user asks to verify it in the app: run `factory-qa-loop`.
- QA report exists and findings need decisions: run `factory-qa-loop` from its triage step.
- User asks for a review of a finished diff: run `factory-critic`.
- QA passed and user wants merge readiness: run `factory-release`.
- User asks about gates, statuses, or DoR/DoD: consult `factory-gates`.
- User asks for an artifact template: consult `factory-artifacts`.
- If new facts hit an escalation or downgrade trigger during any flow, re-run `factory-classify` and switch flows; carry finished artifacts forward.
- Resume an in-flight run: open its run folder, read `transcript.md` for the last completed stage and the recorded next action, continue from there; do not redo completed artifacts.
- If requirements change mid-flight (even without a flow change), every artifact derived from the old requirement — tech plan, decomposition, QA plan — is stale; bring each in line with the new requirement before proceeding.

## Artifact rules

- Every stage produces a file artifact, not just chat output, because the next stage, a resumed run, and the Human Owner all read it.
- When file writes are allowed and `PRODUCT_WORK_ITEM_ROOT` is set by an explicit Product Workspace binding, resolve it as an absolute existing directory containing exactly one matching `project.json` or `ticket.json`, then create the run at `$PRODUCT_WORK_ITEM_ROOT/processes/factory/<YYYY-MM-DD-HHMM>-factory-<slug>/`. Do not infer a work item from the current repository, ticket-like text, or the latest session. If the variable is set but invalid, stop and repair the binding instead of writing elsewhere.
- When `PRODUCT_WORK_ITEM_ROOT` is unset, keep the standalone behavior: create `meetings/<YYYY-MM-DD-HHMM>-factory-<slug>/` once per run.
- Keep all run artifacts in the resolved run folder: `transcript.md`, `classification.md`, `requirements.md`, `ux-spec.md`, `tech-plan.md`, `decomposition.md`, `build-log.md`, `pr-description.md`, `review.md`, `qa-test-design.md` (Large only), `qa-plan.md`, `qa-report.md`, `triage.md`, `retest.md`, `final-qa.md`, `release-dossier.md`, `rollout.md`.
- `transcript.md` is the run's state cursor: every stage appends its status, key decisions, and the exact next action. Clarification, intake, and discovery stages that have no dedicated file write their output here.
- In a Product Workspace, `transcript.md` remains the factory stage journal; it does not replace the separately captured full host-session transcript.
- In plan mode or when writes are not allowed, emit the same artifact content in chat and stop at the same human decision points.

## Boundaries

- Agents never merge. Final merge to main requires Human Owner approval and the protected branch policy.
- Do not commit, push, open PRs, deploy, or transition tickets unless the user separately asks.
- Therefore a factory run ends at **`Approved for Merge`** / ready-for-merge: opening the PR, running CI, and the merge itself happen outside the run, or inside it only on a separate explicit user request. The Merge Gate's CI/merge conditions are checked at merge time by whoever merges.
- Technical stages wait while blocking product questions are open: ask the questions, record assumptions, separate blocking from non-blocking, and stop.
- A QA report is input for triage, never an automatic verdict.
- AI Factory is self-contained: factory stages do not route through other plugins' skills. Roles, the review contract, and the emulator QA runbook are all defined in `factory-*` skills.
