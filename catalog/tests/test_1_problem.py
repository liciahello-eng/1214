"""문제 1 상품 목록 — 재현 테스트: 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다."""

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from catalog.tests.factories import make_category, make_products, make_store


def count_queries(client):
    with CaptureQueriesContext(connection) as captured:
        client.get("/products/")
    return len(captured.captured_queries)


class QueryCountTest(TestCase):
    # 목록을 여는 쿼리 수가 상품 수와 무관하다
    def test_g1_query_count_does_not_grow_with_products(self):
        category = make_category("대량", "bulk", display_order=1)
        stores = [make_store(), make_store(), make_store(is_open=False)]
        make_products(5, category, stores)
        self.client.get("/products/")  # 처음 한 번은 버린다(준비 쿼리가 섞이지 않게)
        few = count_queries(self.client)
        make_products(20, category, stores)
        many = count_queries(self.client)
        self.assertEqual(many, few, f"상품 5개 → 쿼리 {few}개, 상품 25개 → 쿼리 {many}개({many - few}개 증가)")
        self.assertLessEqual(few, 8, f"상품 5개 → 쿼리 {few}개(8개 이하여야 한다)")
