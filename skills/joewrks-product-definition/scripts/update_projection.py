#!/usr/bin/env python3
"""Refresh the mechanical parts of MASTER_PLANNING_SPEC.md and planning-review-core.html.

The condensed product text stays hand-written. This rewrites only what the state
decides on its own:
  * blocks between <!-- JOEFLOW:IDENTITY:BEGIN --> / END and
    <!-- JOEFLOW:SOURCE-MAP:BEGIN --> / END, regenerated whole;
  * outside those blocks, the first `code` value after the labels "Revision:",
    "Definition digest:" and "Approval Manifest digest:"/"Approval Manifest:",
    "revision N" in the review header, and approval-manifest-rN.json links.
It then lists, per added/changed/superseded/retired record, the document lines that
name it, so the author edits exactly those rows. Without --write nothing is written.

2.0.3 (postmortem: dozens of hand-edited spec and review lines per approval):
  * a stale revision number in the title/header area (what projection_check.py reports as
    stale_*_title_revision, e.g. "이 문서는 revision N의 내용을…") is rewritten too;
  * an optional <!-- JOEFLOW:APPROVALS:BEGIN --> / END block is regenerated from
    approval_history and joeflow-project.json (revision, time, the user's words, decisions);
  * (2.1.1) an optional <!-- JOEFLOW:DELEGATIONS:BEGIN --> / END block lists each value the records hand to
    design or implementation with what must stay true of it (freeze_checks.delegated_items);
  * `restating_lines` lists hand-written lines that restate a changed record's old sentences
    without naming its ID, found by comparing with the previously approved state
    (--previous-state, or found in git history next to STATE_JSON); without it the list is
    marked NOT_COMPUTED, not empty.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
from pathlib import Path

from approval_status import approval_status
from approval_v2 import approval_manifest_digest, compute_approval_manifest, definition_digest
from authority_binding_v2 import canonical_record_index
from cli_output import use_utf8_stdio
from project_pin import read_project
from projection_check import HEAD_REVISION, _approval_digest, _title_findings


TYPE_LABELS = {  # objects key -> (prefix, Korean label, English label)
    "goals": ("GOAL", "목표", "Goals"), "users": ("USR", "사용자", "Users"),
    "requirements": ("REQ", "요구사항", "Requirements"), "decisions": ("DEC", "결정", "Decisions"),
    "rules": ("RULE", "규칙", "Rules"), "flows": ("FLOW", "흐름", "Flows"),
    "screens": ("SCR", "화면", "Screens"), "states": ("STATE", "상태", "States"),
    "data": ("DATA", "데이터", "Data"), "integrations": ("INT", "연동", "Integrations"),
    "acceptance_criteria": ("AC", "완료 기준", "Acceptance criteria"), "tasks": ("TASK", "작업", "Tasks"),
    "unknowns": ("UNK", "질문", "Unknowns"),
}
BLOCK = "<!-- JOEFLOW:{name}:BEGIN -->\n{body}\n<!-- JOEFLOW:{name}:END -->"
BLOCK_RE = r"<!-- JOEFLOW:{name}:BEGIN -->\r?\n(?:.*?\r?\n)?<!-- JOEFLOW:{name}:END -->"  # an empty block counts


def _mentions(text: str, record_id: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(record_id)}(?![\w-])", text) is not None


def facts(state: dict[str, object]) -> dict[str, object]:
    project = state["project"]
    approval = state.get("approval") if isinstance(state.get("approval"), dict) else {}
    manifest = compute_approval_manifest(state)
    approved = approval.get("status") == "APPROVED" and approval.get("approved_revision") == project["definition_revision"]
    history = [entry for entry in state.get("approval_history") or [] if isinstance(entry, dict)]
    status = approval_status(state)
    return {
        "revision": project["definition_revision"],
        "definition_status": project.get("definition_status"),
        "approval_status": approval.get("status"),
        "approved": approved,
        "approved_at": approval.get("approved_at") if approved else None,
        "definition_digest": definition_digest(state),
        "manifest_digest": approval.get("approved_manifest_digest") if approved else approval_manifest_digest(manifest),
        "previous": [(entry["revision"], entry.get("manifest_digest"))
                     for entry in history if entry.get("revision") != project["definition_revision"]],
        "bundled": status["revisions_without_own_approval"],
        "manifest": manifest,
        "project_approvals": None,
    }


def identity_block(f: dict[str, object], korean: bool, html: bool, manifest_file: str | None = None) -> str:
    m = f["manifest"]
    counts = {key: len(m[key]) for key in ("added", "changed", "superseded", "retired")}
    previous = ", ".join(f"rev {rev} `{(digest or '')[:8]}…`" for rev, digest in f["previous"]) or ("없음" if korean else "none")
    bundled = ", ".join(map(str, f["bundled"]))
    if korean:
        state_text = "승인됨" if f["approved"] else "승인 대기"
        rows = [
            f"Revision: `{f['revision']}` · {f['definition_status']} · {state_text}"
            + (f" ({f['approved_at']})" if f["approved_at"] else ""),
            f"Definition digest: `{f['definition_digest']}`",
            f"Approval Manifest digest: `{f['manifest_digest']}`"
            + (f" (rev {m['from_revision']}→{f['revision']}: " if m['from_revision'] is not None else f" (첫 승인, rev {f['revision']}: ")
            + f"추가 {counts['added']} · 변경 {counts['changed']} · 대체 {counts['superseded']} · 폐기 {counts['retired']})",
            f"이전 승인: {previous}" + (f" (rev {bundled}은 다음 승인에 포함)" if bundled else ""),
        ]
    else:
        state_text = "approved" if f["approved"] else "pending approval"
        rows = [
            f"Revision: `{f['revision']}` · {f['definition_status']} · {state_text}"
            + (f" ({f['approved_at']})" if f["approved_at"] else ""),
            f"Definition digest: `{f['definition_digest']}`",
            f"Approval Manifest digest: `{f['manifest_digest']}`"
            + (f" (rev {m['from_revision']}→{f['revision']}: " if m['from_revision'] is not None else f" (first approval, rev {f['revision']}: ")
            + f"added {counts['added']} · changed {counts['changed']} · superseded {counts['superseded']} · retired {counts['retired']})",
            f"Previous approvals: {previous}" + (f" (rev {bundled} were approved inside a later Manifest)" if bundled else ""),
        ]
    if manifest_file:
        rows[2] += f" ({manifest_file})" if html else f" ([{manifest_file}]({manifest_file}))"
    if html:
        if manifest_file:
            rows[2] = rows[2].replace(f"({manifest_file})", f'(<a href="{manifest_file}">{manifest_file}</a>)')
        return "\n".join("<li>" + re.sub(r"`([^`]*)`", r"<code>\1</code>", row) + "</li>" for row in rows)
    return "\n".join(f"- {row}" for row in rows)


def source_map_block(state: dict[str, object], korean: bool) -> str:
    objects = state.get("objects") if isinstance(state.get("objects"), dict) else {}
    head = "| 종류 | 현재 | 대체·폐기 |\n|---|---|---|" if korean else "| Type | Current | Superseded or retired |\n|---|---|---|"
    lines = [head]
    for key, (prefix, ko, en) in TYPE_LABELS.items():
        records = [r for r in objects.get(key) or [] if isinstance(r, dict) and isinstance(r.get("id"), str)]
        if not records:
            continue
        current = [r["id"] for r in records if r.get("status") not in {"SUPERSEDED", "RETIRED"}]
        old = [r["id"] for r in records if r.get("status") in {"SUPERSEDED", "RETIRED"}]
        lines.append(f"| {ko if korean else en} (`/objects/{key}`) | {', '.join(current) or '-'} | {', '.join(old) or '-'} |")
    return "\n".join(lines)


def delegations_block(state: dict[str, object], korean: bool) -> str:
    """2.1.1: every value the CURRENT records hand to design or implementation, with what must stay true of it, so
    the design tool checks its choice against the bound (a delegated length set to 0 removed a behaviour)."""
    from freeze_checks import delegated_items  # local: only this block needs it

    items = delegated_items(state)
    if not items:
        return "- 위임 항목 없음" if korean else "- nothing delegated"
    head = ("| 레코드 | 위임 문장 | 지킬 것 |\n|---|---|---|" if korean else
            "| Record | Delegated sentence | Must stay true |\n|---|---|---|")
    missing = ("(적지 않음 — 행동 수량이면 freeze_checks가 막음)" if korean else
               "(not stated; freeze_checks blocks it for a behaviour quantity)")
    rows = [head]
    for item in items:
        sentence = str(item["sentence"]).replace("|", "\\|")
        keeps = str(item["keeps"]).replace("|", "\\|") if item["keeps"] else (missing if item["quantity"] else "-")
        rows.append(f"| {item['record']}{item['pointer']} | {sentence} | {keeps} |")
    return "\n".join(rows)


def _replace_block(text: str, name: str, body: str) -> tuple[str, bool]:
    pattern = re.compile(BLOCK_RE.format(name=name), re.S)
    if not pattern.search(text):
        return text, False
    return pattern.sub(lambda _: BLOCK.format(name=name, body=body), text, count=1), True


def _outside_blocks(text: str, edit) -> str:
    parts = re.split(r"(<!-- JOEFLOW:[A-Z-]+:BEGIN -->.*?<!-- JOEFLOW:[A-Z-]+:END -->)", text, flags=re.S)
    return "".join(part if part.startswith("<!-- JOEFLOW:") else edit(part) for part in parts)


LABEL_LINE = re.compile(
    r"^(?:- |\s*<li>)(?:Revision|Definition digest|Approval Manifest(?: digest)?|Status|이전 승인|Previous approvals)\b.*$", re.M)


def adopt(text: str) -> tuple[str, bool]:
    """Wrap the first run of consecutive identity label lines in an IDENTITY block."""
    if "<!-- JOEFLOW:IDENTITY:BEGIN -->" in text:
        return text, False
    lines = text.split("\n")
    start = next((i for i, line in enumerate(lines) if LABEL_LINE.match(line)), None)
    if start is None:
        return text, False
    end = start
    while end + 1 < len(lines) and LABEL_LINE.match(lines[end + 1]):
        end += 1
    block = BLOCK.format(name="IDENTITY", body="\n".join(lines[start:end + 1])).split("\n")
    return "\n".join(lines[:start] + block + lines[end + 1:]), True


def refresh(text: str, f: dict[str, object], state: dict[str, object], html: bool,
            adopt_identity: bool = False, manifest_file: str | None = None) -> tuple[str, list[str]]:
    korean = re.search(r"[가-힣]", text) is not None
    notes = []
    if adopt_identity:
        text, adopted = adopt(text)
        if adopted:
            notes.append("identity label lines wrapped in a generated block")
    text, found = _replace_block(text, "IDENTITY", identity_block(f, korean, html, manifest_file))
    notes.append("identity block regenerated" if found else "no identity block; label lines updated only")
    if not html:
        text, found = _replace_block(text, "SOURCE-MAP", source_map_block(state, korean))
        if found:
            notes.append("source map block regenerated")
        text, found = _replace_block(text, "DELEGATIONS", delegations_block(state, korean))
        notes.append("delegations block regenerated" if found else
                     "no DELEGATIONS block: add <!-- JOEFLOW:DELEGATIONS:BEGIN --> / END to section 8 to list what "
                     "the definition hands to design with its bounds")
    value = {"Revision": str(f["revision"]), "Definition digest": f["definition_digest"],
             "Approval Manifest digest": f["manifest_digest"], "Approval Manifest": f["manifest_digest"]}

    def labels(part: str) -> str:
        for label, new in value.items():
            if new is None:
                continue
            part = re.sub(rf"({re.escape(label)}:\s*)`[^`\n]*`", lambda m: f"{m.group(1)}`{new}`", part)
            part = re.sub(rf"({re.escape(label)}:\s*)<code>[^<\n]*</code>", lambda m: f"{m.group(1)}<code>{new}</code>", part)
        part = re.sub(r"(?i)(REVIEW VIEW[^\n<]*?\brevision )\d+", lambda m: f"{m.group(1)}{f['revision']}", part)
        return re.sub(r"approval-manifest-r\d+\.json", f"approval-manifest-r{f['revision']}.json", part)

    text = _outside_blocks(text, labels)
    text, fixed = fix_head_revisions(text, f, state, html)
    notes.extend(fixed)
    if not html or "<!-- JOEFLOW:APPROVALS:BEGIN -->" in text:
        text, found = _replace_block(text, "APPROVALS", approvals_block(state, korean, html,
                                                                        f.get("project_approvals")))
        if found:
            notes.append("approvals block regenerated")
    if not html:
        text, generated = append_approval_line(text, state, korean, f.get("project_approvals"))
        notes.extend(generated)
    # A label line with more text after its value (time, counts, earlier approvals) is only partly updated.
    for number, line in _hand_written_lines(text):
        bare = re.sub(r"</li>\s*$", "", line)
        if LABEL_LINE.match(line) and re.search(r"(?:`|</code>)(?=[^`]*$)(?![^`]*</code>)\s*\S", bare):
            notes.append(f"line {number}: text after the updated value is not maintained; check it or use --adopt")
    return text, notes


def fix_head_revisions(text: str, f: dict[str, object], state: dict[str, object], html: bool) -> tuple[str, list[str]]:
    """Rewrite the revision numbers projection_check.py would report as stale in the title/header area."""
    last = approval_status(state)["last_approved_revision"]
    findings = _title_findings(text, f["revision"], html, "stale", last, _approval_digest(state, last))
    if not findings:
        return text, []
    lines = text.split("\n")
    notes = []
    for finding in findings:
        number = finding["line"] - 1
        before = lines[number]

        def swap(match: re.Match) -> str:
            group = 2 if match.group(2) else 1
            if int(match.group(group)) != finding["actual"]:
                return match.group(0)
            start, end = match.start(group) - match.start(0), match.end(group) - match.start(0)
            return match.group(0)[:start] + str(f["revision"]) + match.group(0)[end:]

        lines[number] = HEAD_REVISION.sub(swap, before)
        if lines[number] != before:
            notes.append(f"line {finding['line']}: header revision {finding['actual']} -> {f['revision']}")
    return "\n".join(lines), notes


def _history_changes(state: dict[str, object]) -> dict[int, list[str]]:
    """Per approved revision, the decision IDs its approval added or changed (from the record hashes)."""
    history = [entry for entry in state.get("approval_history") or [] if isinstance(entry, dict)]
    changes, before = {}, {}
    for entry in history:
        hashes = entry.get("record_hashes") if isinstance(entry.get("record_hashes"), dict) else {}
        changes[entry.get("revision")] = sorted(rid for rid, digest in hashes.items()
                                                if rid.startswith("DEC-") and before.get(rid) != digest)
        before = hashes
    return changes


def _approval_row(entry: dict[str, object], state: dict[str, object], korean: bool,
                  quotes: dict[object, str], changes: dict[int, list[str]]) -> str:
    index = canonical_record_index(state)
    revision = entry.get("revision")
    decided = []
    for rid in changes.get(revision, []):
        record = index.get(rid, (None, {}))[1]
        statement = str(record.get("statement") or "").replace("\n", " ")
        decided.append(f"{rid} {statement[:90]}{'…' if len(statement) > 90 else ''}")
    approval = state.get("approval") if isinstance(state.get("approval"), dict) else {}
    when = entry.get("approved_at") or (approval.get("approved_at") if approval.get("approved_revision") == revision
                                         else None) or "?"
    said = f", {'사용자 말' if korean else 'user'} \"{quotes[revision]}\"" if revision in quotes else ""
    head = (f"revision {revision} {'승인' if korean else 'approved'} ({when}{said}; "
            f"Manifest `{str(entry.get('manifest_digest') or '')[:8]}…`)")
    body = ("; ".join(decided) if decided else ("결정 변경 없음" if korean else "no decision changed"))
    return f"{head}: {body}"


def _quotes(project_approvals: list[dict[str, object]] | None) -> dict[object, str]:
    return {entry.get("revision"): entry["quote"] for entry in project_approvals or []
            if isinstance(entry, dict) and entry.get("quote")}


def approvals_block(state: dict[str, object], korean: bool, html: bool,
                    project_approvals: list[dict[str, object]] | None) -> str:
    history = [entry for entry in state.get("approval_history") or [] if isinstance(entry, dict)]
    quotes, changes = _quotes(project_approvals), _history_changes(state)
    rows = []
    for entry in reversed(history):
        row = _approval_row(entry, state, korean, quotes, changes)
        rows.append("<li>" + re.sub(r"`([^`]*)`", r"<code>\1</code>", row) + "</li>" if html else f"- {row}")
    return "\n".join(rows) if rows else ("- 승인 기록 없음" if korean else "- no approvals yet")


APPROVAL_LINE = re.compile(r"^(\s*[-*]\s+(?:\*\*[^*\n]{1,16}\*\*\s*)?)revision\s+(\d+)\s*(?:승인|approved)\b", re.I)


def append_approval_line(text: str, state: dict[str, object], korean: bool,
                         project_approvals: list[dict[str, object]] | None) -> tuple[str, list[str]]:
    """A document without an APPROVALS block that keeps one hand-written line per approval ('- **승인.** revision N
    승인 …') gets the line for each approved revision it lacks, in the same form, after its last such line."""
    if "<!-- JOEFLOW:APPROVALS:BEGIN -->" in text:
        return text, []
    lines = text.split("\n")
    found = [(number, int(match.group(2)), match.group(1)) for number, line in enumerate(lines)
             for match in [APPROVAL_LINE.match(line)] if match]
    if not found:
        return text, []
    seen = {revision for _, revision, _ in found}
    newest = max(found, key=lambda item: item[1])
    after = [revision for number, revision, _ in found if number > newest[0]]
    newest_first = bool(after) and all(revision < newest[1] for revision in after)
    # a newest-first list gets the new line above its newest line; otherwise below it
    last, prefix = (newest[0] - 1 if newest_first else newest[0]), newest[2]
    history = [entry for entry in state.get("approval_history") or [] if isinstance(entry, dict)]
    missing = [entry for entry in history if isinstance(entry.get("revision"), int) and entry["revision"] > max(seen)]
    if not missing:
        return text, []
    quotes, changes = _quotes(project_approvals), _history_changes(state)
    new = [prefix + _approval_row(entry, state, korean, quotes, changes) for entry in missing]
    if newest_first:
        new.reverse()
    lines[last + 1:last + 1] = new
    return "\n".join(lines), [f"line {last + 2}: approval line generated for revision "
                              f"{', '.join(str(e['revision']) for e in missing)} (same form as line {newest[0] + 1})"]


_TOKEN = re.compile(r"[0-9A-Za-z가-힣]{2,}")


def _tokens(text: str) -> set[str]:
    return {word.lower() for word in _TOKEN.findall(re.sub(r"<[^>]+>", " ", text))}


def _field_strings(value: object, path: str = ""):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for position, item in enumerate(value):
            yield from _field_strings(item, f"{path}/{position}")
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in {"id", "status", "materiality"}:
                yield from _field_strings(item, f"{path}/{key}")


def _split_sentences(text: str) -> list[str]:
    return [part for part in re.split(r"(?<=[.!?。])\s+|;\s*|\n", text) if part.strip()]


def _gained_text(old: str, new: str) -> str:
    """The words the new text has that the old did not, as contiguous spans joined by ' … '."""
    a, b = old.split(" "), new.split(" ")
    spans = [" ".join(b[j1:j2]) for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
             if tag in {"insert", "replace"} and j2 > j1]
    return " … ".join(spans)[:300]


def restating_lines(f: dict[str, object], state: dict[str, object], previous: dict[str, object] | None,
                    docs: dict[str, str]) -> dict[str, object]:
    """Hand-written lines that restate a changed sentence of an added or changed record (named by ID or not).

    A line restates a sentence when it holds at least half of the sentence's words (4 or more). Only sentences
    that are new, or that the previous approved state had and this one changed or dropped, are compared."""
    if previous is None:
        return {"status": "NOT_COMPUTED",
                "why": "no previously approved state (pass --previous-state, or keep state.json under git)"}
    index, old_index = canonical_record_index(state), canonical_record_index(previous)
    sentences, gained = [], {}
    for row in f["manifest"]["added"] + f["manifest"]["changed"]:
        rid = row["id"]
        new = dict(_field_strings(index.get(rid, (None, {}))[1]))
        old = dict(_field_strings(old_index.get(rid, (None, {}))[1]))
        for path, text in new.items():
            if old.get(path) == text:
                continue
            kept = set(_split_sentences(text))
            for sentence in (_split_sentences(old[path]) if path in old else _split_sentences(text)):
                if path in old and sentence in kept:
                    continue
                words = _tokens(sentence)
                if len(words) >= 4:
                    sentences.append((f"{rid}{path}", words))
            if path in old:
                gained[f"{rid}{path}"] = _gained_text(old[path], text)
            else:
                gained[f"{rid}{path}"] = text[:300]
    found = {}
    for name, text in docs.items():
        rows = []
        for number, line in _hand_written_lines(text):
            words = _tokens(line)
            hits = sorted({where for where, sentence in sentences
                           if len(sentence & words) >= 4 and len(sentence & words) / len(sentence) >= 0.5})
            if hits:
                rows.append({"line": number, "restates": hits[:8], "text": re.sub(r"<[^>]+>", "", line).strip()[:140],
                             "records_now_say": {where: gained[where] for where in hits[:8] if gained.get(where)}})
        found[name] = rows
    return {"status": "COMPUTED", "compared_with_revision": previous["project"]["definition_revision"], **found}


def previous_approved_state(state_path: Path, from_revision: int | None) -> dict[str, object] | None:
    """The state as last approved (definition_revision == from_revision, APPROVED), from git history next to it."""
    if from_revision is None:
        return None
    try:
        folder = state_path.resolve().parent
        commits = subprocess.run(["git", "log", "--format=%H", "-n", "60", "--", state_path.name], cwd=folder,
                                 capture_output=True, text=True, timeout=30).stdout.split()
        prefix = subprocess.run(["git", "rev-parse", "--show-prefix"], cwd=folder, capture_output=True, text=True,
                                timeout=30).stdout.strip()
        for commit in commits:
            shown = subprocess.run(["git", "show", f"{commit}:{prefix}{state_path.name}"], cwd=folder,
                                   capture_output=True, timeout=30)
            if shown.returncode != 0:
                continue
            candidate = json.loads(shown.stdout.decode("utf-8"))
            approval = candidate.get("approval") or {}
            if (candidate.get("project", {}).get("definition_revision") == from_revision
                    and approval.get("status") == "APPROVED"):
                return candidate
    except (OSError, subprocess.SubprocessError, ValueError, json.JSONDecodeError):
        return None
    return None


def _hand_written_lines(text: str) -> list[tuple[int, str]]:
    lines, depth = [], 0
    for number, line in enumerate(text.split("\n"), 1):
        if re.match(r"<!-- JOEFLOW:[A-Z-]+:BEGIN -->", line):
            depth += 1
        elif re.match(r"<!-- JOEFLOW:[A-Z-]+:END -->", line):
            depth -= 1
        elif depth == 0:
            lines.append((number, line))
    return lines


def worklist(f: dict[str, object], docs: dict[str, str]) -> list[dict[str, object]]:
    rows = []
    hand = {name: _hand_written_lines(text) for name, text in docs.items()}
    for category in ("added", "changed", "superseded", "retired"):
        for row in f["manifest"][category]:
            where = {
                name: [n for n, line in lines if _mentions(line, row["id"])]
                for name, lines in hand.items()
            }
            rows.append({"id": row["id"], "category": category, "lines": where,
                         "current_text": str(row["summary"]).replace("\n", " ")})
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("state", help="canonical state.json (schema 0.2.0)")
    parser.add_argument("--spec", required=True, help="MASTER_PLANNING_SPEC.md")
    parser.add_argument("--review", help="planning-review-core.html")
    parser.add_argument("--write", action="store_true", help="write the refreshed files (default: show the diff only)")
    parser.add_argument("--adopt", action="store_true",
                        help="wrap existing identity label lines in a generated IDENTITY block (once per document)")
    parser.add_argument("--previous-state", help="the state as last approved, for restating_lines (default: found in git)")
    args = parser.parse_args(argv)
    try:
        state = json.loads(Path(args.state).read_text(encoding="utf-8"))
        paths = {"spec": Path(args.spec)} | ({"review": Path(args.review)} if args.review else {})
        before = {name: path.read_bytes().decode("utf-8") for name, path in paths.items()}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    f = facts(state)
    project = read_project(args.state)
    f["project_approvals"] = project.get("approvals") if isinstance(project, dict) else None
    previous = None
    if args.previous_state:
        try:
            previous = json.loads(Path(args.previous_state).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            print(json.dumps({"ok": False, "error": f"--previous-state: {exc}"}, ensure_ascii=False))
            return 2
    else:
        previous = previous_approved_state(Path(args.state), f["manifest"]["from_revision"])
    saved = paths["spec"].parent / f"approval-manifest-r{f['revision']}.json"
    manifest_file = saved.name if saved.is_file() else None
    after, notes, diffs = {}, {}, {}
    for name, raw in before.items():
        newline = "\r\n" if "\r\n" in raw else "\n"  # work on LF, keep the file's own line endings
        text = raw.replace("\r\n", "\n")
        after[name], notes[name] = refresh(text, f, state, html=name == "review", adopt_identity=args.adopt,
                                           manifest_file=manifest_file)
        diffs[name] = "".join(difflib.unified_diff(
            text.splitlines(True), after[name].splitlines(True), str(paths[name]), str(paths[name]), n=0))
        if args.write and after[name] != text:
            paths[name].write_bytes(after[name].replace("\n", newline).encode("utf-8"))
    report = {
        "ok": True, "written": args.write, "revision": f["revision"],
        "compared_with_revision": f["manifest"]["from_revision"], "notes": notes,
        "changed_lines": {name: sum(1 for line in d.splitlines() if line[:1] in "+-" and not line.startswith(("+++", "---")))
                          for name, d in diffs.items()},
        "records_to_edit_by_hand": worklist(f, after),
        "restating_lines": restating_lines(f, state, previous, after),
        "next": ("edit the lines in records_to_edit_by_hand and restating_lines, then run projection_check.py and "
                 "render_check.py on the review HTML: delivery is complete only when projection_check reports "
                 "delivery_complete true"),
        "diff": diffs,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main())
