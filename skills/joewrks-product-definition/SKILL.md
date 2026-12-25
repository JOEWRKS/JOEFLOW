---
name: joewrks-product-definition
description: Use when a product, feature, website, app, workflow, or redesign needs product and UX decisions resolved before implementation, especially when requirements contain ambiguity, assumptions, missing states, policy gaps, edge cases, or conflicting expectations.
---

# JOEFLOW

Settle what the product does before anyone builds it. The user's approval of the exact plan closes planning.

If the project has a `product-definition/<slug>/state.json`, or needs a compiled implementation contract, read [full-route.md](references/full-route.md) and follow that instead. Otherwise this page is all there is to read: do not open the other files or the script.

## 1. Ask

Read the request and every source; note contradictions. Send the questions together, numbered Q1, Q2…, each with options and your recommendation. Look for limits and the exact instant they flip, money in and out, who comes first, partial or repeated actions, what happens to things that already exist, what the operator can do. Ask again only for what an answer opened. Money, deadlines, cancellation, eligibility and deletion are yours only when the user hands them over.

## 2. Write `product-definition/<slug>/PLAN.md`

In the user's language, complete enough that a developer needs no guess (boundaries, states, refusals, computed examples).

```markdown
# <product> 기획서
- 판: 1
- 상태: 승인 대기
- 승인한 말: 없음
- 승인 지문: 없음

## 문답
| 번호 | 물은 것 | 주인의 답 |
|---|---|---|
| Q1 | 반납 기한 | 2주 |
| Q2 | 연체료 | 맡김 |

## 규칙
### 대출
- R1 [주인 Q1] 빌린 때부터 14일 뒤 같은 시각까지 반납한다.
- R2 [기획·중요] 정확히 그 시각은 기한 안이다.
- R3 [맡김 Q2·중요] 연체료는 하루 100원이다.

## 하지 않는 것
- R4 [기획] 책 예약은 만들지 않는다.

## 계산 예시
```

- Every rule has an ID and says who decided it: `[주인 Q1]` or `[주인 <file>]` the user's own words, `[맡김 Q2]` left to you, `[기획]` filled in by you. English: `[OWNER Q1]`, `[DELEGATED Q2]`, `[PLANNER]`. `·중요` (`·KEY`) marks yours that touch money, places, eligibility or order.
- One decision per rule. What you add to the user's words is your own rule, as R2 is.
- Text under these two headings is a rule or indented under one. Give a reason only where the user might disagree.

## 3. Show everything, then wait

`python <this folder>/scripts/check_light_plan.py PLAN.md` names what to fix, then the IDs to show. Send the user **every** one of those rules, important first, one short line each: ID and what it decides. Never fold some into "other details" or point at the file instead. Then stop.

## 4. Record the approval

Only the user's own words approve. `… PLAN.md --approve "<their words>" --shown R2,R3,R4` takes the IDs your message contained and refuses if one is missing. After any later change, raise `판`, set `승인 대기`, and ask again.
