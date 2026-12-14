"""문제 2 회원가 — 재현 테스트: 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-2.md)으로 계산한 값이다. 지금 화면의 값을 베끼지 않는다.
테스트 이름의 번호(c1 · g1 · g2)는 harness/CONTRACT-2.md 「재현 테스트」 표의 번호다.
"""

from django.test import TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import describe_follow, follow_report, source_report


class MemberPriceProblemTest(TestCase):
    def setUp(self):
        self.bread = make_category("식빵", "bread")
        self.walnut = make_product("호두 깜빠뉴", self.bread, price=4350, slug="walnut-campagne")

    # 장바구니 단가도 상세 화면의 회원가와 같다 (C1) · F-PRICING-005 · T-PRICING-005-REG-001
    def test_c1_cart_unit_equals_detail_price(self):
        # Given: 골드 등급, 호두 깜빠뉴(4,350원) 2개 — 규칙: 4,350 × 90 ÷ 100 = 3,915 → 3,910원, 줄 금액 3,910 × 2 = 7,820원
        # When: 상세 → 장바구니 → 주문을 따라 간다
        seen = screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold")
        # Then: 장바구니 단가 = 상세 회원가, 장바구니 합계 = 주문 금액
        self.assertEqual(seen["detail"], "3,910원")
        self.assertEqual(seen["cart_unit"], seen["detail"])
        self.assertEqual(seen["cart_unit"], "3,910원")
        self.assertEqual(seen["cart_total"], seen["order_total"])
        self.assertEqual(seen["cart_total"], "7,820원")

    # 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 (G1) · F-PRICING-006 · T-PRICING-006-REG-001
    def test_g1_rate_setting_reaches_all_screens(self):
        # Given: 테스트 안에서만 골드 할인율을 15%로 덮어쓴다 — 규칙: 4,350 × 85 ÷ 100 = 3,697.5 → 3,690원, 배너 「골드 회원 15% 할인」
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):
            # When: 골드 등급으로 다섯 화면을 따라 간다
            report = follow_report(screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold"))
        # Then: 목록 · 상세 · 장바구니 · 주문 · 배너가 모두 따른다(5/5)
        following = sum(ok for ok, _ in report.values())
        self.assertEqual(following, len(report), describe_follow(report))

    # 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 (G2) · F-PRICING-007 · T-PRICING-007-REG-001
    def test_g2_rate_read_once_and_not_hardcoded(self):
        # Given: 앱 코드(catalog의 .py · templates의 .html)
        # When: 설정 접근 위치와 할인 숫자 · 문구를 직접 적은 위치를 찾는다
        found = source_report()
        # Then: 설정 참조 1곳, 하드코딩 0곳
        self.assertEqual(len(found["setting_reads"]), 1, f"설정 참조: {found['setting_reads']}")
        self.assertEqual(found["literals"], [], f"하드코딩: {found['literals']}")
