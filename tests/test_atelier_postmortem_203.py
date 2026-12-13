"""Reproduction tests for the 2026-12 postmortem of a real project run (JOEFLOW 2.0.3 candidate).

The records of that project are private and are not in this repository. Put them in
tests/fixtures/local/atelier-postmortem/ (gitignored: gzipped state/spec/review files and cases.json,
see evals/atelier-postmortem-20261213/report.md). Without them every test here SKIPS with the reason
LOCAL_POSTMORTEM_FIXTURES_ABSENT, which the unittest summary counts; nothing passes silently.
With them, each test fails on v2.0.2 and passes on the fix. Neutral, always-run tests of the same
mechanisms are in tests/test_postmortem_mechanisms_203.py.

D1 FREEZE state-flow consistency and money/state defaults        D2 agent_proposed_defaults
D3 user-decision links surfaces and offers coverage cells        D4 Git Bash (MSYS) pointer and path arguments
D5 projection title line, restating lines, stale approval claims, render receipt
D6 visual refinement path and code-ahead-of-approval              D7 what a proof device does not prove
D8 the live approved state still validates with the same approval digest under the new core
"""

import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "joewrks-product-definition"
SCRIPTS = SKILL / "scripts"
LOCAL = ROOT / "tests" / "fixtures" / "local" / "atelier-postmortem"
GIT_BASH = Path("C:/Program Files/Git/bin/bash.exe")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}
ABSENT = ("LOCAL_POSTMORTEM_FIXTURES_ABSENT: private project records not in tests/fixtures/local/atelier-postmortem "
          "(see evals/atelier-postmortem-20261213/report.md)")
CASES = json.loads((LOCAL / "cases.json").read_text(encoding="utf-8")) if (LOCAL / "cases.json").exists() else None


def _run(script, *args, cwd, env=None):
    result = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)], cwd=cwd,
                            capture_output=True, stdin=subprocess.DEVNULL, check=False, env=env or ENV)
    return result.returncode, result.stdout.decode("utf-8"), result.stderr.decode("utf-8", "replace")


@unittest.skipIf(CASES is None, ABSENT)
class PostmortemCase(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, True)

    def fixture(self, name, as_name=None):
        target = self.dir / (as_name or name)
        target.write_bytes(gzip.decompress((LOCAL / f"{name}.gz").read_bytes()))
        return target

    def run_json(self, script, *args, expect=None):
        code, out, err = _run(script, *args, cwd=self.dir)
        if expect is not None:
            self.assertEqual(code, expect, out + err)
        try:
            return code, json.loads(out)
        except json.JSONDecodeError:
            self.fail(f"{script} printed no JSON (exit {code}): {out[:400]} {err[-800:]}")


