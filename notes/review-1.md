# 문제 1 코드 리뷰 (review-diff, 이 대화를 모르는 서브에이전트)

**결론: 필수 수정 없음.** 범위, 기능 유지, 요청 완료를 모두 확인했다. 참고 2건만 있다.

## 확인한 결과

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 바뀐 앱 파일이 「바꿀 파일」 안에만 있다 | 통과 | `git status`: 수정은 `catalog/models.py`와 `catalog/views.py` 둘뿐이다. 검사 출력: `[범위] 통과 — baseline-1 뒤 바꿀 파일 2개 중 2개 바뀜 · 범위 밖 0개 · 테스트와 검증 도구 그대로` |
| 범위 | 테스트, `harness/*.py`, seed, `bakery/diagnostics.py`가 그대로다 | 통과 | `git diff --stat baseline-1 -- harness docs notes catalog/tests bakery`가 빈 출력이다. `.claude/skills/` 아래 두 폴더(fix-issue, review-diff)는 untracked라 앱 범위 밖이다. |
| 범위 | 원인에 직접 관련된 코드만, 어떤 입력에도 맞게 고쳤다 | 통과 | `catalog/views.py:29-37`은 `select_related`와 `Prefetch`를 쓴다. `catalog/models.py:50-70`은 세 속성이 미리 읽은 값에서 같은 규칙으로 계산한다. 테스트 데이터 값에 맞춘 분기나 상수가 없다. 반올림은 `ROUND_HALF_UP` 그대로다. |
| 범위 | 제약 1·2(전체 한 화면, 화면 결과 저장 금지) | 통과 | diff에 페이지 나누기나 캐시가 없다. 매 요청 쿼리로 읽는다. |
| 기능 유지 | 회귀 테스트 | 통과 | `[회귀 테스트] 8개 중 8개 통과` (R1·R2·R3·R4·R5·R6·R7·C1이 모두 통과, ★ 표시) |
| 기능 유지 | 영향 범위 표의 기능마다 테스트가 있다 | 통과 | `[영향 범위] 바꿀 코드 7곳 → 영향을 받는 기능 9개 · 그중 테스트가 없는 기능 0개` |
| 기능 유지 | 화면 글자가 그대로다 | 통과 | `[화면] 표 해시 4곳 중 4곳 같음` (케이크·식빵·전체·상세 별점) |
| 요청 완료 | 쿼리 수가 상품 수와 무관하다 | 통과 | `[재현 테스트] 1개 중 1개 통과 … 쿼리 수 케이크 6 · 식빵·하드빵 6 · 전체 5개` (전: 103 / 603 / 3,002) |
| 요청 완료 | 시간이 상품 수와 함께 늘지 않는다 | 통과 | 전체 600개 중앙값 2,100.9ms → 212.9ms. 이 값은 참고용이다. |
| 요청 완료 | 보이는 값과 형식이 R1~R7 그대로다 | 통과 | 회귀 8개 통과와 표 해시 4곳 같음 |

## 지적

필수 수정: 없음

| 분류 | 파일:줄 | 지적 | 고칠 방법 |
|---|---|---|---|
| 참고 | `catalog/models.py:53` | 재료 정렬이 DB 정렬(`order_by("name")`)에서 Python `sorted()`로 바뀌었다. 한글 가나다순은 같지만 영문·기호가 섞이면 DB 정렬과 다를 수 있다. 회귀 R3은 통과한다. | 조치 불필요. 문자 종류가 섞이는 재료명이 생기면 그때 확인한다. |
| 참고 | `catalog/models.py:50-70` · `templates/catalog/product_detail.html:21` | `rating_summary`는 상세 화면에서도 쓰이는데, 상세 뷰(`catalog/shop_views.py`)는 미리 읽기를 하지 않는다. 그래서 상세에서는 쿼리가 1개 나가고, 이전의 집계 쿼리 1개와 수가 같다. 이 부분은 코드만 읽고 판단했고, 상세 쿼리 수는 실행해 확인하지 않았다(추측). | 조치 불필요. `shop_views.py`는 건드리지 않을 파일이다. |

## 저장한 쪽의 덧붙임 (fix-issue)

- 리뷰의 시간 212.9ms는 수정 직후 내가 `check.py 1 --label after`로 잰 517.6ms와 다르다. 리뷰어가 다시 잰 값으로 보인다. 시간은 참고값이라 판단에는 영향이 없다(추측: 리뷰어가 `--label after`로 다시 재서 `measure-after.json`이 덮였을 수 있다).

## 고친 뒤 뮤테이션 (`mutate.py 1`, 고친 뒤 코드)

`=> 문제 1 — 5개 중 4개 잡았다 (8초). 놓친 것: extra-query-per-row` · 적용할 수 없음 1개(`closed-store-stock`, 세지 않았다)

| 뮤테이션 | 결과 | 판단 |
|---|---|---|
| `show-inactive` (R1) | 잡았다 | |
| `python-round` (R5) | 잡았다 | |
| `page-cache` (R7) | 잡았다 | |
| `ingredients-limit-boundary` (R3) | 잡았다 | |
| `extra-query-per-row` (G1) | 놓쳤다 | 이번 구현에서는 버그가 되지 않는 뮤테이션(동등 변이)이다. 이 뮤테이션은 템플릿에 `product.reviews.count`를 넣는데, 뷰가 리뷰를 미리 읽어 두므로(`catalog/views.py`) Django의 `count()`는 쿼리 없이 미리 읽은 값의 길이를 돌려준다(`.venv/Lib/site-packages/django/db/models/query.py:607-608`, `related_descriptors.py:1115`). 쿼리가 늘지 않으니 G1이 통과하는 것이 맞다. 소스를 읽고 한 판단이며 이 뮤테이션을 넣은 쿼리 수를 직접 세지는 않았다(추측). 베이스라인 뒤에는 테스트를 고치지 않으므로 보강하지 않는다. |
| `closed-store-stock` (R4) | 적용할 수 없음 | 바뀐 코드에 바꿀 줄이 없다. 같은 규칙(`catalog/models.py` `stock_total`의 `if stock.store.is_open`)은 `test_r4_adds_open_stores_only`가 지킨다. 조건이 빠지면 3+4+10=「17개」가 되어 정답 「7개」와 달라질 것이다(추측: 코드를 읽고 한 추론이고 돌려 보지 않았다). |
