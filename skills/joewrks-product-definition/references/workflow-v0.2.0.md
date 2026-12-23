# Product Definition workflow — State 0.2.0

찾기 → 애매한 것 정하기 → 기준 고정 → 사용자 승인 → 구현 전달 → 구현 검증

```text
DISCOVER → CLOSE → FREEZE → APPROVE → HANDOFF → VERIFY
```

This is the installed workflow for native State `0.2.0` projects. The canonical authority remains `product-definition/<project-slug>/state.json` throughout the lifecycle.

## Choose the state contract first

- For a new project, copy `templates/state-v0.2.0.example.json`; [first-plan-guide.md](first-plan-guide.md) shows example states at the DISCOVER and CLOSED stages and where each kind of evidence goes. Keep `migration.mode = NATIVE`, `project.definition_status = OPEN`, and `approval.status = UNAPPROVED` until the real workflow establishes otherwise.
- For an existing State `0.2.0` project, read its canonical state first and resume from its current lifecycle position.
- For a feature added to a product that already runs without a definition, use `NEW_PRODUCT` scoped to the change and record the behaviour that must stay as a baseline ([feature-extension.md](feature-extension.md)); `EXISTING_PRODUCT_RECONCILIATION` is only for a migrated legacy definition.
- For an existing State `0.1.2.1` project, validate with the frozen legacy contract. Do not silently migrate. Use `scripts/migrate_state.py --apply` only after the user explicitly asks to adopt V2; the result is an OPEN, UNAPPROVED reconciliation candidate rather than automatic Semantic Closure.

The native template does not assert Product Definition closure, user approval, approval time, downstream authority, or implementation conformance.

## DISCOVER — find what is missing

Inspect documented intent, prior decisions, repository state, tests, runtime behavior, designs, APIs, schemas, and external constraints. Record sources using the evidence class they actually support. Observed code or runtime behavior may prove what exists, but it does not by itself prove intended product meaning.

Disposition every discovered material surface as in scope, out of scope with authority, or open with a truthful unknown. Resolve contradictions by selecting or creating explicit authority; acknowledgement alone is not resolution.

## CLOSE — decide only what must be decided

Resolve factual questions from sufficient authoritative evidence. Apply the V2 Materiality and decision-authority rules before an agent default or user question. Ask the user only for a real material product choice, one highest-leverage question at a time.

Independent-axis questions are the exception to one at a time: the OPEN questions of one Grill Pack target whose axes are `independent_decision` and that block nothing may be shown together as one recommendation table (`next_product_question.py STATE_JSON --grouped --markdown`, which marks each group `present_as_one_table`). Ask the questions that shape the product (topology, scope, core flow) one at a time first. When the user answers a table with "all as recommended" (or names the exceptions), record it with `new_records.py --state STATE --patch PATCH resolve --accept-recommended --pack PACK [--surface SURF] --words "<the user's words>"` and resolve the exceptions one by one; every question keeps its own decision.

Record an answer to an existing question with `new_records.py --state STATE --patch PATCH resolve UNK --option OPT --words "<the user's words>"`; add `--also UNK=OPT` for each other open question the same answer decides. The builder derives the resolution mode from the question's decision authority (`scripts/decision_policy.py`): an answer that picks the recommendation of a `USER_CONFIRMATION` question is `USER_ACCEPTED_RECOMMENDATION`; a question that derives `USER_DECISION_REQUIRED` (high-risk, or its recommendation is not HIGH confidence) is answered as `USER_DECISION` even when the user picks the recommended option, and `--accepted` is refused with that reason. The same patch drops the answered question from every `blocks_unknown_refs`, adds the decision to the surfaces it belongs to and answers the OPEN coverage cells the question held.

A topology question answered "yes" turns the domain on in the same revision: `new_records.py ... topology-on DEC` sets the profile `ACTIVE`, adds the forced-kind surface (`--new-surface SURF --name ...` for MONEY, ASYNC, PERMISSION and DESTRUCTIVE_ACTION; `--target SURF` for AUTH and FILE_UPLOAD), the pack's coverage row with its version and digest, and one OPEN question per axis. The axis questions are skeletons with two generic options; rewrite each in the product's terms (`new_records.py --replace ... question --unknown UNK --pack PACK --axis AXIS --surface SURF ...`) before asking. "No" is `topology-off DEC --rationale "..."`.

