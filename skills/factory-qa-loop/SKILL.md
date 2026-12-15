---
name: factory-qa-loop
description: "AI Factory QA loop: build a QA execution plan, run emulator QA with evidence, write the QA report, judge every finding from the product and technical sides, make triage decisions, run fix/requirements/test-plan/environment loops, retest, and record the final QA status. Use for 'factory qa', 'run the QA loop', emulator QA of a factory build, triaging QA findings, retest requests, or when a QA report needs product/technical verdicts instead of blind fixes."
model: inherit
effort: high
---

# factory-qa-loop - QA execution, report, triage, retest

QA loop for the Medium and Large flows (Small uses its own smoke QA). Its goal is evidence that the built feature behaves as the requirements say, and a decision on every place where it does not. A QA report records actual behavior; it is input for triage, never an automatic verdict, because a failed scenario can mean wrong code, a wrong requirement, a wrong test plan, or a broken environment — and fixing the code blindly is wrong in three of those four cases.

```text
QA Execution Plan → Emulator QA → QA Report
→ Triage of each finding (product + technical judgement)
→ Fix / Requirements / Test Plan / Environment loop
→ Retest → Final QA Report
```

The order is load-bearing: each step consumes the previous step's artifact. Whether parts run as helpers or in parallel is your call, within the device and isolation limits below.

## 1. QA Execution Plan — Staff Engineer → `qa-plan.md`

- **Input:** requirements + UX spec + tech plan + known risks. For Large, also the QA test design (`qa-test-design.md`); Medium has no separate test-design stage, so the execution plan includes the test-case design.
- **Done when:** `qa-plan.md` (template in `factory-artifacts`) has feature, change description, what changed, preconditions, environment, test accounts, setup steps, test data, scenarios with steps / expected / evidence required, edge cases, pass criteria, and fail criteria — and every scenario has an unambiguous expected behavior and the evidence it needs (screenshots, logs).

## 2. Emulator QA — QA Executor

- **Input:** build + QA plan + emulator + test account.
- **Goal:** walk every scenario in the running app and record what actually happens.
- The slow parts (AVD boot, build and install) can start in the background while the plan is finalized.
- For each scenario: capture the starting state, execute the steps, capture evidence, mark `pass` / `fail` / `blocked` / `not run`, record expected vs actual.
- One device runs scenarios one after another. With several AVDs, scenario groups can be split across devices, one executor per device, merged into one report.
- Execute through the adb runbook below; it is self-contained and maintained inside AI Factory. When the user's or the project's own instructions name a tool for driving devices, run the same steps through that tool; the adb runbook is the default otherwise.
- The runbook is Android-specific. For backend-only, web, or other non-Android scope there is no emulator pass: verify through automated tests plus an API/manual smoke checklist, mark emulator scenarios `not applicable` in the report, and say so plainly — never fake a device run.
- Evidence layout inside the run folder: `screenshots/`, `ui-trees/`, `logcat.txt`.
- **Done when:** every scenario has a status and evidence, or is `blocked` with its blocker named.

### adb runbook

```bash
adb devices                                                 # pick <serial>; if empty:
$ANDROID_HOME/emulator/emulator -list-avds                  # then start one in the background:
$ANDROID_HOME/emulator/emulator -avd <name> &
adb -s <serial> wait-for-device shell \
  'while [ "$(getprop sys.boot_completed)" != "1" ]; do sleep 2; done'   # wait for full boot
adb -s <serial> install -r <path-to-apk>                    # install the build under test
adb -s <serial> shell cmd package resolve-activity --brief <package>
adb -s <serial> shell am start -n <package>/<activity>      # launch app
adb -s <serial> exec-out uiautomator dump /dev/tty > ui-trees/<step>.xml
                                                            # strip the trailing "UI hierchary dumped..." line before XML parsing
adb -s <serial> shell input tap <x> <y>                     # center of bounds="[x1,y1][x2,y2]"
adb -s <serial> shell input swipe <x1> <y1> <x2> <y2>       # scroll; keep ~150-200px off edges
adb -s <serial> shell input text "hello%sworld"             # type; spaces must be escaped as %s
adb -s <serial> shell input keyevent 4                      # back
adb -s <serial> exec-out screencap -p > screenshots/<step>.png
adb -s <serial> logcat -c                                   # clear before a scenario
adb -s <serial> logcat -d > logcat.txt                      # save after; crashes: logcat -b crash
```

