"""문제 3 픽업 예약 — 재현 테스트: 고치기 전에는 실패가 정상, 고친 뒤 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-3.md의 RP1 · RP6 · 결정 테이블 E2 · E3 · E8 · E9)으로 정했다.
지금 화면의 결과(월요일 예약 완료 · 한도를 넘긴 예약 완료)는 알려진 버그라 정답으로 옮기지 않았다.
harness/CONTRACT-3.md 「재현」 표의 다섯 경우와 맞춘다. 지금 시각은 2026-12-01(화) 14:00(서울)으로 고정한다.
"""

import re

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity, Reservation
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"
SLUG = "walnut-campagne"
DONE = re.compile(r"^예약 완료: 확인 번호 P\d{5}$")


class PickupProblemTestCase(TestCase):
    """본점(08:00~20:00, 월요일 휴무) · 호두 깜빠뉴 · 지금 2026-12-01(화) 14:00."""

    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        self.product = make_product("호두 깜빠뉴", make_category("빵", "bread"), slug=SLUG)
        freeze = frozen_now(NOW)
        freeze.__enter__()
        self.addCleanup(freeze.__exit__, None, None, None)

    def attempt(self, quantity, date, time):
        before = saved_counts()
        result = reserve(self.client, self.store, SLUG, quantity, date, time)
        after = saved_counts()
        return result, {key: after[key] - before[key] for key in after}

    def assert_done(self, result, saved):
        self.assertRegex(result["message"], DONE)
        self.assertEqual(saved, {"reservations": 1, "notifications": 1})

    def assert_rejected(self, result, saved, text):
        self.assertEqual(result["message"], text)
        self.assertEqual(saved, {"reservations": 0, "notifications": 0})


class ClosedWeekdayTest(PickupProblemTestCase):
    # 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 (C1) · F-PICKUP-008 · T-PICKUP-008-REG-001
    def test_c1_closed_weekday_rejected_and_other_day_accepted(self):
        # Given: 본점은 월요일 휴무. 정답 데이터셋: 12-07(월) 11:00 2개는 휴무 안내로 거절, 12-06(일) 11:00 2개는 예약 완료 (E2 · E3)
        rows = [
            ("2026-12-07", "선택한 날(월요일)은 본점 휴무일입니다."),
            ("2026-12-06", None),
        ]
        for date, expected in rows:
            with self.subTest(date=date):
                # When
                result, saved = self.attempt(2, date, "11:00")
                # Then
                if expected is None:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, expected)


class DailyLimitTest(PickupProblemTestCase):
    # 하루 한도는 시각이 달라도 그날 합계로 센다 (C2) · F-PICKUP-009 · T-PICKUP-009-REG-001
    def test_c2_daily_limit_counts_all_times_of_the_day(self):
        # Given: 본점 · 호두 깜빠뉴 하루 한도 12개
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        # 정답 데이터셋: (이미 있는 예약(날짜, 시각, 수량), 이번 예약(날짜, 시각, 수량)) → 정답(None이면 예약 완료)
        rows = [
            (("2026-12-02", "11:00", 10), ("2026-12-02", "12:00", 3), "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."),  # E8: 10 + 3 > 12
            (("2026-12-02", "11:00", 10), ("2026-12-02", "12:00", 2), None),  # E9: 10 + 2 = 12
            (("2026-12-03", "11:00", 10), ("2026-12-02", "12:00", 10), None),  # 다른 날의 예약은 세지 않는다
        ]
        for (given_date, given_time, given_quantity), (date, time, quantity), expected in rows:
            with self.subTest(given=(given_date, given_time, given_quantity), new=(date, time, quantity)):
                Reservation.objects.all().delete()
                first, _ = self.attempt(given_quantity, given_date, given_time)
                self.assertTrue(first["ok"], f"Given의 예약이 받아지지 않았다: {first}")
                # When: 같은 날 다른 시각에(또는 다른 날에) 예약한다
                result, saved = self.attempt(quantity, date, time)
                # Then
                if expected is None:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, expected)
