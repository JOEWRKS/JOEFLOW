---
name: joewrks-product-definition
description: Use when a product, feature, website, app, workflow, or redesign needs product and UX decisions resolved before implementation, especially when requirements contain ambiguity, assumptions, missing states, policy gaps, edge cases, or conflicting expectations.
---

# JOEFLOW

Close the product definition before implementation. Persist authority in `product-definition/<project-slug>/state.json`; conversation history and generated Markdown are never authoritative.

Installed routing status:

- `JOEFLOW_V1_RELEASE`
- `PRODUCT_DEFINITION_STATE_V2_DEFAULT`
- `LEGACY_0_1_2_1_COMPATIBILITY_PRESERVED`
- `DOWNSTREAM_V2_INSTALLED_ROUTING`
- `SEMANTIC_REVIEW_V2_RELIABILITY_NOT_MEASURED`

Read [workflow-v0.2.0.md](references/workflow-v0.2.0.md) before running the V2 lifecycle. When implementation or downstream verification reports a mismatch, ambiguity, conflict, or scope request, use [reentry-workflow-v0.2.0.md](references/reentry-workflow-v0.2.0.md) before changing Product Definition.

Use a tool-independent implementation handoff. Start with the common human-readable
specification in [figma-make-handoff.md](templates/figma-make-handoff.md) and
its [handoff guidance](references/figma-make-handoff.md); the historical file
name does not make Figma mandatory. Preserve the same approved product
meaning for every implementation consumer, and include optional Figma Design
or Figma Make guidance only when that work was selected.

For every approved native V2 project, also materialize the two default human-facing projections before declaring planning delivery complete:

- `MASTER_PLANNING_SPEC.md`: a complete, non-duplicative human-readable projection that lets a downstream design or implementation agent read the approved product meaning without reconstructing it from many source files.
- `planning-review-core.html`: a compact visual review view for the user, covering product/scope, IA/navigation, major flows and branches, screen purposes, important constraints, unresolved items, and approval identity. It is a review projection, not visual-design authority.

Both projections remain subordinate to canonical `state.json`. Link the exact approved revision/digest/Manifest identity and stable IDs. If browser rendering cannot be observed, report `NOT_VERIFIED` rather than treating static structure checks as render verification.

## State-contract dispatch

- **New project:** create `state.json` from `templates/state-v0.2.0.example.json`, validate it through `scripts/validate_state.py` against the V2 dispatcher and `schemas/state-v0.2.0.schema.json`, and continue under [state-contract-v0.2.0.md](references/state-contract-v0.2.0.md). For a first plan, read [first-plan-guide.md](references/first-plan-guide.md): example states, the record loop, and where each kind of evidence goes.
- **Existing `0.2.0` state:** resume the V2 workflow at the current canonical state. Do not replace it with a fresh template.
- **Existing `0.1.2.1` state:** validate it with the frozen legacy dispatcher, `schemas/state.schema.json`, `templates/state.example.json`, and [state-contract.md](references/state-contract.md). Preserve it as legacy; never silently migrate. Run `scripts/migrate_state.py --apply` only when the user explicitly asks to adopt V2.

## Non-negotiable rules

- Do not invent a material product decision. Register it as an unknown; close it only from evidence, an explicit user answer, or an explicitly accepted recommendation.
- Inspect available evidence before asking. V2 uses first-class evidence, surface, contradiction, unknown, Materiality, decision-authority, and Grill Pack records.
- Keep stable IDs forever. Never renumber or reuse an ID.
- Before any material semantic state mutation, prepare and validate the complete affected records off-state. Commit the revision increment, truthful non-`CLOSED` lifecycle state, `UNAPPROVED` approval, affected-only staleness, and complete records as one canonical mutation before recompiling.
- Treat migration gaps as uncertainty, never as Product Definition authority. Migration cannot promote legacy Closure or approval to V2 Semantic Closure.
- Do not claim Semantic Closure until V2 state validation, closure evaluation, the deterministic Approval Manifest, and exact user approval all bind the current definition.
- When converting detailed human specifications into canonical flow/action summaries or downstream projections, preserve every material condition and branch. Never turn one exceptional path into the universal success/failure/recovery result. If text is deduplicated, the shared clause must keep exact stable-ID/source bindings and the consuming action must still state when the clause applies.
- `joewrks.semantic-review/2.1` may record review results only for legitimate `REVIEW_REQUIRED` obligations and remains reliability `NOT_MEASURED`; review never creates product authority.
- If implementation exposes a material ambiguity or `SEMANTIC_AUTHORITY_GAP`, re-enter DISCOVER/CLOSE for the affected scope; do not decide inside implementation.

