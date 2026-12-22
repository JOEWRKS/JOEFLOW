#!/usr/bin/env python3
"""Open definition_revision N+1 from a record patch and write it only if the result validates."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from approval_status import approval_status
from candidate_preflight_v2 import readiness_summary
from cli_output import use_utf8_stdio
from decision_policy import new_acceptance_errors
from explain_state_errors import explain
from freeze_checks import INACTIVE, _all_records, freeze_check, live_text_naming
from project_pin import schema_message, version_report
from revision_v2 import LIFECYCLE_STATUSES, RevisionError, open_revision
from state_validation_v2 import semantic_readiness_metrics


def _write(payload: dict[str, object]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Patch JSON keys: evidence, objects (group -> records), surfaces, grill_profile (domain -> profile cell, "
               "e.g. {\"MONEY\": {\"status\": \"ACTIVE\", ...}}; new_records.py topology-on/-off writes it), cells "
               "(edits like {\"cell\": \"coverage[REQ-001].cells.acceptance\", \"add\": [{\"record_id\": \"AC-009\", \"pointer\": \"/assertion\"}]}), "
               "rows (new coverage rows as draft_freeze.py writes them; an action may carry \"shape\", a row \"default_authority\": "
               "[{\"record_id\": ..., \"pointer\": ...}], and the cells they imply may be left out). "
               "Every record the revision changes must be in the patch.",
    )
    parser.add_argument("state", help="canonical state.json (schema 0.2.0)")
    parser.add_argument("--patch", required=True, help="JSON file with the records and cell edits of this revision")
    parser.add_argument("--status", default="READY_FOR_REVIEW", choices=sorted(LIFECYCLE_STATUSES))
    parser.add_argument("--write", action="store_true", help="replace the state file when the new revision validates")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    path = Path(args.state)
    try:
        original = path.read_bytes()
        state = json.loads(original.decode("utf-8"))
        patch = json.loads(Path(args.patch).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        _write({"written": False, "errors": [{"code": "read_error", "message": str(exc), "path": ""}]})
        return 2
    if not isinstance(state, dict) or state.get("schema_version") != "0.2.0":
        _write({"written": False, "errors": [{"code": "unsupported_schema_version", "message": schema_message("open_revision.py", state), "path": "schema_version"}]})
        return 1

    before = approval_status(state)
    try:
        candidate, report = open_revision(state, patch, status=args.status)
    except RevisionError as exc:
        _write({"written": False, "errors": [exc.error]})
        return 1
    if not before["current_revision_approved"]:
        report["warning"] = (
            f"revision {before['definition_revision']} was never approved; its changes will reach the user "
            "only inside the next Approval Manifest"
        )
    # 2.1.1: IDs this revision supersedes or retires that CURRENT sentences still name (reread them now; at
    # READY_FOR_REVIEW freeze_checks stale_references blocks the same mentions)
    was_live = {r["id"] for _, r in _all_records(state) if r.get("status") not in INACTIVE}
    ended = {r["id"]: r.get("superseded_by") for _, r in _all_records(candidate)
             if r.get("status") in INACTIVE and r["id"] in was_live}
    if ended:
        mentions = live_text_naming(candidate, ended)
        if mentions:
            report["text_to_reread"] = mentions
    validation = explain(candidate)
    if validation["valid"]:
        # 2.1.2: only what this revision adds; validate_state.py keeps accepting older records
        added = new_acceptance_errors(state, candidate)
        validation = {**validation, "valid": not added, "errors": [*validation["errors"], *added]}
    report["validation_errors"] = validation["errors"]
    notice = version_report(path, state)["notice"]
    if notice:
        report["version_notice"] = notice
    ready = True
    if validation["valid"] and args.status == "READY_FOR_REVIEW":
        blockers = {name: count for name, count in semantic_readiness_metrics(candidate).items() if count}
        if blockers:
            ready = False
            report["readiness_findings"] = readiness_summary(candidate, blockers)
            report["readiness_message"] = (
                "READY_FOR_REVIEW needs semantic readiness, or build_approval_manifest.py cannot build the Manifest: "
                "fix the named records in the patch (for an orphan rule or decision, bind it in a coverage cell or "
                "point it at a record that is), or write with --status OPEN to keep discovering"
            )
    if validation["valid"] and args.status == "READY_FOR_REVIEW":
        check = freeze_check(candidate)
        report["freeze_checks"] = {key: check[key] for key in ("counts", "read", "limits") if key in check}
        if check["findings"]:
            ready = False
            report["freeze_findings"] = check["findings"]
            report["freeze_message"] = (
                "READY_FOR_REVIEW is the FREEZE point: a STATE table that a FLOW/AC/RULE sentence contradicts, a "
                "money/state default no user decision states, a sentence naming a superseded ID, or a behaviour "
                "quantity delegated to design without what must stay true, must be settled first. Fix the records in the patch, "
                "or ask the user (new_records.py question, then resolve) and put the value in the decision; "
                "write with --status OPEN meanwhile"
            )
    written = False
    if args.write and validation["valid"] and not report["unresolved"] and ready:
        if path.read_bytes() != original:
            _write({"written": False, "errors": [{"code": "state_changed", "message": "state file changed during the run; rerun", "path": str(path)}]})
            return 2
        temporary = path.with_name(f".{path.name}.open-revision.tmp")
        temporary.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        os.replace(temporary, path)
        written = True
    _write({"written": written, **report})
    return 0 if validation["valid"] and not report["unresolved"] and ready else 1


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main())