When the last open question of a surface is answered, an `OPEN` material surface is no longer valid (`OPEN_PRODUCT_SURFACE_WITHOUT_UNKNOWN`): either a real question is still undecided and is opened on the surface, or the answers are the surface's authority. Then draft the requirement from the decisions and move the surface to `IN_SCOPE` in the same patch: `new_records.py ... requirement --from-decisions DEC-a,DEC-b --surface SURF --requirement REQ`. `resolve` lists such surfaces under `surfaces_left_without_open_question` with this command. Edit the drafted statement into one requirement (`new_records.py ... edit REQ --set /statement "..."`); FREEZE then gives it its Core row.

Every material resolution keeps exact provenance through evidence, unknowns, decisions, and affected canonical authority. AI autonomy is limited to non-material, local, safely reversible details.

**A new question answered in the same revision** (`new_records.py --state STATE --patch PATCH user-decision ...`) gets the same surface work as `resolve` (2.1.0): the decision is added to the `decision_refs` of every surface in `--affects` and of `--surface`, and when the decision is MATERIAL and no coverage cell binds it the report's `coverage_offer` names the Core boundary cells of those surfaces' requirements; rerun with `--bind coverage[REQ-…].cells.boundary` (or bind it yourself) so READY_FOR_REVIEW does not stop at `orphan_material_authority`. Without `--state` the report says the surfaces were not linked.

**Details you propose inside the user's decision.** When the user chooses the direction and you fill in the unstated details (a breakpoint, how a menu closes, focus order), record each with `--agent-default "LABEL=STATEMENT"` on `user-decision`, `resolve` or `refine`. They go into the decision's `agent_proposed_defaults`, are not written into the decision statement as if the user had said them (the builders refuse a statement that contains a number or quoted phrase only an `--agent-default` names, and FREEZE reports one as `agent_detail_in_user_statement`), and the Approval Manifest lists them apart (`agent_proposed_defaults`); `check_approval.py` returns them under `present_to_user`, and the approval request shows each one as "agent proposal, confirmed by your approval". The user's approval of that Manifest is what confirms them.

**Money and state defaults are the user's.** A duration, amount or count in a sentence about payment, refund, stock, cancellation, expiry or deletion, the moment stock is taken or released, and any automatic cancel/refund/expiry are never agent defaults: `--agent-default` refuses them, and FREEZE refuses a record that states one no user decision (or the user's own intent evidence) states. Ask them as questions while CLOSE is open — "미결제 예약은 얼마 뒤 자동으로 만료하나요?", "재고는 예약할 때 빼나요, 결제가 끝났을 때 빼나요?" — and put the chosen value in the decision.

Questions about how the user experiences the product (first use, input mechanics, what fits on the smallest screen) are product choices like any other; do not let data and computation questions crowd them out.

## FREEZE — bind claims to exact authority

While a native definition is `OPEN`, requirements and screens may exist before their Core and UX coverage rows: once every question of a surface is answered, mark the surface `IN_SCOPE` with its requirement as authority and write the records and coverage at your pace. Rows that exist are validated; every missing row is an error again at `READY_FOR_REVIEW`. No placeholder authoring question is needed for this stretch. `scripts/draft_freeze.py STATE_JSON --patch PATCH_JSON` writes the missing rows into the patch (`rows`) with the exact axis inventory: cells the record graph decides are filled, every other cell is `DECIDE` with candidates and must be settled by you before `open_revision.py` will accept it. It does not choose which rule answers an axis. A row may declare a `shape` (actions) or a `default_authority` and omit the cells they imply; see [coverage-inheritance.md](coverage-inheritance.md). `scripts/compact_coverage.py STATE_JSON --write` converts existing rows where that loses nothing.

Complete the experience pass in `ux-state-taxonomy.md` first: user journey, interaction mechanics and smallest-viewport information budget. Bind Core, specialist Grill, and UX coverage to exact CURRENT canonical pointers and hashes. `COVERED` requires a valid authority binding, `OPEN` requires a truthful unknown, and `N/A` requires a rationale plus basis binding. When `surface_manifest.grill_profile.AUTH` or `PERMISSION` is a justified `N/A`, the UX axes listed for it in `ux-profile-inheritance-v1.json` (account, permission and session axes) may be omitted from every screen instead of repeating the same `N/A`; a written cell is still validated.

Run from any consumer working directory by using the absolute installed skill directory:

```text
python <skill-directory>/scripts/validate_state.py STATE_JSON
python <skill-directory>/scripts/validate_closure.py STATE_JSON
python <skill-directory>/scripts/build_approval_manifest.py STATE_JSON
```

Do not set a persistent `PYTHONPATH`.

