# 문제 2 코드 리뷰 — 회원가 (review-diff)

비교 기준: `baseline-2`. 리뷰는 이 대화를 모르는 눈으로 `git diff` · `git status` · `check.py 2 --label after` 출력을 직접 읽고 한 것이다.

## 결론

필수 수정 없음. 범위, 기능 유지, 요청 완료 모두 확인했다.

## 확인한 결과

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 바뀐 앱 파일이 「바꿀 파일」 안에만 있다 | 맞음 | `git status`는 수정 3개(`catalog/shop_views.py` · `catalog/templatetags/member.py` · `templates/partials/header_extra.html`)와 새 파일 `catalog/pricing.py`다. 4개 모두 CONTRACT-2 추천안의 「바꿀 파일」이다 |
| 범위 | 테스트 · `harness/` · seed · `bakery/diagnostics.py` · `bakery/settings.py` · `docs/` · `reservations/`가 그대로다 | 맞음 | `git diff baseline-2 --name-status`에 위 파일 외 변경이 없다. `[범위] 통과 — baseline-2 뒤 바꿀 파일 4개 중 4개 바뀜 · 범위 밖 0개 · 테스트와 검증 도구 그대로` |
| 범위 | 원인에 직접 관련된 일반 코드만 고쳤고, 테스트 값에 맞춘 분기나 상수가 없다 | 맞음 | `catalog/pricing.py:11-20`은 `price * (100 - rate) // 100`에서 10원 미만을 버린다. 뷰 3곳과 목록 필터가 이 함수를 부른다 |
| 범위 | 제약 1 · 2 (설정 한 곳, 화면 코드에 숫자와 버림 규칙 금지) | 지킴 | `catalog/pricing.py:11`만 설정을 읽는다. 뷰와 템플릿에 `0.9` · 반올림 · 버림 식 · 「10%」가 없다. 검사 출력 `설정 참조 1곳 · 하드코딩 0곳` |
| 범위 | 제약 3 (설정값은 그대로) | 지킴 | `bakery/settings.py`는 diff에 없다 |
| 범위 | 제약 4 (표시 형식과 화면 구성은 그대로) | 지킴 | 템플릿 변경은 `header_extra.html` 두 줄뿐이다(`{% load member %}` 추가, 배너 숫자를 필터로 교체) |
| 기능 유지 | 회귀 테스트 | 통과 | `[회귀 테스트] 4개 중 4개 통과` (P1 · P2 · P3 · P4 모두 통과) |
| 기능 유지 | 영향 범위 표의 기능 중 테스트가 없는 것 | 없음 | `[영향 범위] 바꿀 코드 6곳 → 영향을 받는 기능 6개 · 그중 테스트가 없는 기능 0개` |
| 기능 유지 | 그 밖의 테스트 | 통과 | `[그 밖의 테스트] test_2_ids.py — 3개 중 3개 통과` |
| 요청 완료 | 재현 테스트 | 통과 | `[재현 테스트] 3개 중 3개 통과` |
| 요청 완료 | 골드 금액이 모든 화면에서 같다 | 충족 | C1 통과. 장바구니 단가 3,910원 · 상세 회원가 3,910원 (측정 비교: 장바구니 단가 3,920 → 3,910) |
| 요청 완료 | 할인율 설정 한 곳만 바꾸면 다섯 화면이 따른다 | 충족 | G1 통과 `설정 반영 화면 5/5`. 설정 반영 화면 2 → 5, 15%로 바꿀 곳 4 → 1 |

## 지적

| 분류 | 파일:줄 | 지적 | 고칠 방법 |
|---|---|---|---|
| 필수 수정 | 없음 | 없음 | 없음 |
| 참고 | `catalog/pricing.py:16-18` | 할인율이 0이면 일의 자리를 버리지 않고 정가를 그대로 돌려준다. P1(일반은 정가)에는 맞다. 골드 할인율을 0으로 두면 P2의 버림도 건너뛰지만, 할인 없음은 정가이므로 문제는 아니다 | 조치 불필요. 운영팀이 골드를 0%로 둘 가능성이 있으면 인지만 해 둔다 |
| 참고 | `catalog/pricing.py:13` | 등급이 `MEMBER_DISCOUNT_RATES`에 없으면 `KeyError`가 난다. 수정 전 상세와 목록도 같았으니 새로 바뀐 동작은 아니다. 세션 등급을 막는 곳이 `set_tier`뿐인지는 열어 보지 않았다(추측: `TIERS`로 검사한다) | 이번 범위 밖이라 조치하지 않는다 |
| 참고 | 작업 트리 | 변경은 커밋하지 않았고 `catalog/pricing.py`는 추적되지 않는 새 파일이다. `after` 측정은 `baseline-2-dirty` 상태에서 했다 | 커밋과 `fixed-2` 태그는 참여자가 한다. 커밋 뒤 `check.py 2 --label after`를 다시 돌리면 기록이 깔끔해진다 |
| 참고 | `notes/FEATURE_MAP.md` | 공통 규칙상 바꾼 파일을 매핑의 「코드」 칸에 고쳐 적어야 한다 | 메인 대화가 `catalog/pricing.py`를 매핑에 적었다(수정 단계 뒤) |

읽을 곳: `catalog/pricing.py` · `catalog/shop_views.py` · `templates/partials/header_extra.html`. 측정 기록: `harness/results/2/measure-after.json`
