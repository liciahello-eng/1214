"""상품 목록 표의 회원가 칸과 헤더 배너에 쓰는 템플릿 필터. 계산은 catalog/pricing.py가 한다.

    {% load member %}
    {{ product.price|member_price:member_tier|won }}
    {{ member_tier|discount_rate }}
"""

from django import template

from catalog import pricing

register = template.Library()


@register.filter
def member_price(price, tier):
    """정가와 회원 등급으로 목록에 보일 회원가(원)."""
    return pricing.member_price(price, tier)


@register.filter
def discount_rate(tier):
    """회원 등급의 할인율(%). 헤더 배너 문구에 쓴다."""
    return pricing.discount_rate(tier)
