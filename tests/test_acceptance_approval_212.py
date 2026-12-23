"""2.1.2: approval refuses a high-risk answer recorded as an accepted recommendation, also when state.json was edited directly."""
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

from approval_v2 import approval_manifest_digest, build_approval_manifest_for_review  # noqa: E402
from decision_policy import new_acceptance_errors  # noqa: E402
from record_approval import prepare_approval  # noqa: E402
from state_validation_v2 import validate_state_v2  # noqa: E402
from tests.test_approval_manifest_v020 import unicode_ready_state  # noqa: E402

AT = "2026-12-23T00:00:00Z"


def accept_money_question(state):
    """What a direct edit of state.json leaves behind; the validator accepts it."""
    unknown, decision = state["objects"]["unknowns"][0], state["objects"]["decisions"][0]
    unknown["recommendation"] = {"recommended_option": "OPT-A", "reasoning_refs": [state["evidence"][0]["id"]],
                                 "tradeoffs": ["Some requests are refused."], "confidence": "HIGH"}
    for item in (unknown, decision):
        item["materiality"]["risk_flags"]["money"] = True
        item.update({"resolution_mode": "USER_ACCEPTED_RECOMMENDATION", "decision_authority": "USER_CONFIRMATION"})
    decision["accepted_recommendation"] = {
        "recommended_option": "OPT-A", "alternatives_presented": ["OPT-A", "OPT-B"],
        "tradeoffs_presented": ["Some requests are refused."], "accepted_by": "user", "accepted_at": None}
    return state


class AcceptanceAtApprovalTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "state.json"
        self.sidecar = Path(directory.name) / "joeflow-project.json"
        self.state = accept_money_question(unicode_ready_state())
        self.assertEqual(validate_state_v2(self.state), [])
        self.save(self.state)

    def save(self, state):
        self.path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def load(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def run_script(self, script, *args):
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)], cwd=ROOT, capture_output=True, check=False)
        return result.returncode, json.loads(result.stdout)

    def approval(self, script, *extra):
        state = self.load()
        digest = approval_manifest_digest(build_approval_manifest_for_review(state))
        return self.run_script(script, self.path, "--revision", state["project"]["definition_revision"],
                               "--manifest-digest", digest, "--at", AT, *extra)

    def next_revision(self, patch):
        patch_path = self.path.with_name("patch.json")
        patch_path.write_text(json.dumps(patch, ensure_ascii=False), encoding="utf-8")
        code, report = self.run_script("open_revision.py", self.path, "--patch", patch_path, "--write")
        self.assertEqual((code, report["written"]), (0, True), report)

    def approve_as_an_earlier_version_did(self):
        state = self.load()
        digest = approval_manifest_digest(build_approval_manifest_for_review(state))
        candidate, _, errors = prepare_approval(state, 1, digest, AT)
        self.assertEqual(errors, [])
        self.save(candidate)
        self.next_revision({"objects": {}})

    def test_a_directly_edited_acceptance_stops_the_check_and_the_recording(self):
        before = self.path.read_bytes()
        for script, extra in (("check_approval.py", ()), ("record_approval.py", ()), ("record_approval.py", ("--write", "--quote", "승인"))):
            with self.subTest(script=script, extra=extra):
                code, report = self.approval(script, *extra)
                self.assertEqual((code, [e["code"] for e in report["errors"]]), (1, ["acceptance_needs_user_decision"]))
                for part in ("DEC-001", "money", "open_revision.py"):
                    self.assertIn(part, report["errors"][0]["message"])
                self.assertNotIn("acceptance_baseline.py", report["errors"][0]["message"])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse(self.sidecar.exists())

    def test_the_correction_named_in_the_message_can_be_approved(self):
        unknown, decision = self.state["objects"]["unknowns"][0], self.state["objects"]["decisions"][0]
        for item in (unknown, decision):
            item.update({"resolution_mode": "USER_DECISION", "decision_authority": "USER_DECISION_REQUIRED"})
        decision["accepted_recommendation"] = None
        self.next_revision({"objects": {"unknowns": [unknown], "decisions": [decision]}})
        code, report = self.approval("record_approval.py", "--write")
        self.assertEqual((code, report.get("recorded")), (0, True), report)

    def test_a_project_of_an_earlier_version_lists_its_records_once_and_goes_on(self):
        self.approve_as_an_earlier_version_did()
        code, report = self.approval("check_approval.py")
        self.assertEqual(code, 1)
        self.assertIn("acceptance_baseline.py", report["errors"][0]["message"])

        code, report = self.run_script("acceptance_baseline.py", self.path)
        self.assertEqual((code, report["written"], [d["id"] for d in report["decisions"]]), (0, False, ["DEC-001"]))
        self.assertFalse(self.sidecar.exists())
        self.assertEqual(self.run_script("acceptance_baseline.py", self.path, "--write")[0], 0)

        code, report = self.approval("record_approval.py", "--write", "--quote", "승인")
        self.assertEqual((code, report.get("recorded")), (0, True), report)
        project = json.loads(self.sidecar.read_text(encoding="utf-8"))
        self.assertEqual(project["acceptance_baseline"]["decisions"], {"DEC-001": ["UNK-001"]})
        self.assertEqual(len(project["approvals"]), 1)

    def test_the_list_is_never_extended_and_a_new_project_cannot_make_one(self):
        code, report = self.run_script("acceptance_baseline.py", self.path, "--write")
        self.assertEqual((code, report["written"]), (1, False))
        self.assertFalse(self.sidecar.exists())

        self.approve_as_an_earlier_version_did()
        self.sidecar.write_text(json.dumps({"joeflow_version": "2.1.2", "acceptance_baseline": {"decisions": {}}}), encoding="utf-8")
        before = self.sidecar.read_bytes()
        code, report = self.run_script("acceptance_baseline.py", self.path, "--write")
        self.assertEqual((code, [d["id"] for d in report["not_listed"]]), (1, ["DEC-001"]))
        self.assertEqual(self.sidecar.read_bytes(), before)
        code, report = self.approval("check_approval.py")
        self.assertEqual(code, 1)
        self.assertNotIn("acceptance_baseline.py", report["errors"][0]["message"])

    # Found by an adversarial review of the first version of this check (2026-12-23).

    def test_a_mistake_made_after_a_clean_approval_cannot_be_listed(self):
        self.save(unicode_ready_state())
        self.assertEqual(self.approval("record_approval.py", "--write")[0], 0)
        self.next_revision({"objects": {}})
        self.save(accept_money_question(self.load()))
        _, report = self.approval("check_approval.py")
        self.assertNotIn("acceptance_baseline.py", report["errors"][0]["message"])
        code, report = self.run_script("acceptance_baseline.py", self.path, "--write")
        self.assertEqual((code, report["written"], [d["id"] for d in report["not_listed"]]), (1, False, ["DEC-001"]))
        self.assertFalse(self.sidecar.exists())
        self.assertEqual(self.approval("record_approval.py", "--write")[0], 1)

    def test_attached_evidence_does_not_hide_a_risky_question(self):
        intent = next(e["id"] for e in self.state["evidence"] if "INTENT" in json.dumps(e))
        unknown, decision = self.state["objects"]["unknowns"][0], self.state["objects"]["decisions"][0]
        unknown["evidence_refs"] = [intent]
        decision["materiality"]["risk_flags"]["money"] = False
        self.assertEqual(validate_state_v2(self.state), [])
        self.save(self.state)
        self.assertEqual([e["code"] for e in self.approval("check_approval.py")[1]["errors"]], ["acceptance_needs_user_decision"])

    def with_second_question(self, state, money):
        """A question answered by the same decision."""
        second = copy.deepcopy(state["objects"]["unknowns"][0])
        second["id"] = "UNK-777"
        second["materiality"]["risk_flags"]["money"] = money
        changed = copy.deepcopy(state)
        changed["objects"]["unknowns"].append(second)
        changed["objects"]["decisions"][0]["source_unknown_refs"].append("UNK-777")
        return changed

    def test_a_question_added_to_an_old_decision_is_checked_on_its_own(self):
        listed = {"DEC-001": ["UNK-001"]}
        for money, expected in ((True, ["acceptance_needs_user_decision"]), (False, [])):
            with self.subTest(money=money):
                changed = self.with_second_question(self.state, money)
                self.assertEqual([e["code"] for e in new_acceptance_errors(self.state, changed)], expected)
                self.assertEqual([e["code"] for e in new_acceptance_errors({}, changed, listed)], expected)

    def test_the_correction_works_for_a_decision_with_two_questions(self):
        state = self.with_second_question(self.state, False)
        self.assertEqual(validate_state_v2(state), [])
        self.save(state)
        message = self.approval("check_approval.py")[1]["errors"][0]["message"]
        self.assertIn("On DEC-001, UNK-001, UNK-777 set", message)
        for item in (*state["objects"]["unknowns"], state["objects"]["decisions"][0]):
            if item["id"] in message:
                item.update({"resolution_mode": "USER_DECISION", "decision_authority": "USER_DECISION_REQUIRED"})
        state["objects"]["decisions"][0]["accepted_recommendation"] = None
        self.next_revision({"objects": {"unknowns": state["objects"]["unknowns"], "decisions": state["objects"]["decisions"][:1]}})
        self.assertEqual(self.approval("check_approval.py")[0], 0)

    def test_an_incomplete_state_is_refused_and_keeps_the_one_chance(self):
        for body in ({"approval_history": [{}]}, {"objects": [1], "approval_history": [{}]},
                     {"schema_version": "0.2.0", "objects": [1], "approval_history": [{}]}):
            with self.subTest(body=body):
                self.save(body)
                code, report = self.run_script("acceptance_baseline.py", self.path, "--write")
                self.assertEqual((code, report["written"]), (1, False))
                self.assertFalse(self.sidecar.exists())


if __name__ == "__main__":
    unittest.main()
