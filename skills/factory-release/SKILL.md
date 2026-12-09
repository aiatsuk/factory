---
name: factory-release
description: "AI Factory release stage: assemble the release dossier from requirements, PR, review, and QA artifacts, run the merge gate checklist, obtain human approval, and set up rollout monitoring with follow-up or incident loops. Use for 'factory release', 'prepare the release dossier', merge readiness checks, 'можно ли мержить', post-QA approval requests, or rollout monitoring after a factory merge."
model: inherit
effort: high
---

# factory-release - dossier, approval, merge, rollout

Closing stage for Medium and Large factory flows, after `factory-qa-loop` records the final QA status and the independent final review (`factory-critic`) has written `review.md`. Its goal is a decision the Human Owner can make in minutes, and a rollout that is watched until it is stable.

```text
Release Dossier → Human Approval → Merge → Rollout Monitoring
```

The order is load-bearing: approval reads the dossier, and merge waits for approval.

## 1. Release Dossier — Product Brain

- Input: requirements + PR + `review.md` + final QA + known risks.
- Output → `release-dossier.md` (template in `factory-artifacts`): included / not included, backend changes, client changes, API changes, migrations/config, feature flags, QA status, final review (verdict, open objections, Gate question from `review.md`), known risks, known issues, monitoring, rollback plan, release notes, decision (Ready / Not Ready / Needs Human Decision).
- The dossier must be readable by the Human Owner in minutes: what ships, what does not, what can break, how to roll back.

## 2. Human Approval — Human Owner

- Input: release dossier + PR + CI status + final QA report + `review.md`. The review's Gate question and any objection marked for the Human Owner are put to them here.
- Output: approved / not approved. Not approved → return the task to the exact stage named in the decision (fix, requirements, QA, review, or dossier).
- Agents prepare everything; only the Human Owner approves, and open MINOR objections or review findings without a failing case are theirs to accept or send back.

## 3. Merge — Human / protected branch policy / CI

Merge Gate (`factory-gates`) — merge is allowed only if:

```text
- PR approved;
- CI green;
- final QA passed, or accepted with explicit non-blocking issues;
- release dossier ready (Medium/Large);
- human approval received;
- rollback understood where needed.
```

Agents never merge. Do not commit, push, or transition tickets unless the user separately asks.

## 4. Rollout Monitoring

- Input: metrics, logs, crashes, user feedback after merge/release.
- Product Brain writes the rollout summary; Staff Engineer handles incident analysis.
- Output → `rollout.md`: rollout report and follow-up tasks, or an incident/fix loop back into the appropriate flow (`factory-classify` the incident if its scope is unclear).
- Done only when rollout is stable and follow-ups are filed.