class D1FreezeConsistency(PostmortemCase):
    """The approved state closed while three records kept the order pending on failure, and a timeout, an automatic
    cancel and the stock-take moment were agent defaults the user was never asked about."""

    def test_approved_state_with_contradiction_does_not_close(self):
        case = CASES["d1"]
        _, result = self.run_json("validate_closure.py", self.fixture("state-rev17-approved.json", "state.json"))
        self.assertFalse(result["closed"])
        findings = result["freeze_checks"]["findings"]
        stays = {(f["record"], f["pointer"]) for f in findings if f["code"] == "stay_contradicts_transition"}
        self.assertEqual(stays, {tuple(pair) for pair in case["stays"]})
        defaults = {f["value"] for f in findings if f["code"] == "material_default_without_user_decision"}
        self.assertTrue(set(case["defaults_include"]) <= defaults, defaults)
        self.assertTrue(any(case["defaults_contains"] in value for value in defaults), defaults)

    def test_ready_state_with_contradiction_cannot_be_approved(self):
        state = self.fixture("state-rev17-ready.json", "state.json")
        _, manifest = self.run_json("build_approval_manifest.py", state, expect=0)
        code, result = self.run_json("check_approval.py", state, "--revision", CASES["d1"]["rev17_revision"],
                                     "--manifest-digest", manifest["manifest_digest"])
        self.assertNotEqual(code, 0, result)
        self.assertFalse(result["ready"])
        self.assertIn("freeze", json.dumps(result["errors"], ensure_ascii=False))

    def test_repair_clears_state_flow_but_not_stock_timing(self):
        _, result = self.run_json("validate_closure.py", self.fixture("state-rev18.json", "state.json"))
        codes = [f["code"] for f in result["freeze_checks"]["findings"]]
        self.assertNotIn("stay_contradicts_transition", codes)
        self.assertEqual([f["kind"] for f in result["freeze_checks"]["findings"]], ["stock_timing"])

    def test_latest_state_closes_with_checks_applied(self):
        _, result = self.run_json("validate_closure.py", self.fixture("state-rev44.json", "state.json"))
        self.assertTrue(result["closed"], result.get("errors"))
        self.assertFalse(any(result["freeze_checks"]["counts"].values()), result["freeze_checks"]["counts"])
        self.assertEqual(result["freeze_checks"]["read"]["state_flow"]["tables_read"], CASES["d1"]["tables_read"])

    def test_downstream_compile_refuses_state_with_contradiction(self):
        state = self.fixture("state-rev17-approved.json", "state.json")
        (self.dir / "handoff.json").write_text("{}", encoding="utf-8")
        code, out, err = _run("compile_downstream_v2.py", state, "handoff.json", cwd=self.dir)
        self.assertEqual(code, 1, out + err)
        self.assertEqual(json.loads(out)["error"]["code"], "FREEZE_CHECK_FINDINGS")

    def test_candidate_preflight_counts_freeze_findings(self):
        # the read-only preflight said PASS for a candidate that READY_FOR_REVIEW and closure then refused
        code, result = self.run_json("preflight_state_candidate.py", self.fixture("state-rev17-ready.json", "state.json"))
        self.assertEqual(result["overall_status"], "FAIL", result.get("summary"))
        self.assertEqual(result["stages"]["freeze_consistency"], "FAIL")
        self.assertGreater(result["summary"]["freeze_finding_count"], 0)


class D2AgentProposedDefaults(PostmortemCase):
    """Details the agent filled in were written into the user's decision as if the user had said them."""

    def with_defaults(self, decided_by="USER"):
        case = CASES["d2"]
        state_path = self.fixture("state-rev44.json", "state.json")
        state = json.loads(state_path.read_text(encoding="utf-8"))
        decision = next(d for d in state["objects"]["decisions"] if d["id"] == case["decision"])
        decision["agent_proposed_defaults"] = [case["default"]]
        decision["decided_by"] = decided_by
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        return state_path

    def test_field_validates_and_manifest_lists_it(self):
        state = self.with_defaults()
        _, report = self.run_json("validate_state.py", state)
        # The field is semantic: adding it to an approved state needs a new revision and approval, nothing else.
        self.assertEqual({e["code"] for e in report["errors"]},
                         {"semantic_change_without_revision_increment", "stale_approval",
                          "missing_or_stale_approval_manifest", "approval_history_gaps"})
        sys.path.insert(0, str(SCRIPTS))
        try:
            from approval_v2 import compute_approval_manifest
        finally:
            sys.path.remove(str(SCRIPTS))
        manifest = compute_approval_manifest(json.loads(state.read_text(encoding="utf-8")))
        self.assertEqual(manifest["agent_proposed_defaults"],
                         [{"decision": CASES["d2"]["decision"], "defaults": [CASES["d2"]["default"]]}])

    def test_field_needs_a_user_decision(self):
        code, report = self.run_json("validate_state.py", self.with_defaults(decided_by="AGENT"))
        self.assertNotEqual(code, 0)
        self.assertIn("invalid_agent_proposed_defaults", json.dumps(report))

    def test_money_state_value_is_refused_as_agent_default(self):
        state = self.fixture("state-rev44.json", "state.json")
        code, out, err = _run("new_records.py", "--state", state, "--patch", "p.json", *CASES["d2"]["money_args"], cwd=self.dir)
        self.assertNotEqual(code, 0)
        self.assertIn("money/state", out + err)


