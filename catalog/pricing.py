"""회원가 계산의 유일한 자리. 할인율은 운영 설정 MEMBER_DISCOUNT_RATES에서만 읽는다(업무 규칙 P2 · 제약 1 · 2).

상세 · 장바구니 · 주문 · 상품 목록 · 헤더 배너가 모두 이 모듈의 함수를 부른다.
"""

from django.conf import settings


def discount_rate(tier):
    """회원 등급의 할인율(%). 설정 한 곳에서만 읽는다."""
    return settings.MEMBER_DISCOUNT_RATES[tier]


def member_price(price, tier):
    """정가와 회원 등급으로 화면에 보일 단가(원). 할인이 없으면 정가 그대로, 있으면 10원 미만을 버린다(P1 · P2)."""
    rate = discount_rate(tier)
    if not rate:
        return price
    discounted = price * (100 - rate) // 100
    return discounted - discounted % 10
