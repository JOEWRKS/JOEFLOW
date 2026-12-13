#!/usr/bin/env python3
"""Shared standard-stream encoding boundary for human-readable JOEFLOW CLIs."""

from __future__ import annotations

import atexit
import os
import re
import subprocess
import sys


def use_utf8_stdio() -> None:
    """Write UTF-8 to redirected stdout/stderr unless PYTHONIOENCODING chooses otherwise.

    On Windows a piped stream inherits the ANSI code page (for example cp949),
    which cannot encode characters such as an em dash and corrupts Korean text
    for UTF-8 readers.
    """
    repair_msys_argv()
    atexit.register(_flush_or_silence)
    previous_hook = sys.excepthook

    def _quiet_closed_pipe(kind, value, traceback):
        # the reader closed the pipe (head, Select-Object -First): the command already did its work
        if isinstance(value, OSError) and (isinstance(value, BrokenPipeError) or value.errno in {22, 32}):
            _silence_stdout()
            return
        previous_hook(kind, value, traceback)

    sys.excepthook = _quiet_closed_pipe
    if os.environ.get("PYTHONIOENCODING"):
        return
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            continue


def _flush_or_silence() -> None:
    """Flush stdout at exit; when the reader has gone (a pipe cut by head, Select-Object -First),
    point the descriptor at devnull so interpreter shutdown does not raise OSError/BrokenPipeError."""
    try:
        sys.stdout.flush()
    except (OSError, ValueError):
        _silence_stdout()


def _silence_stdout() -> None:
    try:
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
    except (OSError, ValueError):
        pass


# ---------------------------------------------------------------- Git Bash (MSYS) argument repair, 2.0.3
#
# Git Bash rewrites arguments that look like POSIX paths before a Windows program sees them:
#   /conditions/0  ->  C:/Program Files/Git/conditions/0   (a JSON pointer; also "#/x" -> "#C:/…/x")
# and with MSYS_NO_PATHCONV=1 exported it stops converting real paths, so /d/JOEWRKS/... reaches
# Python unconverted. Both broke a real project run (postmortem 2026-12).

_DRIVE_PATH = re.compile(r"^[A-Za-z]:[\\/]")
_POSIX_DRIVE = re.compile(r"^/([A-Za-z])(/.*)?$")
_roots: list[str] | None = None


def _msys_roots() -> list[str]:
    """Windows forms of the MSYS root ("/"), longest first."""
    global _roots
    if _roots is not None:
        return _roots
    found = []
    if os.environ.get("MSYSTEM") or os.environ.get("EXEPATH"):
        try:
            out = subprocess.run(["cygpath", "-m", "/"], capture_output=True, text=True, timeout=5).stdout.strip()
            if out:
                found.append(out)
        except (OSError, subprocess.SubprocessError):
            pass
    exe = os.environ.get("EXEPATH")
    if exe:
        exe = exe.replace("\\", "/").rstrip("/")
        found.append(exe[:-4] if exe.lower().endswith("/bin") else exe)
    found += ["C:/Program Files/Git", "C:/Program Files (x86)/Git"]
    roots = []
    for root in found:
        root = root.replace("\\", "/").rstrip("/") + "/"
        if root.lower() not in [r.lower() for r in roots]:
            roots.append(root)
    _roots = sorted(roots, key=len, reverse=True)
    return _roots


class PointerError(ValueError):
    pass


def normalize_pointer(pointer: str) -> str:
    """A JSON pointer as the author meant it: '/x/0', 'x/0' and '//x/0' are the same pointer, and a pointer that
    Git Bash rewrote into '<git root>/x/0' (or '#<git root>/x/0') is recovered. Any other drive path is refused."""
    text = pointer.strip()
    if text.startswith("#"):
        text = text[1:]
    if _DRIVE_PATH.match(text):
        slashed = text.replace("\\", "/")
        for root in _msys_roots():
            if slashed.lower().startswith(root.lower()):
                return "/" + slashed[len(root):]
        raise PointerError(
            f"pointer {pointer!r} is a Windows path, not a JSON pointer: Git Bash (MSYS) converts arguments that "
            "start with '/'. Write the pointer without its leading slash (conditions/0), or prefix only this command "
            "with MSYS_NO_PATHCONV=1 (do not export it: it also stops /d/... script paths from converting)")
    if text.startswith("//"):
        return text[1:]
    if text and not text.startswith("/"):
        return "/" + text
    return text


def repair_msys_argv(argv: list[str] | None = None) -> list[str]:
    """On Windows, turn an unconverted MSYS path argument (/d/JOEWRKS/x.json, --state=/d/...) into D:/... when that
    file or its folder exists. Arguments that are not such paths are left alone."""
    target = sys.argv if argv is None else argv
    if os.name != "nt":
        return target
    for position, value in enumerate(target):
        if position == 0 or not isinstance(value, str):
            continue
        prefix, sep, path = value.partition("=") if value.startswith("--") and "=" in value else ("", "", value)
        match = _POSIX_DRIVE.match(path)
        if not match:
            continue
        windows = f"{match.group(1).upper()}:{match.group(2) or '/'}"
        parent = os.path.dirname(windows.rstrip("/"))
        # a new file in an existing folder counts; a bare drive root does not ("/d/x" may be a pointer)
        if os.path.exists(windows) or (os.path.isdir(parent) and len(parent.rstrip("/\\")) > 2):
            target[position] = f"{prefix}{sep}{windows}"
    return target
