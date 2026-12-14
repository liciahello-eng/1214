# 문제 1 원인 분석 — 상품 목록이 상품 수에 비례해 느려진다

코드는 고치지 않았다. 근거는 `docs/request-1.md` · `docs/rules-1.md` · `notes/problems.md` · `harness/CONTRACT-1.md` 「문제 기록」과 직접 열어 본 코드다.

## 1. 요청을 따라간 길

`/products/` → `catalog/urls.py:9` → `catalog/views.py:27` `product_list` → `templates/catalog/product_list.html` → `catalog/models.py`의 `Product` 속성

## 2. 왜 느린가

`product_list`는 상품 쿼리 하나만 만들어 템플릿에 넘긴다(`catalog/views.py:29-36`). 상품마다 필요한 값(종류 · 재료 · 재고 · 별점)은 템플릿이 행마다 꺼낼 때 그때그때 쿼리로 가져온다(N+1).

| 행마다 나가는 쿼리 | 코드 | 쿼리 |
|---|---|---|
| 종류 이름 | `product_list.html:20` `product.category.name` — `select_related`가 없어 외래키를 행마다 읽는다 | 1 |
| 주요 재료 | `product_list.html:23` → `models.py:54` `self.ingredients.order_by("name")` | 1 |
| 재고 | `product_list.html:24` → `models.py:62` `self.stocks.filter(...).aggregate(...)` | 1 |
| 별점 | `product_list.html:27`에서 `product.rating_summary`를 **두 번** 부른다(「리뷰 없음」 비교 + 출력). 부를 때마다 `models.py:68` `self.reviews.filter(...).aggregate(...)` | 2 |
| 합계 | | **5** |

화면 전체에서 행과 무관하게 나가는 쿼리:

- 상품 목록 쿼리 1번. `product_list.html:5`의 `products|length`가 한 번 읽어 결과를 들고 있어서 `for`가 다시 묻지 않는다.
- 종류 필터 `category_nav()` 1번(`views.py:9-13`, `views.py:37`).
- `?category=`가 있으면 `get_object_or_404(Category)` 1번(`views.py:33`).

### 계산이 잰 숫자와 맞는지

| 화면 | 상품 | 계산 | 계산값 | 잰 값(`CONTRACT-1.md` 재현) |
|---|---|---|---|---|
| 전체 | 600 | 600×5 + 상품 1 + 필터 1 | 3,002 | 3,002 |
| 식빵·하드빵 | 120 | 120×5 + 상품 1 + 필터 1 + 종류 조회 1 | 603 | 603 |
| 케이크 | 20 | 20×5 + 상품 1 + 필터 1 + 종류 조회 1 | 103 | 103 |

세 화면 모두 맞는다. 로그인한 브라우저처럼 세션이 있으면 세션 읽기 1번이 더 붙을 수 있다(`catalog/context_processors.py:7`). 측정 도구의 요청에는 세션이 없어 이번 숫자에는 들어 있지 않다(추측: 세션 쿠키가 없는 요청이면 읽지 않는다고 본 것이고, 직접 확인하지 않았다).

시간이 상품 수에 비례해 늘어나는 것도(75.9 → 433.3 → 2,170.1ms) 같은 원인으로 읽힌다. 규칙 R1~R7이 아니라 값을 가져오는 방식이 문제다.

## 3. 고치는 방법 두 가지

공통: 화면에 보이는 값(R1~R7)은 그대로 둔다. 제약 1(한 화면에 모두) · 제약 2(화면 결과를 저장해 두지 않는다)를 지키므로 페이지 나누기와 캐시는 후보에서 뺀다.

### 방법 A — 한꺼번에 미리 읽고, 속성은 읽어 둔 값으로 계산한다 (추천)

- `catalog/views.py`: 상품 쿼리에 `select_related("category")`, `prefetch_related`(재료 · 재고(+매장) · 리뷰)를 건다.
- `catalog/models.py`: `ingredient_names` · `stock_total` · `rating_summary`가 `.filter()` / `.order_by()` 쿼리 대신 `.all()`(미리 읽어 둔 값)에서 파이썬으로 골라 계산한다. 영업 매장만 더하기(R4) · 숨김 리뷰 빼기(R5) · 가나다순 3개(R3)는 같은 규칙을 파이썬으로 옮긴 것이다. 반올림은 지금처럼 `ROUND_HALF_UP`을 그대로 쓴다.
- 템플릿은 바꾸지 않는다. 별점을 두 번 불러도 미리 읽어 둔 값을 계산할 뿐 쿼리가 나가지 않는다.
- 예상 쿼리: 상품 1 + 재료 1 + 재고 1 + 리뷰 1 + 종류 필터 1 = 5개(종류 선택 시 +1). 상품 수와 무관하다.
- 바꾸는 파일 2개. 미리 읽지 않고 부르면(상세 화면) 지금처럼 쿼리 1번으로 그대로 동작한다.
- 위험: 속성이 파이썬으로 계산하므로 R3 · R4 · R5 경계(재료 3개/4개, 휴업 매장 재고, 숨김 리뷰, 4.25 → 4.3)를 테스트로 지켜야 한다. R7은 요청마다 새로 읽으므로 유지된다.

