# JOEFLOW 2.1.2 personal install receipt (2026-12-23)

- Approval: "게시·설치", then "마저 게시" after the PR checks (user, said directly to this session, 2026-12-23).
- Release: tag `v2.1.2` at `55a17f1`, PR https://github.com/JOEWRKS/JOEFLOW/pull/3 (4 of 4 checks passed; the automatic Codex review of `55a17f1` reported no findings), GitHub Release https://github.com/JOEWRKS/JOEFLOW/releases/tag/v2.1.2.
- Codex overlay install `~/.codex/skills/joewrks-product-definition`: `python -B evals/v2.1.2-release-20261223/install_2_1_2.py 55a17f1`, first in a temporary home, then for real; both gave manifest `1ede14c4…5e610ad`.
  - Copied 8 files (6 scripts, state-contract-v0.2.0.md, VERSION); patched workflow-v0.2.0.md, all hunks. 2 preserved local overlay files, 3 composed, none missing; 281 files.
  - Backup `~/.codex/skills-backups/joewrks-product-definition-before-2-1-2-55a17f1-20261223` (manifest `e1a2c715…1c491697`). Receipt JSON `evals/joeflow-u1-personal-install/personal-install-overlay-receipt.json`.
- Claude Code: clone `.local/joe-latest-20261029/JOEFLOW` fast-forwarded to `55a17f1`.
- Checked in both installs: VERSION 2.1.2, the changed files equal the tag, `validate_state.py` accepts a copy of a real project state, and `acceptance_baseline.py` lists its earlier records (13).
