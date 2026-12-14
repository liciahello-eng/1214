"""문제 2 회원가 — 회귀 테스트: 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-2.md)과 지킬 기능 체크리스트(notes/keep-2.md)의 정답 데이터셋으로 정했다.
화면에 보이는 글자(상세 · 목록 · 장바구니 · 주문 · 배너)로만 확인하고, 계산 함수 이름이나 쿼리는 보지 않는다.
테스트 이름의 번호(p1 · p2 ...)는 harness/CONTRACT-2.md 「지킬 기능」 표의 번호다.

장바구니 단가(10원 미만 버림 경계, 정가 4,350원)가 지금 규칙과 다른 것은 알려진 버그라 재현 테스트(C1)가 맡는다.
그래서 이 파일의 회귀 테스트는 장바구니 값을 10원 미만이 남지 않는 정가(5,000 · 2,990원은 반올림해도 같다)로만 읽는다.
"""

import re

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices, set_tier

BANNER = re.compile(r'id="member-banner"[^>]*>(.*?)</', re.S)


def banner_on(client, url):
    match = BANNER.search(client.get(url).content.decode("utf-8"))
    return " ".join(match.group(1).split()) if match else ""


class PricingFeatureTest(TestCase):
    def setUp(self):
        self.bread = make_category("식빵", "bread")

    def product(self, price):
        return make_product(f"빵{price}", self.bread, price=price)

    # 일반 등급에는 모든 화면에서 정가가 보인다 (P1) · F-PRICING-001 · T-PRICING-001-FUNC-001
    def test_p1_basic_sees_list_price_everywhere(self):
        # Given: 일반 등급 · 정가 · 수량 → 모든 화면의 단가와 금액 (10원 미만이 남는 정가와 없는 정가, 수량 1과 2)
        dataset = [
            (4350, 1, "4,350원", "4,350원"),
            (5000, 2, "5,000원", "10,000원"),
        ]
        for price, quantity, unit, total in dataset:
            with self.subTest(price=price, quantity=quantity):
                product = self.product(price)
                # When: 일반 등급으로 목록 → 상세 → 장바구니 → 주문을 따라 간다
                seen = screen_prices(self.client, product.slug, quantity=quantity, tier="basic")
                # Then: 어느 화면에도 할인이 없다
                self.assertEqual(seen["list"], unit)
                self.assertEqual(seen["detail"], unit)
                self.assertEqual(seen["cart_unit"], unit)
                self.assertEqual(seen["order_unit"], unit)
                self.assertEqual(seen["cart_total"], total)
                self.assertEqual(seen["order_total"], total)
                self.assertEqual(seen["banner"], "")

    # 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 (P2) · F-PRICING-002 · T-PRICING-002-FUNC-001
    def test_p2_gold_price_by_dataset(self):
        # Given: 골드 등급 · 정가 → 회원가 (10% 할인, 10원 미만 버림)
        #   4,350 × 90 ÷ 100 = 3,915 → 3,910 / 5,000 → 4,500 / 2,990 → 2,691 → 2,690
        dataset = [(4350, "3,910원"), (5000, "4,500원"), (2990, "2,690원")]
        for price, expected in dataset:
            with self.subTest(price=price):
                product = self.product(price)
                # When: 골드 등급으로 화면을 따라 간다
                seen = screen_prices(self.client, product.slug, quantity=1, tier="gold")
                # Then: 목록 · 상세 · 주문이 같은 회원가를 보인다 (장바구니 단가는 C1이 읽는다)
                self.assertEqual(seen["list"], expected)
                self.assertEqual(seen["detail"], expected)
                self.assertEqual(seen["order_unit"], expected)
                self.assertEqual(seen["order_total"], expected)

    # 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-001
    def test_p3_line_and_total_by_dataset(self):
        # Given: 등급 · 정가 · 수량 → 단가 · 줄 금액 (한 상품이면 합계 = 줄 금액)
        dataset = [
            ("basic", 4350, 1, "4,350원", "4,350원"),
            ("basic", 4350, 3, "4,350원", "13,050원"),
            ("gold", 5000, 2, "4,500원", "9,000원"),
            ("gold", 2990, 2, "2,690원", "5,380원"),
        ]
        for tier, price, quantity, unit, line in dataset:
            with self.subTest(tier=tier, price=price, quantity=quantity):
                product = self.product(price)
                # When
                seen = screen_prices(self.client, product.slug, quantity=quantity, tier=tier)
                # Then: 장바구니와 주문이 같은 줄 금액 · 합계를 보인다
                self.assertEqual(seen["cart_unit"], unit)
                self.assertEqual(seen["cart_line"], line)
                self.assertEqual(seen["cart_total"], line)
                self.assertEqual(seen["order_unit"], unit)
                self.assertEqual(seen["order_total"], line)

    # 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-002
    def test_p3_total_sums_lines(self):
        # Given: 일반 등급, 4,350원 × 1 + 5,000원 × 2 담기 → 합계 4,350 + 10,000 = 14,350원
        first, second = self.product(4350), self.product(5000)
        set_tier(self.client, "basic")
        self.client.post("/cart/clear/")
        self.client.post(f"/cart/add/{first.slug}/", {"quantity": 1})
        self.client.post(f"/cart/add/{second.slug}/", {"quantity": 2})
        # When: 장바구니를 열고 주문한다
        cart = self.client.get("/cart/").content.decode("utf-8")
        order = self.client.post("/order/", follow=True).content.decode("utf-8")
        # Then: 장바구니 합계와 주문 금액이 줄 금액의 합이다
        self.assertRegex(cart, r'id="cart-total"[^>]*>\s*14,350원')
        self.assertRegex(order, r'id="order-total"[^>]*>\s*14,350원')

    # 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 (P4) · F-PRICING-004 · T-PRICING-004-FUNC-001
    def test_p4_banner_matches_rate_on_every_screen(self):
        # Given: 설정의 골드 할인율 10%, 골드 등급 → 배너 「골드 회원 10% 할인」, 일반 등급에는 배너 없음
        product = self.product(4350)
        seen = screen_prices(self.client, product.slug, quantity=1, tier="gold")
        # When: 골드 등급으로 여러 화면을 연다
        screens = ["/", "/products/", f"/products/{product.slug}/", "/cart/"]
        # Then: 모든 화면의 배너가 실제 적용 할인율(10% → 상세 회원가 3,910원)과 같다
        self.assertEqual(seen["detail"], "3,910원")
        for url in screens:
            with self.subTest(url=url):
                self.assertEqual(banner_on(self.client, url), "골드 회원 10% 할인")
        set_tier(self.client, "basic")
        for url in screens:
            with self.subTest(url=url, tier="basic"):
                self.assertEqual(banner_on(self.client, url), "")
