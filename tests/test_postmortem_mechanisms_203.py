"""Always-run tests of the 2.0.3 postmortem mechanisms on synthetic records (no private project data).

The reproduction on the real project's records is tests/test_atelier_postmortem_203.py (skips when the
local fixtures are absent). These tests keep the mechanisms covered in a clean checkout.
"""

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "joewrks-product-definition" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import cli_output  # noqa: E402
from freeze_checks import agent_details_in, detail_tokens, freeze_check, freeze_gate_error  # noqa: E402


def _state(rule: str, decisions=(), unknowns=()):
    return {
        "schema_version": "0.2.0",
        "evidence": [],
        "objects": {
            "states": [{"id": "STATE-001", "status": "CURRENT", "name": "예약 상태",
                        "conditions": ["예약 상태는 확인 대기, 확인 실패, 확정 중 하나다.",
                                       "허용 전이: 확인 대기→확인 실패|확정; 확인 실패→확인 대기"]}],
            "flows": [{"id": "FLOW-001", "status": "CURRENT", "entry": "예약을 연다.",
                       "paths": ["확인에 실패하면 예약은 확인 대기로 남고 다시 시도 버튼이 보인다."], "outcomes": []}],
            "rules": [{"id": "RULE-001", "status": "CURRENT", "statement": rule}],
            "decisions": list(decisions), "unknowns": list(unknowns),
        },
    }


class FreezeChecks(unittest.TestCase):
    def test_stay_contradicts_transition(self):
        check = freeze_check(_state("예약은 한 번에 하나다."))
        stays = [f for f in check["findings"] if f["code"] == "stay_contradicts_transition"]
        self.assertEqual([(f["record"], f["pointer"]) for f in stays], [("FLOW-001", "/paths/0")])

    def test_money_state_default_needs_a_user_decision(self):
        rule = "결제하지 않은 예약은 48시간 뒤 자동 만료된다."
        untraced = freeze_check(_state(rule))
        values = {f["value"] for f in untraced["findings"] if f["code"] == "material_default_without_user_decision"}
        self.assertIn("48시간", values)
        decided = freeze_check(_state(rule, decisions=[{
            "id": "DEC-001", "status": "CURRENT", "decided_by": "USER", "source_unknown_refs": [],
            "statement": "결제하지 않은 예약은 48시간 뒤 자동 만료한다."}]))
        self.assertFalse([f for f in decided["findings"] if f["code"] == "material_default_without_user_decision"])

    def test_agent_detail_in_user_statement(self):
        decision = {"id": "DEC-002", "status": "CURRENT", "decided_by": "USER", "source_unknown_refs": ["UNK-002"],
                    "statement": "좁은 화면(600px 미만)에서는 제목이 한 단계 작다.",
                    "agent_proposed_defaults": [{"label": "breakpoint", "statement": "좁은 화면은 600px 미만"}]}
        unknown = {"id": "UNK-002", "status": "RESOLVED", "question": "좁은 화면에서 제목을 줄일까?",
                   "resolution_summary": "사용자: 제목 좀 작게",
                   "options": [{"id": "OPT-A", "statement": "좁은 화면에서 제목이 한 단계 작다", "consequence": "두 줄"}]}
        check = freeze_check(_state("예약은 한 번에 하나다.", decisions=[decision], unknowns=[unknown]))
        found = [f for f in check["findings"] if f["code"] == "agent_detail_in_user_statement"]
        self.assertEqual([f["value"] for f in found], ["600px"])

    def test_detail_tokens_ignore_record_ids(self):
        self.assertEqual(detail_tokens("DEC-010 REQ-001 기준은 600px, \"바깥 탭\" 3단계"), {"600px", "바깥 탭", "3단계"})
        self.assertEqual(agent_details_in("600px 미만", [{"label": "b", "statement": "600px"}], ["600px 미만이라고 함"]), [])

    def test_gate_refuses_with_findings_and_ignores_other_schemas(self):
        self.assertEqual(freeze_gate_error(_state("예약은 한 번에 하나다."))["code"], "FREEZE_CHECK_FINDINGS")
        self.assertIsNone(freeze_gate_error({"schema_version": "0.1.21"}))

    def test_outputs_say_what_they_cannot_see(self):
        check = freeze_check(_state("예약은 한 번에 하나다."))
        self.assertTrue(check["limits"])
        # 2.1.1 added stale_references and delegations (tests/test_postmortem_211.py)
        self.assertLessEqual({"state_flow", "material_defaults", "agent_details"}, set(check["counts"]))


class MsysPointers(unittest.TestCase):
    def setUp(self):
        self.saved = cli_output._roots
        cli_output._roots = ["C:/Program Files/Git/", "C:/Program Files/Git"]
        self.addCleanup(setattr, cli_output, "_roots", self.saved)

    def test_rewritten_pointer_is_recovered(self):
        for given in ("C:/Program Files/Git/conditions/0", "#C:/Program Files/Git/conditions/0", "conditions/0",
                      "//conditions/0", "/conditions/0"):
            self.assertEqual(cli_output.normalize_pointer(given), "/conditions/0", given)

    def test_other_drive_path_is_refused(self):
        with self.assertRaises(cli_output.PointerError):
            cli_output.normalize_pointer("D:/work/conditions/0")


if __name__ == "__main__":
    unittest.main()
