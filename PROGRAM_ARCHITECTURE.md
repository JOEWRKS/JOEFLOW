# JOEFLOW 프로그램 구조

## 1. 핵심 요약

- 프로그램 이름: **JOEFLOW**
- 적용 범위: Product Definition, downstream conformance, semantic review, evaluation 도구의 통합 운영
- 런타임 skill/package ID: **`joewrks-product-definition`** 유지
- 런타임 ID rename: 미수행

| 항목 | 값 |
| --- | --- |
| 프로그램 이름 | `JOEFLOW` |
| 프로그램 릴리스 | `v2.2.0` |
| 저장소 | `JOEWRKS/JOEFLOW` |
| 런타임 skill/package ID | `joewrks-product-definition` |
| canonical Product Definition authority | `product-definition/<project-slug>/state.json` |
| 가벼운 길의 기준 문서(새 기획 기본) | `product-definition/<project-slug>/PLAN.md` |
| 현재 Product Definition 상태 계약 | `0.2.0` |
| 현재 downstream authority 계약 | `joewrks.action-conformance/2.1` |
| 현재 semantic-review 경계 | `joewrks.semantic-review/2.1` / reliability `NOT_MEASURED` |
| repaired v0.4.3 calibration input | `748254d6def81080a2fd2736115a3ab5e0bde5a3` |
| v0.4.3 environment-blocked disposition | `6a0674c5d00a40790afef78cfa19494314b894e3` |

설치된 routing marker:

```text
PRODUCT_DEFINITION_STATE_V2_DEFAULT
LEGACY_0_1_2_1_COMPATIBILITY_PRESERVED
DOWNSTREAM_V2_INSTALLED_ROUTING
SEMANTIC_REVIEW_V2_RELIABILITY_NOT_MEASURED
```

- 현재 Product Definition 상태 계약: `0.2.0`
- 현재 V2 downstream authority 계약: `joewrks.action-conformance/2.1`
- 현재 V2 semantic-review 경계: `joewrks.semantic-review/2.1` / reliability `NOT_MEASURED`
- 과거 호환성: 상태 `0.1.2.1`, `joewrks.action-conformance/1.0`, `joewrks.semantic-review/1.0`, v0.4.3 evidence
- 계약 버전: 상호 독립 관리
- 이 기준선의 전체 프로그램 릴리스: `v2.2.0`

## 2. 설계 목적

- 구현 전 중요한 제품·UX 모호성 해소
- 확정 결정을 명시적 authority로 보존
- 승인 내용을 downstream 구현 의무로 컴파일
- 구현 의미 drift 탐지
- semantic interpretation의 반복 신뢰 가능성 평가
- 운영 구조: 결정 확정·구현 인계·검증의 단계별 체계

비대체 범위:

- 사용자 승인
- 실제 제품 구현
- Product Definition authority를 대신하는 review 결과

## 3. 주요 기능

```text
JOEFLOW
│
├─ 1. Product Definition Core
│  ├─ state contract 0.2.0 (installed default)
│  ├─ evidence discovery
│  ├─ Product Surface + Evidence + Contradictions
│  ├─ unknown / Materiality / decision authority
│  ├─ canonical state.json authority
│  ├─ requirements / rules / data / flows / screens / states
│  ├─ Core + specialist Grill coverage bindings
│  ├─ Approval Manifest + definition digest
│  └─ deterministic Semantic Closure Gate
│
├─ 2. Downstream Conformance
│  ├─ joewrks.handoff-definition/2.1 → joewrks.action-conformance/2.1
│  ├─ exact M4 source seeds + scope commitments
│  ├─ DIRECT_AUTHORITY / MACHINE_DERIVED / REVIEW_REQUIRED
│  ├─ hard SEMANTIC_AUTHORITY_GAP re-entry
│  ├─ implementation / Figma handoff obligations
│  └─ dependency-scoped audit
│
├─ 3. Semantic Review
│  ├─ joewrks.semantic-review/2.1 only for REVIEW_REQUIRED obligations
│  ├─ only legitimate REVIEW_REQUIRED obligations
│  ├─ exact obligation/value binding
│  ├─ assurance, never Product Definition authority
│  └─ reliability NOT_MEASURED
│
└─ 4. Evaluation & Calibration Harness
   ├─ behavioral / dogfood evaluations
   ├─ official calibration controller
   ├─ calibration control plane
   ├─ frozen raw-output evidence
   ├─ disagreement / reliability metrics
   └─ isolated reviewer execution boundary
```