**Git Bash (MSYS) on Windows.** Git Bash rewrites arguments that start with `/`: a JSON pointer `/conditions/0` reaches Python as `C:/Program Files/Git/conditions/0`, and `#/x` is rewritten too. The builders recover such a pointer and also accept it without the leading slash (`edit STATE-001 --set conditions/0 "…"`). Do not `export MSYS_NO_PATHCONV=1`: it also stops `/d/...` paths from converting (`python /d/.../open_revision.py` then fails before any JOEFLOW code runs). Call scripts by `D:/...` paths, or put `MSYS_NO_PATHCONV=1` in front of one command only. With it set, file arguments such as `--state /d/x/state.json` are converted by the scripts themselves.

**FREEZE consistency checks (2.1.0).** `validate_closure.py` (and so `check_approval.py` / `record_approval.py`), `open_revision.py --status READY_FOR_REVIEW`, and the downstream entry points (`compile_downstream_v2.py`, `audit_downstream_v2.py`, `verify_runtime_v2.py`, which refuse with `FREEZE_CHECK_FINDINGS`) also run `scripts/freeze_checks.py`; a finding keeps `closed` false and refuses the step:

- `stay_contradicts_transition` — a FLOW/AC/RULE/SCR/REQ/DATA/INT sentence keeps the object in state X on an event ("실패하면 예약은 확인 대기로 남고") while a STATE record's table moves X to a state named by that event ("확인 대기→확인 실패"); `transition_state_not_enumerated`, `unreachable_state`; `unparsed_transition_text` when a STATE record speaks of transitions but has no table the check can read. Write transitions as `허용 전이: A→B|C; B→D` in one condition and list the states as "… A, B, C 중 하나다".
- `material_default_without_user_decision` — a money/state default (see CLOSE) that no CURRENT user decision states; `material_default_in_agent_proposal` — one placed in `agent_proposed_defaults`.
- `agent_detail_in_user_statement` — a user decision's statement contains a number or quoted phrase that only its own `agent_proposed_defaults` name (not the question, its options or the recorded answer). The builders refuse the same case when you record the decision.
- `stale_id_in_text` (2.1.1) — a CURRENT record's free text (a decision statement, rule, AC assertion, flow path, purpose…) names a record ID that is `SUPERSEDED` or `RETIRED` ("배너는 DEC-012 그대로" after DEC-012 was superseded by DEC-015); the finding names the record, field, stale ID and its replacement. Reread the sentence against the replacement and say what it means now. The record that superseded the ID is exempt, and so is a mention marked historical: `replaces DEC-012`, `supersedes DEC-012`, `(superseded) DEC-012`, `was DEC-012`, `DEC-012 (대체됨)`, `대체된 DEC-012`, `이전 DEC-012`, `DEC-012을 대체한다`, `DEC-012을 대신한다`.
- `delegated_value_without_invariant` (2.1.1) — a sentence hands a behaviour quantity (a length, duration, speed, count, interval, delay, number of frames…) to design or implementation ("배너 고정 길이는 DESIGN이 정한다", "the hold length is left to design") without what must stay true of it. Write the bound in the same or the next sentence: `… DESIGN이 정한다; 지킬 것: 배너 고정은 모든 화면 폭에서 0보다 길다` / `Delegated: hold length, keeps: the hold exists at every width`. If the bound is product behaviour the user has not stated, ask. Delegated layout, size, shape, font, colour or easing needs no bound; `update_projection.py` lists every delegation with its bound in the spec's `<!-- JOEFLOW:DELEGATIONS -->` block (section 8) so the design side checks its value against it.

These are text checks. The output's `limits` says what they cannot see; `closed: true` lists what it proves (`proves`) and what it does not (`does_not_prove`). Fix a finding in the records, or ask the user; never word a sentence just to slip past the check.

**Which JOEFLOW version.** A project uses one JOEFLOW version at a time. `python <skill-directory>/scripts/joeflow_version.py STATE_JSON` shows the version of the scripts you are running and the version the project recorded in `joeflow-project.json` next to `state.json` (the 0.2.0 state schema has no field for it); `--pin` records the running version (or `--pin X.Y.Z`). `approval_status.py`, `open_revision.py`, `record_approval.py` and `check_approval.py` print a `version_notice` when the project has no pin or pins a different version. When project notes or memory name another copy of the scripts than the one installed, run `joeflow_version.py` with each copy, use the pinned one, and change the pin only when the project adopts the other version (say so in the project notes). All 1.x versions read state 0.2.0; a newer version may accept or build records an older one rejects. A script that refuses a state names the `schema_version` it found and what to do (`0.1.2.1` is legacy; see Dispatch above).