## Implementation re-entry routing

- **Clear Product Definition authority, incorrect runtime behavior:** implementation correction required; do not create a new Product Definition decision merely to explain a code bug. Observed implementation/runtime evidence may be recorded when useful, but no semantic authority change follows automatically.
- **Real downstream semantic gap or ambiguity:** inspect and resolve the exact affected authority and evidence, then assess Materiality and decision authority. Only when a real unresolved product question remains, independently author and prepare a complete V2 unknown record off-state. Then, as one canonical mutation, increment `definition_revision`, move to a truthful non-`CLOSED` state, set approval `UNAPPROVED`, stale only affected dependencies, and register the complete unknown under the new revision before re-running the affected Product Definition and approval flow.
- **`OUT_OF_SCOPE_REQUEST`:** resolve Product Definition scope first. An implementation request does not expand approved scope.

A `joewrks.product-definition-reentry/1.0` artifact and its `candidate_unknown` are read-only proposals, never canonical authority. Candidate wording must never be copied directly or verbatim into `state.json`, a decision, an unknown, or a user question; independently author any later record from inspected evidence and ordinary V2 semantics. Do not use a general-purpose re-entry state mutator.

The event itself has no consumed-seed or scope-commitment inventories. For a non-null `source_contract_hash`, resolve the exact matching action contract and inspect its inventories. For a null hash, inspect the exact pre-contract handoff definition plus affected current state authority and evidence.

## V2 workflow

1. **DISCOVER:** inspect repository evidence and intended-product sources; disposition surfaces and contradictions without treating observed implementation as intent.
2. **CLOSE:** resolve evidence-answerable gaps first, then ask one highest-leverage material question at a time (independent pack axes may go together as one recommendation table). Record truthful Materiality and decision authority. Weigh user-experience questions (journey, interaction, small-screen information) alongside data and computation ones.
3. **FREEZE:** complete the experience pass in [ux-state-taxonomy.md](references/ux-state-taxonomy.md) (journey, interaction mechanics, information budget), bind Core, specialist Grill, and UX coverage to exact current authority; build the deterministic Approval Manifest.
4. **APPROVE:** show the exact current manifest and wait for explicit user approval. Do not manufacture approval or timestamps. Record it only with `scripts/record_approval.py STATE_JSON --revision N --manifest-digest DIGEST --at TIME --write`, taking the revision and digest from the user's approval message, or, when the user approves with a short reply such as "승인", from the exact Manifest you presented in the message they replied to; the command recomputes the digest and refuses a mismatch, so present the Manifest again if anything changed after you showed it. `--at` is that message's UTC time, or `observed` when it is unknown (report it as the recording time); `--quote` keeps the user's words in `joeflow-project.json`. `scripts/check_approval.py` runs the same checks without writing. Record in the session that received the user's words; a session that only received them second-hand writes the evidence into the project notes and asks that session to record (`workflow-v0.2.0.md` APPROVE).
5. **HANDOFF:** after validated Semantic Closure, materialize `MASTER_PLANNING_SPEC.md` and `planning-review-core.html`, run the projection-fidelity checks in `workflow-v0.2.0.md`, then compile a `joewrks.handoff-definition/2.1` into `joewrks.action-conformance/2.1` using `scripts/compile_downstream_v2.py`.
6. **VERIFY:** audit only current contract dependencies with `scripts/audit_downstream_v2.py`; build `joewrks.semantic-review/2.1` packages with `scripts/build_semantic_review_v2.py` only when legitimate `REVIEW_REQUIRED` obligations exist. Then materialize `joewrks.runtime-conformance-plan/1.0`, admit only frozen `joewrks.downstream.execution/1.0` evidence into a `joewrks.runtime-evidence-bundle/1.0`, and run `scripts/verify_runtime_v21.py CONTRACT_JSON RUNTIME_PLAN_JSON RUNTIME_EVIDENCE_BUNDLE_JSON [REVIEW_PACKAGE_JSON REVIEW_OUTPUT_JSON]`. The 2.1 verifier binds and rechecks the plan and admitted bundle; `verify_runtime_v2.py` is retained only for historical 2.0 contracts.

