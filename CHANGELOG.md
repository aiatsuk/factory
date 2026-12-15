# Changelog

All notable changes to AI Factory. Newest first. Each version is tagged `vX.Y.Z` on `main`.

## 1.1.2 — 2026-12-15

- Wording only. The Technical Gate now says what a "protected or high-risk area" is: a Large
  hard-trigger area in `factory-classify`, or a path the project's own guidance marks as protected.
- The `factory-small` hotfix commit line applies when the user asks for the commit, in agreement with
  `ai-factory`'s "do not commit unless the user asks".
- `factory-qa-loop`: tap coordinates come from the UI tree dump because its bounds are exact, where a
  screenshot estimate is not; and when the user's or the project's instructions name a tool for driving
  devices, the same runbook steps run through that tool (the adb runbook stays the default).

## 1.1.1 — 2026-12-14

- Failures: a failed helper, build, test or background job is diagnosed first. An ordinary obstacle
  (a timeout, a busy device, a flaky install, a wrong command) is worked through; only what remains
  after that and one retry becomes a blocker, and something deliberately withheld is named, not worked
  around. The red-tests rule is unchanged.
- The final reviewer is started with `high` effort where the runtime lets one be set, in `ai-factory`
  and `factory-critic`.
- `factory-small` and `factory-medium` no longer set `effort: medium` in their frontmatter, so
  neither flow lowers the effort for implementation: started directly they run at the session's
  effort, and reached through `ai-factory` they keep its `high`. A skill names an effort only where
  the job needs `high`; the other `model` and `effort` lines are unchanged.

## 1.1.0 — 2026-12-09

- Quality is checked once, on the final result: the Small, Medium and Large flows drop the review and
  critic passes between stages (Requirements/Technical/PR Review gate passes, the per-diff critic,
  the Small lightweight review and the per-fix review in the QA loop). Each flow now ends with smoke QA
  or the QA loop, then one independent review of the final diff (`factory-critic`, now the final
  review contract with verdicts approve / request changes / needs human), then human approval.
- Gates are the done criteria a stage meets while it finishes, not separate passes. The human
  decision points stay: requirements approval in Large (`Requirements Approved` / `Needs
  Clarification`), the plan split, and the merge approval. Tracker statuses keep their names; PR
  Review now follows final QA.
- Stages are written as goal, why and done criteria; the Large flow's 16 numbered stages become seven
  ordered phases. Whether a role runs as a helper agent is the model's call.
- Artifact names, templates, decision words and the adb runbook are unchanged.
- New contract tests for the flow order, stable names, and prompt style.

## 1.0.3 — 2026-10-24

- Skill frontmatter: every stage inherits the model (the factory pins no model) and sets effort where it
  matters: ai-factory, factory-large, critic, qa-loop and release at high; small and medium at
  medium; classify, gates and artifacts keep the session's effort.

## 1.0.2 — 2026-10-01

- Small flow: state the test, review and smoke QA checks generically, keeping the viewed-stories case only as an example.
- Hotfix guidance: state the root-cause rule plainly before any code, keeping the 3-fix circuit breaker.

## 1.0.1 — 2026-08-27

- Add `ai-factory.json`, the machine-readable update contract with the version, release tag, entry points and version locations.
- Document the canonical source and version policy in the README.
- Test that every version location and the release tag agree.

## 1.0.0 — 2026-08-27

- First public release: the `ai-factory` entry point, task classification, Small, Medium and Large flows, artifact templates, gate rules, adversarial review, QA loop and release stage.
- Host plugin manifests and a marketplace entry.
- Bundle tests for the declared skills and manifests.
