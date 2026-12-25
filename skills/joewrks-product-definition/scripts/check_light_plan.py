#!/usr/bin/env python3
"""Check a light-route PLAN.md, name the rules to show, and record the user's approval.

  check_light_plan.py PLAN.md                               check; name every delegated and planner rule
  check_light_plan.py PLAN.md --approve WORDS --shown R2,R3  write the approval into the header

It finds rules without an ID or a source tag, an owner rule that cites a question the owner left open,
rules missing from the approval request, and a plan changed after its approval. It cannot tell whether a
tag is true, whether the request really contained the rules named in --shown, or whether a rule is good.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from cli_output import use_utf8_stdio


RULE_HEADINGS = {"규칙", "하지 않는 것", "rules", "not included"}
ANSWER_HEADINGS = {"문답", "questions"}
RULE = re.compile(r"^(?:[-*]\s+)?\*{0,2}(R\d+)\*{0,2}[.:]?\s*(.*)$")
TAG = re.compile(r"^\*{0,2}\[(주인|맡김|기획|OWNER|DELEGATED|PLANNER)\b\s*([^\]]*)\]\*{0,2}\s*(.*)$", re.S)
SOURCE = {"주인": "owner", "OWNER": "owner", "맡김": "delegated", "DELEGATED": "delegated",
          "기획": "planner", "PLANNER": "planner"}
KEY = re.compile(r"\s*·\s*(?:중요|KEY)\s*")
QUESTION = re.compile(r"\bQ\d+(?!\d)")
LEFT_OPEN = {"맡김", "delegated"}
HEADER = {"revision": ("판", "Revision"), "status": ("상태", "Status"),
          "words": ("승인한 말", "Approval words"), "fingerprint": ("승인 지문", "Approval fingerprint")}
WAITING = {"승인 대기", "awaiting approval"}
APPROVED = {"ko": "승인됨", "en": "Approved"}


def header_line(field: str) -> re.Pattern[str]:
    names = "|".join(re.escape(name) for name in HEADER[field])
    return re.compile(rf"^- ({names}):[ \t]*(.*)$", re.M)


def split_header(text: str) -> tuple[str, str]:
    """The lines before the first `## ` heading, and the plan itself."""
    match = re.search(r"^## ", text, re.M)
    return (text[:match.start()], text[match.start():]) if match else (text, "")


def fingerprint(text: str) -> str:
    """Covers the title, the revision and the whole body, not the approval lines."""
    header, body = split_header(text)
    title = header.split("\n", 1)[0].strip()
    revision = header_line("revision").search(header)
    covered = "\n".join([title, revision.group(2).strip() if revision else "", *(line.rstrip() for line in body.split("\n"))])
    return hashlib.sha256(covered.strip().encode("utf-8")).hexdigest()[:16]


def sections(body: str) -> list[tuple[str, list[tuple[int, str]]]]:
    result: list[tuple[str, list[tuple[int, str]]]] = []
    fenced = False
    for number, line in enumerate(body.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            result.append((line[3:].strip().lower(), []))
        elif result:
            result[-1][1].append((number, line))
    return result


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def read_plan(text: str) -> dict[str, object]:
    header, body = split_header(text)
    offset = header.count("\n")
    problems: list[dict[str, object]] = []
    rules: list[dict[str, object]] = []
    answers: dict[str, str] = {}
    seen: dict[str, int] = {}
    parts = sections(body)

    def problem(code: str, line: int | None, message: str) -> None:
        problems.append({"code": code, "line": line, "message": message})

    for field in HEADER:
        if not header_line(field).search(header):
            problem("header_missing", None, f"the header needs a line '- {HEADER[field][0]}: …'")
    for name, lines in parts:
        if name in ANSWER_HEADINGS:
            for _, line in lines:
                cells = table_cells(line)
                if line.lstrip().startswith("|") and re.fullmatch(r"Q\d+", cells[0]):
                    answers[cells[0]] = cells[-1]
    if not any(name in RULE_HEADINGS for name, _ in parts):
        problem("no_rules_section", None, "write the rules under '## 규칙' (or '## Rules')")
    for name, lines in parts:
        if name not in RULE_HEADINGS:
            continue
        for number, line in lines:
            at = number + offset
            if not line.strip() or line.startswith("#"):
                continue
            if line[0] in " \t" and rules:
                rules[-1]["text"] += " " + line.strip()
                continue
            match = RULE.match(line)
            if not match:
                problem("line_without_rule", at, f"start with an ID and a source tag, or indent it under its rule: {line.strip()[:70]}")
                continue
            rule_id, rest = match.groups()
            if rule_id in seen:
                problem("duplicate_id", at, f"{rule_id} is already used on line {seen[rule_id]}")
            seen[rule_id] = at
            tag = TAG.match(rest)
            if not tag:
                problem("rule_without_source", at, f"{rule_id} has no [주인 …], [맡김 …] or [기획] tag")
                continue
            source, detail = SOURCE[tag.group(1)], tag.group(2)
            key = bool(KEY.search(detail))
            detail = KEY.sub("", detail).strip()
            if not tag.group(3).strip():
                problem("empty_rule", at, f"{rule_id} says nothing")
            cited = QUESTION.findall(detail)
            for question in cited:
                if question not in answers:
                    problem("unknown_question", at, f"{rule_id} cites {question}, which is not in the answer table")
            if source == "owner":
                if not detail:
                    problem("owner_without_source", at, f"{rule_id} needs the question or document where the user said it")
                left = [q for q in cited if answers.get(q, "").strip().lower() in LEFT_OPEN]
                if left:
                    problem("owner_rule_was_left_open", at, f"{rule_id} is tagged as the user's, but {', '.join(left)} was left to you: tag it [맡김 …]")
            if source == "delegated" and not cited:
                problem("delegated_without_question", at, f"{rule_id} needs the question the user left to you")
            rules.append({"id": rule_id, "source": source, "key": key, "text": tag.group(3).strip(), "line": at})
    if parts and not rules and not problems:
        problem("no_rules", None, "the plan has no rules")
    return {"header": header, "rules": rules, "answers": answers, "problems": problems}


def approval_state(text: str, header: str) -> str:
    """waiting, approved, or changed (approved once, but the plan is no longer the approved text)."""
    def value(field: str) -> str:
        match = header_line(field).search(header)
        return match.group(2).strip() if match else ""

    if value("status").lower() in WAITING:
        return "waiting"
    return "approved" if value("status") in APPROVED.values() and value("fingerprint") == fingerprint(text) else "changed"


def to_show(rules: list[dict[str, object]]) -> list[dict[str, object]]:
    return sorted((rule for rule in rules if rule["source"] != "owner"), key=lambda rule: not rule["key"])


def write_approval(text: str, words: str) -> str:
    header, body = split_header(text)
    korean = bool(re.search(r"^- 상태:", header, re.M))
    values = {"status": APPROVED["ko" if korean else "en"], "words": json.dumps(words, ensure_ascii=False),
              "fingerprint": fingerprint(text)}
    for field, value in values.items():
        header = header_line(field).sub(lambda match, value=value: f"- {match.group(1)}: {value}", header, count=1)
    return header + body


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", help="PLAN.md")
    parser.add_argument("--approve", metavar="WORDS", help="the user's exact approval words")
    parser.add_argument("--shown", default="", metavar="IDS", help="the rules the approval request contained, e.g. R2,R3")
    args = parser.parse_args(argv)
    path = Path(args.plan)
    try:
        raw = path.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 2
    newline = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    plan = read_plan(text)
    problems, rules = plan["problems"], plan["rules"]
    state = approval_state(text, plan["header"])
    if state == "changed" and not any(item["code"] == "header_missing" for item in problems):
        problems.append({"code": "changed_after_approval", "line": None,
                         "message": "the header says approved, but this text has no recorded approval: "
                                    "raise the revision, set the status to waiting, and ask again"})
    pending = to_show(rules)
    if args.approve is not None and not problems:
        shown = set(re.findall(r"R\d+", args.shown))
        missing = [rule["id"] for rule in pending if rule["id"] not in shown]
        if state == "approved":
            problems.append({"code": "already_approved", "line": None, "message": "this exact plan is already approved"})
        elif not args.approve.strip():
            problems.append({"code": "no_approval_words", "line": None, "message": "--approve needs the user's own words"})
        elif missing:
            problems.append({"code": "not_shown", "line": None,
                             "message": f"the request did not contain {', '.join(missing)}: show them and ask again"})
    if problems:
        for item in problems:
            where = f"line {item['line']}: " if item["line"] else ""
            print(f"{item['code']}: {where}{item['message']}")
        print(f"NOT READY: {len(problems)} to fix")
        return 1
    if args.approve is not None:
        path.write_bytes(write_approval(text, args.approve.strip()).replace("\n", newline).encode("utf-8"))
        print(f"approval recorded: {path}")
        return 0
    counts = {name: sum(rule["source"] == name for rule in rules) for name in ("owner", "delegated", "planner")}
    print(f"OK: {len(rules)} rules (owner {counts['owner']}, delegated {counts['delegated']}, planner {counts['planner']}); {state}")
    if state == "waiting" and pending:
        key = [rule["id"] for rule in pending if rule["key"]]
        other = [rule["id"] for rule in pending if not rule["key"]]
        print(f"Show all {len(pending)} in the approval request, one line each.")
        for label, ids in (("important first", key), ("then", other)):
            if ids:
                print(f"{label}: {','.join(ids)}")
    return 0


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main())
