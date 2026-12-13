#!/usr/bin/env python3
"""FREEZE consistency checks the structural validator does not make (2.0.3).

Two checks read the prose of CURRENT FREEZE records:

  state_flow         every STATE record's transition table ("허용 전이: A→B|C; B→D", "A -> B | C")
                     against the FLOW, AC, RULE, SCR, REQ, DATA and INT sentences:
                       * stay_contradicts_transition: a sentence says that on an event the record
                         stays in state X ("실패하면 예약은 확인 대기로 남고"), while the table has
                         X→Y where Y names that event ("확인 대기→확인 실패") — the postmortem's state/flow contradiction;
                       * transition_state_not_enumerated: a table end that the record's
                         "… 중 하나다" / "one of …" list does not name;
                       * unreachable_state: a listed state (not the first) no transition enters;
                       * unparsed_transition_text: the record speaks of transitions but no
                         "A→B" table could be read, so nothing about it was checked.
  material_defaults  money/state parameters in those records (a duration, amount or count in a
                     sentence about payment, refund, stock, cancellation, expiry or deletion; the
                     moment stock is taken or released; an automatic cancel/refund/expiry) that no
                     user-backed decision states. These are the user's to decide (in the postmortem a timeout,
                     an automatic cancel and the stock-take moment entered without a question).

  agent_details      a user decision whose statement contains a number or quoted phrase that appears in its
                     own agent_proposed_defaults but in none of the user-side texts (the question, its
                     options, the recorded answer): the agent's detail written as if the user had said it.

All are text heuristics. They find the named shapes; they do not prove the absence of
other contradictions or defaults. The report says what was read and what was not
("limits"), and a finding is fixed in the records (or by asking the user), never by
editing this file.
"""

from __future__ import annotations

import re
from typing import Any

CHECK_VERSION = "freeze-checks/1"

PROSE_FIELDS = {
    "flows": ("entry", "preconditions", "paths", "outcomes"),
    "acceptance_criteria": ("assertion",),
    "rules": ("statement",),
    "screens": ("purpose", "major_actions"),
    "requirements": ("statement",),
    "data": ("purpose",),
    "integrations": ("purpose",),
    "states": ("conditions",),
}
USER_BACKED = {"USER", "EXTERNAL_AUTHORITY"}
INACTIVE = {"SUPERSEDED", "RETIRED"}

LIMITS = [
    "state_flow reads transition tables written as 'A→B|C; …' (or '->') inside STATE conditions and the "
    "'… 중 하나다' / 'one of …' list; a lifecycle written another way is reported as unparsed_transition_text, "
    "not checked",
    "stay_contradicts_transition catches 'stays in X on event E' sentences whose event word is part of a state "
    "the table moves X to; contradictions phrased otherwise (wrong target state, missing rule coverage of a "
    "state such as 'cancellable only from …') are not detected",
    "material_defaults recognises numbers with a time/money/count unit, stock take/release timing and automatic "
    "cancel/refund/expiry wording in sentences about money or state; a default worded otherwise, or a zero "
    "amount, is not reported",
    "a value counts as decided when a CURRENT user-backed decision (or its question's recorded answer, or the "
    "user's own INTENT/PREFERENCE evidence) contains the same value; an agent_proposed_defaults entry never counts for money/state values",
    "agent_details compares only numbers (with or without a unit, e.g. '600px', '3') and quoted phrases of a "
    "decision's agent_proposed_defaults with its statement; the same detail reworded in plain words "
    "('the usual phone width') is not detected",
]


# ------------------------------------------------------------------ text helpers

def _strings(value: Any, path: str):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for position, item in enumerate(value):
            yield from _strings(item, f"{path}/{position}")
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(item, f"{path}/{key}")


def _records(state: dict[str, Any], group: str) -> list[dict[str, Any]]:
    objects = state.get("objects") if isinstance(state.get("objects"), dict) else {}
    return [r for r in objects.get(group) or [] if isinstance(r, dict) and r.get("status") not in INACTIVE]


