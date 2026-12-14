# 풀 문제 — 초안 (고르는 것은 내가 한다)

gap.md에서 「올리기를 막는 줄」과 「keep.md의 기능을 깨뜨릴 수 있는 줄」만 올렸다.
완료 상태의 판 번호는 교안 목표(Wagtail 8.1 · Django 6 · Python 3.12)를 따른다.

## 문제 1. 의존성 고정이 새 판을 막는다

- **무엇이 막나** Django·Wagtail이 옛 범위로 고정, wagtailfontawesome·debug-toolbar도 옛 판
- **근거** gap.md 패키지 · requirements/base.txt:1-5
- **완료 상태** 새 가상환경(.venv312)에 Wagtail 8.1 · Django 6가 설치되고 `pip check`에 충돌이 없다
- **확인 방법** `.\.venv312\Scripts\python.exe -m pip show wagtail django` / `-m pip check` / `--version`이 3.12
- **얽힘** 문제 2~5가 이 문제가 풀려야 시험할 수 있다 → 함께 푼다

## 문제 2. 코드가 옛 import 경로와 옛 패널 이름을 쓴다

- **무엇이 깨지나** 새 판에서 서버가 아예 안 켜질 수 있음(추측) → 모든 기능
- **근거** gap.md 코드 · `wagtail.core` 9개 파일, 옛 패널 29곳, modeladmin
- **완료 상태** `manage.py check` 통과, 서버가 켜지고 모든 화면이 200
- **확인 방법** `.\.venv312\Scripts\python.exe manage.py check` / 1부의 화면 일곱 개 다시 열기

## 문제 3. 마이그레이션과 StreamField 데이터

- **무엇이 깨지나** 본문(StreamField)이 있는 빵 · 블로그 · 매장 · 홈 페이지의 본문, 오래된 마이그레이션의 옛 경로 참조
- **근거** gap.md 코드 · base/models.py:124,174,306,350 외, 마이그레이션 grep
- **완료 상태** 실제 DB를 올린 뒤 페이지 31 · 이미지 37이 그대로고 본문이 화면에 그대로 나온다
- **확인 방법** 올리기 전후 `Page.objects.count()` · `Image.objects.count()`, `manage.py makemigrations --check --dry-run`이 깨끗, 블로그 글 하나를 브라우저로 비교
- **얽힘** 문제 2와 함께 풀어야 한다(경로가 먼저 맞아야 마이그레이션이 돈다)

## 문제 4. 프런트 JS · 아이콘이 오래됐다

- **무엇이 막나/깨지나** 지원 끝난 jQuery 1.12.4 · bootstrap 3.3.7, IE8용 파일, FontAwesome 패키지 → ☰ 메뉴 접기, 드롭다운, 아이콘
- **근거** gap.md 템플릿·프런트 · base.html:42-43, head.html:30-31,46-47, header.html:5
- **완료 상태** 좁은 창에서 ☰를 눌러 메뉴가 열리고, 아이콘이 그림으로 보인다
- **확인 방법** 브라우저 창을 좁혀 ☰ 클릭 / 푸터·빵 부스러기의 아이콘 확인
- **판단 필요** 지원 끝난 JS를 바꿀지 남길지는 내가 정한다(decisions.md에 적기)

## 문제 5. 검색 · 문의 · API가 새 판에서 같은 결과를 내는가

- **무엇이 깨질 수 있나** 검색 색인과 결과, 폼 제출, API 응답 항목
- **근거** gap.md 기능별 위험 5·6·7 · search/views.py, base/models.py:330-367, api.py
- **완료 상태** `/search/?q=bread` 결과 9개 링크, 문의 감사 화면, `/api/v2/pages/` 항목 이름과 값이 keep.md와 같다
- **확인 방법** 4부 기능 중심 테스트 + 브라우저로 직접

## 문제 6. 테스트가 0개다

- **무엇이 막나** 올리다 깨져도 알 수 없다
- **근거** 교안 1부 · 저장소에 tests 없음
- **완료 상태** keep.md의 줄마다 테스트가 있고 지금 판에서 모두 통과
- **확인 방법** `.\.venv\Scripts\python.exe manage.py test` (4부에서)

## 올리지 않은 줄

| 줄 | 이유 |
|---|---|
| production.txt의 boto3 · uwsgi · whitenoise · elasticsearch 등 | 로컬 실습·유저 기능과 무관. 배포 때 따로 |
| `USE_L10N` 설정 | 문제 2의 설정 정리에 포함 |
| `modeladmin` | 관리 화면 전용(범위 밖). 단, 서버가 켜지려면 문제 2에서 같이 손봐야 할 수 있음 |
| Google Maps 키 | 원래도 키 없이 동작, 기능 목록에 없음 |

## 아직 모르는 것

- 새 판(8.1/6)의 실제 요구는 공식 릴리스 노트로 확인하지 못했다. 4부 계획 때 확인