When `validate_state.py` reports errors, `python <skill-directory>/scripts/explain_state_errors.py STATE_JSON` reruns the same validation read-only and adds a `hint` to each error it can explain: the authority classes a source kind supports, and for a coverage cell the allowed record types and pointer roots, the status shape, and each failing binding with its bound and current value hash.

To open the next revision, write a patch with every record the revision adds or changes (`evidence`, `objects` by group, `surfaces`) and any coverage-cell edits addressed by stable ID, such as `{"cell": "coverage[REQ-001].cells.acceptance", "add": [{"record_id": "AC-009", "pointer": "/assertion"}]}`, then run:

```text
python <skill-directory>/scripts/open_revision.py STATE_JSON --patch PATCH_JSON --write
```

It increments `definition_revision`, sets `UNAPPROVED` and the requested non-`CLOSED` status (`READY_FOR_REVIEW` by default; at `READY_FOR_REVIEW` it also requires semantic readiness and names each blocking record under `readiness_findings`, such as a new rule no coverage cell binds — fix the patch or write with `--status OPEN` to keep discovering), applies the patch, re-hashes only bindings that point at patched records, recomputes a `CURRENT` discovery baseline, and writes only when the result validates with no unresolved binding. A binding whose record changed without being in the patch, or that points at a record that is no longer `CURRENT`, is reported instead of refreshed. It warns when the base revision was never approved. It applies only records you authored under the ordinary evidence, unknown, decision and binding contracts; it is not a re-entry mutator and must never receive a re-entry artifact or `candidate_unknown` text. Keep the patch file next to `state.json` (for example `rev32-patch.json`): the previous approved state plus that patch reproduces the revision exactly, which is how an audit checks it. `scripts/refresh_bindings.py STATE_JSON [--accept IDS] [--write]` lists broken bindings and re-hashes only those for the record IDs you accept.

`python <skill-directory>/scripts/new_records.py --patch PATCH_JSON <kind> ...` appends complete records to that patch from the fields you decide: `evidence`; `question` (an OPEN unknown, `USER_CONFIRMATION` when it carries a recommendation); `user-decision` (a RESOLVED unknown plus the CURRENT decision the user stated or the recommendation the user accepted with `--accepted`); and `authoring` (a non-material agent unknown and decision for writing already-decided meaning into records). Options are `ID=statement|consequence`. Option IDs, statements, consequences and tradeoffs may not be a reserved non-answer word — `none`, `false`, `n/a`, `na`, `later`, `tbd`, in any case — because the validator reads them as "no answer"; use `NO_HINT`, `OFF` or `SKIP` instead of `NONE`. `--recommend ID` needs at least one `--reason` and one `--tradeoff`, and `user-decision --accepted` needs `--recommend` with both (what the user was shown); the command refuses these before writing the patch, and `open_revision.py` names the option index, field and value it rejects. Put the user's intent evidence of an OPEN question in `--reason`, not `--evidence`: evidence that already supports the required class makes the question `EVIDENCE_RESOLVABLE`, so it is never asked. Review the result with `open_revision.py` without `--write` before writing.

A user answer passed on by another session is `new_records.py relayed --relayer WHO --quote "the user's words"`. Add `--asked "..."` with the exact question or message the user was answering when you have it, or `--asked-summary "..."` when you only have the relayer's description of it; both go into the evidence claim so a reader sees what the answer answered. The answer's quote, not the question text, is what may close a question.

When a revision replaces records, put the new records in the patch, then run `python <skill-directory>/scripts/supersede_records.py STATE_JSON --patch PATCH_JSON --replace OLD=NEW` (repeat `--replace` for each pair, for example the decision and its source unknown). It marks each OLD record `SUPERSEDED` by NEW, re-points reference fields of current records (such as `affects`, `decision_refs`, `reasoning_refs`, `applies_to`) to NEW, and moves coverage bindings from OLD to NEW at the same pointer. Provenance (`resolved_by`, `source_unknown_refs`), free text, and historical records are left unchanged; provenance that still names OLD is listed under `provenance_to_review`, and CURRENT sentences that still name OLD under `text_to_reread` (2.1.1; `open_revision.py` lists the same for the IDs a patch supersedes or retires). Reread each against NEW now and edit it in the same patch, or mark the mention historical (`DEC-012을 대체`); FREEZE refuses it otherwise (`stale_id_in_text`). It does not rewrite rules or other meaning derived from OLD; change those records yourself in the same patch.