Rules:

- Take tap coordinates from the bounds in the UI tree dump, which are exact, rather than estimating them from a screenshot.
- If a target node is missing and scrollable elements exist: swipe, re-dump, re-search at least once before concluding it is missing.
- Never fake execution. No emulator, build, or test account → mark the scenarios `blocked` and report the blocker.

## 3. QA Report — QA Executor, formatted by Product Brain → `qa-report.md`

- **Done when:** `qa-report.md` (template in `factory-artifacts`) has build, environment, totals (passed/failed/blocked), failed scenarios with expected vs actual + evidence + severity + likely area, blocked scenarios, known limitations, and a recommendation (ready for triage / ready for approval / not ready).

## 4. Triage — Product Brain + Staff Engineer, Human Owner if needed → `triage.md`

- **Goal:** decide what each finding actually is before anyone changes anything.
- Judge each finding from both sides: the product side (does actual behavior violate the requirements, or are the requirements incomplete or contested?) and the technical side (code bug, test-plan issue, environment issue, or acceptable limitation; which area; what severity?). The two judgements are independent, so they can run in parallel; the decision waits for both.
- Pick exactly one decision per finding (template in `factory-artifacts`):

| Decision | When | Then |
|---|---|---|
| Needs Code Fix | code violates requirements | Implementation Engineer fixes with a regression test → retest |
| Needs Requirements Update | requirements incomplete or contested | Product Brain updates → Staff Engineer checks impact → QA plan updated → implementation updated if needed → retest |
| Needs Test Plan Update | expected behavior in QA plan is wrong | update QA plan → retest corrected scenario |
| Environment Issue | fixtures, staging, test data broken | fix setup → rerun scenario |
| Create Follow-up | real but non-blocking | linked follow-up ticket |
| No Action | behavior matches requirements | record rationale |
| Block Merge | high severity / data/security/crash/core flow | fix required before merge |
| Needs Human Decision | product and technical verdicts conflict | Human Owner decides |

- **Done when:** every finding has a triage record with finding, product verdict, technical classification, severity (Low/Medium/High/Critical), decision, owner, required action, retest required, and next status.
- Fixes are not reviewed one by one; the independent final review (`factory-critic`) after the loop covers them. Fixes for independent findings can run in parallel under the same worktree-isolation rules as implementation; the retest then batches all fixed scenarios in one run.

## 5. Retest — QA Executor → `retest.md`

- **Input:** updated build + failed scenarios + updated QA plan.
- Re-run the fixed scenarios plus adjacent regression checks, with evidence. New or surviving findings go back to triage.
- **Loop bound:** if the same finding survives two retest cycles, or a fix introduces a new finding of equal or higher severity, stop looping: record it as `Needs Human Decision` with its history in `triage.md`. A loop that is not converging will not converge by repetition, and marking `passed` to escape it hides a defect.

## 6. Final QA Report → `final-qa.md`

- **Done when:** the original report and the retests are consolidated into `final-qa.md` with final status `passed` or `blocked`, and outstanding non-blocking issues listed explicitly. This is the QA Gate (`factory-gates`).

## Next

- Final QA **passed** (or accepted with explicit non-blocking issues) → the independent final review (`factory-critic`), then `factory-release` for the dossier and approval.
- Final QA **blocked** → report the blockers to the Human Owner with the triage history; the task returns to the stage each blocker's triage decision names, or stops if the Human Owner halts it.
