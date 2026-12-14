# 기능 · 코드 · 테스트 매핑

고친 파일에서 다시 돌릴 테스트를 바로 찾는 표다. 선별 규칙과 ID 규칙은 CLAUDE.md 「공통 규칙」 · 「이름 규칙」을 따른다.

- 한 행 = 기능 하나. 기능 ID는 `F-{DOMAIN}-{NNN}`, 테스트 ID는 `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`이다.
- 코드 칸: 그 기능이 실행하는 앱 코드(`파일:함수`). 모든 화면이 실행하는 코드는 「공용」을 붙이고 아래 「공용 코드」 표에도 적는다.
- 테스트 칸: `테스트 ID → 테스트 이름`을 ` · `로 잇는다. 테스트 전의 기능은 비워 둔다(ID 검사가 건너뛴다).
- 검증 기준 번호 칸: `harness/CONTRACT-N.md` 표의 번호. 검사 도구는 이 번호와 테스트 이름을 읽는다.
- 문제 1의 테스트는 베이스라인(`baseline-1`) 뒤라 고치지 않으므로 주석 끝에 ID가 없다. 매핑이 ID를 잇는다. ID가 주석 끝에 붙는 것은 문제 2 · 3 테스트부터다.
- 이 표는 두 담당의 보고를 받아 메인 대화가 한 번에 적는다(담당은 쓰지 않는다).

## 기능 매핑

| 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호 |
|---|---|---|---|---|
| F-CATALOG-001 | 판매 중인 상품만 목록에 보인다 | catalog/views.py:product_list | T-CATALOG-001-FUNC-001 → test_r1_shows_active_products_only | R1 |
| F-CATALOG-002 | 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다 | catalog/views.py:product_list | T-CATALOG-002-FUNC-001 → test_r2_category_order_then_name_order | R2 |
| F-CATALOG-003 | 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다 | catalog/models.py:Product.ingredient_names · templates/catalog/product_list.html | T-CATALOG-003-FUNC-001 → test_r3_three_ingredients_all_shown · T-CATALOG-003-FUNC-002 → test_r3_four_ingredients_cut_to_three_plus_rest · T-CATALOG-003-FUNC-003 → test_r3_sorted_by_name_not_insertion_order | R3 |
| F-CATALOG-004 | 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다 | catalog/models.py:Product.stock_total · templates/catalog/product_list.html | T-CATALOG-004-FUNC-001 → test_r4_sold_out_at_zero_and_count_at_one · T-CATALOG-004-FUNC-002 → test_r4_adds_open_stores_only · T-CATALOG-004-FUNC-003 → test_r4_closed_store_only_is_sold_out | R4 |
| F-CATALOG-005 | 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다 | catalog/models.py:Product.rating_summary · templates/catalog/product_list.html | T-CATALOG-005-FUNC-001 → test_r5_average_without_hidden_rounds_half_up · T-CATALOG-005-FUNC-002 → test_r5_one_step_below_rounding_boundary · T-CATALOG-005-FUNC-003 → test_r5_no_reviews_and_only_hidden_reviews · T-CATALOG-005-FUNC-004 → test_r5_single_review | R5 |
| F-CATALOG-006 | 상품명을 누르면 그 상품의 상세 화면으로 간다 | catalog/views.py:product_list · catalog/urls.py · templates/catalog/product_list.html | T-CATALOG-006-FUNC-001 → test_r6_name_links_to_detail · T-CATALOG-006-FUNC-002 → test_r6_category_filter_shows_that_category_only | R6 |
| F-CATALOG-007 | 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다 | catalog/views.py:product_list | T-CATALOG-007-FUNC-001 → test_r7_stock_change_shows_on_next_request · T-CATALOG-007-FUNC-002 → test_r7_review_change_shows_on_next_request | R7 |
| F-CATALOG-008 | 상품 상세의 별점도 목록과 같게 보인다 | catalog/models.py:Product.rating_summary · catalog/shop_views.py:product_detail · templates/catalog/product_detail.html | T-CATALOG-008-FUNC-001 → test_c1_detail_rating_matches_list | C1 |
| F-CATALOG-009 | 목록을 여는 쿼리 수가 상품 수와 무관하다 | catalog/views.py:product_list · catalog/models.py:Product.ingredient_names · catalog/models.py:Product.stock_total · catalog/models.py:Product.rating_summary · templates/catalog/product_list.html | T-CATALOG-009-REG-001 → test_g1_query_count_does_not_grow_with_products | G1 |
| F-PRICING-001 | 일반 등급에는 모든 화면에서 정가가 보인다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price · catalog/pricing.py:member_price · templates/catalog/product_list.html | T-PRICING-001-FUNC-001 → test_p1_basic_sees_list_price_everywhere | P1 |
| F-PRICING-002 | 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 | catalog/pricing.py:member_price · catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price | T-PRICING-002-FUNC-001 → test_p2_gold_price_by_dataset | P2 |
| F-PRICING-003 | 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 | catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · templates/catalog/cart.html · templates/catalog/order_complete.html | T-PRICING-003-FUNC-001 → test_p3_line_and_total_by_dataset · T-PRICING-003-FUNC-002 → test_p3_total_sums_lines | P3 |
| F-PRICING-004 | 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 | templates/partials/header_extra.html (공용) · catalog/templatetags/member.py:discount_rate · catalog/pricing.py:discount_rate | T-PRICING-004-FUNC-001 → test_p4_banner_matches_rate_on_every_screen | P4 |
| F-PRICING-005 | 장바구니 단가도 상세 화면의 회원가와 같다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create | T-PRICING-005-REG-001 → test_c1_cart_unit_equals_detail_price | C1 |
| F-PRICING-006 | 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 | catalog/shop_views.py:product_detail · catalog/shop_views.py:cart_view · catalog/shop_views.py:order_create · catalog/templatetags/member.py:member_price · catalog/templatetags/member.py:discount_rate · catalog/pricing.py · templates/partials/header_extra.html (공용) · bakery/settings.py (공용) | T-PRICING-006-REG-001 → test_g1_rate_setting_reaches_all_screens | G1 |
| F-PRICING-007 | 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 | catalog/pricing.py:discount_rate · catalog/shop_views.py · catalog/templatetags/member.py · templates/partials/header_extra.html (공용) | T-PRICING-007-REG-001 → test_g2_rate_read_once_and_not_hardcoded | G2 |
| F-PICKUP-001 | 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 | reservations/views.py:reservation_new | T-PICKUP-001-FUNC-001 → test_ok_valid_reservation_saves_one_reservation_and_one_notification | OK |
| F-PICKUP-002 | 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 | reservations/views.py:reservation_new | T-PICKUP-002-FUNC-001 → test_rp2_pickup_time_within_business_hours_until_30_min_before_close | RP2 |
| F-PICKUP-003 | 픽업은 지금부터 2시간 뒤부터 받는다 | reservations/views.py:reservation_new | T-PICKUP-003-FUNC-001 → test_rp3_pickup_from_two_hours_after_now | RP3 |
| F-PICKUP-004 | 픽업 날짜는 오늘부터 7일 이내만 받는다 | reservations/views.py:reservation_new | T-PICKUP-004-FUNC-001 → test_rp4_pickup_date_within_seven_days | RP4 |
| F-PICKUP-005 | 한 번에 1~10개만 받는다 | reservations/views.py:reservation_new | T-PICKUP-005-FUNC-001 → test_rp5_quantity_one_to_ten | RP5 |
| F-PICKUP-006 | 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 | reservations/views.py:reservation_new | T-PICKUP-006-FUNC-001 → test_rp6_same_slot_pileup_over_daily_limit_shows_remaining | RP6 |
| F-PICKUP-007 | 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 | reservations/views.py:reservation_new | T-PICKUP-007-FUNC-001 → test_prio_highest_priority_message_only | PRIO |
| F-PICKUP-008 | 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 | reservations/views.py:reservation_new | T-PICKUP-008-REG-001 → test_c1_closed_weekday_rejected_and_other_day_accepted | C1 |
| F-PICKUP-009 | 하루 한도는 시각이 달라도 그날 합계로 센다 | reservations/views.py:reservation_new | T-PICKUP-009-REG-001 → test_c2_daily_limit_counts_all_times_of_the_day | C2 |