`build_approval_manifest.py` writes one compact, key-sorted, ASCII-safe JSON line on every machine-readable success or error path. Success and semantic/lifecycle rejection use stdout with exit codes `0` and `1`; usage, read, and output failures use stderr with exit code `2`. Consumers must parse JSON rather than depend on localized unescaped text, and must discard any partial stdout when the exit code is `2`. The command remains read-only and has no file-output option.

## APPROVE — show the exact change before recording approval

Present the deterministic Approval Manifest for the current definition revision and digest. Record approval only from the user's explicit approval of that exact manifest. Do not infer approval, invent an approval time, or copy legacy approval into the V2 current approval object.

Record the approval with:

```text
python <skill-directory>/scripts/record_approval.py STATE_JSON --revision N --manifest-digest DIGEST --at YYYY-MM-DDTHH:MM:SSZ --write
```

Take `N` and `DIGEST` from the user's approval message. When the user approves with a short reply such as "승인", take them from the exact Manifest you presented in the message they replied to. If any record changed after you presented it, the recomputed digest no longer matches and the command refuses; present the new Manifest and ask again. The command recomputes the current Approval Manifest, refuses a revision or digest mismatch, a state that is not `READY_FOR_REVIEW` / `UNAPPROVED`, or a result that does not reach Semantic Closure, and then writes `approval`, the exact `approval_history` commitment, and `CLOSED` together. Use the approval message's UTC time for `--at`; when that time is not available, pass `--at observed` and report the result's `approved_at_source: observed_at_recording`. Add `--quote "the user's words"` (for example `--quote "이대로 승인"`); with `--write` the words, the time source and any `--relayed-from` are appended to `approvals` in `joeflow-project.json` next to `state.json`, and `approval_status.py` shows them for the approved revision. Commit that file with `state.json`. Without `--write` it only checks and prints what it would record.

Before asking for approval, and whenever you only want to check, run `python <skill-directory>/scripts/check_approval.py STATE_JSON --revision N --manifest-digest DIGEST`. It runs the same checks as `record_approval.py` and has no write option, so a permission policy that holds back anything named "record approval" need not stop the check.

Both commands refuse a CURRENT decision recorded as `USER_ACCEPTED_RECOMMENDATION` whose question needs the user's own decision (`acceptance_needs_user_decision`, 2.1.2), however it got into `state.json`. Correct it as the message says and present the new Manifest. A project approved with an earlier version may hold such records: run `python <skill-directory>/scripts/acceptance_baseline.py STATE_JSON`, show the listed decisions to the user, then add `--write` once to keep them as they are. It lists only decisions that an approved revision already contains unchanged; one added or edited since must be corrected. The list is never extended.

Its `present_to_user` (2.1.0) lists what the approval request must show besides the change counts: `agent_proposed_defaults` (each under its decision), `visual_refinements` (one batch), and `high_risk_decisions_in_this_revision` (with `high_risk_decisions_total` for the whole definition).

**Approval that reaches you through another session.** Record approval in the session that received the user's approval words directly. A session that only received them second-hand does not record: it writes the evidence into the project notes (the user's words verbatim, the relaying session's ID, the revision and Manifest digest it refers to, and the time if known), runs `check_approval.py`, and asks the session that holds the user's words to run `record_approval.py ... --quote "..." --write`. That session then reports the result, and the implementing session commits `state.json` and `joeflow-project.json` and updates the projections. When the user tells a relaying session to record it, that session passes `--relayed-from SESSION --quote "..."`; `--relayed-from` without the user's exact words is refused (`relayed_approval_needs_quote`), as a relayed summary cannot close a question.

`python <skill-directory>/scripts/approval_status.py STATE_JSON` is read-only. It reports the approved revisions, revisions still pending since the last approval with their change counts, and revisions that were never approved on their own. Run it before implementing or reporting work on a revision: work built on a pending revision is unapproved until the user approves the current manifest.

**Code before approval is recorded, not silent (2.1.0).** When you implement decisions of a revision the user has not approved yet, record it in the same turn: `python <skill-directory>/scripts/mark_code_ahead.py STATE_JSON --what "<commit or files>: <one line>" [--decisions DEC-a,DEC-b] --write` (appends to `joeflow-project.json`). `approval_status.py` then reports `unapproved_decisions` and `code_ahead_of_approval` (standing `AHEAD` until an approval covers the revision, then `APPROVED_LATER`) and adds it to its summary, so the ROADMAP/TASK line that quotes the summary shows it. Report such work as "implemented ahead of approval (rev N pending)", never as done.

