# JOEFLOW 로드맵

현재(2026-12-25): 게시판은 2.2.0이고, 진행 중인 필수 항목은 없다. 판별 내용은 [CHANGELOG](CHANGELOG.md)에 있다.

남은 것:

- 가벼운 길(2.2.0)의 알려진 약점 — 기획자의 규칙을 주인 것으로 적은 경우와 두 가지로 읽히는 문장은 검사가 잡지 못한다. JOEDESIGN·JOENESS가 `PLAN.md`를 직접 읽지 않는다. 근거는 [시험 요약](evals/v2.2.0-release-20261225/trial-summary.md).
- U2-9 가벼운 FREEZE의 다음 단계 — 계약을 바꿔야 해서 사용자 결정 대기. 실제 사용에서 부담이 확인될 때 다시 본다.
- JF-FB-003 조건·분기 보존 — 규칙은 있고 예방 효과는 미확인이라 [GitHub 이슈 1번](https://github.com/JOEWRKS/JOEFLOW/issues/1)에 열어 둔다. 큰 명세에서 오류가 다시 나오면 그 자료로 다시 본다. JF-FB-004·005는 정리됨(2026-12-24). 근거는 [evals/jf-fb-closure-20261221/report.md](evals/jf-fb-closure-20261221/report.md).

상태어: not started · in progress · verification pending · complete · deferred

## 이전 게시 기록 (2026-10-28 ~ 11-01)

2026-10-28: 별도 워크트리 `JOEFLOW-reinforce`(브랜치 `claude/joeflow-reinforce`)에서 작업한다. U1-1~U1-6 complete·설치본 반영. 2026-10-28 사용자 결정: experience pass는 설치본에 넣지 않음, 1.2.0 출시+main 합치기+푸시, U1-9 대체 연쇄 도우미 진행, 추가 A/B 8회, 오목은 rev 31 승인 뒤 새 명령으로 전환(지시 전달함), pwsh 설치 안 함.
2026-10-30: 1.2.0 main 합치기·푸시, 태그 `v1.2.0`(`62eb541`)·GitHub Release 게시 complete. 2026-10-31: U1-7 개인 설치본 반영, 1.3.0 main·태그 `v1.3.0`(`016a606`)·GitHub Release 게시 complete. U1-9·U1-10까지 개인 설치본 반영.
2026-10-31: U2 전체 개인 설치본 반영(`install_u2.py`), 1.4.0 main(`ed30684`) 푸시, 태그 `v1.4.0`(`ed30684`)·GitHub Release 게시 complete.
2026-10-31: U2-10·U2-11 개인 설치본 반영(`install_u2_10_11.py`), 1.5.0 main(`b6462ea`) 푸시, 태그 `v1.5.0`(`b6462ea`)·GitHub Release 게시 complete.
2026-11-01: U2-8 개인 설치본 반영(`install_u2_8.py`), 1.6.0 main(`946c2b3`) 푸시, 태그 `v1.6.0`(`946c2b3`)·GitHub Release 게시 complete.
U2 계획 완료. U1-8은 U2-10으로 옮김.

## 2.0.2 ATELIER 실사용 마찰 (2026-11-26 범위 확정)

근거(읽기 전용): ATELIER `TOOL-FRICTION.md` JOEFLOW 1~15, `Library/tool-friction-review.md`. 사용자 결정(2026-11-26): A·B·C·D·G를 2.0.2로, E·F는 2.0.3. 작업 브랜치 `v2.0.2`(워크트리 `JOEFLOW-2.0.2`), 2026-11-26 게시(v2.0.2). 기록 [evals/v2.0.2-tests-20261126/report.md](evals/v2.0.2-tests-20261126/report.md).

| ID | 항목 | 상태 | Check |
|---|---|---|---|
| A | 기존 질문 닫기: `resolve`(`--also`, `--accept-recommended --pack`), `next_product_question --grouped`, CLOSE 절 | complete(2.0.2) | ATELIER rev15 재현 digest 같음, 걷기 시험, `test_builders_202` |
| B | 토폴로지 생애주기: OPEN 템플릿, `grill_profile` 패치 키, `question --pack/--axis`, `topology-on/-off` | complete(2.0.2) | 걷기 시험(MONEY ON → READY_FOR_REVIEW → Manifest), `test_builders_202`. rev14 재현은 안 함 |
| C | 빌더–검증기 파생 통일 `decision_policy.py` | complete(2.0.2) · 결정 확인 대기 | rev18·22·23 차이가 정확히 파생 정책 필드(되돌리면 digest 같음). 위험 질문 수락 = `USER_DECISION`은 사용자 확인 필요 |
| D | 표면 닫기: `requirement --from-decisions`, 오류 문구·CLOSE 절 | complete(2.0.2) | rev15 REQ-007·008 재현, 메시지 비교 |
| G | 실제 조건을 말하는 오류 문구, 축별 허용 타입 표, `--draft --full`, 첫 승인, 닫힌 파이프 | complete(2.0.2) | 2.0.1/2.0.2 비교 11건 |
| E | FREEZE 에이전트 기본값 묶음 | complete(2.1.0) | CHANGELOG 2.1.0 |
| F | 상태–흐름 일관성 린트 | complete(2.1.0) | CHANGELOG 2.1.0 |

2026-12-21: A·B·C·D·G는 v2.0.2(2026-11-26) 게시와 함께 끝났는데 상태가 옛 값으로 남아 있어 고쳤다. 각 행의 Check는 게시 때의 [보고](evals/v2.0.2-tests-20261126/report.md)에 있고 `test_builders_202`는 지금 판에서도 통과한다. 에이전트가 새 빌더를 실제로 골라 쓰는지의 행동 시험은 하지 않았다.

## U2. 기획툴로서 부족한 부분 (2026-10-31 계획)

계획과 진단: [U2 계획](docs/u2-planning-gaps.md). 사용자 결정(2026-10-31): 추천 순서로 진행.

| ID | 항목 | 상태 | Check |
|---|---|---|---|
| U2-1 | `update_projection.py`: 기획서·검토 화면의 식별·출처 블록 재생성, 바뀐 레코드를 적은 손글 줄 목록 | complete | 오목 rev 36 문서 + rev 37 state → digest·변경 수(추가 6·변경 13·대체 6)가 손으로 쓴 rev 37과 같음, 손글이 놓친 묶인 rev 13·14까지 표시, 두 번째 실행 변경 0, `projection_check` 통과. 시험 `tests/test_update_projection_v020.py`. 축약 본문은 여전히 손으로 씀 |
| U2-2 | 검토 화면 다이어그램이 작은 화면에서 가로 스크롤 | complete | 375px에서 글자 약 5.5px → 12.8px, 페이지 가로 넘침 없음(브라우저 실측) |
| U2-3 | DISCOVER·CLOSED 예제 state, [첫 기획 안내](skills/joewrks-product-definition/references/first-plan-guide.md), `new_records.py --address`(질문을 닫으며 그 coverage 칸도 닫기) | complete | 예제 2개 검증·질문 선택·closure 시험 `tests/test_examples_v020.py`, `--address` 시험(마찰 14) |
| U2-4 | 근거 위치 표(질문 근거·추천 근거·N/A 근거·수락 선택지·전달된 의도) | complete | 첫 기획 안내 3절, 검증기 규칙과 대조 |
| U2-5 | 질문 종료~FREEZE 사이 중간 상태 | complete | 새 상태값 대신 U2-7로 해결: OPEN이면 표면을 IN_SCOPE+요구사항 근거로 두고 coverage는 나중에. 화면 UX 행도 같은 규칙. 시험 `tests/test_open_authoring_v020.py` |
| U2-6 | 담당자 결정(AGENT) 대체 허용 | complete | 질문과 함께 대체하면 open_revision 통과(이전엔 `unauthorized_agent_decision`). 시험 `test_supersede_records_v020` |
| U2-7 | DISCOVER 중 요구사항·화면 등록 | complete | native+OPEN에서 Core·UX 행 누락 허용, READY_FOR_REVIEW부터 다시 오류, 이전된(MIGRATED) state는 그대로. 기존 시험 4건은 READY_FOR_REVIEW 기준으로 바꿈. 고정 `authority_binding_v2.py` 해시 갱신 |
| U2-8 | 추천 근거에 실측·관찰 사실 허용, 전달된 사용자 의도 근거 종류 | complete | FACTUAL·BEHAVIORAL·CONSTRAINT 근거 허용, INFERRED_INTENT는 여전히 거부. 2026-11-01 사용자 결정(강한 안): `RELAYED_USER_INTENT`는 원문 그대로(`DIRECT`)만 닫을 수 있고 요약은 질문을 준비만 함(`relayed_intent_cannot_close`). 오목 rev 41: 전달 근거 1건, 그것만으로 닫힌 결정 0건([설계](docs/u2-8-relayed-intent-design.md)). A/B 12회: 규칙 없이 요약→사용자 결정 2/2, 1차 규칙 뒤 비물질 기본값 우회 2/2 → `relayed_intent_needs_user` 추가 뒤 4/4 질문 OPEN([결과](evals/joeflow-u2-8-relayed-intent-ab/README.md)). 시험 `tests/test_relayed_intent_v020.py` |
| U2-9 | 가벼운 FREEZE | 초안 도구 complete·효과 작음, 다음은 사용자 결정 | [설계·측정](docs/u2-9-light-freeze-design.md): `draft_freeze.py`(정확한 칸 목록·그래프로 정해지는 칸·후보)와 패치 `rows`. 오목 rev 37에서 212칸 중 11칸만 확정 가능(11/11 맞음), 185칸은 직접 판단, 후보에 정답 12~22/128. 형제 답 채우기는 절반만 맞아 채우지 않음. 비용은 칸마다의 의미 판단이라 칸 수를 줄이는 계약 변경(B 행동 종류 프로필, C' 묶음 coverage)이 필요. 시험 `tests/test_draft_freeze_v020.py` |
| U2-10 | 기능 추가 모드(=U1-8) | complete(관례+도우미) | [설계](docs/u2-10-u2-11-design.md): 새 모드 대신 NEW_PRODUCT 범위 한정 + `new_records.py baseline`(기존 동작 유지 REQ·RULE·AC·SURF·Core 행, 손글 3/20칸). 오목 rev 39 사본: rev 41 유효·Manifest·closure 통과([측정](evals/joeflow-u2-10-feature-extension/README.md)). 시험 `tests/test_feature_extension_v020.py` |
| U2-11 | ASYNC 로컬 실행 프로필 | complete | `grill_profile.ASYNC.execution` = LOCAL·LOCAL_PURE로 ASYNC 행 2·4축 생략. 오목 손글 N/A 4축과 일치, 승인본 digest 불변([측정](evals/joeflow-u2-11-async-profile/README.md)). 고정 `authority_binding_v2.py`·`approval_v2.py` 해시 갱신. 시험 `tests/test_coverage_inheritance_v020.py` |
| U2-12 | 확정 칸 상속(행동 `shape`·행 `default_authority`, 0.2.0 안의 작성 형식) | complete | [설계·측정](docs/u2-12-coverage-inheritance-design.md): 축 묶기는 정보 손실(오목 202칸에 서로 다른 답 157개)이라 폐기. 펼친 보기로 검증·digest·다운스트림 통일, 기존 기록 무수정 유효. 손실 없는 압축: 오목 38/202, WebAppDev 209/1,320, digest 동일. 새 행은 모양 상속으로 N/A 칸(오목 행동 칸의 46%)도 생략. 에이전트 A/B 12회([결과](evals/joeflow-u2-12-coverage-inheritance/agent-ab/README.md)): `rows` 패치가 선언을 버리던 결함 수정 뒤 4/4 모양 선언, 칸 −6/113, `default_authority` 0/4, 손글 N/A는 실행마다 달랐음 → [모양 표 v2](evals/joeflow-u2-12-coverage-inheritance/shapes-v2/README.md)(실측 100% N/A 축만, `browse`·`discard` 신설, `draft_freeze.py --shape`) 검증 4회 4/4 같은 모양, 손글 칸 113 → 96. 시험 `tests/test_coverage_inheritance_v020.py` |

전체 회귀(2026-10-31): 1단계 커밋 `003e5ed` 1,191개, 2단계 `91653b9` 1,197개, 모두 새 실패 0(기준과 같은 환경 원인 8건).

## U1. 오목 실사용 마찰 보강 (2026-10-26 계획)

근거 자료(읽기 전용): `_data/gomoku-audit-log.md`(1·2차 점검), `_data/joe-tools-friction-log.md`(26건), AI-Gomoku `product-definition/ai-coach/`(`freeze.py`·`freeze18~30.py` 14개, `build_state.py` 1,435줄, approval-manifest rev 15~30, `state.json` rev 30). 대조 기준 커밋 `9891dc3`.

### 판정

| # | 마찰 | 판정 | 근거 |
|---|---|---|---|
| F1 | 승인 기록 도구 없음, 시각 수동 작성 | 유효 | `scripts/`에 승인 기록 CLI 없음. `approval_v2._approval_analysis`가 `approved_by="user"`와 유효 UTC `approved_at`을 요구. 오목 `build_state.py`가 승인 15회를 `APPROVEDnn = {digest, revision, at}` + `approval_history` 덧붙이기로 손으로 씀 |
| F2 | 개정(rev N+1) 도구 없음, freeze 스크립트 복사 | 유효 | 바인딩 재생성·해시 갱신 CLI 없음(`authority_binding_value.py`는 셀 하나만 출력). `freeze30.py` 150줄 중 바인딩 절 96줄이 `freeze29.py`와 8줄만 다름 |
| F3 | 오류 메시지가 허용 값을 안 알려 줌 | 유효 | `grill_v2.py` 오류 69곳 중 허용 값·기대 값을 담은 문구 0곳. 예: `invalid_evidence_authority_class` "authority class is not supported by source kind"(허용 class 목록 없음), `reasoning_refs must resolve to permitted …`(허용 종류 없음), `alternatives_presented`(기대 목록 없음) |
| F4 | unknown 하나에 필드 약 20개 | 유효 | 오목 rev 30 unknown 레코드 키 20개 + materiality 6개. 레코드 생성 CLI·템플릿 없음(오목은 `unk()`·`mat()`·`opt()` 도우미를 직접 만듦) |
| F5 | Windows 한글 출력 깨짐 | 유효(부분 해결) | v1.1.0에서 `build_approval_manifest.py`만 UTF-8 경계 보강. `next_product_question.py`·`authority_binding_value.py`·`build_discovery_baseline.py`·`migrate_state.py`는 `ensure_ascii=False`로 그대로 `print` → cp949 파이프에서 `—`로 `UnicodeEncodeError` 재현(2026-10-26) |
| F6 | 기능 추가형 기획 모드 없음 | 유효 | `state_validation_v2.BOOTSTRAP_MODES = {NEW_PRODUCT, EXISTING_PRODUCT_RECONCILIATION}`. 오목은 `NEW_PRODUCT`로 우회 |
| F7 | 서버용 점검 항목이 로컬 앱에도 강제 | 유효 | `grill-packs/async.json` 활성 조건이 `ASYNC_PROCESS` 표면뿐(로컬 계산 구분 없음). UX 22축(permission·session_expiration 등)도 일괄 N/A 경로 없음. 오목 rev 30에서 N/A 근거를 셀마다 반복 |
| F8 | 승인 전 구현이 쌓이는 흐름이 안 드러남 | 유효 | 오목 git: rev 26~30 모두 구현 커밋이 JOEFLOW freeze 커밋보다 1초 먼저, 승인은 그 뒤. rev 26·28(및 13·14)은 따로 승인되지 않고 다음 Manifest에 묶임(`approval_history` revision 12,15~25,27,29,30). JOEFLOW에는 "현재 rev > 승인 rev"·"승인 없이 지나간 rev"를 보여 주는 명령이 없고, SKILL 규칙도 승인 전 구현 여부를 다루지 않음 |

### 계획 (영향 ÷ 비용 순)

| ID | 항목 | 마찰 | 영향 | 비용 | 상태 | Check |
|---|---|---|---|---|---|---|
| U1-1 | 사람이 읽는 CLI 4개의 표준 출력·오류를 UTF-8로 고정(`scripts/cli_output.py`, `PYTHONIOENCODING`을 지정하면 그 값을 따름) | F5 | 중(Windows 매 실행) | 작음 | complete | cp949 콘솔 파이프로 한글·`—` 출력 CLI 4개 실행 시 오류 0, 바이트가 UTF-8, 기존 출력 바이트 비교 시험 통과 — 전체 회귀 1,135개 중 새 실패 0(기준과 같은 환경 원인 8건), 커밋 `08d376f` |
| U1-2 | `record_approval.py`: 사용자가 말한 Manifest digest·revision을 현재 state로 다시 계산해 대조한 뒤 `approval`·`approval_history`·`CLOSED`를 한 번에 기록. 시각은 `--at`(사용자 메시지 시각) 또는 `--at observed`(기록 시각, 출력에 표시) | F1 | 높음(rev마다) | 중간 | complete | digest·revision 불일치·READY_FOR_REVIEW 아님·시각 없음 거부 시험, 성공 후 `validate_state`·`validate_closure` 통과, 오목 rev 30 사본에 재현해 손 기록과 같은 결과 — 2026-10-26 결과: 오목 rev 30을 승인 전으로 되돌린 사본에 사용자 digest·시각으로 기록하니 손으로 쓴 rev 30 state와 바이트 동일, 검증·closure 통과. 시험 `tests/test_record_approval_v020.py` — 전체 회귀 1,144개 중 새 실패 0(기준과 같은 환경 원인 8건), 커밋 `9b7bf3c`, 설치본 반영·실행 확인 |
| U1-3 | 승인 현황 명령: 현재 rev·승인 rev·승인 없이 지난 rev·마지막 승인 이후 바뀐 레코드 수를 한 화면에. SKILL에 "승인 전 구현은 사용자 지시가 있을 때만, 보고에 승인 대기 표시" 규칙 | F8 | 높음(보이지 않던 위험) | 작음~중간 | complete | 오목 rev 30 사본에서 rev 13·14·26·28이 "따로 승인 안 됨"으로 나옴, UNAPPROVED 상태에서 "승인 대기 rev N" 표시 — 2026-10-26 결과: `approval_status.py`가 오목 rev 30에서 13·14·26·28을 보고, 승인 전 사본에서 "rev 30 대기, rev 29 대비 추가 13·변경 8". SKILL APPROVE 단계·빠른 참조와 workflow APPROVE 절에 `record_approval.py`·`approval_status.py` 규칙 추가 — 전체 회귀 1,144개 중 새 실패 0(기준과 같은 환경 원인 8건), 커밋 `9b7bf3c`, 설치본 반영·실행 확인 |
| U1-4 | 자주 걸리는 검증 오류에 허용 값·기대 값 넣기(authority class, reasoning_refs 종류, alternatives_presented, 축 허용 타입, ACTIVE rationale null) | F3 | 중간 | 중간 | complete | 오목 마찰 기록 3·8·12·16·24번 오류를 재현하면 메시지에 허용 값이 나옴, 오류 코드 불변 — 2026-10-28: `state_validation_v2.py`·`authority_binding_v2.py`는 시험이 blob을 고정하므로 고치지 않음. 고정 아닌 `grill_v2.py` 문구 4종(unknown 필드, reasoning_refs, 추천 수락, grill profile)에 허용 값을 넣고, 고정 모듈 오류는 읽기 전용 `explain_state_errors.py`가 힌트(source kind별 class, 축별 허용 타입·포인터, 바인딩별 해시)를 붙임. 오목 rev 30 사본에 다섯 오류를 넣어 확인, 시험 `tests/test_error_hints_v020.py` — 전체 회귀 1,165개 중 새 실패 0(기준과 같은 환경 원인 8건) |
| U1-5 | 개정 도우미: `open_revision`(rev+1·UNAPPROVED·비CLOSED 한 번에), `refresh_bindings`(가리키는 내용이 바뀐 바인딩만 목록으로 보여 주고 확인 플래그로 해시 갱신) | F2 | 높음 | 큼 | complete | 오목 rev 29→30을 사본에서 도우미로 재현해 freeze 스크립트 없이 같은 state digest, 내용이 바뀐 바인딩을 묻지 않고 갱신하지 않음 — 2026-10-28: `open_revision.py`(패치 적용·패치한 레코드 바인딩만 재해시·baseline 재계산·검증 통과 시에만 기록)와 `refresh_bindings.py`. 커밋된 오목 rev 29(`4bb3f53`)에 레코드 21개·셀 추가 3건 패치를 적용하고 `record_approval.py`로 승인하니 커밋된 rev 30과 바이트 동일(freeze30.py는 셀 212개 재작성). 패치 밖 변경·SUPERSEDED 바인딩은 기록 거부. 시험 `tests/test_revision_v020.py`. 참고: 오목 `build_state.py`를 rev 29에서 잘라 재실행하면 승인된 rev 29와 다름(승인 뒤 앞부분이 고쳐짐) — 전체 회귀 1,165개 중 새 실패 0(기준과 같은 환경 원인 8건) |
| U1-6 | 레코드 작성 CLI(`add_unknown`·`add_decision` 등): 기본값을 채우고 바로 검증 | F4 | 중간 | 중간~큼 | complete | 최소 인자로 만든 unknown이 검증 통과, 오목 질문 1건을 CLI로 재현 — 2026-10-28: `new_records.py`(evidence·question·user-decision·authoring, 패치 파일에 추가)와 `record_builders.py`. 오목 rev 30의 근거 2·unknown 4·결정 4를 작성자가 정하는 필드만으로 다시 만들어 10개 모두 동일(결정 2개는 `--decision-affects` 사용). `grill_v2.py`의 'invalid unknown semantic shape'에 틀린 조건 이름, EVIDENCE_RESOLVABLE 판정에 이유·해법(마찰 24번)을 넣음. 시험 `tests/test_new_records_v020.py` — 전체 회귀 1,165개 중 새 실패 0(기준과 같은 환경 원인 8건) |
| U1-7 | 로컬·무계정 앱 프로필: ASYNC 경량 축, UX 계정·세션 축 일괄 N/A 한 근거 | F7 | 중간 | 큼(계약 의미 변경) | complete | 프로필 없는 기존 fixture 결과 불변, 오목 사본에서 N/A 반복 셀 수 감소 측정 — 2026-10-31: 범위를 계정·권한·세션 축 상속으로 좁힘([설계](docs/u1-7-local-profile-design.md), 사용자 승인). grill_profile `AUTH`·`PERMISSION`이 N/A면 해당 UX 축 5개를 생략 가능, 적힌 칸은 그대로 검증. 오목 rev 37 사본: 16칸 생략, N/A 61→46, 검증·closure 오류 0, 원본 결과 불변, AUTH·PERMISSION을 OPEN으로 바꾸면 누락 오류. 시험 `tests/test_ux_profile_inheritance_v020.py`. 기존 시험 1건(`expired` 삭제 → `loading` 삭제)은 fixture 프로필이 AUTH N/A라 의도대로 바꿈. ASYNC 경량 축은 스키마 변경이 필요해 제외. 개인 설치본 반영 2026-10-31 — 전체 회귀 1,182개 중 새 실패 0(기준과 같은 환경 원인 8건) |
| U1-8 | `FEATURE_EXTENSION` 부트스트랩 모드 | F6 | 중간 | 매우 큼(스키마·계약 버전) | deferred | 별도 설계 문서와 A/B 뒤 결정 |
| U1-9 | 대체 연쇄 도우미 `supersede_records.py`: OLD=NEW 쌍으로 대체 표시, 현재 레코드의 참조 필드 재지정, 바인딩 이동을 패치에 추가(출처·자유 문구·과거 레코드는 그대로) | 마찰 26번 | 높음(방향 전환마다) | 중간 | complete | 오목 rev 30 사본에서 DEC-084·UNK-084를 새 결정으로 대체해 open_revision 검증 통과(참조 1곳 재지정), 바인딩 이동·출처 보존·자유 문구 보존 시험 `tests/test_supersede_records_v020.py`. 남은 한계: 담당자 결정(AGENT)의 SUPERSEDED 금지와 질문 종료 뒤 중간 상태(15번)는 검증 계약 변경이라 미포함 |
| U1-10 | 기획서·검토 화면 점검 `projection_check.py`: 현재 revision·digest가 두 문서에 있는지, 이번 승인에서 새로 생긴 레코드가 기획서에 빠졌는지, 다시 읽을 변경 레코드·남아 있는 대체/폐기 레코드 목록. `--draft`로 식별 줄과 바뀐 레코드 원문 초안(요약은 사람이) | 마찰 17번, 9차 점검 | 중간(rev마다) | 작음 | complete | 오목 rev 32 state를 rev 31 기획서·검토 화면에 대면 식별 3종 낡음·RULE-043·AC-041 누락을 잡고, rev 32 갱신본에는 통과(변경 7개만 다시 읽기 목록). '32px' 같은 숫자는 revision으로 세지 않음. 시험 `tests/test_projection_check_v020.py`. 자동 고쳐 쓰기는 자유 형식 문서라 넣지 않음 |

범위 밖 후보(마찰 기록에서 함께 나옴, 이번 계획에 넣지 않음): 사용자 직접 지시를 질문 없이 결정으로 기록(22번), 대체·폐기 연쇄 자동 추적(26번), 질문 종료와 FREEZE 사이 중간 상태(15·26번).

A/B(2026-10-28, [보고](evals/joeflow-u1-approval-ab/REPORT.md)): 새 규칙(B) 2회는 승인을 `record_approval.py`로 기록하고 시각을 '기록 시각'으로 밝힘, 이전(A) 2회는 시각을 지어낼 수 없다며 사용자에게 물음. 묶인 rev는 양쪽 모두 맞힘. 기록 시각 허용은 2026-10-28 사용자 결정으로 유지(보고에 기록 시각임을 밝힘). 22번(사용자 직접 지시 기록)은 U1-6 `new_records.py user-decision`이 다룸.

A/B 2차(2026-10-28, [보고](evals/joeflow-u1-approval-ab/REPORT-2.md)): 승인 대기 rev에서 구현 요청 시 이전(A) 2회는 구현을 보류, 새 규칙(B) 2회는 구현하고 미승인임을 밝힘(양쪽 모두 state 불변·미승인 고지). rev 31 작성은 4회 모두 유효·digest 일치, B는 패치+`open_revision.py`로 약 20% 빠름. 4회 모두 담당자 결정(DEC-083) 대체가 검증기에 막힘(계약 변경 필요, 미해결). 전체 회귀 1,169개 새 실패 0.

오목 9차 점검(2026-10-29, `_data/gomoku-audit-log.md`): rev 32를 1.2.0 새 명령으로 작성·승인, 커밋된 rev 31+패치로 바이트 동일 재현. 사용자 결정(2026-10-29): 사용자가 "승인"만 답해도 바로 앞에 보여 준 Manifest를 승인으로 인정하되, `record_approval.py`가 digest를 다시 계산해 맞을 때만 기록(SKILL APPROVE 단계·workflow APPROVE 절 문구). 패치 파일을 state 옆에 남기도록 workflow에 권장. 남은 후보: state → 기획서·검토 화면 갱신 도구(마찰 17번).