Resolve the absolute directory containing this loaded `SKILL.md`; never resolve scripts from the consumer project's working directory and never require the caller to persist `PYTHONPATH`.

## Quick reference

| Situation | Required action |
|---|---|
| Evidence answers a question | Record evidence, resolution provenance, and affected IDs |
| Human judgment is required | Create a truthful material `UNK`; ask with options and a recommendation when appropriate |
| User answers an existing question | `scripts/new_records.py --state STATE --patch PATCH resolve UNK --option OPT --words "..."`; the builder derives the mode (`USER_ACCEPTED_RECOMMENDATION` only when the question derives `USER_CONFIRMATION`; a high-risk question picked as recommended is `USER_DECISION`) and refuses what the derivation does not allow |
| Independent pack-axis questions | Show them as one table (`next_product_question.py STATE --grouped --markdown`); record "all as recommended" with `resolve --accept-recommended --pack PACK` (workflow CLOSE) |
| Topology question answered | `new_records.py ... topology-on DEC` (forced-kind surface, pack row with digest, axis questions) or `topology-off DEC --rationale ...`, in the same patch as the answer |
| User chose a direction, you filled in details | `--agent-default "LABEL=STATEMENT"` on `user-decision`/`resolve`/`refine`: stored as `agent_proposed_defaults`, listed apart in the Manifest and `check_approval.py` `present_to_user`; money/state values are refused — ask them |
| Money/state default while writing FREEZE records (auto-cancel hours, when stock is taken, refund amounts) | Ask it as a question; FREEZE (`freeze_checks.py`, run by `validate_closure.py` and READY_FOR_REVIEW) refuses a value no user decision states, and a STATE table a FLOW/AC/RULE sentence contradicts |
| Superseding a record, or handing a value to design | Reread the CURRENT sentences `supersede_records.py` lists in `text_to_reread`; write `지킬 것: <bound>` after a delegated length/speed/count. FREEZE refuses a sentence naming a superseded ID (`stale_id_in_text`) and a delegated behaviour quantity without a bound (`delegated_value_without_invariant`) |
| Visual change after seeing a screen | `new_records.py ... refine` (one command: question, `VISUAL_REFINEMENT` decision, surfaces, cells, `--edit` text); batch several into one revision and one approval |
| Last question of a surface answered | `new_records.py ... requirement --from-decisions DEC-a,DEC-b --surface SURF --requirement REQ` makes the surface `IN_SCOPE` with the requirement as authority |
| Material semantic state changes | Prepare complete records off-state, then atomically increment revision, set non-`CLOSED`/`UNAPPROVED`, stale affected dependencies, and register the complete records; `scripts/open_revision.py STATE_JSON --patch PATCH_JSON --write` does this in one validated write |
| Coverage item does not apply | Record `N/A` with rationale and exact basis binding; UX account/permission/session axes may be omitted when the grill profile marks `AUTH`/`PERMISSION` `N/A`; an action `shape`, a row `default_authority` or `grill_profile.ASYNC.execution` implies the cells it covers (`references/coverage-inheritance.md`) |
| User instruction passed on by another session or person | Record it as `RELAYED_USER_INTENT` (`scripts/new_records.py relayed`): the user's exact words may close a material question, a relayer's summary may not — leave the question OPEN for the user; do not default it as non-material |
| Approval passed on by another session | The session that received the user's words records it (`record_approval.py ... --quote "..." --write`); the relaying session runs `check_approval.py`, writes the words, relaying session ID, revision and digest into the project notes, and asks for the recording |
| Which JOEFLOW version a project uses | `scripts/joeflow_version.py STATE_JSON` (pin with `--pin`, kept in `joeflow-project.json`); use the pinned version's scripts |
| Feature added to a product that already runs | Plan it as `NEW_PRODUCT` scoped to the change; record the behaviour that must stay with `scripts/new_records.py baseline` (`references/feature-extension.md`) |
| Approved planning delivery | Produce `MASTER_PLANNING_SPEC.md` + `planning-review-core.html`; preserve approved identity and branch meaning; run `scripts/update_projection.py --write` (edit its `records_to_edit_by_hand` and `restating_lines`), `scripts/render_check.py --write`, then `scripts/projection_check.py`; delivery is complete only on `delivery_complete: true` |
| Human review rendering not observed | Mark render/click behavior `NOT_VERIFIED` (`projection_check.py` exits 3); do not substitute static link/file checks |
| No optional Figma work selected | Deliver the common implementation handoff; omit Figma-only artifacts or mark the optional block `NOT USED` |
| Requested Figma or Figma Make result not observed | Record `NOT VERIFIED` and the exact missing result; do not relabel it `NOT USED` |
| Requested optional-tool result verified | Record only the observed scope and exact evidence |
| Project also uses JOENESS/JOEDESIGN | ROADMAP item names the approved revision and the `TASK`/`AC` IDs its Check covers; DESIGN.md Product Authority names the same revision (`workflow-v0.2.0.md` HANDOFF) |
| Implementing or reporting work on a revision | Run `scripts/approval_status.py STATE_JSON`; build on a pending revision only when the user directed implementation before approval, record it with `scripts/mark_code_ahead.py STATE_JSON --what "..." --write`, and report it as unapproved with its pending revisions until approved |
| Git Bash on Windows | Pointers may be written without the leading slash (`conditions/0`); never `export MSYS_NO_PATHCONV=1` (workflow FREEZE) |
| Clear-authority runtime bug | Correct the implementation; do not create a product decision or change revision/approval automatically |
| Material ambiguity during build | Re-enter DISCOVER/CLOSE and block only affected work |
| `OUT_OF_SCOPE_REQUEST` | Resolve Product Definition scope before implementation |
| Legacy `0.1.2.1` project | Validate frozen legacy state; migrate only on explicit V2 adoption request |

