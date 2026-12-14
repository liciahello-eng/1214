# 차이 분석 — 지금(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

작성: 2026-12-14. 근거는 파일:줄 또는 명령 출력이다.
**한계:** Wagtail 8.1 · Django 6의 릴리스 노트와 지원 표는 이번에 열어 보지 않았다. 새 판의 동작에 관한 줄은 「추측」이라 적었다. 4부 계획 전에 공식 문서로 확인한다.

## 패키지

| 항목 | 막는 것 / 위험 | 근거 | 확인 |
|---|---|---|---|
| Django | `Django>=4.0,<4.1`로 고정 → 6으로 못 올림 | requirements/base.txt:1 | 확인 |
| Wagtail | `wagtail>=2.16,<2.17`로 고정 | requirements/base.txt:3 | 확인 |
| wagtailfontawesome | `>=1.1.3,<1.2` — 2022년 판. 새 Wagtail 지원 여부 불명, import에 `pkg_resources` 사용 | requirements/base.txt:4, `.venv/.../wagtailfontawesome/wagtail_hooks.py:2` (실행 시 UserWarning) | 확인(경고) / 호환은 추측 |
| django-debug-toolbar | `>=3.2,<4` — Django 6 지원 판이 아님(추측) | requirements/base.txt:5, settings/base.py:66,78, urls.py:6,22 | 추측 |
| django-dotenv | 1.4.1 고정, 오래된 패키지 | requirements/base.txt:2, manage.py:5-9 | 확인 / 호환은 추측 |
| Pillow(간접) | Wagtail 2.16이 Pillow<10으로 묶고 그 판은 Python 3.12 설치 파일이 없음 — 교안 1부 설명 | 교안 1부(직접 확인 아님) | 교안 인용 |
| production 전용 | psycopg2, uwsgi, boto3 1.9, whitenoise 5, django-storages 1.8, elasticsearch 5.5.3 등 2019~2022년 판. 로컬 실습에는 안 씀 | requirements/production.txt | 확인(파일) |
| Python | 런타임 3.10.2 표기 | runtime.txt:1 | 확인 |

## 코드

| 항목 | 위험 | 근거 | 확인 |
|---|---|---|---|
| `wagtail.core.*` import 경로 | 3.0에서 `wagtail`로 옮겨졌고 옛 경로는 제거됨 → 새 판에서 ImportError(추측). `wagtail updatemodulepaths` codemod 대상 | base/blocks.py:3, base/models.py:16-17, blog/models.py:14-15, breads/models.py:10-11, locations/models.py:9,11, search/views.py:5, base/templatetags/navigation_tags.py:3, load_initial_data.py:8; settings/base.py:60 `'wagtail.core'` | 확인(grep) / 제거는 추측 |
| 오래된 패널 이름 | `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`은 `FieldPanel`로 통합, `wagtail.admin.edit_handlers` 경로도 바뀜 | base/models.py:8-14,19 / 29곳 사용(grep) | 확인(grep) / 제거는 추측 |
| `wagtail.contrib.modeladmin` | 새 판에서 별도 패키지로 빠짐(추측). 관리 화면 전용이라 유저 기능과는 무관 | base/wagtail_hooks.py:1-2,24-72, settings/base.py:57 | 추측 |
| `StreamField` 저장 방식 | `use_json_field` 없이 선언 → DB의 본문이 옛 방식. 새 판은 JSON 저장을 전제하고 데이터 마이그레이션이 필요(추측). 본문이 있는 페이지 전부가 영향 | base/models.py:124,174,306,350, blog/models.py:70, breads/models.py:101, locations/models.py:142 | 확인(선언) / 영향은 추측 |
| 오래된 마이그레이션 | 마이그레이션이 `wagtail.core.*` 를 참조 → 옛 경로가 사라지면 마이그레이션 자체가 깨짐(추측) | base/migrations/0001,0002, blog/migrations/0001,0003, breads/migrations/0001,0003 (grep 결과) | 확인(grep) |
| `USE_L10N` | Django 5에서 제거된 설정 | settings/base.py:152 | 추측 |
| `DEFAULT_AUTO_FIELD` | AutoField로 명시되어 있어 문제 없음 | settings/base.py:91 | 확인 |
| 검색 | `Page.objects.live().search()`와 `Query`(search_promotions) 사용 — 새 판에서 API 변화 가능. 검색 색인도 새 DB에서 다시 만들어야 함(추측) | search/views.py:6,17-33, settings/base.py:44,179-181 | 추측 |
| 시각 의존 | `datetime.now()`가 서버 시각 기준 → 올려도 같지만 테스트에서 시각 고정 필요 | locations/models.py:186 | 확인 |
| 태그 URL | `tag.url`을 문자열로 직접 조립 | blog/models.py:118-122 | 확인 |

