"""2.1.1 reproductions on synthetic records (no private project data).

Two defects a real trial project found in 2.1.0:

1. A CURRENT decision kept saying "the banner stays as DEC-001" after DEC-001 was superseded. supersede_records.py
   moved the structured references; no check read the sentence. -> freeze_checks stale_references, and the
   supersede report lists the live sentences that still name the old ID.
2. A decision delegated a hold length to design without a bound; design set it to 0 and the hold disappeared.
   -> freeze_checks delegations, and the MASTER_PLANNING_SPEC DELEGATIONS block lists each delegated item with
   what must stay true of it.

On 2.1.0 every test here fails (no such findings, no report key, no block).
"""

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "joewrks-product-definition" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from freeze_checks import freeze_check, freeze_gate_error  # noqa: E402


def _decision(rid, statement, status="CURRENT", superseded_by=None):
    record = {"id": rid, "status": status, "decided_by": "USER", "source_unknown_refs": [], "statement": statement,
              "affects": ["SURF-001"]}
    if superseded_by:
        record["superseded_by"] = superseded_by
    return record


def _state(decisions, rules=()):
    return {"schema_version": "0.2.0", "evidence": [], "surface_manifest": {"records": []},
            "objects": {"decisions": list(decisions), "rules": list(rules), "unknowns": [], "states": [],
                        "flows": []}}


OLD = _decision("DEC-001", "첫 화면 배너는 영상이 재생되는 고정 구간 뒤 카드로 줄어든다.", "SUPERSEDED", "DEC-003")
NEW = _decision("DEC-003", "첫 화면 배너는 고정 구간 뒤 카드로 줄어들고, 영상이 없으면 같은 고정과 축소가 정지 사진으로 "
                           "일어난다. DEC-001을 대체한다.")


def _codes(check, code):
    return [f for f in check["findings"] if f["code"] == code]


class StaleIdInText(unittest.TestCase):
    def test_current_sentence_naming_a_superseded_id_is_a_finding(self):
        section = _decision("DEC-002", "첫 화면 배너는 DEC-001 그대로이고 그 아래에 상품 줄 목록을 둔다.")
        check = freeze_check(_state([OLD, section, NEW]))
        found = _codes(check, "stale_id_in_text")
        self.assertEqual([(f["record"], f["pointer"], f["value"], f["replacement"]) for f in found],
                         [("DEC-002", "/statement", "DEC-001", "DEC-003")])
        self.assertIn("DEC-003", found[0]["message"])
        self.assertEqual(freeze_gate_error(_state([OLD, section, NEW]))["code"], "FREEZE_CHECK_FINDINGS")

    def test_superseding_record_and_marked_history_are_exempt(self):
        marked = [
            _decision("DEC-002", "상품 줄 목록은 배너 아래다(이전 DEC-001의 배치를 따르지 않는다)."),
            _decision("DEC-004", "This replaces DEC-001 for the section only."),
            _decision("DEC-005", "배너 동작은 (superseded) DEC-001이 아니라 지금 결정을 따른다."),
            _decision("DEC-006", "DEC-001 (대체됨)의 영상 길이 문구는 쓰지 않는다."),
        ]
        check = freeze_check(_state([OLD, NEW, *marked]))
        self.assertEqual(_codes(check, "stale_id_in_text"), [])

    def test_rule_text_is_read_and_reference_lists_are_not(self):
        rule = {"id": "RULE-001", "status": "CURRENT", "statement": "배너는 DEC-001과 같은 속도로 줄어든다.",
                "decision_refs": ["DEC-001"]}
        check = freeze_check(_state([OLD, NEW], rules=[rule]))
        self.assertEqual([(f["record"], f["pointer"]) for f in _codes(check, "stale_id_in_text")],
                         [("RULE-001", "/statement")])

    def test_supersede_report_lists_live_sentences_to_reread(self):
        from supersede_records import supersede

        live_old = _decision("DEC-001", OLD["statement"])
        section = _decision("DEC-002", "첫 화면 배너는 DEC-001 그대로이고 그 아래에 상품 줄 목록을 둔다.")
        patch = {"objects": {"decisions": [NEW]}}
        report = supersede(_state([live_old, section]), patch, {"DEC-001": "DEC-003"})
        self.assertEqual([(row["id"], row["pointer"], row["names"], row["now"]) for row in report["text_to_reread"]],
                         [("DEC-002", "/statement", "DEC-001", "DEC-003")])


class DelegatedValueNeedsInvariant(unittest.TestCase):
    def test_delegated_length_without_bound_is_a_finding(self):
        decision = _decision("DEC-003", NEW["statement"] + " 고정 구간 길이와 카드 모서리는 시각 규칙(DESIGN)이 정한다.")
        check = freeze_check(_state([OLD, decision]))
        found = _codes(check, "delegated_value_without_invariant")
        self.assertEqual([(f["record"], f["pointer"]) for f in found], [("DEC-003", "/statement")])
        self.assertIn("지킬 것", found[0]["next_action"])

    def test_bound_or_keeps_marker_satisfies_it(self):
        for tail in (" 고정 구간 길이는 시각 규칙(DESIGN)이 정한다; 지킬 것: 고정 구간은 모든 화면 폭에서 0보다 길다.",
                     " 위임: 고정 구간 길이, 지킬 것: 영상이 없어도 고정이 있다.",
                     " The hold length is left to design; keeps: the hold exists at every width."):
            with self.subTest(tail=tail):
                check = freeze_check(_state([OLD, _decision("DEC-003", NEW["statement"] + tail)]))
                self.assertEqual(_codes(check, "delegated_value_without_invariant"), [])

    def test_visual_only_delegation_is_listed_not_flagged(self):
        from freeze_checks import delegated_items

        state = _state([OLD, _decision("DEC-003", NEW["statement"] + " 카드 크기·모서리·이징은 DESIGN이 정한다.")])
        self.assertEqual(_codes(freeze_check(state), "delegated_value_without_invariant"), [])
        self.assertEqual([(i["record"], i["quantity"], i["keeps"]) for i in delegated_items(state)],
                         [("DEC-003", False, None)])

    def test_projection_block_lists_delegations_with_invariants(self):
        from update_projection import delegations_block

        state = _state([OLD, _decision("DEC-003", NEW["statement"] + " 고정 구간 길이는 DESIGN이 정한다. "
                                                  "지킬 것: 고정 구간은 0보다 길다.")])
        block = delegations_block(state, korean=True)
        self.assertIn("DEC-003", block)
        self.assertIn("0보다 길다", block)


class CountsNameEveryCheck(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(set(freeze_check(_state([]))["counts"]),
                         {"state_flow", "material_defaults", "agent_details", "stale_references", "delegations"})


if __name__ == "__main__":
    unittest.main()
