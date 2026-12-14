"""문제 3 픽업 예약 — 회귀 테스트: 고치기 전후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-3.md의 RP1~RP6 · 제약 1~3 · 결정 테이블 E1~E9)과
지킬 기능 체크리스트(notes/keep-3.md)의 정답 데이터셋으로 정했다. 지금 화면 값을 베끼지 않았다.
화면의 결과 문구(#result-message)와 저장된 예약 · 매장 알림 수로만 확인하고, 쿼리 모양이나 함수 이름은 보지 않는다.
테스트 이름의 번호(ok · rp2 ...)는 harness/CONTRACT-3.md 「지킬 기능」 표의 번호다.
지금 시각은 2026-12-01(화) 14:00(서울)으로 고정한다(제공 도구 flow.frozen_now).
휴무 요일(월요일) 판단이 걸린 입력은 재현 테스트(test_3_problem.py)가 맡는다. 여기서는 휴무 판단이 이기지 않는 입력만 쓴다.
"""

import re

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity, Reservation
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"
SLUG = "walnut-campagne"
DONE = re.compile(r"^예약 완료: 확인 번호 P\d{5}$")

MSG_QUANTITY = "한 번에 1~10개까지 예약할 수 있습니다."
MSG_DATE_RANGE = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_HOURS = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_LEAD = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."


def msg_limit(remaining):
    return f"선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 {remaining}개)."


class PickupTestCase(TestCase):
    """본점(08:00~20:00, 월요일 휴무) · 호두 깜빠뉴 · 지금 2026-12-01(화) 14:00."""

    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        self.bread = make_category("빵", "bread")
        self.product = make_product("호두 깜빠뉴", self.bread, slug=SLUG)
        freeze = frozen_now(NOW)
        freeze.__enter__()
        self.addCleanup(freeze.__exit__, None, None, None)

    def attempt(self, quantity, date, time, slug=SLUG):
        """화면에서 예약하고, 결과 문구와 이번에 늘어난 저장 수(예약 · 알림)를 돌려준다."""
        before = saved_counts()
        result = reserve(self.client, self.store, slug, quantity, date, time)
        after = saved_counts()
        return result, {key: after[key] - before[key] for key in after}

    def given_reserved(self, quantity, date, time, slug=SLUG):
        result, _ = self.attempt(quantity, date, time, slug)
        self.assertTrue(result["ok"], f"Given의 예약이 받아지지 않았다: {result}")

    def assert_done(self, result, saved):
        self.assertRegex(result["message"], DONE)
        self.assertEqual(saved, {"reservations": 1, "notifications": 1})

    def assert_rejected(self, result, saved, text):
        self.assertEqual(result["message"], text)
        self.assertEqual(saved, {"reservations": 0, "notifications": 0})


