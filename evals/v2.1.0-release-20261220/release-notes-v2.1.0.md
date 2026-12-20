# JOEFLOW 2.1.0

한 실제 프로젝트의 사후 검토가 찾은 JOEFLOW 결함 7개를 고친 판입니다(작업 중 이름 "2.0.3 후보"). 그 프로젝트 기록은 비공개라 저장소에 넣지 않았습니다. 기록은 [evals/atelier-postmortem-20261213/report.md](../atelier-postmortem-20261213/report.md)입니다.

**바뀐 것**

- (1) FREEZE 일관성 검사 `scripts/freeze_checks.py`: STATE 전이표와 흐름·규칙·AC 문장의 모순, 도달할 수 없는 상태, 사용자가 정하지 않은 돈·상태 기본값, 사용자 결정문에 들어간 에이전트 세부를 찾습니다. 발견이 있으면 `validate_closure`(closed false), 승인, READY_FOR_REVIEW, downstream 진입점, 후보 preflight가 모두 멈춥니다.
- (2) 결정의 선택 필드 `agent_proposed_defaults`: 사용자가 방향을 정하고 에이전트가 채운 세부를 따로 기록하고, 승인 매니페스트가 따로 나열합니다. 돈·상태 값은 거절합니다.
- (3) `new_records.py user-decision --state`가 영향받는 표면에 결정을 연결하고 Core boundary 칸을 제시합니다(`coverage_offer`, `--bind`).
- (4) Git Bash: 바뀐 포인터와 `/d/...` 파일 인자를 되돌립니다.
- (5) 투영: `update_projection.py`가 제목 줄 revision과 승인 이력 줄을 고치고, 바뀐 레코드를 다시 말하는 줄을 `restating_lines`로 알립니다. `projection_check.py`는 낡은 "승인 대기" 문장을 찾고, `render_check.py` 영수증이 없으면 종료 코드 3과 `delivery_complete: false`를 냅니다.
- (6) `new_records.py refine`: 화면을 보고 고른 시각 조정 하나를 명령 하나로 기록합니다.
- (7) 출력이 증명하지 않는 것을 적습니다(`proves`·`does_not_prove`, `limits`, `not_checked`).

State 0.2.0과 바인딩 계약 identity는 그대로입니다. 보호 코어(스키마·`state_validation_v2`·`approval_v2`)를 바꿔 고정 해시를 갱신했습니다.

**확인된 것**

- 재현 시험(비공개 기록, 로컬에서만 돎) 24개 중 23개가 2.0.2에서 실패하고 2.1.0에서 통과합니다. 나머지 1개는 회귀 확인용으로 두 버전에서 통과합니다. 같은 장치의 합성 시험 `tests/test_postmortem_mechanisms_203.py`는 항상 돕니다.
- 대조군이 있는 행동 시험(시나리오 3개 × 버전별 4회, 눈가림 채점 3명): 2.0.2는 1/12, 2.1.0은 12/12.

**확인되지 않은 것·한계**

- FREEZE는 문구를 맞춰 보는 검사라, 다른 말로 쓴 모순이나 기본값은 놓칩니다. 자세한 목록은 기록 보고서 6절에 있습니다.
- 이미 승인된 state도 FREEZE 발견이 있으면 이제 closed false입니다.

개인 설치: [install_2_1_0.py](install_2_1_0.py).
