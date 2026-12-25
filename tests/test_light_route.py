"""The light route: PLAN.md source tags, a complete approval request, approval binding; and --delegated on the full route."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "joewrks-product-definition"
SCRIPT = SKILL / "scripts" / "check_light_plan.py"
sys.path.insert(0, str(SKILL / "scripts"))

import freeze_checks  # noqa: E402
import state_builders  # noqa: E402
from decision_policy import PolicyError  # noqa: E402

GUIDE = (SKILL / "SKILL.md").read_text(encoding="utf-8")
PLAN = re.search(r"```markdown\n(.*?)```", GUIDE, re.S).group(1)


class LightPlan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "PLAN.md"

    def run_plan(self, text, *args):
        if text is not None:
            self.path.write_bytes(text.encode("utf-8"))
        done = subprocess.run([sys.executable, str(SCRIPT), str(self.path), *args], capture_output=True, encoding="utf-8")
        return done.returncode, done.stdout + done.stderr

    def refused(self, text, code):
        status, out = self.run_plan(text)
        self.assertEqual(status, 1, out)
        self.assertIn(code, out)

    def test_the_guides_own_example_is_clean_and_lists_every_non_owner_rule_important_first(self):
        status, out = self.run_plan(PLAN)
        self.assertEqual(status, 0, out)
        self.assertIn("important first: R2,R3\nthen: R4\n", out)
        self.assertNotIn("100원", out)  # the plan already holds the text; printing it again only costs tokens

    def test_silent_or_mislabelled_rules_are_refused(self):
        self.refused(PLAN.replace("R4 [기획]", "R4"), "rule_without_source")
        self.refused(PLAN.replace("- R4 [기획] ", "- "), "line_without_rule")
        self.refused(PLAN.replace("R4 [기획]", "R3 [기획]"), "duplicate_id")
        self.refused(PLAN.replace("[맡김 Q2·중요]", "[주인 Q2]"), "owner_rule_was_left_open")
        self.refused(PLAN.replace("[주인 Q1]", "[주인]"), "owner_without_source")
        self.refused(PLAN.replace("[주인 Q1]", "[주인 Q7]"), "unknown_question")
        self.refused(PLAN.replace("[맡김 Q2·중요]", "[맡김·중요]"), "delegated_without_question")

    def test_question_number_directly_followed_by_the_key_mark_is_read(self):
        self.refused(PLAN.replace("[맡김 Q2·중요]", "[맡김 Q9·중요]"), "unknown_question")

    def test_approval_needs_every_rule_shown_then_binds_the_text(self):
        status, out = self.run_plan(PLAN, "--approve", "승인합니다", "--shown", "R2,R3")
        self.assertEqual((status, "R4" in out), (1, True), out)
        self.assertEqual(self.path.read_text(encoding="utf-8"), PLAN)
        status, out = self.run_plan(None, "--approve", "승인합니다", "--shown", "R2 R3 R4")
        self.assertEqual(status, 0, out)
        approved = self.path.read_text(encoding="utf-8")
        self.assertIn('- 승인한 말: "승인합니다"', approved)
        self.assertEqual(self.run_plan(None)[0], 0)
        self.refused(approved.replace("하루 100원", "하루 200원"), "changed_after_approval")
        self.refused(PLAN.replace("승인 대기", "승인됨"), "changed_after_approval")
        again = approved.replace("하루 100원", "하루 200원").replace("승인됨", "승인 대기").replace("판: 1", "판: 2")
        self.assertEqual(self.run_plan(again)[0], 0)

    def test_tables_crlf_bom_and_english_plans(self):
        table = PLAN.replace("- R4 [기획] 책", "- **R4** [기획] 책").replace("\n", "\r\n")
        self.assertEqual(self.run_plan("\ufeff" + table)[0], 0)
        english = ("# Library plan\n- Revision: 1\n- Status: awaiting approval\n- Approval words: none\n- Approval fingerprint: none\n\n"
                   "## Questions\n| No | Asked | Answer |\n|---|---|---|\n| Q1 | fee | delegated |\n\n## Rules\n- R1 [DELEGATED Q1·KEY] 100 won a day.\n")
        self.assertEqual(self.run_plan(english)[0], 0)
        self.assertEqual(self.run_plan(None, "--approve", "ok", "--shown", "R1")[0], 0)
        self.assertIn("- Status: Approved", self.path.read_text(encoding="utf-8"))


class Delegated(unittest.TestCase):
    def state(self, answer, label):
        return {"objects": {
            "unknowns": [{"id": "UNK-001", "resolution_summary": answer}],
            "decisions": [{"id": "DEC-001", "status": "CURRENT", "decided_by": "USER", "statement": "환불은 정책을 따른다",
                           "source_unknown_refs": ["UNK-001"],
                           "agent_proposed_defaults": [{"label": label, "statement": "환불은 24시간 전까지 받는다"}]}]}}

    def codes(self, state):
        return [item["code"] for item in freeze_checks.material_default_findings(state)[0]]

    def test_money_value_passes_only_when_the_user_left_it_to_the_agent(self):
        self.assertEqual(self.codes(self.state("그건 알아서 정해 주세요", "DELEGATED: 환불 기한")), [])
        self.assertIn("material_default_in_agent_proposal", self.codes(self.state("네", "DELEGATED: 환불 기한")))
        self.assertIn("material_default_in_agent_proposal", self.codes(self.state("그건 알아서 정해 주세요", "환불 기한")))

    def test_builder_needs_the_users_delegating_words(self):
        item = [{"label": "DELEGATED: 환불 기한", "statement": "24시간"}]
        state_builders.require_delegating_words(item, "알아서 정해 주세요")
        with self.assertRaises(PolicyError):
            state_builders.require_delegating_words(item, "24시간으로 해 주세요")


if __name__ == "__main__":
    unittest.main()