class D3UserDecisionSurfaces(PostmortemCase):
    """user-decision --affects left the surfaces without the decision and the boundary binding was added by hand."""

    def test_surfaces_linked_and_cells_offered(self):
        case = CASES["d3"]
        state = self.fixture("state-rev42.json", "state.json")
        _, report = self.run_json("new_records.py", "--state", state, "--patch", "p.json", *case["args"], expect=0)
        patch = json.loads((self.dir / "p.json").read_text(encoding="utf-8"))
        linked = {s["id"] for s in patch.get("surfaces", []) if case["decision"] in s.get("decision_refs", [])}
        self.assertEqual(linked, set(case["surfaces"]))
        self.assertIn(case["bind"], report["coverage_offer"][0]["cells"])

    def test_bound_decision_reaches_ready_for_review(self):
        case = CASES["d3"]
        state = self.fixture("state-rev42.json", "state.json")
        self.run_json("new_records.py", "--state", state, "--patch", "p.json", *case["args"], "--bind", case["bind"], expect=0)
        _, result = self.run_json("open_revision.py", state, "--patch", "p.json", "--status", "READY_FOR_REVIEW", "--write")
        self.assertEqual(result["validation_errors"], [])
        self.assertTrue(result["written"])


@unittest.skipUnless(sys.platform == "win32" and GIT_BASH.exists(), "needs Git Bash on Windows")
class D4GitBash(PostmortemCase):
    """'--set /conditions/0' reached Python as 'C:/Program Files/Git/conditions/0'; exporting MSYS_NO_PATHCONV=1 then
    broke '/d/...' paths."""

    def bash(self, command, no_pathconv=False):
        env = {**ENV}
        env.pop("MSYS_NO_PATHCONV", None)
        if no_pathconv:
            env["MSYS_NO_PATHCONV"] = "1"
        python = Path(sys.executable).as_posix()
        script = (SCRIPTS / "new_records.py").as_posix()
        result = subprocess.run([str(GIT_BASH), "-c", command.format(python=f'"{python}"', script=f'"{script}"')],
                                cwd=self.dir, capture_output=True, stdin=subprocess.DEVNULL, env=env, check=False)
        return result.returncode, result.stdout.decode("utf-8"), result.stderr.decode("utf-8", "replace")

    def edit(self, state_arg, no_pathconv=False):
        case = CASES["d4"]
        return self.bash('{python} -B {script} --state ' + state_arg + f' --patch p.json edit {case["record"]} '
                         f'--set /statement "{case["text"]}"', no_pathconv)

    def test_pointer_survives_msys_conversion(self):
        self.fixture("state-rev44.json", "state.json")
        code, out, err = self.edit("state.json")
        self.assertEqual(code, 0, out + err)
        patch = json.loads((self.dir / "p.json").read_text(encoding="utf-8"))
        record = next(r for r in patch["objects"]["rules"] if r["id"] == CASES["d4"]["record"])
        self.assertEqual(record["statement"], CASES["d4"]["text"])

    def test_drive_path_argument_with_no_pathconv(self):
        state = self.fixture("state-rev44.json", "state.json")
        code, out, err = self.edit("/" + state.drive[0].lower() + state.as_posix()[2:], no_pathconv=True)
        self.assertEqual(code, 0, out + err)
        self.assertTrue((self.dir / "p.json").exists())