## 템플릿 · 프런트

| 항목 | 위험 | 근거 | 확인 |
|---|---|---|---|
| jQuery 1.12.4 · bootstrap.js 3.3.7 | 지원 끝난 JS. ☰ 메뉴 접기가 `data-toggle="collapse"`(bootstrap 3)에 기댐 → JS를 바꾸면 메뉴가 안 열릴 수 있음 | templates/base.html:42-43, includes/header.html:5 | 확인 |
| html5shiv · respond | IE8용 파일 | includes/head.html:46-47 | 확인 |
| FontAwesome 글꼴 | `{% fontawesome_css %}`(wagtailfontawesome)와 `fa fa-*` 클래스로 그림. 패키지가 바뀌면 아이콘이 사라질 수 있음 | includes/head.html:30-31, includes/footer.html:9-27, tags/breadcrumbs.html:11 | 확인 |
| 드롭다운 메뉴 | `data-toggle="dropdown"` 역시 bootstrap 3 | tags/top_menu.html (caret-custom dropdown-toggle) | 확인 |
| 지도 | Google Maps 스크립트 + `GOOGLE_MAP_API_KEY` (키가 없으면 지도 안 나옴, 원래도 같음) | locations/location_page.html:88-109, locations/models.py:~196 | 확인 |

## 데이터

| 항목 | 위험 | 근거 | 확인 |
|---|---|---|---|
| 페이지 · 이미지 수 | 올리기 전 기준: 페이지 31, 이미지 37, 태그 13 | Django shell 출력(2026-12-14) | 확인 |
| 마이그레이션 순서 | 2.16 → 8.1 사이 Wagtail 마이그레이션이 많음. DB를 올리기 전에 복사해 둘 것 | 교안 4부 | 추측 |

## 기능별 위험 (keep.md 기준)

| keep.md | 위험 | 연결된 위 줄 |
|---|---|---|
| 1 메뉴 | ☰ 접기 · 드롭다운이 bootstrap 3 JS에 의존, 아이콘은 FontAwesome 패키지 | 프런트 3줄 |
| 2 블로그 | 정렬은 쿼리(`-date_published`)라 안전. 태그 라우팅은 RoutablePageMixin — 새 판에서 import 확인(추측) | blog/models.py:~140-170 |
| 3 빵 | StreamField · 스니펫 FK. 본문 데이터 변환 영향 | StreamField 줄 |
| 4 매장 | 시각 의존 + StreamField | locations/models.py:186 |
| 5 검색 | 검색 API와 색인 | 검색 줄 |
| 6 문의 | `wagtail.contrib.forms`의 폼 제출 흐름 변화 가능(추측). 이메일은 콘솔 백엔드 | base/models.py:330-367 |
| 7 API | `wagtail.api.v2` 응답에 필드가 늘거나 바뀔 수 있음(추측) | api.py:1-17 |
| 8 데이터 | 마이그레이션 · StreamField 변환 | 데이터 줄 |
