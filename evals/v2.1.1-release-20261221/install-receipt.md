# JOEFLOW 2.1.1 personal install receipt (2026-12-21)

- Approval: "고치고 게시" (user, said directly to the parent session, 2026-12-21, after the controlled behaviour trial).
- Release: tag `v2.1.1` at `6b6dae9`, GitHub Release https://github.com/JOEWRKS/JOEFLOW/releases/tag/v2.1.1.
- Codex overlay install `~/.codex/skills/joewrks-product-definition`: `python -B evals/v2.1.1-release-20261221/install_2_1_1.py 6b6dae9`, first as a dry run on a copy, then for real; both gave manifest `4e3726c5…a702ad`.
  - Copied 5 scripts (freeze_checks, open_revision, state_contract_dispatch, supersede_records, update_projection) and VERSION; patched the 3 composed documents (SKILL.md, workflow-v0.2.0.md, templates/master-planning-spec.md), all hunks.
  - Origins: 2 preserved local overlay files, 3 composed, none missing from the install; 279 files.
  - Backup `~/.codex/skills-backups/joewrks-product-definition-before-2-1-1-6b6dae9-20261221` (manifest `944fd5b4…c7b1594`). Receipt JSON `evals/joeflow-u1-personal-install/personal-install-overlay-receipt.json`.
- Claude Code: clone `.local/joe-latest-20261029/JOEFLOW` fast-forwarded to `6b6dae9`.