class D5Projections(PostmortemCase):
    """The spec title line, approval narrative and review HTML were hand-edited; the review was never rendered."""

    def refreshed(self, *extra, write=True):
        state = self.fixture("state-rev44.json", "state.json")
        spec = self.fixture("spec-rev43.md", "MASTER_PLANNING_SPEC.md")
        review = self.fixture("review-rev43.html", "planning-review-core.html")
        _, report = self.run_json("update_projection.py", state, "--spec", spec, "--review", review, *extra,
                                  *(["--write"] if write else []))
        return spec, report

    def test_refresh_fixes_title_line(self):
        spec, _ = self.refreshed()
        self.assertIn(CASES["d5"]["title_expect"], spec.read_text(encoding="utf-8").splitlines()[CASES["d5"]["title_line"]])

    def test_refresh_lists_body_lines_restating_changed_records(self):
        previous = self.fixture("state-rev43.json", "previous.json")
        _, report = self.refreshed("--previous-state", previous, write=False)
        self.assertTrue(report["restating_lines"]["spec"], report.get("restating_lines"))

    def test_refresh_generates_approval_line_and_gives_the_clause_to_copy(self):
        case = CASES["d5"]
        previous = self.fixture("state-rev43.json", "previous.json")
        spec, report = self.refreshed("--previous-state", previous)
        line = spec.read_text(encoding="utf-8").splitlines()[case["approval_line"] - 1]
        self.assertIn(f"revision {case['approval_revision']}", line)
        rows = report["restating_lines"]["spec"]
        self.assertTrue(rows and all(row["records_now_say"] for row in rows), rows)

    def test_stale_approval_claim_is_reported(self):
        state = self.fixture("state-rev44.json", "state.json")
        spec = self.fixture("spec-rev44.md", "MASTER_PLANNING_SPEC.md")
        review = self.fixture("review-rev44.html", "planning-review-core.html")
        code, report = self.run_json("projection_check.py", state, "--spec", spec, "--review", review)
        self.assertEqual(code, 1)
        self.assertEqual([c["revision"] for c in report["spec"]["stale_approval_claims"]], [CASES["d5"]["stale_claim_revision"]])

    def test_delivery_needs_a_render_receipt(self):
        case = CASES["d5"]
        state = self.fixture("state-rev44.json", "state.json")
        spec = self.fixture("spec-rev44.md", "MASTER_PLANNING_SPEC.md")
        spec.write_text(spec.read_text(encoding="utf-8").replace(case["fix_from"], case["fix_to"]), encoding="utf-8")
        review = self.fixture("review-rev44.html", "planning-review-core.html")
        code, report = self.run_json("projection_check.py", state, "--spec", spec, "--review", review)
        self.assertEqual(code, 3, report)
        self.assertFalse(report["delivery_complete"])
        self.assertEqual(report["render"]["status"], "NOT_VERIFIED")
        self.run_json("render_check.py", state, "--review", review, "--method", "browser", "--write",
                      "--observed", case["observed"], expect=0)
        code, report = self.run_json("projection_check.py", state, "--spec", spec, "--review", review)
        self.assertEqual(code, 0, report)
        self.assertTrue(report["delivery_complete"])
        review.write_text(review.read_text(encoding="utf-8") + "\n<!-- edited -->\n", encoding="utf-8")
        code, report = self.run_json("projection_check.py", state, "--spec", spec, "--review", review)
        self.assertEqual(code, 3, "an edited review needs a new render receipt")