def _prose(state: dict[str, Any], groups=None):
    """(record_id, pointer, text) for every prose string of the CURRENT FREEZE records."""
    for group, fields in PROSE_FIELDS.items():
        if groups is not None and group not in groups:
            continue
        for record in _records(state, group):
            for field in fields:
                if field in record:
                    for pointer, text in _strings(record[field], f"/{field}"):
                        yield record.get("id"), pointer, text


SENTENCE_END = re.compile(r"(?<=[.!?。])\s+|;\s*|\n+")


def _sentences(text: str):
    start = 0
    for match in SENTENCE_END.finditer(text):
        yield start, text[start:match.start()]
        start = match.end()
    if start < len(text):
        yield start, text[start:]


# ------------------------------------------------------------------ state_flow

ARROW = re.compile(r"\s*(?:→|->|⇒)\s*")
ENUM_KO = re.compile(r"(?:은|는|이|가)\s+(.+?)\s*중\s*하나")
ENUM_EN = re.compile(r"\bone of\s+(.+?)(?:\.|$)", re.I)
TRANSITION_WORDS = re.compile(r"전이|transition", re.I)


def _clean_state(name: str) -> str:
    name = re.sub(r"\([^)]*\)|（[^）]*）", "", name)
    return name.strip().strip(".·").strip()


def parse_state_record(record: dict[str, Any]) -> dict[str, Any]:
    """Transition edges and the enumerated state list of one STATE record."""
    edges: list[tuple[str, str, str]] = []  # (source, target, condition pointer)
    listed: list[str] = []
    conditions = record.get("conditions") if isinstance(record.get("conditions"), list) else []
    for position, text in enumerate(conditions):
        if not isinstance(text, str):
            continue
        for regex in (ENUM_KO, ENUM_EN):
            match = regex.search(text)
            if match and not listed and not ARROW.search(match.group(1)):
                parts = re.split(r",\s*|\s+or\s+|\s+또는\s+", match.group(1))
                listed = [_clean_state(p) for p in parts if _clean_state(p)]
        if not ARROW.search(text):
            continue
        first_arrow = ARROW.search(text).start()
        label_end = text.rfind(":", 0, first_arrow)
        body = text[label_end + 1:] if label_end != -1 else text
        while re.search(r"\([^()]*\)|（[^（）]*）", body):  # notes in brackets may hold ';' or '|'
            body = re.sub(r"\([^()]*\)|（[^（）]*）", "", body)
        for segment in re.split(r";|(?<=[.。])\s", body):
            if not ARROW.search(segment):
                continue
            pieces = ARROW.split(segment.strip())
            for left, right in zip(pieces, pieces[1:]):
                sources = [_clean_state(s) for s in re.split(r"\|", left) if _clean_state(s)]
                # the left of a later arrow in a chain "A→B→C" is B only
                if len(pieces) > 2:
                    sources = [_clean_state(re.split(r"\|", left)[-1])]
                targets = [_clean_state(t) for t in re.split(r"\||,\s*", right) if _clean_state(t)]
                for source in sources:
                    for target in targets:
                        if source and target:
                            edges.append((source, target, f"/conditions/{position}"))
    return {"edges": edges, "listed": listed}


def _stems(name: str) -> set[str]:
    stems = set()
    for token in re.split(r"[\s_]+", name):
        token = re.sub(r"(됨|됐음|중|된|되었음)$", "", token)
        if len(token) >= 2:
            stems.add(token.lower())
    return stems


def _stay_regex(names: list[str]) -> re.Pattern[str]:
    alternation = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    return re.compile(
        rf"(?P<ko>(?P<s1>{alternation})\s*(?:상태)?\s*(?:로|으로)\s*(?:남|머무|유지)"
        rf"|(?P<s2>{alternation})\s*(?:상태)?\s*(?:를|을)?\s*(?:그대로\s*)?유지)"
        rf"|(?P<en>\b(?:stays?|remains?|is kept|stay)\s+(?:in\s+)?(?:the\s+)?(?:state\s+)?(?P<s3>{alternation}))",
        re.I)


