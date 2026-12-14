# 문제 2 원인 분석 — 골드 회원 금액이 화면마다 다르다

2단계(원인 · 범위) 결과다. 코드는 고치지 않았다. 담당 서브에이전트가 `diagnosing-bugs` 절차로 분석한 보고를 옮겼다. 추천안과 「영향 범위」 앞 세 칸은 `harness/CONTRACT-2.md`에 있다.

## 자료

- `docs/request-2.md` · `docs/rules-2.md`(P1~P4 · 제약 1~4) · `notes/problems.md` 「요청 2」 · `harness/CONTRACT-2.md` 「문제 기록」 · `notes/keep-2.md`
- 직접 연 코드: `catalog/shop_views.py` · `catalog/templatetags/member.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html` · `templates/base.html` · `bakery/settings.py:69`(`MEMBER_DISCOUNT_RATES = {"basic": 0, "gold": 10}`)
- 되풀이할 신호: `.\.venv\Scripts\python.exe harness\measure.py 2 --label analysis` (5초 안에 끝나고 값이 같게 나온다. 결과: `harness/results/2/measure-analysis.json`)

## 화면별 계산식과 잰 값 (골드, 호두 깜빠뉴 정가 4,350원, 2개)

| 화면 | 코드에서 읽은 계산 | 계산 결과 | 잰 값 |
|---|---|---|---|
| 목록 회원가 | `member.py:16-18`: 설정 rate=10 → 4,350 × 90 // 100 = 3,915 → 3,915 − 3,915 % 10 | 3,910 | 3,910원 (일치) |
| 상세 회원가 | `shop_views.py:17-19`: 위와 같은 식(뷰에 복제) | 3,910 | 3,910원 (일치) |
| 장바구니 단가 | `shop_views.py:70`: `Decimal(4350 * 0.9).quantize(Decimal("1E1"), ROUND_HALF_UP)` = 3,915를 10원 단위로 반올림 | 3,920 | 3,920원 (일치), 합계 3,920 × 2 = 7,840원 (일치) |
| 주문 단가 · 금액 | `shop_views.py:92`: `int(4350 * 0.9) // 10 * 10` = 3,915 // 10 × 10 | 3,910 → 3,910 × 2 = 7,820 | 7,820원 (일치) |
| 배너 | `header_extra.html:11`: 「골드 회원 10% 할인」을 직접 적음 | 10% 고정 | 「골드 회원 10% 할인」 (일치) |

- 이 식들에서 3,910원과 3,920원이 직접 나오고, 잰 값과 모두 맞는다.
- 규칙(P2)은 10원 미만 버림이다. 장바구니만 반올림이라 3,915가 3,920으로 올라간다. 금액이 갈라진 직접 원인이다.
- 주문은 버림이라 금액은 맞지만 `0.9`가 코드에 박혀 있어 설정을 바꾸면 따라가지 않는다. 지금은 우연히 맞는 것이다.
- 15% 덮어쓰기 측정: 목록 · 상세만 따라가고(2/5) 장바구니(3,920원) · 주문(3,910원) · 배너(10%)는 따라가지 않았다. 설정을 읽는 곳(`shop_views.py:17`, `member.py:16`)만 따라간다는 식 분석과 일치한다.

## 원인 후보와 버린 이유

| 후보 | 판단 |
|---|---|
| A. 장바구니가 `0.9` 하드코딩 + 반올림이다 | 채택. 3,920원이 직접 나온다 |
| B. 주문의 `0.9` 하드코딩 | 부분 원인. 지금 금액(3,910원)은 맞지만 15%일 때 틀려진다(주문 3,910원 측정) |
| C. 배너 문구 하드코딩 | 채택. 15%일 때 배너가 틀리다(측정) |
| D. 설정값 `MEMBER_DISCOUNT_RATES`가 틀렸다 | 버림. 목록 · 상세가 설정대로 3,910원이고, 설정값은 운영팀 몫이다(제약 3) |
| E. 세션 등급 · context processor 문제 | 버림. 모든 화면이 같은 `member_tier`를 읽고 등급 표시는 맞다 |
| F. 부동소수 오차(`4350 * 0.9`)가 3,920의 원인 | 버림. 4,350 × 0.9 = 3,915.0이라 오차가 아니라 `ROUND_HALF_UP`이 올린다 |

## 두 방법 견줌 (제약으로 막힌 방법은 뺌)

막힌 방법: 설정값을 코드에서 바꾸기(제약 3) · 화면에 상수를 적어 3,910에 맞추기(제약 2) · 화면 형식 바꾸기(제약 4).