### 방법 B — 데이터베이스에서 합계를 미리 계산해 붙이고, 템플릿이 그 값을 쓴다

- `catalog/views.py`: `annotate`로 영업 매장 재고 합 · 보이는 리뷰 별점 합 · 리뷰 수를 붙이고 재료는 `prefetch_related`.
- `templates/catalog/product_list.html`: 속성 대신 붙인 값을 쓰도록 바꾼다.
- 바꾸는 파일 2개. 하지만 (1) 재고와 리뷰 두 관계를 한 쿼리에서 함께 합치면 행이 겹쳐 합이 부풀 수 있어 서브쿼리로 풀어야 하고, (2) R3 · R5 문구와 반올림 규칙이 템플릿 또는 뷰에 따로 한 벌 더 생겨 상세 화면의 `rating_summary`(`models.py:66`)와 두 곳으로 갈린다.

### 비교

| 기준 | 방법 A | 방법 B |
|---|---|---|
| 바꾸는 파일 | 2개(`views.py` · `models.py`) | 2개(`views.py` · `product_list.html`) |
| 화면 값 유지 | 규칙 코드가 한 곳(`models.py`)에 남는다 | 규칙 코드가 두 곳으로 갈린다 |
| 쿼리 수 | 5개(상수) | 약 3~4개(상수) |
| 위험 | 파이썬 계산 경계 | 합 중복 · 규칙 이중 관리 |

파일 수는 같다. 화면 값이 그대로여야 한다는 조건에서 규칙이 한 곳에 남는 **방법 A를 추천**한다.

## 4. 어디까지 영향이 가나 (방법 A 기준)

| 바꿀 코드 | 쓰는 곳 | 영향을 받는 화면 · 기능 |
|---|---|---|
| `models.py` `ingredient_names` | `product_list.html:23` 만 쓴다 | 상품 목록의 주요 재료 칸(R3) |
| `models.py` `stock_total` | `product_list.html:24` 만 쓴다 | 상품 목록의 재고 칸(R4) |
| `models.py` `rating_summary` | `product_list.html:27`(2번), **`product_detail.html:21`** | 상품 목록의 별점 칸(R5), **상품 상세의 리뷰 별점 줄(새 기능)** |
| `views.py` `product_list` | `catalog/urls.py:9` | 상품 목록 전체와 종류 필터(R1 · R2 · R6 · R7) |

- `product_list`는 홈(`home.html:11-13`) · 상품 상세(`product_detail.html:5`) · 주문 완료 화면(`order_complete.html:20`)의 링크가 가리키는 화면이라, 링크가 같은 목록으로 이어지는지만 보면 된다.
- 상품 상세의 별점 줄은 같은 속성을 쓰는데 지킬 기능 체크리스트(`notes/keep-1.md`)에 없다. 테스트로 지켜야 한다.
- 이번에 건드리지 않는 것: 회원가 칸(`product_list.html:14,22`, `catalog/context_processors.py`, `templatetags/member.py`)은 요청 2, 픽업 예약은 요청 3이다.
- 재고를 줄이는 주문 쪽 코드(`shop_views.py`)가 이 속성을 쓰는지 검색했고 쓰지 않았다(`stock_total` · `ingredient_names` · `rating_summary` 검색 결과가 위 두 템플릿뿐).

## 5. 지킬 기능 후보

R1 ~ R7(`harness/CONTRACT-1.md` 「지킬 기능」)에 더해:

- 상품 상세 화면의 별점 줄(새 기능): 숨김 리뷰를 뺀 평균 · 리뷰 수 · 「리뷰 없음」이 지금과 같다.
- 종류 필터 링크의 상품 수 표시(`category_nav`)는 이번에 바꾸지 않아 영향이 없다(참고).

## 6. 확인하지 못한 것 (추측)

- 상품 상세 화면의 쿼리 수 변화는 재지 않았다.
- 방법 A의 예상 쿼리 5개는 코드로 센 값이다. 고친 뒤 `check.py 1 --label after`로 확인한다.