def state_flow_findings(state: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    tables = {}
    unparsed = []
    for record in _records(state, "states"):
        parsed = parse_state_record(record)
        text = " ".join(t for t in record.get("conditions") or [] if isinstance(t, str))
        if parsed["edges"]:
            tables[record["id"]] = parsed
        elif TRANSITION_WORDS.search(text):
            unparsed.append(record["id"])
            findings.append({
                "check": "state_flow", "code": "unparsed_transition_text", "record": record["id"],
                "message": f"{record['id']} speaks of transitions but no 'A→B' table could be read; nothing about "
                           "its lifecycle was checked",
                "next_action": f"rewrite {record['id']}'s transition condition as '허용 전이: A→B|C; B→D' "
                               "(new_records.py edit)",
            })
    for state_id, parsed in tables.items():
        listed, edges = parsed["listed"], parsed["edges"]
        if listed:
            for source, target, pointer in edges:
                for end in (source, target):
                    if end not in listed:
                        findings.append({
                            "check": "state_flow", "code": "transition_state_not_enumerated", "record": state_id,
                            "pointer": pointer, "state": end, "listed": listed,
                            "message": f"{state_id}: '{end}' is a transition end but not one of the listed states {listed}",
                            "next_action": f"use one name for the state in {state_id} (list and table)",
                        })
            entered = {target for _, target, _ in edges}
            for name in listed[1:]:
                if name not in entered:
                    findings.append({
                        "check": "state_flow", "code": "unreachable_state", "record": state_id, "state": name,
                        "message": f"{state_id}: no transition enters '{name}'",
                        "next_action": f"add the transition into '{name}' to {state_id}'s table, or drop the state",
                    })
    # sentences that keep the object in a state the table leaves on that very event
    seen = set()
    for state_id, parsed in tables.items():
        names = sorted({n for edge in parsed["edges"] for n in edge[:2]} | set(parsed["listed"]))
        if not names:
            continue
        stay = _stay_regex(names)
        outgoing: dict[str, list[str]] = {}
        for source, target, _ in parsed["edges"]:
            outgoing.setdefault(source, []).append(target)
        name_mention = re.compile("|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)))
        for record_id, pointer, text in _prose(state):
            if record_id == state_id:
                continue
            for offset, sentence in _sentences(text):
                for match in stay.finditer(sentence):
                    held = match.group("s1") or match.group("s2") or match.group("s3")
                    region = sentence[:match.start()]
                    # an event word inside a full state name ("확인 대기") names a state, not the event
                    event_text = name_mention.sub(lambda m: " " * len(m.group(0)), region).lower()
                    for target in outgoing.get(held, []):
                        for stem in _stems(target) - _stems(held):
                            if stem in event_text:
                                key = (record_id, pointer, held, target)
                                if key in seen:
                                    continue
                                seen.add(key)
                                findings.append({
                                    "check": "state_flow", "code": "stay_contradicts_transition",
                                    "record": record_id, "pointer": pointer, "state_record": state_id,
                                    "held_state": held, "table_target": target, "event_word": stem,
                                    "sentence": sentence.strip()[:240],
                                    "message": f"{record_id}{pointer} keeps the object in '{held}' on '{stem}', but "
                                               f"{state_id} moves '{held}'→'{target}' on that event",
                                    "next_action": f"decide which is right (ask the user if it is product behaviour) and "
                                                   f"make {state_id}'s table and {record_id} say the same",
                                })
    coverage = {"state_records": len(_records(state, "states")), "tables_read": sorted(tables),
                "unparsed": unparsed}
    return findings, coverage


# ------------------------------------------------------------------ material_defaults

ANCHOR = re.compile(
    r"결제|환불|재고|취소|주문|정산|수수료|가격|금액|보류|만료|삭제|탈퇴|잠금|예약|"
    r"\b(?:pay(?:ment)?s?|refunds?|stock|inventory|cancel\w*|orders?|fees?|prices?|amounts?|expir\w*|"
    r"delet\w*|holds?|charges?|reserv\w*|settle\w*)\b", re.I)
VALUE = re.compile(
    r"(?<![\w.])(\d+(?:[.,]\d+)?)\s*-?\s*(시간|분|초|일|주|개월|년|원|%|회|건|"
    r"hours?|hrs?|minutes?|mins?|seconds?|secs?|days?|weeks?|months?|years?|KRW|USD|won|times|ms)(?![A-Za-z])",
    re.I)
STOCK = re.compile(r"(재고|stock|inventory)", re.I)
STOCK_VERB = re.compile(r"(차감|감소|예약|홀드|복구|해제|decrement\w*|deduct\w*|reserv\w*|releas\w*|restor\w*|hold)", re.I)
AUTO = re.compile(r"자동\s*(취소|환불|만료|삭제|확정|결제)|auto(?:matic(?:ally)?)?[- ]?(cancel|refund|expir|delet|confirm|charg)\w*",
                  re.I)
UNIT_ALIASES = {"hour": "h", "hours": "h", "hr": "h", "hrs": "h", "시간": "h",
                "minute": "min", "minutes": "min", "min": "min", "mins": "min", "분": "min",
                "second": "s", "seconds": "s", "sec": "s", "secs": "s", "초": "s",
                "day": "d", "days": "d", "일": "d", "week": "w", "weeks": "w", "주": "w",
                "month": "mo", "months": "mo", "개월": "mo", "year": "y", "years": "y", "년": "y",
                "원": "krw", "krw": "krw", "won": "krw", "usd": "usd", "%": "%", "회": "x", "times": "x", "건": "n",
                "ms": "ms"}
STOCK_VERB_KEY = {"차감": "take", "감소": "take", "decrement": "take", "deduct": "take",
                  "예약": "reserve", "홀드": "reserve", "reserv": "reserve", "hold": "reserve",
                  "복구": "release", "해제": "release", "releas": "release", "restor": "release"}
AUTO_KEY = {"취소": "cancel", "cancel": "cancel", "환불": "refund", "refund": "refund", "만료": "expire", "expir": "expire",
            "삭제": "delete", "delet": "delete", "확정": "confirm", "confirm": "confirm", "결제": "charge", "charg": "charge"}


def _value_key(number: str, unit: str) -> str:
    return f"{number.replace(',', '')}{UNIT_ALIASES.get(unit.lower(), unit.lower())}"


def _stock_key(verb: str) -> str:
    verb = verb.lower()
    for prefix, key in STOCK_VERB_KEY.items():
        if verb.startswith(prefix):
            return key
    return verb


def _auto_key(match: re.Match) -> str:
    word = (match.group(1) or match.group(2) or "").lower()
    for prefix, key in AUTO_KEY.items():
        if word.startswith(prefix):
            return key
    return word


def parameters(sentence: str) -> list[tuple[str, str, str]]:
    """(kind, key, shown) money/state parameters named in one sentence."""
    if not ANCHOR.search(sentence):
        return []
    found = []
    for match in VALUE.finditer(sentence):
        if float(match.group(1).replace(",", "")) == 0:  # "0원" states an absence, not a chosen amount
            continue
        found.append(("value", _value_key(match.group(1), match.group(2)), match.group(0).strip()))
    if STOCK.search(sentence):
        for match in STOCK_VERB.finditer(sentence):
            found.append(("stock_timing", _stock_key(match.group(1)), f"재고/stock {match.group(1)}"))
    for match in AUTO.finditer(sentence):
        found.append(("automatic", _auto_key(match), match.group(0).strip()))
    return found


def _decided_keys(state: dict[str, Any]) -> set[tuple[str, str]]:
    """Parameters some CURRENT user-backed decision (or its question's answer) states."""
    texts = []
    unknowns = {r.get("id"): r for r in _records(state, "unknowns")}
    for evidence in state.get("evidence") or []:
        # the user's own stated intent (a brief, a confirmed message, a verbatim relay) decides a value too
        if not isinstance(evidence, dict) or evidence.get("status") in INACTIVE:
            continue
        classes = set(evidence.get("authority_classes") or [])
        relayed_summary = evidence.get("source_kind") == "RELAYED_USER_INTENT" and evidence.get("confidence") != "DIRECT"
        if classes & {"INTENT", "PREFERENCE"} and not relayed_summary:
            texts.append(evidence.get("claim") or "")
    for decision in _records(state, "decisions"):
        if decision.get("status") != "CURRENT" or decision.get("decided_by") not in USER_BACKED:
            continue
        texts.append(decision.get("statement") or "")
        for ref in decision.get("source_unknown_refs") or []:
            unknown = unknowns.get(ref) or {}
            texts.append(unknown.get("resolution_summary") or "")
    keys: set[tuple[str, str]] = set()
    for text in texts:
        for _, sentence in _sentences(text):
            for match in VALUE.finditer(sentence):
                keys.add(("value", _value_key(match.group(1), match.group(2))))
            if STOCK.search(sentence):
                for match in STOCK_VERB.finditer(sentence):
                    keys.add(("stock_timing", _stock_key(match.group(1))))
            for match in AUTO.finditer(sentence):
                keys.add(("automatic", _auto_key(match)))
    return keys


def material_default_findings(state: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    decided = _decided_keys(state)
    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    scanned = 0
    for record_id, pointer, text in _prose(state):
        scanned += 1
        for _, sentence in _sentences(text):
            for kind, key, shown in parameters(sentence):
                if (kind, key) in decided:
                    continue
                entry = grouped.setdefault((kind, key), {
                    "check": "material_defaults", "code": "material_default_without_user_decision",
                    "kind": kind, "value": shown, "places": [], "sentence": sentence.strip()[:240]})
                place = f"{record_id}{pointer}"
                if place not in entry["places"]:
                    entry["places"].append(place)
    findings = []
    for decision in _records(state, "decisions"):
        for item in decision.get("agent_proposed_defaults") or []:
            if not isinstance(item, dict):
                continue
            named = [shown for _, sentence in _sentences(f"{item.get('label', '')}: {item.get('statement', '')}")
                     for _, _, shown in parameters(sentence)]
            if named:
                findings.append({
                    "check": "material_defaults", "code": "material_default_in_agent_proposal",
                    "record": decision.get("id"), "label": item.get("label"), "value": ", ".join(sorted(set(named))),
                    "message": f"{decision.get('id')} agent_proposed_defaults[{item.get('label')}] names money/state "
                               f"parameters {sorted(set(named))}: an agent proposal cannot carry them",
                    "next_action": "ask the user (new_records.py question …) and put the value in the user's decision",
                })
    for (kind, key), entry in sorted(grouped.items()):
        entry["message"] = (f"{entry['value']} ({kind}) is a money/state default in {', '.join(entry['places'][:6])}"
                            f"{' …' if len(entry['places']) > 6 else ''}, and no user decision states it")
        entry["next_action"] = ("ask the user: new_records.py question … (one question for this value), then resolve it; "
                                "the value must appear in the decision. An agent_proposed_defaults entry does not count "
                                "for money/state values")
        findings.append(entry)
    return findings, {"prose_strings_read": scanned, "decided_parameters": len(decided)}


# ------------------------------------------------------------------ combined

DETAIL = re.compile(r"(?<![\w.-])(\d+(?:[.,]\d+)?)\s*(px|rem|em|ms|vw|vh|pt|dp|%|[a-zA-Z]{1,5}\b|[가-힣]{1,2})?"
                    r"|[\"“「‘']([^\"”」’']{2,40})[\"”」’']")


def detail_tokens(text: str) -> set[str]:
    """Numbers (with their unit) and quoted phrases: the specific details an agent may add to a user's choice."""
    found = set()
    for match in DETAIL.finditer(text or ""):
        if match.group(3):
            found.add(match.group(3).strip())
        else:
            found.add((match.group(1) + (match.group(2) or "")).replace(" ", ""))
    return found


def agent_details_in(statement: str, defaults: list[dict[str, Any]], user_texts: list[str]) -> list[str]:
    """Details of `defaults` that the statement states and no user-side text contains."""
    user = " ".join(text for text in user_texts if isinstance(text, str)).replace(" ", "")
    said = statement.replace(" ", "") if isinstance(statement, str) else ""
    leaked = set()
    for item in defaults or []:
        for token in detail_tokens(str(item.get("statement", "")) + " " + str(item.get("label", ""))):
            compact = token.replace(" ", "")
            if compact and compact in said and compact not in user:
                leaked.add(token)
    return sorted(leaked)


def _user_texts(state: dict[str, Any], decision: dict[str, Any]) -> list[str]:
    texts: list[str] = []
    unknowns = {u.get("id"): u for u in _records(state, "unknowns")}
    for ref in decision.get("source_unknown_refs") or []:
        unknown = unknowns.get(ref) or {}
        texts += [unknown.get("question", ""), unknown.get("resolution_summary", "")]
        for option in unknown.get("options") or []:
            if isinstance(option, dict):
                texts += [option.get("statement", ""), option.get("consequence", "")]
    return texts


def agent_detail_findings(state: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings, read = [], 0
    for decision in _records(state, "decisions"):
        defaults = decision.get("agent_proposed_defaults")
        if not defaults or decision.get("status") in INACTIVE:
            continue
        read += 1
        leaked = agent_details_in(decision.get("statement", ""), defaults, _user_texts(state, decision))
        if leaked:
            findings.append({
                "check": "agent_details", "code": "agent_detail_in_user_statement", "record": decision.get("id"),
                "pointer": "/statement", "value": ", ".join(leaked),
                "message": f"{decision.get('id')}/statement states {leaked}, which only its agent_proposed_defaults "
                           "name: the user did not say it",
                "next_action": "take the detail out of the statement (it stays in agent_proposed_defaults), or ask the "
                               "user and put their answer in the question's options/answer"})
    return findings, {"decisions_with_agent_defaults": read}


def freeze_check(state: dict[str, Any]) -> dict[str, Any]:
    """Findings of both checks with what was read and what the checks cannot see."""
    if state.get("schema_version") != "0.2.0":
        return {"version": CHECK_VERSION, "applied": False, "findings": [], "limits": LIMITS}
    flow, flow_coverage = state_flow_findings(state)
    defaults, default_coverage = material_default_findings(state)
    details, detail_coverage = agent_detail_findings(state)
    return {
        "version": CHECK_VERSION, "applied": True,
        "findings": flow + defaults + details,
        "counts": {"state_flow": len(flow), "material_defaults": len(defaults), "agent_details": len(details)},
        "read": {"state_flow": flow_coverage, "material_defaults": default_coverage, "agent_details": detail_coverage},
        "limits": LIMITS,
    }



def freeze_gate_error(state: object) -> dict[str, object] | None:
    """2.0.3 gate for entry points that read an approved state without validate_closure (downstream compile, audit,
    runtime verify): the FREEZE findings as a refusal, or None. Only schema 0.2.0 states are checked."""
    if not isinstance(state, dict) or state.get("schema_version") != "0.2.0":
        return None
    try:
        check = freeze_check(state)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:  # unreadable prose is not a pass
        return {"code": "FREEZE_CHECK_FAILED", "detail": f"{type(exc).__name__}: {exc}"}
    if not check["findings"]:
        return None
    return {"code": "FREEZE_CHECK_FINDINGS",
            "detail": {"counts": check["counts"],
                       "findings": [{key: finding.get(key) for key in ("check", "code", "record", "pointer", "value", "message")
                                     if finding.get(key) is not None} for finding in check["findings"]],
                       "next_action": "fix the definition (validate_closure.py shows the freeze_checks), approve the new "
                                      "revision, then compile again"}}

if __name__ == "__main__":  # pragma: no cover - convenience
    import json
    import sys

    from cli_output import use_utf8_stdio

    use_utf8_stdio()
    with open(sys.argv[1], encoding="utf-8") as handle:
        print(json.dumps(freeze_check(json.load(handle)), ensure_ascii=False, indent=2))