- **번호 확정:** F-PRICING-001~007과 F-PICKUP-001~009는 두 문제의 「지킬 기능」 · 「재현 테스트」 표 순서와 같게 나와 확정했다(테스트 담당 보고). 이 ID는 이제 바꾸지 않는다.
- **문제 3 후보:** 「예약 현황」 표(`reservations/status.py:daily_status` · `templates/reservations/_status.html`)는 keep-3 · CONTRACT-3에 없는 새 기능이다. 지킬지는 사람이 정한 뒤 `F-PICKUP-010`으로 더한다(지금은 행을 만들지 않았다).
- **문제 2 후보:** 목록의 골드 회원가 칸(P2)은 F-PRICING-002의 코드(`member_price`)에 들어 있다. 문제 1 때 행이 없던 기능이다.
- F-CATALOG-009의 G1은 「재현 테스트」 표의 테스트라 TYPE을 REG로 했다(쿼리 수를 재지만 고치기 전 실패가 정상인 재현 테스트).
- 문제 1의 상품 목록에는 회원가 칸(`catalog/templatetags/member.py:member_price`, 값은 P2라 PRICING)이 있지만, `notes/keep-1.md`에 기능으로 적혀 있지 않아 이번에는 행을 만들지 않았다. 문제 2의 지킬 기능에서 `F-PRICING-NNN`으로 만든다.

## 공용 코드

모든 화면이 실행하는 코드다. 이 파일이 바뀌면 매핑에서 기능을 찾지 않고 테스트를 전부 돌린다.

| 코드 | 공용인 이유 |
|---|---|
| templates/base.html (공용) | 모든 화면 템플릿이 `{% extends "base.html" %}`로 쓴다 |
| catalog/context_processors.py:member (공용) | 모든 요청의 템플릿에 회원 등급 · 장바구니 수를 넘긴다 |
| templates/partials/header_extra.html (공용) | `templates/base.html:57`이 모든 화면의 머리글에 포함한다(할인 배너) |
| bakery/settings.py (공용) | 설정(할인율 · 미들웨어 · 템플릿 · 세션)을 모든 화면이 읽는다 |
| bakery/urls.py (공용) | 모든 화면의 주소를 정한다 |
| bakery/diagnostics.py (공용) | 모든 요청이 거치는 미들웨어다(고치지 않는 파일) |
