"""문제 1 상품 목록 — 회귀 테스트: 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-1.md)과 지킬 기능 체크리스트(notes/keep-1.md)의 정답 데이터셋으로 정했다.
화면에 보이는 글자(표의 칸)로만 확인하고, 쿼리 모양이나 함수 이름은 보지 않는다.
테스트 이름의 번호(r1 · c1 ...)는 harness/CONTRACT-1.md 「지킬 기능」 표의 번호다.
"""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows

DETAIL_RATING = re.compile(r"<h2>리뷰\s*<span[^>]*>(.*?)</span>", re.S)


def list_rows(client, url="/products/"):
    return read_rows(client.get(url).content)


def cell(client, product_name, col):
    return by_name(list_rows(client))[product_name][col]


class StockTest(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)
        self.main, self.gangnam = make_store("본점"), make_store("강남점")
        self.closed = make_store("수원점", is_open=False)

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_sold_out_at_zero_and_count_at_one(self):
        # 영업 매장 재고 0개 → 「품절」 / 1개 → 「1개」 (결과가 바뀌는 값과 한 칸 넘은 값)
        make_product("재고 없음", self.cake, stocks=[(self.main, 0)])
        make_product("재고 하나", self.cake, stocks=[(self.main, 1)])
        self.assertEqual(cell(self.client, "재고 없음", "stock"), "품절")
        self.assertEqual(cell(self.client, "재고 하나", "stock"), "1개")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_adds_open_stores_only(self):
        # 영업 매장 3개 + 4개 + 휴업 매장 10개 → 3 + 4 = 「7개」(리뷰도 함께 있어 합이 부풀지 않는지 본다)
        make_product("재고 둘", self.cake, stocks=[(self.main, 3), (self.gangnam, 4), (self.closed, 10)],
                     reviews=[4, 5, (1, True)])
        self.assertEqual(cell(self.client, "재고 둘", "stock"), "7개")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_closed_store_only_is_sold_out(self):
        # 휴업 매장에만 재고 5개 → 「품절」
        make_product("휴업만", self.cake, stocks=[(self.closed, 5)], reviews=[3, 4])
        self.assertEqual(cell(self.client, "휴업만", "stock"), "품절")


class VisibilityAndOrderTest(TestCase):
    # 판매 중인 상품만 목록에 보인다
    def test_r1_shows_active_products_only(self):
        # 판매 중 5개 + 판매 중지 1개 → 5줄만 보이고 판매 중지 상품은 없다
        cake = make_category("케이크", "cake", display_order=1)
        for i in range(5):
            make_product(f"판매 {i}", cake)
        make_product("중지 상품", cake, is_active=False)
        shown = names(list_rows(self.client))
        self.assertEqual(len(shown), 5, f"판매 중 5개 + 중지 1개 → 목록 {len(shown)}줄")
        self.assertNotIn("중지 상품", shown)

    # 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_category_order_then_name_order(self):
        # 종류 순서 · 이름순과 다르게 등록한 상품: 식빵(순서 2)을 먼저 만들고, 같은 종류의 이름도 가나다 반대로 등록한다
        # 종류 이름순이면 식빵이 먼저지만 표시 순서는 케이크(1)가 먼저다
        bread = make_category("식빵", "bread", display_order=2)
        cake = make_category("케이크", "cake", display_order=1)
        make_product("우유 식빵", bread)
        make_product("호두 롤", cake)
        make_product("녹차 롤", cake)
        self.assertEqual(names(list_rows(self.client)), ["녹차 롤", "호두 롤", "우유 식빵"])