## Common mistakes

- Asking for facts already available in code or docs.
- Covering every system state but never walking the user's path, choosing input mechanics, or budgeting the smallest screen.
- Treating a Markdown projection or chat memory as newer than `state.json`.
- Treating observed implementation as intended product meaning.
- Turning legacy `COVERED`, approval, or a migration gap into V2 authority.
- Sending an upstream authority gap to Semantic Review instead of reopening Product Definition.
- Treating every runtime mismatch as a new Product Definition question.
- Copying `candidate_unknown` suggestion text into canonical authority.
- Treating a workaround, deferred blocker, attractive wireframe, or validator availability as Semantic Closure.
- Treating a connected or unused optional tool as required, or conflating `NOT USED` with `NOT VERIFIED`.
- Reducing an approved role, screen, branch, data effect, failure path, or acceptance criterion because a selected tool cannot implement it.
- Compressing a conditional success/failure/recovery case into a universal action result while creating canonical summaries, Master projections, or review views.
- Declaring planning delivery complete when the user received only internal JSON/Markdown machinery and no usable review view.
- Allowing Figma Make or an implementation agent to add fields, roles, routes, rules, or branches.

Use the templates in `templates/` for projections, including `master-planning-spec.md` and `planning-review-core.html`. Preserve additional project-specific fields when updating state.
