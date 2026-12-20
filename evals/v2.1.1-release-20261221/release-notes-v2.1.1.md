# JOEFLOW 2.1.1

시험 프로젝트를 2.1.0으로 감사해 찾은 JOEFLOW 결함 2개를 고친 판입니다. 그 프로젝트 기록은 비공개라 저장소에 넣지 않았고, 재현 시험 `tests/test_postmortem_211.py`는 합성 레코드로 같은 모양을 만듭니다. 자세한 내용은 [CHANGELOG](../../CHANGELOG.md) 2.1.1입니다.

**바뀐 것**

- (1) 문장 속 낡은 ID: `freeze_checks.py`의 `stale_references`(`stale_id_in_text`)가 현재 레코드 문장이 SUPERSEDED·RETIRED ID를 부르면 찾습니다. 과거임을 밝힌 언급은 예외입니다. `supersede_records.py`·`open_revision.py`가 `text_to_reread`로 다시 읽을 문장을 냅니다.
- (2) 범위 없는 위임 값: `delegations`(`delegated_value_without_invariant`)가 행동 수량을 디자인에 맡기면서 지킬 것(`지킬 것:`, `keeps:`, `> 0`, `최소`)이 없는 문장을 찾습니다. `update_projection.py`가 MASTER_PLANNING_SPEC에 `<!-- JOEFLOW:DELEGATIONS -->` 표를 씁니다.

State 0.2.0과 계약 identity는 그대로입니다.

**확인된 것**

- 재현 시험: 2.1.0 코드에서 9건 중 7건 실패, 2.1.1에서 모두 통과.
- 대조군 행동 시험(합성 기획 과제, 판마다 Opus 3회, 눈가림 채점): 맡긴 값에 지킬 것을 적음 2.1.0 0/3 → 2.1.1 3/3. 대체된 ID를 부르는 문장은 두 판 모두 6/6이 사용자 질문으로 올렸습니다.

**확인되지 않은 것·한계**

- 둘 다 문장 휴리스틱입니다. ID 없이 옛 뜻을 말하는 문장, 다른 말로 쓴 위임은 찾지 못합니다.
- 행동 시험은 과제 하나, 판마다 3회입니다.

개인 설치: [install_2_1_1.py](install_2_1_1.py).
