"""2.1.2: a revision cannot newly record a high-risk answer as an accepted recommendation, even from a hand-written patch."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "joewrks-product-definition" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from decision_policy import new_acceptance_errors  # noqa: E402
from state_validation_v2 import validate_state_v2  # noqa: E402
from tests.test_revision_v020 import _approved_rev1  # noqa: E402

MONEY = "HIGH,MULTI_FLOW,true,REVERSIBLE,money"
PLAIN = "HIGH,MULTI_FLOW,true,REVERSIBLE"


class AcceptanceModeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path, self.state = _approved_rev1(directory.name)
        self.path = Path(self.path)
        self.patch = Path(directory.name) / "patch.json"
        self.requirement = self.state["objects"]["requirements"][0]["id"]

    def run_script(self, script, *args):
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)], cwd=ROOT, capture_output=True, check=False)
        return result.returncode, json.loads(result.stdout)

    def write_patch(self, materiality, confidence="HIGH", by_hand=True):
        """The question and its answer in one patch; by_hand turns the builder's USER_DECISION into an acceptance."""
        self.patch.unlink(missing_ok=True)
        code, report = self.run_script(
            "new_records.py", "--patch", self.patch, "evidence", "--id", "EVD-701", "--source-kind", "USER_CONFIRMED_INTENT",
            "--class", "INTENT", "--locator", "chat", "--claim", "사용자가 결제를 넣자고 했다.")
        self.assertEqual(code, 0, report)
        code, report = self.run_script(
            "new_records.py", "--patch", self.patch, "user-decision", "--unknown", "UNK-701", "--decision", "DEC-701",
            "--question", "결제 정보를 저장할까요?", "--why", "결제가 바뀐다.", "--option", "KEEP=저장한다|다음 결제가 빠르다",
            "--option", "DROP=저장하지 않는다|매번 입력한다", "--affects", self.requirement, "--materiality", materiality,
            "--recommend", "DROP", "--confidence", confidence, "--reason", "EVD-701", "--tradeoff", "매번 입력해야 한다",
            "--statement", "결제 정보를 저장하지 않는다.", "--summary", "사용자 답: \"추천대로\"")
        self.assertEqual(code, 0, report)
        if by_hand:
            patch = json.loads(self.patch.read_text(encoding="utf-8"))
            self.accept(self.record(patch, "UNK-701"), self.record(patch, "DEC-701"))
            self.patch.write_text(json.dumps(patch, ensure_ascii=False), encoding="utf-8")

    def record(self, value, record_id):
        if isinstance(value, dict):
            if value.get("id") == record_id:
                return value
            value = list(value.values())
        if isinstance(value, list):
            for item in value:
                found = self.record(item, record_id)
                if found is not None:
                    return found
        return None

    @staticmethod
    def accept(unknown, decision):
        for item in (unknown, decision):
            item.update({"resolution_mode": "USER_ACCEPTED_RECOMMENDATION", "decision_authority": "USER_CONFIRMATION"})
        decision["accepted_recommendation"] = {
            "recommended_option": "DROP", "alternatives_presented": ["KEEP", "DROP"],
            "tradeoffs_presented": unknown["recommendation"]["tradeoffs"], "accepted_by": "user", "accepted_at": None}

    def open(self):
        return self.run_script("open_revision.py", self.path, "--patch", self.patch, "--status", "OPEN", "--write")

    def codes(self, report):
        return [item["code"] for item in report["validation_errors"]]

    def test_a_hand_written_acceptance_of_a_money_question_is_refused_with_the_right_command(self):
        before = self.path.read_bytes()
        self.write_patch(MONEY)
        code, report = self.open()
        self.assertEqual((code, report["written"], self.codes(report)), (1, False, ["acceptance_needs_user_decision"]))
        message = report["validation_errors"][0]["message"]
        for part in ("DEC-701", "UNK-701", "money", "new_records.py resolve"):
            self.assertIn(part, message)
        self.assertEqual(self.path.read_bytes(), before)

    def test_a_recommendation_without_high_confidence_is_refused_too(self):
        self.write_patch(PLAIN, confidence="MEDIUM")
        self.assertEqual(self.codes(self.open()[1]), ["acceptance_needs_user_decision"])

    def test_an_ordinary_acceptance_and_a_recorded_user_decision_are_written(self):
        for materiality, by_hand in ((PLAIN, True), (MONEY, False)):
            with self.subTest(materiality=materiality):
                original = self.path.read_bytes()
                self.write_patch(materiality, by_hand=by_hand)
                code, report = self.open()
                self.assertEqual((code, report["written"], report["validation_errors"]), (0, True, []))
                self.path.write_bytes(original)

    def test_records_of_earlier_versions_stay_valid_and_editable(self):
        self.write_patch(MONEY, by_hand=False)
        self.assertEqual(self.open()[0], 0)
        old = json.loads(self.path.read_text(encoding="utf-8"))
        self.accept(self.record(old, "UNK-701"), self.record(old, "DEC-701"))
        self.assertEqual(validate_state_v2(old), [])
        edited = copy.deepcopy(old)
        self.record(edited, "DEC-701")["statement"] = "결제 정보는 저장하지 않는다."
        self.assertEqual(new_acceptance_errors(old, edited), [])

    def test_a_risk_named_only_on_the_decision_is_refused(self):
        self.write_patch(PLAIN)
        patch = json.loads(self.patch.read_text(encoding="utf-8"))
        decision, unknown = self.record(patch, "DEC-701"), self.record(patch, "UNK-701")
        decision["materiality"] = copy.deepcopy(unknown["materiality"])
        decision["materiality"]["risk_flags"]["money"] = True
        candidate = {"objects": {"decisions": [decision], "unknowns": [unknown]}, "evidence": []}
        self.assertEqual([e["code"] for e in new_acceptance_errors({"objects": {}}, candidate)], ["acceptance_needs_user_decision"])


if __name__ == "__main__":
    unittest.main()