class PickupFeaturesTest(PickupTestCase):
    # 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 (OK) · F-PICKUP-001 · T-PICKUP-001-FUNC-001
    def test_ok_valid_reservation_saves_one_reservation_and_one_notification(self):
        # Given: 규칙을 모두 지키는 입력 두 건(12-02 11:00 2개, 12-03 11:00 1개)
        # When: 화면에서 차례로 예약한다
        first, saved_first = self.attempt(2, "2026-12-02", "11:00")
        # Then: 「예약 완료」와 함께 예약 1건 · 알림 1건이 저장된다
        self.assert_done(first, saved_first)
        second, saved_second = self.attempt(1, "2026-12-03", "11:00")
        self.assert_done(second, saved_second)
        # Then: 합계도 예약 2건 · 알림 2건이다
        self.assertEqual(saved_counts(), {"reservations": 2, "notifications": 2})

    # 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 (RP2) · F-PICKUP-002 · T-PICKUP-002-FUNC-001
    def test_rp2_pickup_time_within_business_hours_until_30_min_before_close(self):
        # Given: 본점 08:00~20:00, 12-02(수) 수량 2. 정답 데이터셋: 19:30 · 08:00은 받고 19:31 · 07:59는 안내
        rows = [("19:30", True), ("19:31", False), ("08:00", True), ("07:59", False)]
        for time, accepted in rows:
            with self.subTest(time=time):
                # When
                result, saved = self.attempt(2, "2026-12-02", time)
                # Then
                if accepted:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, MSG_HOURS)

    # 픽업은 지금부터 2시간 뒤부터 받는다 (RP3) · F-PICKUP-003 · T-PICKUP-003-FUNC-001
    def test_rp3_pickup_from_two_hours_after_now(self):
        # Given: 지금 14:00, 12-01(오늘) 수량 2. 정답 데이터셋: 16:00은 받고 15:59 · 15:30은 안내
        rows = [("16:00", True), ("15:59", False), ("15:30", False)]
        for time, accepted in rows:
            with self.subTest(time=time):
                # When
                result, saved = self.attempt(2, "2026-12-01", time)
                # Then
                if accepted:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, MSG_LEAD)

    # 픽업 날짜는 오늘부터 7일 이내만 받는다 (RP4) · F-PICKUP-004 · T-PICKUP-004-FUNC-001
    def test_rp4_pickup_date_within_seven_days(self):
        # Given: 지금 12-01(화), 11:00 수량 2. 정답 데이터셋: 12-08(7일째)은 받고 12-09는 안내
        rows = [("2026-12-08", True), ("2026-12-09", False)]
        for date, accepted in rows:
            with self.subTest(date=date):
                # When
                result, saved = self.attempt(2, date, "11:00")
                # Then
                if accepted:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, MSG_DATE_RANGE)

    # 한 번에 1~10개만 받는다 (RP5) · F-PICKUP-005 · T-PICKUP-005-FUNC-001
    def test_rp5_quantity_one_to_ten(self):
        # Given: 12-02(수) 11:00, 하루 한도 20. 정답 데이터셋: 수량 1 · 10은 받고 0 · 11은 안내
        rows = [(1, True), (10, True), (0, False), (11, False)]
        for quantity, accepted in rows:
            with self.subTest(quantity=quantity):
                # When
                result, saved = self.attempt(quantity, "2026-12-02", "11:00")
                # Then
                if accepted:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, MSG_QUANTITY)

    # 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 (RP6) · F-PICKUP-006 · T-PICKUP-006-FUNC-001
    def test_rp6_same_slot_pileup_over_daily_limit_shows_remaining(self):
        # Given: 본점 · 호두 깜빠뉴 하루 한도 12개, 12-02 11:00에 10개가 이미 있다
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        make_product("호밀빵", self.bread, slug="rye-bread")
        # 정답 데이터셋: (이미 있는 예약[(수량, 상품)], 이번 수량) → 정답(None이면 예약 완료, 글자면 그 안내)
        rows = [
            ([(10, SLUG)], 3, msg_limit(2)),  # 10 + 3 = 13 > 12
            ([(10, SLUG)], 2, None),  # 10 + 2 = 12, 한도를 딱 채운다
            ([(10, SLUG), (2, SLUG)], 1, msg_limit(0)),  # 12 + 1 = 13
            ([(10, "rye-bread")], 3, None),  # 다른 상품의 예약은 세지 않는다
        ]
        for existing, quantity, expected in rows:
            with self.subTest(existing=existing, quantity=quantity):
                Reservation.objects.all().delete()
                for count, slug in existing:
                    self.given_reserved(count, "2026-12-02", "11:00", slug)
                # When: 같은 시각(11:00)에 예약한다
                result, saved = self.attempt(quantity, "2026-12-02", "11:00")
                # Then
                if expected is None:
                    self.assert_done(result, saved)
                else:
                    self.assert_rejected(result, saved, expected)

    # 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 (PRIO) · F-PICKUP-007 · T-PICKUP-007-FUNC-001
    def test_prio_highest_priority_message_only(self):
        # Given: 호두 깜빠뉴 하루 한도 1개(수량 2면 한도도 어긴다). 순서: 수량 → 날짜 범위 → 휴무 → 영업시간 → 2시간 → 한도
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=1)
        # 정답 데이터셋: (수량, 날짜, 시각, 함께 어긴 규칙) → 가장 높은 안내 하나
        rows = [
            (11, "2026-12-09", "11:00", "수량 + 날짜 범위", MSG_QUANTITY),
            (11, "2026-12-07", "11:00", "수량 + 휴무(월요일)", MSG_QUANTITY),
            (11, "2026-12-02", "19:45", "수량 + 영업시간", MSG_QUANTITY),
            (2, "2026-12-09", "19:45", "날짜 범위 + 영업시간", MSG_DATE_RANGE),
            (2, "2026-12-14", "11:00", "날짜 범위 + 휴무(월요일)", MSG_DATE_RANGE),
            (2, "2026-12-01", "07:30", "영업시간 + 2시간", MSG_HOURS),
            (2, "2026-12-02", "19:45", "영업시간 + 한도", MSG_HOURS),
            (2, "2026-12-01", "15:00", "2시간 + 한도", MSG_LEAD),
            (2, "2026-12-02", "11:00", "한도만", msg_limit(1)),
        ]
        for quantity, date, time, which, expected in rows:
            with self.subTest(which=which):
                # When
                result, saved = self.attempt(quantity, date, time)
                # Then: 안내는 정확히 하나이고 아무것도 저장하지 않는다
                self.assert_rejected(result, saved, expected)