class IngredientsTest(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_three_ingredients_all_shown(self):
        # 재료 3개 → 3개 모두 표시(「외 0개」가 붙지 않는다)
        make_product("재료 셋", self.cake, ingredients=["버터", "밀가루", "달걀"])
        self.assertEqual(cell(self.client, "재료 셋", "ingredients"), "달걀, 밀가루, 버터")

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_four_ingredients_cut_to_three_plus_rest(self):
        # 재료 4개 → 3개 + 「외 1개」
        make_product("재료 넷", self.cake, ingredients=["설탕", "버터", "밀가루", "달걀"])
        self.assertEqual(cell(self.client, "재료 넷", "ingredients"), "달걀, 밀가루, 버터 외 1개")

    # 주요 재료는 가나다순으로 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_sorted_by_name_not_insertion_order(self):
        # 이름순과 다르게 넣은 재료(호두, 버터, 밀가루, 설탕, 달걀) → 달걀, 밀가루, 버터 외 2개
        make_product("재료 다섯", self.cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        self.assertEqual(cell(self.client, "재료 다섯", "ingredients"), "달걀, 밀가루, 버터 외 2개")


class RatingTest(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_average_without_hidden_rounds_half_up(self):
        # 보이는 리뷰 4 · 4 · 5 · 4점 + 숨김 1점 → (4+4+5+4)÷4 = 4.25 → 「4.3 (4)」
        make_product("별점 상품", self.cake, reviews=[4, 4, 5, 4, (1, True)])
        self.assertEqual(cell(self.client, "별점 상품", "rating"), "4.3 (4)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_one_step_below_rounding_boundary(self):
        # 보이는 리뷰 4 · 4 · 4 · 4 · 5점 → 21÷5 = 4.2 → 「4.2 (5)」 (반올림 경계 바로 아래)
        make_product("아래 상품", self.cake, reviews=[4, 4, 4, 4, 5])
        self.assertEqual(cell(self.client, "아래 상품", "rating"), "4.2 (5)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_no_reviews_and_only_hidden_reviews(self):
        # 리뷰 0개 → 「리뷰 없음」 / 숨김 리뷰만 있어도 보이는 리뷰가 없으므로 「리뷰 없음」
        make_product("리뷰 없는 상품", self.cake)
        make_product("숨김만 있는 상품", self.cake, reviews=[(1, True)])
        self.assertEqual(cell(self.client, "리뷰 없는 상품", "rating"), "리뷰 없음")
        self.assertEqual(cell(self.client, "숨김만 있는 상품", "rating"), "리뷰 없음")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_single_review(self):
        # 리뷰 1개(5점) → 「5.0 (1)」
        make_product("하나 상품", self.cake, reviews=[5])
        self.assertEqual(cell(self.client, "하나 상품", "rating"), "5.0 (1)")

    # 상품 상세의 별점도 목록과 같게 보인다
    def test_c1_detail_rating_matches_list(self):
        # 목록과 같은 데이터 네 가지를 상세 화면에서도 읽는다
        cases = {
            "상세 4.3": ([4, 4, 5, 4, (1, True)], "4.3 (4)"),
            "상세 4.2": ([4, 4, 4, 4, 5], "4.2 (5)"),
            "상세 5.0": ([5], "5.0 (1)"),
            "상세 없음": ([(1, True)], "리뷰 없음"),
        }
        for name, (reviews, expected) in cases.items():
            with self.subTest(상품=name):
                product = make_product(name, self.cake, reviews=reviews)
                detail = self.client.get(f"/products/{product.slug}/").content.decode("utf-8")
                shown = " ".join(DETAIL_RATING.search(detail).group(1).split())
                self.assertEqual(shown, expected, f"상세 별점 「{shown}」, 기대 「{expected}」")
                self.assertEqual(cell(self.client, name, "rating"), expected)


class LinkAndFilterTest(TestCase):
    # 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        # slug가 cake-001이면 /products/cake-001/ 로 이어지고, 그 화면이 열린다
        cake = make_category("케이크", "cake", display_order=1)
        make_product("링크 상품", cake, slug="cake-001")
        row = by_name(list_rows(self.client))["링크 상품"]
        self.assertEqual(row["href"], "/products/cake-001/")
        response = self.client.get(row["href"])
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "링크 상품")

    # 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_category_filter_shows_that_category_only(self):
        # 종류 필터 ?category=cake → 케이크 상품만, 판매 중지 상품은 없다
        cake = make_category("케이크", "cake", display_order=1)
        bread = make_category("식빵", "bread", display_order=2)
        make_product("케이크 상품", cake)
        make_product("케이크 중지", cake, is_active=False)
        make_product("식빵 상품", bread)
        self.assertEqual(names(list_rows(self.client, "/products/?category=cake")), ["케이크 상품"])
        self.assertEqual(names(list_rows(self.client, "/products/?category=bread")), ["식빵 상품"])


class FreshnessTest(TestCase):
    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_stock_change_shows_on_next_request(self):
        # 본점 재고 3 + 강남점 4 = 「7개」 → 본점을 8로 바꾸고 새로 고침 → 8 + 4 = 「12개」
        cake = make_category("케이크", "cake", display_order=1)
        main, gangnam = make_store("본점"), make_store("강남점")
        make_product("변하는 재고", cake, stocks=[(main, 3), (gangnam, 4)])
        self.assertEqual(cell(self.client, "변하는 재고", "stock"), "7개")
        Stock.objects.filter(store=main).update(quantity=8)
        self.assertEqual(cell(self.client, "변하는 재고", "stock"), "12개")

    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_review_change_shows_on_next_request(self):
        # 리뷰 4점 1개 → 「4.0 (1)」 → 5점 리뷰를 더하고 새로 고침 → 「4.5 (2)」
        cake = make_category("케이크", "cake", display_order=1)
        product = make_product("변하는 리뷰", cake, reviews=[4])
        self.assertEqual(cell(self.client, "변하는 리뷰", "rating"), "4.0 (1)")
        Review.objects.create(product=product, rating=5)
        self.assertEqual(cell(self.client, "변하는 리뷰", "rating"), "4.5 (2)")
