#!/usr/bin/env python3
"""Check, read-only, whether an approval of revision N / Manifest digest D would record cleanly.

Runs exactly the checks of record_approval.py (state validation, Manifest
recomputation, revision and digest match, Semantic Closure of the approved
candidate) and never writes. Use it before asking the user to approve, and in a
session that only received the approval second-hand.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from approval_v2 import compute_approval_manifest
from cli_output import use_utf8_stdio
from freeze_checks import delegating_answer, is_delegated
from project_pin import schema_message, version_report
from record_approval import OBSERVED, _approval_time, acceptance_errors, add_provenance_arguments, prepare_approval, provenance_errors


def present_to_user(state: dict[str, object]) -> dict[str, object]:
    """2.0.3: what the approval request must show apart from the change counts, so approving is knowing."""
    manifest = compute_approval_manifest(state)
    objects = state.get("objects") if isinstance(state.get("objects"), dict) else {}
    added_or_changed = {row["id"] for name in ("added", "changed") for row in manifest[name]}
    refinements = [{"id": d.get("id"), "statement": d.get("statement")} for d in objects.get("decisions") or []
                   if isinstance(d, dict) and d.get("decision_type") == "VISUAL_REFINEMENT" and d.get("id") in added_or_changed]
    proposed, delegated = [], []
    for row in manifest.get("agent_proposed_defaults", []):
        for target, wanted in ((proposed, False), (delegated, True)):
            items = [item for item in row["defaults"] if is_delegated(item) is wanted]
            if items:
                target.append({"decision": row["decision"], "defaults": items})
    unmarked = [{"id": d.get("id"), "statement": d.get("statement"), "answer": answer}
                for d in objects.get("decisions") or []
                if isinstance(d, dict) and d.get("status") == "CURRENT" and d.get("id") in added_or_changed
                and not any(is_delegated(item) for item in d.get("agent_proposed_defaults") or [])
                and (answer := delegating_answer(state, d))]
    shown = {
        "delegated_to_agent": delegated,
        "left_to_agent_but_recorded_as_the_users": unmarked,
        "agent_proposed_defaults": proposed,
        "visual_refinements": refinements,
        "high_risk_decisions_in_this_revision": [row for row in manifest["high_risk_decisions"]
                                                 if row.get("id") in added_or_changed],
        "high_risk_decisions_total": len(manifest["high_risk_decisions"]),
        "how": ("list every delegated_to_agent item one by one as 'you left this to me, I chose …', money, places, "
                "eligibility and order first; a decision under left_to_agent_but_recorded_as_the_users needs --delegated "
                "in the record, and is shown the same way; "
                "list each agent-proposed default under its decision as 'agent proposal, confirmed by your approval', "
                "and the visual refinements as one batch, in the message that asks for approval"),
    }
    return shown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("state", help="canonical state.json (schema 0.2.0, READY_FOR_REVIEW, UNAPPROVED)")
    parser.add_argument("--revision", required=True, type=int)
    parser.add_argument("--manifest-digest", required=True)
    parser.add_argument("--at", default=OBSERVED, help="as for record_approval.py (default observed)")
    add_provenance_arguments(parser)
    args = parser.parse_args(argv)
    path = Path(args.state)
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"ready": False, "errors": [{"code": "read_error", "message": str(exc), "path": str(path)}]}, ensure_ascii=False))
        return 2
    errors = []
    if not isinstance(state, dict) or state.get("schema_version") != "0.2.0":
        errors = [{"code": "unsupported_schema_version", "message": schema_message("check_approval.py", state), "path": "schema_version"}]
    approved_at, _ = _approval_time(args.at)
    if not errors and approved_at is None:
        errors = [{"code": "invalid_approval_time", "message": f"--at must be YYYY-MM-DDTHH:MM:SSZ (UTC) or '{OBSERVED}'; got {args.at!r}", "path": "--at"}]
    errors = errors or provenance_errors(args)
    candidate = None
    if not errors:
        candidate, commitment, errors = prepare_approval(state, args.revision, args.manifest_digest, approved_at)
        errors = errors or acceptance_errors(state, path)
        if errors:
            candidate = None
    payload = {"ready": not errors, "written": False, "errors": errors,
               "version_notice": version_report(path, state if isinstance(state, dict) else None)["notice"]}
    if candidate is not None:
        payload["present_to_user"] = present_to_user(state)
        payload.update({"revision": args.revision, "manifest_digest": args.manifest_digest,
                        "definition_digest": commitment["definition_digest"],
                        "next": "after the user approves, run record_approval.py with the same arguments and --write "
                                "in the session that received the user's words"})
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main())
