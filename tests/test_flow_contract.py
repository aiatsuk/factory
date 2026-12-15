"""Contract tests for the factory flow text.

Other skills, Delivery and existing runs rely on the artifact names, verdict words,
statuses and decision words below, and the owner's prompting rules shape the flow:
quality is checked once, on the final result, and helpers are the model's call.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[1] / "skills"
FLOWS = ("factory-small", "factory-medium", "factory-large")

ARTIFACTS = {
    "transcript.md", "classification.md", "requirements.md", "ux-spec.md",
    "tech-plan.md", "decomposition.md", "build-log.md", "pr-description.md",
    "review.md", "qa-test-design.md", "qa-plan.md", "qa-report.md", "triage.md",
    "retest.md", "final-qa.md", "release-dossier.md", "rollout.md",
}
DECISIONS = (
    "Needs Code Fix", "Needs Requirements Update", "Needs Test Plan Update",
    "Environment Issue", "Create Follow-up", "No Action", "Block Merge",
    "Needs Human Decision",
)
FULL_STATUSES = {
    "New Idea", "Task Classification", "Needs Product Clarification",
    "Ready for Requirements", "Requirements Approved",
    "Ready for Technical Discovery", "Technical Plan Ready",
    "Ready for Decomposition", "Ready for Engineering", "In Development",
    "Developer Tests", "PR Preparation", "PR Review", "Needs Code Fix",
    "Ready for QA", "QA In Progress", "QA Failed", "QA Triage",
    "Needs Requirements Update", "Needs Test Plan Update", "Ready for Retest",
    "Final QA Passed", "Ready for Release Approval", "Approved for Merge",
    "Merged", "Rollout Monitoring", "Done",
}
SMALL_STATUSES = [
    "Task Classification", "Ready for Implementation", "In Development",
    "Smoke QA", "Review", "Approved for Merge", "Merged", "Done",
]


def read(skill: str) -> str:
    return (SKILLS / skill / "SKILL.md").read_text()


def all_skills() -> dict[str, str]:
    return {p.parent.name: p.read_text() for p in SKILLS.glob("*/SKILL.md")}


def pipeline(skill: str) -> str:
    match = re.search(r"```text\n(.*?)```", read(skill), re.S)
    assert match, skill
    return match.group(1)


def status_block(text: str, heading: str) -> list[str]:
    block = re.search(re.escape(heading) + r"\n\n```text\n(.*?)```", text, re.S)
    assert block, heading
    names = re.split(r"→|\(|\)|/|\n", block.group(1))
    return [n.strip() for n in names if n.strip()]


class FinalReviewOnceTest(unittest.TestCase):
    def test_each_flow_reviews_once_after_qa_and_before_approval(self) -> None:
        for flow in FLOWS:
            steps = pipeline(flow)
            review = steps.index("Independent final review")
            qa = steps.index("QA loop") if "QA loop" in steps else steps.index("Smoke QA")
            approval = steps.index("Human approval") if "Human approval" in steps else steps.index("Release")
            self.assertLess(qa, review, flow)
            self.assertLess(review, approval, flow)
            self.assertEqual(1, steps.lower().count("review"), flow)
            self.assertLessEqual(steps.lower().count("critic"), 1, flow)
            self.assertIn("factory-critic", read(flow), flow)

    def test_review_appears_only_in_the_final_review_section(self) -> None:
        for flow in FLOWS:
            body = re.sub(r"```text\n.*?```", "", read(flow), count=1, flags=re.S)
            for section in body.split("\n## ")[1:]:
                heading = section.splitlines()[0].lower()
                if "final review" in heading:
                    continue
                self.assertNotIn("review", heading, f"{flow}: {heading}")
                self.assertNotIn("critic", section.lower(), f"{flow}: {heading}")

    def test_no_intermediate_review_or_critic_passes(self) -> None:
        forbidden = (
            "before its gate", "before the verdict", "Lightweight Review",
            "Staff Engineer reviews", "three-axis review", "PR Review Gate must pass before QA",
            "Check the Technical Gate", "Check Technical Gate",
        )
        for name, text in all_skills().items():
            for phrase in forbidden:
                self.assertNotIn(phrase, text, f"{name}: {phrase}")

    def test_review_contract_keeps_its_output_block(self) -> None:
        critic = read("factory-critic")
        for token in ("[BLOCKING]", "[MAJOR]", "[MINOR]", "Simpler alternative:",
                      "Gate question:", "review.md", "did not write"):
            self.assertIn(token, critic)
        for verdict in ("approve", "request changes", "needs human"):
            self.assertIn(f"Verdict: {verdict}", critic)


class ReviewReachesTheOwnerTest(unittest.TestCase):
    def test_approval_reads_the_review(self) -> None:
        release = read("factory-release")
        approval = release.split("## 2. Human Approval", 1)[1].split("\n## ", 1)[0]
        self.assertIn("`review.md`", approval)
        self.assertIn("Gate question", approval)
        self.assertIn("Final review:", read("factory-artifacts"))

    def test_unreproduced_findings_go_to_the_owner_in_every_flow(self) -> None:
        for flow in FLOWS:
            self.assertIn("needs human", read(flow), flow)
        self.assertIn("needs human", read("factory-gates").split("**PR Review Gate**", 1)[1].split("\n\n", 1)[0])
        self.assertIn("Verdict: needs human", read("factory-critic"))

    def test_protected_area_approval_reaches_medium_and_large(self) -> None:
        for flow in ("factory-medium", "factory-large"):
            text = read(flow)
            self.assertIn("Technical Gate", text, flow)
            self.assertIn("protected or high-risk area (a Large hard-trigger area in `factory-classify`, or a path the project's own guidance marks as protected) without the Human Owner's approval", text, flow)


class PromptStyleTest(unittest.TestCase):
    def test_no_shouting_or_self_check_passes(self) -> None:
        for name, text in all_skills().items():
            self.assertIsNone(re.search(r"\b(IMPORTANT|MUST|CRITICAL)\b", text), name)
            for phrase in ("double-check", "double check", "extra careful",
                           "think step by step", "explain your reasoning"):
                self.assertNotIn(phrase, text.lower(), f"{name}: {phrase}")

    def test_helpers_are_the_models_call(self) -> None:
        for name, text in all_skills().items():
            self.assertNotIn("when the runtime allows", text, name)
            self.assertNotIn("Delegate roles to subagents", text, name)
        self.assertIn("is your call", read("ai-factory"))

    def test_ordinary_obstacles_are_worked_through_before_a_blocker(self) -> None:
        text = read("ai-factory")
        line = next(l for l in text.splitlines() if l.startswith("- Failures are reported, not faked"))
        self.assertIn("ordinary obstacle", line)
        self.assertIn("one retry", line)
        self.assertIn("becomes a blocker", line)
        self.assertIn("undocumented red tests", line)
        self.assertIn("deliberately withheld", line)

    def test_final_reviewer_is_started_at_high_effort(self) -> None:
        for skill in ("ai-factory", "factory-critic"):
            text = read(skill)
            self.assertIn("`high` effort where the runtime lets you set", text, skill)
        self.assertIn("did not write", read("factory-critic"))
        self.assertIn("say so in `review.md`", read("ai-factory"))

    def test_every_skill_inherits_the_model(self) -> None:
        for name, text in all_skills().items():
            front = text.split("---", 2)[1]
            self.assertIn("\nmodel: inherit\n", front, name)

    def test_a_skill_names_an_effort_only_where_it_needs_high(self) -> None:
        for name, text in all_skills().items():
            front = text.split("---", 2)[1]
            efforts = re.findall(r"^effort:\s*(\S+)\s*$", front, re.MULTILINE)
            self.assertIn(efforts, ([], ["high"]), name)
        for flow in ("factory-small", "factory-medium"):
            self.assertNotIn("\neffort:", read(flow).split("---", 2)[1], flow)

    def test_flow_stages_state_done_criteria(self) -> None:
        for flow in FLOWS:
            self.assertGreaterEqual(read(flow).count("**Done when:**"), 2, flow)


class StableNamesTest(unittest.TestCase):
    def test_run_artifact_names_are_unchanged(self) -> None:
        text = read("ai-factory")
        line = next(l for l in text.splitlines() if l.startswith("- Keep all run artifacts"))
        self.assertEqual(ARTIFACTS, set(re.findall(r"`([a-z-]+\.md)`", line)))

    def test_decision_catalogue_is_unchanged(self) -> None:
        for skill in ("factory-gates", "factory-qa-loop", "factory-artifacts"):
            text = read(skill)
            for decision in DECISIONS:
                self.assertIn(decision, text, f"{skill}: {decision}")

    def test_tracker_statuses_keep_their_names(self) -> None:
        gates = read("factory-gates")
        self.assertEqual(FULL_STATUSES, set(status_block(gates, "Full set (Medium/Large):")))
        self.assertEqual(SMALL_STATUSES, status_block(gates, "Simplified set (Small):"))
        self.assertIn(" → ".join(SMALL_STATUSES), read("factory-small"))

    def test_human_decision_points_remain(self) -> None:
        large = read("factory-large")
        self.assertIn("Requirements Approved", large)
        self.assertIn("Needs Clarification", large)
        self.assertIn("Human Owner", large)
        for flow in FLOWS + ("factory-release", "ai-factory"):
            self.assertIn("agents never merge", read(flow).lower(), flow)
        self.assertIn("Approved for Merge", read("ai-factory"))
        self.assertIn("Propose, then wait.", read("factory-gates"))

    def test_gate_names_remain(self) -> None:
        gates = read("factory-gates")
        for gate in ("Requirement Gate", "Technical Gate", "QA Gate",
                     "PR Review Gate", "Merge Gate"):
            self.assertIn(f"**{gate}**", gates)

    def test_cross_references_point_to_shipped_skills(self) -> None:
        names = set(all_skills())
        for name, text in all_skills().items():
            for ref in set(re.findall(r"`((?:ai-)?factory(?:-[a-z]+)?)`", text)):
                self.assertIn(ref, names, f"{name} -> {ref}")


if __name__ == "__main__":
    unittest.main()
