#!/usr/bin/env python3
"""Record, visibly, that code was written on a revision the user has not approved yet (2.0.3).

In the postmortem case code went in first and the approval followed, silently. This does not
forbid that; it makes it a recorded fact. With --write it appends to `joeflow-project.json`
next to state.json:

  {"revision": N, "decisions": ["DEC-…"], "what": "commit/file/summary", "recorded_at": "…Z"}

approval_status.py then lists the entry (standing AHEAD until a later approval covers the
revision, then APPROVED_LATER) and adds it to its summary line, so the next reader sees
that the code is ahead of the definition. Refused when the current revision is approved:
code on an approved revision is not ahead of anything.

  python mark_code_ahead.py STATE_JSON --what "abc1234 src/header.css: narrow header" [--decisions DEC-010,DEC-011] [--write]
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys

from approval_status import approval_status
from cli_output import use_utf8_stdio
from project_pin import append_code_ahead, project_file
from state_validation import load_state


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("state")
    parser.add_argument("--what", required=True, help="what was written: commit, files, one line")
    parser.add_argument("--decisions", help="DEC-a,DEC-b the code implements (default: the unapproved decisions)")
    parser.add_argument("--write", action="store_true", help="append the entry to joeflow-project.json")
    args = parser.parse_args(argv)
    try:
        state = load_state(args.state)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"written": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    status = approval_status(state)
    if status["current_revision_approved"]:
        print(json.dumps({"written": False, "error": f"revision {status['definition_revision']} is approved; code on it "
                          "is not ahead of approval"}, ensure_ascii=False))
        return 1
    decisions = ([item.strip() for item in args.decisions.split(",") if item.strip()] if args.decisions
                 else status["unapproved_decisions"])
    unknown = sorted(set(decisions) - set(status["unapproved_decisions"]))
    if unknown:
        print(json.dumps({"written": False, "error": f"{unknown} are not decisions added or changed since the last "
                          f"approval {status['unapproved_decisions']}"}, ensure_ascii=False))
        return 1
    entry = {"revision": status["definition_revision"], "decisions": decisions, "what": args.what.strip(),
             "recorded_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    path = append_code_ahead(args.state, entry) if args.write else project_file(args.state)
    print(json.dumps({"written": args.write, "project_file": str(path), "entry": entry,
                      "summary": status["summary"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main(sys.argv[1:]))
