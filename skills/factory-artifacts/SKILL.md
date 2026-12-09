---
name: factory-artifacts
description: "AI Factory reference: canonical artifact templates — task classification, final requirements, technical plan, PR description, QA execution plan, QA report, triage decision, release dossier; the final review format lives in factory-critic. Use when any factory stage needs to emit its artifact, when checking an artifact for completeness, or when the user asks for a factory template."
model: inherit
---

# factory-artifacts - canonical templates

Every factory stage ends in a file artifact the next stage, a resumed run, and the Human Owner can read. Use these templates as written, so artifacts from different runs look alike; drop a section only when it is genuinely not applicable and say so. The `review.md` format (objection block and verdict) is defined in `factory-critic`.

## Task Classification

```text
Task Classification

Title:

Task kind:
Feature / Bug / Tech debt / UX polish / Analytics / QA / Release

Recommended flow:
Small Task Flow / Medium Feature Flow / Large Feature Flow

Classification status:
Ready / Needs Clarification / Needs Technical Check

Confidence:
High / Medium / Low

Reason:

Scorecard:
- Product complexity:
- UX complexity:
- Technical complexity:
- Integration complexity:
- Risk:
- QA complexity:
- Rollout complexity:
- Uncertainty:
Total:

Blocking questions:
1.

Assumptions:
1.

Routing:
If ... → Small
If ... → Medium
If ... → Large

Recommended next step:
```

## Final Requirements

```text
Final Requirements

Feature:

Goal:

User story:

MVP scope:

Business rules:
1.

Acceptance criteria:
1.

Non-goals:
-

Analytics:
-

Error/offline/unauthorized behavior:

Open questions:
None / list

Recommended next status:
Ready for Technical Discovery
```

## Technical Plan

```text
Technical Plan

Affected systems:

Proposed approach:

Backend impact:

Client impact:

API/state impact:

Data/migration impact:

Caching/offline impact:

Performance considerations:

Security/privacy considerations:

Risks:
1.

Mitigations:
1.

Expected tests:

Recommended next status:
Ready for Decomposition / Ready for Implementation
```

## PR Description

```text
PR Title:

Summary:
-

Tests:
-

Risks:
-
```

## QA Execution Plan

```text
QA Execution Plan

Feature:

Change description:

What changed:

Preconditions:

Environment:

Test accounts:

Setup:
1.

Test data:

Scenarios:

Scenario 1:
Name:
Steps:
1.
Expected:
Evidence required:

Edge cases:

Pass criteria:

Fail criteria:
```

## QA Report

```text
QA Execution Report

Feature:

Build:

Environment:

Summary:
- Total scenarios:
- Passed:
- Failed:
- Blocked:

Failed scenarios:

1. Scenario name
Expected:
Actual:
Evidence:
Severity:
Likely area:

Blocked scenarios:

Known limitations:

Recommendation:
Ready for triage / Ready for approval / Not ready
```

## Triage Decision

```text
Triage Decision

Finding:

Product verdict:

Technical classification:
Code bug / Requirements issue / Test plan issue / Environment issue / Non-blocking / Needs human

Severity:
Low / Medium / High / Critical

Decision:
Needs Code Fix / Needs Requirements Update / Needs Test Plan Update / Environment Issue / Create Follow-up / No Action / Block Merge / Needs Human Decision

Owner:

Required action:

Retest required:
Yes / No

Next status:
```

## Release Dossier

```text
Release Dossier

Feature:

Included:

Not included:

Backend changes:

Client changes:

API changes:

Migrations/config:

Feature flags:

QA status:

Final review:
(verdict from review.md, open objections, and the Gate question)

Known risks:

Known issues:

Monitoring:

Rollback plan:

Release notes:

Decision:
Ready / Not Ready / Needs Human Decision
```