After approval, rerun state and closure validation. `definition_status = CLOSED` means the current bounded Product Definition satisfies Semantic Closure; it does not mean implementation or deployment is complete.

The approved state must then be projected into the default human delivery pair before planning delivery is reported complete:

- `MASTER_PLANNING_SPEC.md` — complete human-readable planning projection for downstream design/implementation consumers.
- `planning-review-core.html` — compact user review view. It summarizes the Master/state and does not create product or visual-design authority.

## HANDOFF — deliver readable planning and compile V2 downstream authority

Before compiling machine authority, materialize the two human-facing projections from the exact approved revision.

When the project also uses JOENESS and JOEDESIGN, hand over IDs, not prose: the ROADMAP item for the work names the approved revision and the `TASK`/`AC` IDs its Check covers (for example "AC-002 observed; DESIGN.md#rule-coverage C1~C2"), and DESIGN.md's Product Authority names the same revision. JOEDESIGN reads `approval_status.py` before designing; a behavior the approved revision does not contain goes back here as re-entry, not into DESIGN.md.

### Projection fidelity check

For each flow and major action represented in the Master or review view:

1. Trace preconditions, actor action, system decision, success, failure, recovery, postcondition, and acceptance IDs back to the approved state/source bindings.
2. Preserve conditional outcomes as conditional. A special offline, stale, normalization, recovery, or invalid-state case must not become the default outcome for every success/failure.
3. If repeated text is deduplicated into a shared clause, keep the clause's exact source/stable-ID identity and state on each consumer when it applies.
4. Check both directions: every material approved branch has a readable destination, and every displayed branch has approved authority.
5. The Master may be comprehensive; the review HTML must remain concise. Do not copy the full action/acceptance corpus into the visual review just to prove completeness.
6. If the environment permits, open the HTML and verify readable text, diagrams, internal navigation, and clipping. If render/click observation is unavailable, record `NOT_VERIFIED`; static file/link checks are not render evidence.

## Candidate preflight

Before asking for approval of a native V2 candidate, run:

```text
python <skill>/scripts/preflight_state_candidate.py CANDIDATE_STATE_JSON [--canonical CANONICAL_STATE_JSON]
```

The command is read-only. It reports exact validation, semantic-readiness, binding, manifest-review-readiness, and approval-stage findings as `joewrks.state-candidate-preflight/1.0`; 2.1.0 adds the FREEZE consistency findings (`stages.freeze_consistency`, `summary.freeze_finding_count`), so a candidate that `open_revision.py --status READY_FOR_REVIEW` would refuse does not pass preflight. A `READY_FOR_REVIEW` / `UNAPPROVED` candidate may pass preflight without fabricating approval; actual approval remains a separate user-authority step.

## Planning projection audit and recovery

Audit materialized planning projections with:

```text
python <skill>/scripts/audit_planning_projections.py AUDIT_INPUT_JSON
```

The input must bind the exact canonical state, an independently hashed approved-scope record, every required projection, its source-identity tokens, and any semantic or render review evidence. Required projection membership comes from the scope record, never a caller downgrade. Unreviewed semantic or render work stays `UNKNOWN` with `findings: null`. A prior receipt may identify unchanged completed projections, but current source, projection, and evidence bytes are always revalidated. Recovery is projection-specific and read-only: the audit names the owner, path, and next action and never edits canonical state, creates approval, or claims that a hash authenticates reviewer authority.

A projection defect is fixed in the projection or its source mapping. Do not change product policy merely to make the projection simpler.

After each approved revision, first refresh the mechanical parts, then run the light read-only check before reporting delivery:

```text
python <skill-directory>/scripts/update_projection.py STATE_JSON --spec MASTER_PLANNING_SPEC.md --review planning-review-core.html [--adopt] --write
```

It regenerates the `<!-- JOEFLOW:IDENTITY -->`, `<!-- JOEFLOW:SOURCE-MAP -->` and (2.1.1, when present) `<!-- JOEFLOW:DELEGATIONS -->` blocks (revision, digests, change counts, earlier approvals, the record ID table, and each value handed to design with what must stay true of it) and, outside them, updates the value after the `Revision:`, `Definition digest:` and `Approval Manifest digest:` labels. `--adopt` wraps an older document's identity lines in a block once. It lists, for each added, changed, superseded or retired record, the hand-written lines that name it; edit those rows yourself. Without `--write` it only shows the diff.