class D6VisualRefinement(PostmortemCase):
    """One small visual change cost a whole revision of hand work, and code went in before approval with nothing on
    record."""

    def test_refine_to_approval_request_and_code_ahead(self):
        case = CASES["d6"]
        state = self.fixture("state-rev44.json", "state.json")
        _, report = self.run_json("new_records.py", "--state", state, "--patch", "p.json", *case["args"], expect=0)
        self.assertEqual(report["auto_bound"]["cells"], case["bound"])
        _, opened = self.run_json("open_revision.py", state, "--patch", "p.json", "--status", "READY_FOR_REVIEW", "--write")
        self.assertEqual(opened["validation_errors"], [])
        self.assertEqual(opened["to_revision"], case["to_revision"])
        _, manifest = self.run_json("build_approval_manifest.py", state, expect=0)
        _, check = self.run_json("check_approval.py", state, "--revision", case["to_revision"],
                                 "--manifest-digest", manifest["manifest_digest"], expect=0)
        shown = check["present_to_user"]
        self.assertEqual([r["id"] for r in shown["visual_refinements"]], [case["decision"]])
        self.assertEqual(shown["agent_proposed_defaults"][0]["decision"], case["decision"])
        self.assertEqual(shown["high_risk_decisions_in_this_revision"], [])
        self.run_json("mark_code_ahead.py", state, "--what", "abc1234 style.css", "--write", expect=0)
        _, status = self.run_json("approval_status.py", state, expect=0)
        self.assertIn(f"Code is ahead of approval: rev {case['to_revision']} {case['decision']}", status["summary"])

    def test_refine_without_edits_binds_the_matching_requirement(self):
        # the surface stands on two requirements; with no edited record the first one (the catalog grid) was taken
        case = CASES["d6"]
        state = self.fixture("state-rev44.json", "state.json")
        args, kept = list(case["args"]), []
        while args:
            item = args.pop(0)
            if item == "--edit":
                args.pop(0)
                continue
            kept.append(item)
        _, report = self.run_json("new_records.py", "--state", state, "--patch", "p.json", *kept, expect=0)
        self.assertEqual(report["auto_bound"]["cells"], case["bound_without_edit"])
        self.assertTrue(report["auto_bound"].get("ambiguous"), report["auto_bound"])

    def test_refine_refuses_money_state(self):
        state = self.fixture("state-rev44.json", "state.json")
        code, out, _ = _run("new_records.py", "--state", state, "--patch", "p.json", *CASES["d6"]["money_args"], cwd=self.dir)
        self.assertNotEqual(code, 0)
        self.assertIn("money/state", out)

    def test_refine_keeps_agent_detail_out_of_the_user_statement(self):
        case = CASES["d6"]
        state = self.fixture("state-rev44.json", "state.json")
        args = list(case["args"])
        args[args.index("--agent-default") + 1] = case["agent_default_detail"]
        args[args.index("--chosen") + 1] = case["chosen_without_detail"]
        code, out, _ = _run("new_records.py", "--state", state, "--patch", "p.json", *args,
                            "--statement", case["statement_with_agent_detail"], cwd=self.dir)
        self.assertNotEqual(code, 0, out)
        self.assertIn("agent_proposed_defaults", out)


class D7ProofLimits(PostmortemCase):
    """The closure and projection checks proved form, not outcome, and said nothing about what they did not check."""

    def test_outputs_state_what_they_do_not_prove(self):
        state = self.fixture("state-rev44.json", "state.json")
        _, closure = self.run_json("validate_closure.py", state)
        self.assertTrue(closure["proves"])
        self.assertTrue(closure["does_not_prove"])
        self.assertTrue(closure["freeze_checks"]["limits"])
        _, projection = self.run_json("projection_check.py", state, "--spec", self.fixture("spec-rev44.md", "SPEC.md"))
        self.assertTrue(projection["checks_performed"])
        self.assertTrue(projection["not_checked"])


class D8LiveStateUnchanged(PostmortemCase):
    """A read-only copy of the project's live approved state still validates, closes, and keeps its approved manifest
    digest under the changed core (the new manifest key appears only when a decision carries agent defaults)."""

    def test_live_state_validates_with_same_digest(self):
        state = self.fixture("state-live.json", "state.json")
        code, report = self.run_json("validate_state.py", state)
        self.assertEqual(code, 0, report)
        _, closure = self.run_json("validate_closure.py", state)
        self.assertTrue(closure["closed"], closure.get("errors"))
        data = json.loads(state.read_text(encoding="utf-8"))
        self.assertEqual(data["approval"]["approved_manifest_digest"], CASES["live"]["manifest_digest"])
        sys.path.insert(0, str(SCRIPTS))
        try:
            from approval_v2 import approval_manifest_digest as manifest_digest, compute_approval_manifest
        finally:
            sys.path.remove(str(SCRIPTS))
        self.assertEqual(manifest_digest(compute_approval_manifest(data)), CASES["live"]["manifest_digest"])


if __name__ == "__main__":
    unittest.main()