과거 State `0.1.2.1`, downstream v1, semantic-review/1.0, frozen execution transport, v0.4.3 evidence의 원래 identity 유지. 설치된 V2 기본값과 구분되는 compatibility boundary로 유지.

### Product Definition Core

- 불완전한 제품 요청을 검토 가능한 명시적 authority로 전환
- 중요한 제품 결정의 묵시적 생성 금지
- 미결정 사항의 unknown 등록
- 명시적 답변의 decision 기록
- 중요 변경의 requirement·flow·screen·state·rule·acceptance criterion·implementation mapping 전파
- canonical authority: `product-definition/<project-slug>/state.json`
- Markdown PRD·plan·wireflow·handoff·summary: state의 projection으로만 사용

현재 core lifecycle:

```text
DISCOVER
→ CLOSE
→ FREEZE
→ APPROVE
→ HANDOFF
→ VERIFY
```

Semantic Closure 필수 조건:

- deterministic validation
- 정확한 coverage-to-authority binding
- 일치하는 Approval Manifest와 definition digest
- 현재 definition revision에 대한 명시적 승인
- 구현 완료 주장 금지

### Downstream Conformance

- Product Definition Closure 이후 승인된 canonical clause를 실행 가능한 downstream obligation으로 컴파일
- 현재 V2 handoff contract: `joewrks.action-conformance/2.1`
- exact M4 coverage binding의 source seed 재사용
- consumed seed와 authority scope identity 고정
- semantic authority gap이 0인 handoff만 materialize
- Product authority와 implementation behavior 분리
- Direct authority와 closed deterministic derivation 분리
- Legitimate qualitative review와 upstream authority gap 분리
- Global definition state와 dependency-local contract validity 분리
- consumer working directory와 무관한 installed wrapper 실행
- persistent `PYTHONPATH` 요구 없음
- Product Definition authority에 대한 read-only 유지
- 과거 `joewrks.action-conformance/1.0`의 frozen·reproducible contract 유지

### Semantic Review

- Structured Product Definition authority 또는 closed derivation으로 안전하게 표현할 수 없는 downstream field만 대상
- Responsibility profile이 허용한 field만 `REVIEW_REQUIRED` 유지
- V2 sidecar: `joewrks.semantic-review/2.1`
- Exact action contract·source obligation·proposed value hash·responsibility rule binding
- Review output: assurance evidence 및 read-only affected-scope re-entry 가능
- Product Definition 또는 action contract 수정 금지
- semantic-review/2.1 reliability: `NOT_MEASURED`
- v0.4.3 calibration disposition 또는 semantic-review/1.0 reliability claim 상속 금지
- 과거 `joewrks.semantic-review/1.0`, **26 action + 12 lifecycle = 38** responsibility rule, v0.4.3 evidence의 frozen compatibility 유지

Terminal review outcome:

```text
APPROVED
REJECTED_CANDIDATE
RUBRIC_ERROR
INPUT_PACKAGE_ERROR
```

- Reliability gate: conjunctive
- Majority vote escape hatch: 없음

### Evaluation & Calibration Harness

- Fresh execution에서의 일관성 측정
- Deterministic unit test 통과와의 분리
- Behavioral A/B evaluation
- End-to-end dogfood
- Downstream-conformance experiment
- Semantic-review golden calibration
- Official calibration controller
- Raw-output freeze 및 evidence binding
- Reliability statistic 및 disagreement classification
- Valid real calibration: reviewer context가 assigned package·run envelope·invocation wrapper만 접근 가능한 환경 필요
- Isolation enforcement: reviewer instruction이 아닌 execution environment 책임

## 4. 사용 방법

### 설치·시작

