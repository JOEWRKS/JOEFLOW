#!/usr/bin/env python3
"""List once the high-risk decisions an earlier JOEFLOW version recorded as USER_ACCEPTED_RECOMMENDATION.

From 2.1.2 record_approval.py and check_approval.py refuse such a record, because the answer was the user's own
decision. A project approved before that may hold them; this command shows them and, with --write, keeps them in
joeflow-project.json so they stay as they are. Only a decision that an approved revision already contains, unchanged
together with its questions, can be listed: one added or edited since is a new mistake and belongs in a corrected
revision (shown under not_listed). The list is written once and never extended.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from cli_output import use_utf8_stdio
from decision_policy import new_acceptance_errors
from project_pin import known_acceptances, read_project, running_version, schema_message, write_project
from record_approval import approved_unchanged
from state_validation import load_state
from state_validation_v2 import validate_state_v2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("state", help="state.json of the project (schema 0.2.0)")
    parser.add_argument("--write", action="store_true", help="keep the shown decisions in joeflow-project.json (once)")
    args = parser.parse_args(argv)

    def finish(payload: dict[str, object], code: int) -> int:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return code

    try:
        state = load_state(args.state)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return finish({"written": False, "error": str(exc)}, 2)
    if state.get("schema_version") != "0.2.0":
        return finish({"written": False, "error": schema_message("acceptance_baseline.py", state)}, 1)
    errors = validate_state_v2(state)
    if errors:
        return finish({"written": False, "error": "the state is not valid; fix it before listing", "validation_errors": errors}, 1)
    project = read_project(args.state)
    if isinstance(project, dict) and "error" in project:
        return finish({"written": False, "error": project["error"]}, 1)

    statements = {d["id"]: d["statement"] for d in state["objects"]["decisions"]}
    known = known_acceptances(args.state)
    found = new_acceptance_errors({}, state, known)
    kept = approved_unchanged(state, found) if known is None else set()

    def shown(errors: list[dict[str, object]]) -> list[dict[str, object]]:
        return [{"id": e["decision"], "questions": e["questions"], "statement": statements[e["decision"]]} for e in errors]

    listable, rest = [e for e in found if e["decision"] in kept], shown([e for e in found if e["decision"] not in kept])
    if known is not None:
        payload = {"written": False, "listed": sorted(known), "not_listed": rest}
        if args.write:
            payload["error"] = "the list exists and is never extended; correct the decisions in not_listed"
        return finish(payload, 1 if args.write or rest else 0)
    if not listable:
        return finish({"written": False, "decisions": [], "not_listed": rest,
                       "note": "no approved revision holds such a record unchanged, so there is nothing to list"},
                      1 if args.write or rest else 0)
    if args.write:
        project = dict(project or {"joeflow_version": None})
        project["acceptance_baseline"] = {
            "decisions": {e["decision"]: e["questions"] for e in listable},
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "recorded_with": running_version()}
        write_project(args.state, project)
    return finish({"written": args.write, "decisions": shown(listable), "not_listed": rest,
                   "next": "commit joeflow-project.json" if args.write else
                           "show these to the user; --write keeps them as they are"}, 0)


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main())