| | 방법 A: 계산을 한 함수로 모으기 (추천) | 방법 B: 세 곳 제자리 수정 |
|---|---|---|
| 내용 | 새 `catalog/pricing.py`에 회원가 함수를 두고 상세 · 장바구니 · 주문 · 목록 필터가 부른다. 배너는 같은 설정에서 읽는 필터로 그린다 | 장바구니 · 주문 · 배너를 그 자리에서 설정을 읽도록 고친다. 버림 식은 각 뷰에 복사한다 |
| 바꿀 파일 수 | 4개 | 2개(`shop_views.py` · `header_extra.html`) |
| 제약 1 (설정 한 곳) | 지킴 | 지킴 |
| 제약 2 (화면 코드에 버림 규칙 금지) | 지킴(뷰에는 함수 호출만) | 어김(버림 식이 뷰에 3중 · 4중으로 남는다. 상세 `shop_views.py:19`도 그대로) |
| 재발 | 계산이 한 곳이라 다시 갈라지기 어렵다 | 다음 화면이 생기면 또 복사된다 |
| 위험 | 새 파일, 파일 수가 늘어남 | 작지만 원인(복제)이 남음 |

## 추천

방법 A. 제약 2를 지키면서 원인인 복제 자체를 없앤다. 수정 뒤 확인은 `check.py 2`(재현 C1 · G1 · G2)와 회귀 P1~P4로 한다.

## 15%로 바꿀 곳 (지금 코드 기준 4곳)

1. 설정 `bakery/settings.py:69` (운영팀이 바꾸는 한 줄, 제약 3)
2. 장바구니 `catalog/shop_views.py:70` (`0.9` 하드코딩 + 반올림)
3. 주문 `catalog/shop_views.py:92` (`0.9` 하드코딩)
4. 배너 `templates/partials/header_extra.html:11` (「10%」 문구)

- 설정을 읽는 곳(참조 2곳): `shop_views.py:17`, `member.py:16`. 하드코딩 3곳은 측정 출력의 `shop_views.py:70` · `92` · `header_extra.html:11`이다.
- 주석의 「10%」(`shop_views.py:69`, `92`)는 계산이 아니라 주석이다. 수정할 때 함께 정리한다.
- 곁가지: 10원 미만 버림 식이 `shop_views.py:19`와 `member.py:18`에도 복제돼 있다. 지금은 동작이 맞지만 방법 A에서 한 함수로 합친다.

## 바꿀 파일 · 건드리지 않을 파일

- 바꿀 파일: `catalog/pricing.py`(새 파일) · `catalog/shop_views.py` · `catalog/templatetags/member.py` · `templates/partials/header_extra.html`
- 건드리지 않을 파일: `bakery/settings.py`(제약 1 · 3) · `catalog/context_processors.py`(공용) · `templates/base.html` · `cart.html` · `order_complete.html` · `product_detail.html` · `product_list.html`(제약 4) · `catalog/models.py` · `catalog/views.py` · `catalog/urls.py` · seed · `bakery/diagnostics.py` · `reservations/` 전체 · `harness/` · `catalog/tests/`

## 함께 영향받는 화면

- `header_extra.html`은 `templates/base.html:57`이 포함한다. 홈 · 상품 목록 · 상세 · 장바구니 · 주문 완료 · 픽업 예약 화면의 머리글 배너에 영향이 간다.
- `member_price` 필터는 상품 목록의 골드 회원가 칸(`product_list.html:22`)에 영향이 간다. 문제 1이 다룬 화면이다.

## 영향 요약

파일 4개를 바꾸면 상세의 회원가 · 장바구니의 단가와 합계 · 주문 완료 금액 · 목록의 골드 회원가 칸 · 모든 화면 머리글의 할인 배너가 영향을 받는다.

## 지킬 기능 체크리스트(`notes/keep-2.md`)에 없는 기능

`notes/keep-2.md`에는 「일반 등급에는 정가가 보인다」(P1) 하나뿐이다. 다음 기능도 테스트로 지켜야 한다.

- 상품 목록의 골드 회원가 칸 (P2) — 문제 1 때 매핑에 행이 없었다
- 주문 완료 화면의 단가 · 금액 (P2 · P3)
- 장바구니의 줄 금액 · 합계 (P3)
- 헤더 배너의 할인율 (P4)

## 추측

| 항목 | 상태 |
|---|---|
| 새 파일 `catalog/pricing.py`의 이름과 함수 모양 | 추측(수정 단계에서 정함). `harness/problems/p2_member_price.py`의 `source_report()`가 새 파일을 어떻게 세는지는 열어 보지 않았다 |
| 배너를 필터로 그리면 `[범위]` · G1 `follow_report()`가 통과한다 | 추측(측정 도구 코드는 열어 보지 않았고 출력만 확인) |
| 배너 방식이 필터가 아닌 context processor여도 되는가 | 추측. 공용 파일이라 피하도록 추천함 |