- 설치 절차와 최초 요청: [README 사용 방법](README.md#4-사용-방법) 기준
- canonical authority 생성·재개: `product-definition/<project-slug>/state.json` 기준
- 적용 계약 선택: state version과 현재 lifecycle 기준
- 과거 계약의 자동 migration 금지

### End-to-end authority flow

```text
Vague idea / evidence
        ↓
Product Definition Core
        ↓
canonical state.json
        ↓
Semantic Closure + exact approval
        ↓
Downstream V2 compiler
        ↓
handoff-definition/2.1 → action-conformance/2.1 contract
        ↓
Implementation / Figma Make
        ↓
dependency audit + implementation evidence
        ↓
semantic-review/2.1 for legitimate REVIEW_REQUIRED fields
        ↓
re-entry for affected authority gaps or ambiguity
```

- 구현 중 발견된 중요 모호성: downstream 묵시 결정 금지, Product Definition 재진입

### Repository mapping

```text
skills/joewrks-product-definition/   # the only folder agents read at run time
├─ SKILL.md                         # Product Definition entrypoint
├─ VERSION                          # program version (equals the root VERSION)
├─ agents/                          # agent metadata (openai.yaml)
├─ references/                      # authority and workflow rules
├─ schemas/                         # canonical schemas
├─ templates/                       # generated projection templates
├─ scripts/                         # validators, record/revision/approval CLIs, projection tools
├─ downstream_v21/                  # current handoff-definition/2.1 and semantic-review/2.1 authority
├─ downstream_v2/                   # frozen action-conformance/2.0 authority
├─ integration_v2/                  # M6 runtime verifier/report outside frozen packages
├─ reviewer_runner/                 # isolated semantic-review runner and evidence
└─ downstream/                      # historical v1 compatibility, adapters, v0.4.3 semantic_review core

product-definition/                 # dogfood authority (frozen path)
docs/                               # QUICKSTART, regression environment, design specs/plans
evals/                              # run records; dated folders per release, archive/ for unreferenced records
├─ semantic-review-v0.4.3/          # frozen (tree hash test, audit FROZEN_PATHS)
├─ core-semantic-closure-v2-m6/     # frozen (audit FROZEN_PATHS)
├─ joeflow-u1-personal-install/     # personal Codex overlay receipt
├─ v2-release-20261119/             # 2.0.0 record and personal overlay installer
├─ v2-tests-20261119/               # 2.0.0 test reports, 2.0.1 record and personal overlay installer
├─ v2.0.2-tests-20261126/           # 2.0.2 replay, walk-through and before/after message records
├─ atelier-postmortem-20261213/     # 2.1.0 postmortem-defect record and behaviour trial
├─ v2.1.0-release-20261220/         # 2.1.0 release notes and personal overlay installer
├─ v2.1.1-release-20261221/         # 2.1.1 release notes and personal overlay installer
├─ v2.1.2-release-20261223/         # 2.1.2 release notes and personal overlay installer
└─ v2.2.0-release-20261225/         # 2.2.0 release notes and light-route trial summary
tests/                              # unittest suite and fixtures
```

## 5. 도구 간 연결

- JOENESS: 작업 순서·진행 상태·완료 근거 관리
- JOEFLOW: 요구사항·규칙·예외·완료 기준 확정
- JOEDESIGN: 화면 제작·시각 기준 수립·디자인 검수
- Implementation/Figma Make: 승인된 downstream obligation 소비
- Semantic Review: legitimate `REVIEW_REQUIRED` field의 assurance
- Evaluation Harness: fresh execution의 일관성·신뢰성 측정

버전 진행 기록:

- **v0.1.x** — deterministic Product Definition authority, state contract, Closure Gate
- **v0.2** — behavioral interrogation refinement와 A/B evaluation
- **v0.3.x** — end-to-end dogfood, Figma/Figma Make handoff, drift auditing
- **v0.4 / v0.4.1.x** — cross-domain downstream conformance와 executable action-contract authority
- **v0.4.2** — fresh downstream-contract efficacy experiment, review-construction instability로 paired result 전 중단
- **v0.4.3** — deterministic semantic-review contract, responsibility model, reliability gate, calibration controller, control-plane hardening
- **v1.0.0** — native State 0.2.0 lifecycle, downstream 2.1 handoff, dogfood-proven human delivery output, conditional-branch preservation rule
- **v1.1.0** — unified JOE tool handoff language, candidate/preflight 및 projection check, UTF-8 manifest output, reproducible Windows regression preparation; frozen contract identity 변경 없음
- **v1.2.0** — experience pass, UTF-8 CLI 출력, 승인 기록·승인 현황, 오류 허용 값 힌트, 패치 기반 revision 개정·대체 연쇄·레코드 작성 CLI; frozen contract identity 변경 없음
- **v1.3.0** — 계정 없는 앱의 UX 축 상속(grill profile `AUTH`·`PERMISSION` N/A이면 계정·권한·세션 UX 축 생략 가능); 바인딩 계약 identity·State 0.2.0 변경 없음, 보호된 `authority_binding_v2.py` 고정 해시 갱신
- **v1.4.0** — U2 기획 보강: 기획서·검토 화면 식별·출처 블록 갱신 도구, OPEN 동안 coverage 행 유예, 담당자 기본값 대체, 관찰 사실 추천 근거, 빠진 coverage 행 초안(`draft_freeze.py --shape`), 행동 `shape`(실측 모양 표 v2)·행 `default_authority`로 확정 칸 상속과 손실 없는 압축(`compact_coverage.py`); State 0.2.0·바인딩 계약 identity 변경 없음, 보호된 `authority_binding_v2.py`·`approval_v2.py` 고정 해시 갱신
- **v1.5.0** — 기존 제품에 기능 추가(`feature-extension.md`, `new_records.py baseline`: 유지할 기존 동작을 기준선 요구사항으로), ASYNC 로컬 실행 프로필(`grill_profile.ASYNC.execution`으로 ASYNC 행 축 생략); State 0.2.0·바인딩 계약 identity 변경 없음, 보호된 `authority_binding_v2.py`·`approval_v2.py` 고정 해시 갱신
- **v1.7.0** — 오목 실사용 마찰 보강: 선택지·추천 오류가 칸·값을 말하고 예약어·추천 근거 누락을 `new_records.py`가 미리 거절, 읽기 전용 `check_approval.py`, 승인 원문·전달 경로와 판 고정을 state 밖 `joeflow-project.json`에 기록(`record_approval.py --quote|--relayed-from`, `joeflow_version.py`), READY_FOR_REVIEW 쓰기 전 semantic readiness 확인; State 0.2.0·고정 모듈·바인딩 계약 변경 없음
- **v1.7.1** — `projection_check.py`가 투영 문서(검토 화면·기획서)의 제목·머리 영역에 적힌 낡은 revision을 `stale_review_title_revision`·`stale_spec_title_revision`으로 검출(본문 변경 이력·범위 표기·"이전 승인" 언급은 제외); State 0.2.0·고정 모듈·바인딩 계약 변경 없음
- **v1.7.2** — `projection_check.py` 제목 검사의 오탐 수정: 머리 영역에서 마지막 승인 revision을 사실대로 적은 문장(마지막/최근/현재 승인된 revision N, last/latest approved N)은 숫자가 state의 마지막 승인 revision과 같을 때 건너뛰고, finding의 next_action에 사실 문장은 고치지 말고 오탐으로 보고하라는 안전 문장 추가; State 0.2.0·고정 모듈·바인딩 계약 변경 없음
- **v1.7.3** — `projection_check.py` 제목 검사의 오탐 수정 2: 머리 영역의 꾸밈말 없는 승인 표기(`승인: revision N (digest)`)가 마지막 승인 revision과 그 승인의 `manifest_digest` 앞 8자 이상을 같은 줄(HTML은 같은 블록 요소)에 적고 현재 revision을 함께 적지 않으면 사실로 보아 건너뜀. `<title>`·`<h1>`·Markdown `# ` 이름 줄은 digest가 있어도 이름으로 읽어 지적 유지; `next_action`·출력 모양 변경 없음
- **v2.0.0** — 저장소 정리(무참조 기록 16개 보관 이동, 1개 삭제, 홈 경로 가림), `SECURITY.md`, `docs/QUICKSTART.md`, README 축약; 스킬 폴더는 `VERSION` 한 파일 외에 1.7.3과 바이트 동일, State 0.2.0·고정 모듈·바인딩 계약 변경 없음
- **v2.0.1** (후보) — 2.0.0 시험 결함 수정: 빈 템플릿에서 시작한 첫 기획이 `open_revision.py --status READY_FOR_REVIEW`에서 discovery baseline을 세워 state.json 손수정 없이 검토에 도달, `new_records.py question`의 `--evidence` 선택화, first-plan-guide·QUICKSTART·README 설치 블록 보완; State 0.2.0·고정 모듈·바인딩 계약 변경 없음
- **v2.0.2** — ATELIER 실사용 마찰 A·B·C·D·G: 기존 질문 닫기(`resolve`, 묶음 수락, `--grouped`), 토폴로지 생애주기(OPEN 템플릿, `topology-on/-off`, `grill_profile` 패치 키), 빌더·검증기 파생 통일(`decision_policy.py`), 표면 닫기(`requirement --from-decisions`), 실제 조건을 말하는 오류 문구; State 0.2.0·보호 모듈·바인딩 계약 변경 없음
- **v2.2.0** — 새 기획의 기본을 가벼운 길로: `SKILL.md` 한 페이지, `PLAN.md` 하나, `check_light_plan.py`. 전체 길은 `references/full-route.md`와 둘로 나눈 워크플로로 이동, 맡긴 결정의 기록 보강; State 0.2.0·바인딩 계약·고정 모듈 변경 없음.
- **v2.1.2** — 위험하거나 확신이 높지 않은 질문을 추천안 수락으로 적은 기록을 새 리비전과 승인에서 거부(`acceptance_needs_user_decision`), 옛 기록을 한 번 남기는 `acceptance_baseline.py`; State 0.2.0·바인딩 계약·고정 모듈 변경 없음.
- **v2.1.1** — 시험 프로젝트 감사 결함 2개: FREEZE `stale_references`(현재 문장이 대체된 ID를 부름, `text_to_reread`), `delegations`(행동 수량을 디자인에 맡기며 지킬 것이 없음), MASTER_PLANNING_SPEC `<!-- JOEFLOW:DELEGATIONS -->` 블록.
- **v2.1.0** — 실제 프로젝트 사후 검토 결함 7개: FREEZE 일관성 검사(`freeze_checks.py`: 상태–흐름 모순, 사용자가 정하지 않은 돈·상태 기본값), 결정의 `agent_proposed_defaults`, `user-decision --state` 표면 연결, Git Bash 경로 복구, 투영 갱신(`restating_lines`, 승인 이력 줄, `render_check.py`), `refine`, 증명하지 않는 것의 출력; State 0.2.0·바인딩 계약 identity 변경 없음, 보호 코어(스키마·`state_validation_v2.py`·`approval_v2.py`) 고정 해시 갱신
- **v1.6.0** — 전달된 사용자 의도 근거 종류 `RELAYED_USER_INTENT`: 사용자 원문 그대로(`DIRECT`)만 직접 확인과 같고, 전달자의 요약은 material 질문을 닫거나 담당자 기본값의 근거가 될 수 없음(`relayed_intent_cannot_close`·`relayed_intent_needs_user`), `new_records.py relayed`; State 0.2.0·바인딩 계약 identity 변경 없음, 보호된 `state_validation_v2.py`·스키마 enum 고정 해시 갱신

## 6. 한계

### Historical v0.4.3 calibration boundary

| 경계 | 상태 |
| --- | --- |
| v0.4.3 specification | `VERIFIED` |
| semantic-review implementation | `VERIFIED` |
| calibration control plane | `VERIFIED_AFTER_RUN_01_REPAIR` |
| Run-01 | `INVALID / CONTROL_PLANE_DEFECT` |
| valid real calibration runs | `0` |
| real reviewer reliability | `NOT_MEASURED` |
| calibration PASS | `NOT_CLAIMED` |
| calibration FAIL | `NOT_CLAIMED` |
| current blocker | `MANIFEST_ONLY_ISOLATION_UNAVAILABLE` |
| v0.4.4 | `BLOCKED_ON_VALID_V043_RELIABILITY_CALIBRATION` |

- Frozen historical status: calibration PASS보다 좁은 범위
- Current V2 contract identity의 정의로 사용 금지
- Capability probe 결과: 현재 collaboration/Codex 환경에서 repository-side Run-01 evidence 접근 가능
- Package-only reviewer isolation의 사실상 증명 불가
- 환경 제한으로부터 semantic defect 또는 rubric defect 추론 금지

### Historical calibration execution boundary

- 다음 valid real calibration의 선행 조건: isolated reviewer runner proof
- Fresh reviewer context 허용 범위: assigned package와 envelope
- Fresh reviewer context 금지 범위: repository, Run-01 evidence, golden answer, seed oracle, prior output, sibling package
- Isolation runner 역할: 시스템 외곽 infrastructure
- Product Definition authority 전환 금지
- 환경 충족 목적의 semantic-review core 수정 금지