2.1.0: it also rewrites a stale revision number in the title/header area (the lines `projection_check.py` would report as `stale_*_title_revision`), regenerates an optional `<!-- JOEFLOW:APPROVALS:BEGIN -->` / `END` block (one line per approval: revision, time, the user's words from `joeflow-project.json`, the decisions it added or changed), and lists under `restating_lines` the hand-written lines that restate a changed sentence of an added or changed record whether or not they name its ID. That list compares with the previously approved state, found in git history next to `state.json` or given with `--previous-state`; without one it says `NOT_COMPUTED`. A document without that block that keeps one line per approval (`- **승인.** revision N 승인 …`) gets the line for each newly approved revision in the same form, placed by the list's own order. Each `restating_lines` row carries `records_now_say`: the words each record it restates gained since the last approval, to fold into the line. Edit the lines in `records_to_edit_by_hand` and `restating_lines`; the rest is generated. Prose that paraphrases a record is not generated: the tool does not know how the document chose to compress it.

Then open the review HTML and record that it rendered: `python <skill-directory>/scripts/render_check.py STATE_JSON --review planning-review-core.html --method headless --write` (an installed Chrome/Edge renders it and the identity text must be in the rendered page), or, after looking at it in a browser yourself, `--method browser --observed "<what you saw, naming revision N>" [--screenshot PNG] --write`. The receipt (`planning-review-core.html.render.json`, commit it) is bound to the HTML's bytes; any later edit makes it stale.


```text
python <skill-directory>/scripts/projection_check.py STATE_JSON --spec MASTER_PLANNING_SPEC.md --review planning-review-core.html
```

It reports whether each projection names the current revision, definition digest and Approval Manifest digest, which records this revision added (`REQ`, `RULE`, `FLOW`, `SCR`, `STATE`, `DATA`, `INT`, `AC`, `TASK` by default) that the spec never names, which changed records the spec names and must be re-read, and which superseded or retired records the spec still names, and any revision number in a document's title or header area (`<title>`, the HTML header before the first section, the Markdown lines before the first `## `) that differs from the current one (`stale_review_title_revision` / `stale_spec_title_revision`; fix those by hand). It skips ranges (`rev 1→2` counts as 2), earlier-approval wording ("이전 승인 rev N", "previous/prior/since rev N") and, only when N is the state's last approved revision, a sentence saying so ("마지막 승인은 revision N", "마지막으로 승인된 것은 revision N", "revision N만 승인됨", "last approved: rev N", "rev N is the latest approved"); a bare "승인 revision N", "Approved: rev N" or "revision N (approved)" is still read as a title unless the same line (in HTML, the same block element) also carries the first 8 or more hex characters of that approval's `manifest_digest` from `approval_history` (`` > 승인: revision N (`dd1e837b…`) ``), does not also name the current revision, and is not the document's name line itself (`<title>`, `<h1>`, a Markdown `# ` heading are always read as the name). If a finding points at a true sentence about another revision, leave the sentence and report a checker false positive. `--draft` prints the identity lines and the current text of every added or changed record; condense it into the projection rather than pasting it. It does not replace the full audit above and does not judge meaning.

2.1.0: it also reports `stale_approval_claims` (a body sentence that still calls an approved revision pending, e.g. "revision N 승인 대기" after rev N was approved), `render` (`VERIFIED` only when a `render_check.py` receipt matches the current HTML bytes and revision, else `NOT_VERIFIED` with the reason), `checks_performed` and `not_checked`. `delivery_complete` is true only when `ok` is true and the render is `VERIFIED`; the exit code is 0 then, 1 when `ok` is false, and 3 when only the render is missing. Report planning delivery complete only on `delivery_complete: true`; otherwise report the `NOT_VERIFIED` reason.

Compile only from a valid approved V2 state and a `joewrks.handoff-definition/2.1` handoff definition:

```text
python <skill-directory>/scripts/compile_downstream_v2.py STATE_JSON HANDOFF_DEFINITION_JSON
```

The wrapper resolves its own installed roots, produces `joewrks.action-conformance/2.1`, and does not write Product Definition authority. A `SEMANTIC_AUTHORITY_GAP` produces affected-scope re-entry rather than a contract with invented meaning.

The current downstream identity is `joewrks.action-conformance/2.1`. Historical `joewrks.action-conformance/2.0` and `joewrks.action-conformance/1.0` remain readable, auditable compatibility artifacts and are not the default current compilation route.

## VERIFY — audit exact dependencies and review only legitimate qualitative meaning

Audit a compiled contract against current Product Definition state:

```text
python <skill-directory>/scripts/audit_downstream_v2.py CONTRACT_JSON STATE_JSON
```

If the valid contract contains legitimate `REVIEW_REQUIRED` obligations, build the exact review package:

```text
python <skill-directory>/scripts/build_semantic_review_v2.py CONTRACT_JSON
```

The semantic-review identity is `joewrks.semantic-review/2.1`, and its reliability remains `NOT_MEASURED`. Do not invoke it when no `REVIEW_REQUIRED` obligations exist. Review output is assurance evidence; it never creates or rewrites product authority.

For a current 2.1 contract, materialize `joewrks.runtime-conformance-plan/1.0`. Before any 2.1 runtime admission, validate each raw record as frozen `joewrks.downstream.execution/1.0` evidence; retain that transport unchanged. Bind the admitted records to the plan and source contract as `joewrks.runtime-evidence-bundle/1.0`. The M6 runtime verifier/report emits the separately frozen `joewrks.runtime-conformance-report/1.0` implementation-conformance evidence; it is read-only and never changes Product Definition authority.

Verify actual execution evidence against the compiled contract with the installed runtime verifier:

```text
python <skill-directory>/scripts/verify_runtime_v21.py CONTRACT_JSON RUNTIME_PLAN_JSON RUNTIME_EVIDENCE_BUNDLE_JSON [REVIEW_PACKAGE_JSON REVIEW_OUTPUT_JSON]
```

Runtime non-conformance is not automatically a Product Definition gap. Route it by inspecting whether exact authority is already clear.

## Re-enter only the affected scope

Use the installed [reentry workflow](reentry-workflow-v0.2.0.md) before changing Product Definition. A re-entry artifact and its `candidate_unknown` are a read-only proposal or evidence, never canonical authority and never an automatic state mutation.

- Read provenance from the actual event shape. When `source_contract_hash` is non-null, resolve the exact matching action contract and inspect its `source_seed_inventory` and `scope_commitments`; when it is null, inspect the exact pre-contract handoff definition plus affected current state authority and evidence.
- If Product Definition authority and local contract dependencies are exact, a runtime mismatch is an implementation bug: correct the implementation without inventing a product decision or automatically changing revision or approval.
- If inspection confirms a real semantic authority gap or ambiguity, return to DISCOVER/CLOSE for the affected scope: inspect and resolve exact evidence first; assess Materiality and decision authority; prepare a complete V2 unknown record off-state; then, as one canonical mutation, increment `definition_revision`, move to a truthful non-`CLOSED` state, set approval to `UNAPPROVED`, stale affected authority and downstream dependencies, and register the complete unknown under the new revision. Reconcile affected Grill and authority bindings and repeat the Approval step.
- `candidate_unknown` wording must never be copied directly or verbatim. Any later canonical unknown or user question is independently authored from inspected evidence and ordinary V2 semantics.
- For `OUT_OF_SCOPE_REQUEST`, scope resolution comes first. An implementation request does not make behavior part of approved scope, even provisionally or temporarily.

An unrelated scope whose exact authority commitments remain current may continue. Final acceptance must still use the current approved definition.

### Visual refinements (2.1.0)

Reacting to a finished screen ("make the title smaller on phones", "move this button left") is a product change, but it does not need a hand-assembled revision. Record each with one command in the open revision's patch:

```text
python <skill-directory>/scripts/new_records.py --state STATE --patch PATCH refine --surface SURF-001 [--surface SURF-004] \
  --question "<the choice as shown>" --chosen "OPT-A=<statement>|<consequence>" --alternative "OPT-B=<statement>|<consequence>" \
  --words "<the user's words>" [--agent-default "LABEL=STATEMENT" ...] [--edit "RULE-003::<old text>=><new text>" ...] [--bind CELL]
```

It writes the RESOLVED question, a `USER_DECISION` of `decision_type` `VISUAL_REFINEMENT`, the surfaces' `decision_refs`, its own coverage binding (`auto_bound`: the Core boundary cell of the requirement whose coverage cites an edited record; with no edited record, the one of the surface's requirements whose text shares the most words with the refinement, reported with `ambiguous: true` and the `alternatives` when the surface stands on more than one: check it, and `--bind` to choose instead), and each `--edit` (text that must occur once in that record). It refuses money/state parameters, risk flags and costly-to-reverse changes: those go through `question` and `resolve`. Several `refine` runs in one patch are one revision, approved once; `check_approval.py` lists them as `visual_refinements`. Code written for them before that approval is recorded with `mark_code_ahead.py`.
