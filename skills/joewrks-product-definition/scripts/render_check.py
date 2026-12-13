#!/usr/bin/env python3
"""Record that planning-review-core.html was rendered and what was seen, bound to its exact bytes (2.0.3).

In the postmortem case the review HTML was never opened again while `projection_check ok` kept passing.
projection_check.py now reports `render: NOT_VERIFIED` and `delivery_complete: false` until a
receipt written here matches the current HTML bytes and revision.

  python render_check.py STATE_JSON --review planning-review-core.html --method headless [--write]
      runs an installed Chrome/Edge headless (--dump-dom) and checks that the rendered DOM text shows
      the current revision and definition digest
  python render_check.py STATE_JSON --review planning-review-core.html --method browser
      --observed "rev 12 identity, all sections, diagrams readable, no clipping" [--screenshot PNG] [--write]
      records what you saw in a browser (it must name the current revision)

Both first run static checks (the identity tokens are in the file, tags are balanced). The receipt
is written next to the HTML as <name>.render.json. Limits, stated in the output: headless proves that
a browser engine parsed the page and the identity text is in the rendered DOM, not that the layout is
readable; browser records the observer's claim, which the receipt binds to these bytes but cannot prove.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from approval_v2 import definition_digest
from cli_output import use_utf8_stdio
from state_validation import load_state

RECEIPT_FORMAT = "joeflow.render-receipt/1"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BROWSERS = [
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
NAMES = ["msedge", "chrome", "google-chrome", "chromium", "chromium-browser", "microsoft-edge"]
LIMITS = {
    "headless": "a browser engine parsed the page and the identity text is in the rendered DOM; layout, clipping and "
                "readability were not judged",
    "browser": "the observer's description of the rendered page, bound to these exact bytes; the tool cannot prove "
               "the observation",
}


def receipt_path(review: Path) -> Path:
    return review.with_name(review.name + ".render.json")


def visible_text(html: str) -> str:
    html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def static_findings(html: str, revision: int, digest: str) -> list[str]:
    findings = []
    text = visible_text(html)
    if not re.search(rf"(?i)\brev(?:ision)?\D{{0,12}}(?<!\d){revision}(?!\d)", text):
        findings.append(f"revision {revision} is not in the visible text")
    if digest[:8] not in text:
        findings.append(f"definition digest {digest[:8]}… is not in the visible text")
    stack = []
    body = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", " ", html, flags=re.S | re.I)
    for match in re.finditer(r"<(/?)([A-Za-z][A-Za-z0-9-]*)\b[^>]*?(/?)>", body):
        closing, name, selfclosing = match.group(1), match.group(2).lower(), match.group(3)
        if name in VOID or selfclosing:
            continue
        if not closing:
            stack.append(name)
        elif name in stack:
            while stack and stack[-1] != name:
                stack.pop()  # implicitly closed (li, p, td …)
            stack.pop()
        else:
            findings.append(f"closing </{name}> without an opening tag")
    leftover = [name for name in stack if name not in {"li", "p", "td", "tr", "th", "dt", "dd", "option", "html", "body", "head"}]
    if leftover:
        findings.append(f"unclosed tags: {leftover[:6]}")
    return findings


def find_browser() -> str | None:
    for candidate in BROWSERS:
        if os.path.isfile(candidate):
            return candidate
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        for name in NAMES:
            for suffix in ("", ".exe"):
                path = os.path.join(folder, name + suffix)
                if os.path.isfile(path):
                    return path
    return None


def headless_dom(browser: str, review: Path) -> tuple[str | None, str | None]:
    url = review.resolve().as_uri()
    try:
        done = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run", "--dump-dom", url],
                              capture_output=True, timeout=90)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, f"{type(exc).__name__}: {exc}"
    if done.returncode != 0 or not done.stdout.strip():
        return None, f"exit {done.returncode}: {done.stderr.decode('utf-8', 'replace')[:300]}"
    return done.stdout.decode("utf-8", "replace"), None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("state")
    parser.add_argument("--review", required=True, help="planning-review-core.html")
    parser.add_argument("--method", required=True, choices=["headless", "browser"])
    parser.add_argument("--observed", help="browser: what you saw (must name the current revision)")
    parser.add_argument("--screenshot", help="browser: a screenshot file of the rendered page (optional)")
    parser.add_argument("--browser", help="headless: browser executable (default: an installed Edge/Chrome)")
    parser.add_argument("--write", action="store_true", help="write the receipt next to the HTML")
    args = parser.parse_args(argv)
    try:
        state = load_state(args.state)
        review = Path(args.review)
        raw = review.read_bytes()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"verified": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    revision = state["project"]["definition_revision"]
    digest = definition_digest(state)
    html = raw.decode("utf-8", "replace")
    report: dict[str, object] = {"review": str(review), "revision": revision, "method": args.method,
                                 "static_findings": static_findings(html, revision, digest)}
    engine = None
    if args.method == "headless":
        engine = args.browser or find_browser()
        if not engine:
            report.update(verified=False, error="no Chrome/Edge found: pass --browser PATH, or open the page yourself "
                                                "and use --method browser --observed '…'")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 1
        dom, error = headless_dom(engine, review)
        if dom is None:
            report.update(verified=False, error=f"headless render failed: {error}")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 1
        rendered = visible_text(dom)
        missing = [token for token in (str(revision), digest[:8]) if token not in rendered]
        report["rendered_text_chars"] = len(rendered)
        report["rendered_missing"] = missing
        observed = f"headless DOM {len(rendered)} chars; identity tokens {'present' if not missing else 'missing ' + str(missing)}"
    else:
        if not args.observed or not re.search(rf"(?<!\d){revision}(?!\d)", args.observed):
            report.update(verified=False, error=f"--observed must say what you saw and name revision {revision}")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 1
        if args.screenshot and not Path(args.screenshot).is_file():
            report.update(verified=False, error=f"--screenshot {args.screenshot} does not exist")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 1
        missing = []
        observed = args.observed.strip()
    verified = not report["static_findings"] and not missing
    receipt = {
        "format": RECEIPT_FORMAT, "review_sha256": hashlib.sha256(raw).hexdigest(), "revision": revision,
        "definition_digest": digest, "method": args.method, "engine": engine, "observed": observed,
        "screenshot": args.screenshot, "limits": LIMITS[args.method],
        "recorded_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    written = False
    if args.write and verified:
        receipt_path(review).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                                        newline="\n")
        written = True
    report.update(verified=verified, written=written, receipt=receipt, receipt_path=str(receipt_path(review)),
                  limits=LIMITS[args.method])
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if verified else 1


def render_status(state: dict[str, object], review: Path | None) -> dict[str, object]:
    """VERIFIED only when a receipt matches the current HTML bytes, revision and definition digest."""
    if review is None:
        return {"status": "NOT_VERIFIED", "why": "no review HTML was given (--review)"}
    path = receipt_path(review)
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
        current = hashlib.sha256(review.read_bytes()).hexdigest()
    except FileNotFoundError:
        return {"status": "NOT_VERIFIED", "why": f"no render receipt ({path.name}): run render_check.py"}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {"status": "NOT_VERIFIED", "why": f"render receipt unreadable: {exc}"}
    revision = state["project"]["definition_revision"]
    if receipt.get("review_sha256") != current:
        return {"status": "NOT_VERIFIED", "why": f"the HTML changed after the render receipt (receipt for revision "
                                                 f"{receipt.get('revision')}): run render_check.py again"}
    if receipt.get("revision") != revision or receipt.get("definition_digest") != definition_digest(state):
        return {"status": "NOT_VERIFIED", "why": f"the receipt is for revision {receipt.get('revision')}, the state is "
                                                 f"at {revision}"}
    return {"status": "VERIFIED", "method": receipt.get("method"), "observed": receipt.get("observed"),
            "recorded_at": receipt.get("recorded_at"), "limits": receipt.get("limits")}


if __name__ == "__main__":
    use_utf8_stdio()
    raise SystemExit(main(sys.argv[1:]))
