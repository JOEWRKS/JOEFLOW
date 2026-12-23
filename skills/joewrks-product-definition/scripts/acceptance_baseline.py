#!/usr/bin/env python3
"""List once the high-risk decisions an earlier JOEFLOW version recorded as USER_ACCEPTED_RECOMMENDATION.

From 2.1.2 record_approval.py and check_approval.py refuse such a record, because the answer was the user's own
decision. A project approved before that may hold them; this command shows them and, with --write, keeps their IDs in
joeflow-project.json so they stay as they are. The list is written once and never extended: a decision added later
is refused at approval. Show the listed decisions to the user before --write; a record of recent work belongs in a
corrected revision, not in this list.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from cli_output import use_utf8_stdio
from decision_policy import new_acceptance_errors
from project_pin import known_acceptances, read_project, running_version, write_project
from state_validation import load_state


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("state", help="state.json of the project (schema 0.2.0)")
    parser.add_argument("--write", action="store_true", help="keep the shown IDs in joeflow-project.json (once)")
    args = parser.parse_args(argv)

    def finish(payload: dict[str, object], code: int) -> int:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return code

    try:
        state = load_state(args.state)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return finish({"written": False, "error": str(exc)}, 2)
    project = read_project(args.state)
    if isinstance(project, dict) and "error" in project:
        return finish({"written": False, "error": project["error"]}, 1)
    statements = {d.get("id"): d.get("statement") for d in (state.get("objects") or {}).get("decisions") or [] if isinstance(d, dict)}
    known = known_acceptances(args.state)
    found = [error["decision"] for error in new_acceptance_errors({}, state, known or frozenset())]
    shown = [{"id": item, "statement": statements.get(item)} for item in found]
    if known is not None:
        return finish({"written": False, "listed": sorted(known), "not_listed": shown,
                       "error": "the list exists and is never extended; correct the decisions in not_listed"} if args.write
                      else {"written": False, "listed": sorted(known), "not_listed": shown}, 1 if args.write or shown else 0)
    if not state.get("approval_history"):
        return finish({"written": False, "not_listed": shown,
                       "note": "no revision was ever approved, so there is nothing of an earlier version to keep"},
                      1 if args.write or shown else 0)
    if args.write:
        project = dict(project or {"joeflow_version": None})
        project["acceptance_baseline"] = {
            "decisions": found, "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "recorded_with": running_version()}
        write_project(args.state, project)
    return finish({"written": args.write, "decisions": shown,
                   "next": "commit joeflow-project.json" if args.write else
                           "show these to the user; --write keeps them as they are, a recent one belongs in a corrected revision"}, 0)


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main())
