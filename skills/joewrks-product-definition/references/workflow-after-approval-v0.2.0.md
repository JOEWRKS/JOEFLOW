# Product Definition workflow after approval — State 0.2.0

Continues [workflow-v0.2.0.md](workflow-v0.2.0.md), which covers DISCOVER to APPROVE.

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
