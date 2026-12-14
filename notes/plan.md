# 판올리기 계획 — Python 3.10 · Django 4.0 · Wagtail 2.16.3 → Python 3.12 · Django 6.0 · Wagtail 8.1

작성: 2026-12-14. 아직 아무것도 고치지 않았다. 근거는 공식 문서(docs.wagtail.org · docs.djangoproject.com)를 읽은 결과와 이 저장소의 grep이다. 확인하지 못한 것은 「추측」이라 적었다.

## 1. 길 (공식 호환표, docs.wagtail.org/en/latest/releases/upgrading.html)

| Wagtail | Django | Python |
|---|---|---|
| 8.1 (2026-11-02, 최신 패치 8.1.1) | 5.2 · 6.0 · 6.1 | 3.11 ~ 3.15 |
| 2.16 (지금) | 3.2 · 4.0 | 3.7 ~ 3.10 |

- 목표 조합 Wagtail 8.1 + Django 6.0 + Python 3.12는 표에 있다. Django는 6.0으로 맞춘다(6.1도 표에 있으나 CONTRACT는 「6.x」).
- 공식 권고는 「한 번에 한 릴리스씩」이다. 직접 건너뛰는 것이 지원되지 않는다는 문장은 못 찾았다. CLAUDE.md는 「한 번에 올린다」이므로 그대로 하되, 이것이 가장 큰 위험이다(아래 4번).
- 사이에 낀 릴리스: 3.0 · 4.0 · 4.1 LTS · 4.2 · 5.0 · 5.1 · 5.2 LTS · 6.0 ~ 6.4 · 7.0 LTS ~ 7.4 LTS · 8.0. 읽은 릴리스 노트: 3.0 · 4.0 · 4.1 · 4.2 · 5.0 · 5.1 · 5.2 · 6.0 ~ 6.4 · 7.0 ~ 7.3 · 8.0 · 8.1. 읽지 못한 것: 7.4 LTS, 패치 노트.

## 2. 새 가상환경과 패키지

| 순서 | 일 | 확인할 것 |
|---|---|---|
| 1 | `..\.tools\python\cpython-3.12.16-*`로 `.venv312` 만들기(`-m venv`는 묻는 명령) | `.venv312\Scripts\python.exe --version` = 3.12.x |
| 2 | `requirements/base.txt` 수정(묻는 파일): `Django>=6.0,<6.1` · `wagtail>=8.1,<8.2` 로 바꾼다 | |
| 3 | 나머지 세 패키지는 PyPI를 못 열어 확인하지 못했다. 설치 때 `pip install --dry-run`으로 풀리는지 본다 | 아래 표 |
| 4 | `requirements.txt`는 `-r production.txt`를 끌어온다. 로컬에는 `requirements/base.txt`만 깐다 | production 패키지(psycopg2 · uwsgi · 옛 boto3 등)는 3.12 설치를 막을 수 있음(추측) |

| 패키지 | 지금 | 문제 | 상태 |
|---|---|---|---|
| wagtailfontawesome | `>=1.1.3,<1.2` | 2022년 판. `pkg_resources` 사용(gap.md), 새 Wagtail 지원 불명. 템플릿이 `{% load wagtailfontawesome %}`(head.html:30)와 `fa fa-*` 클래스로 아이콘을 그림 | **추측** — 대체 패키지와 `{% fontawesome_css %}` 태그가 있는지 못 읽음. 사용자 판단 필요 |
| django-debug-toolbar | `>=3.2,<4` | Django 6 지원 판이 아님 | **추측** — 지원하는 판으로 올린다(dry-run으로 확인) |
| django-dotenv | `1.4.1` | 오래됨. `manage.py:5-9`가 `dotenv.read_dotenv()`를 씀 | **추측** — Python 3.12에서 되는지 설치 때 확인. 바꾸면 `manage.py`도 고친다 |
| Pillow(간접) | Wagtail이 정함 | Wagtail 8.1 문서에 하한이 안 나옴. Django 쪽 표는 3.12에 Pillow 10.1+ | 설치 때 resolver가 정한다 |

## 3. 고칠 곳 (유저 기능은 그대로)

| # | 곳 | 무엇을 | 근거(릴리스) | 확인 |
|---|---|---|---|---|
| 1 | `settings/base.py` INSTALLED_APPS | `'wagtail.core'` → `'wagtail'` | 5.0에서 `wagtail.core` 제거 | 문서 |
| 2 | 앱 코드 18개 `.py` + 마이그레이션 | `wagtail.core.*` → `wagtail.*`(models · fields · blocks · url_routing). `wagtail updatemodulepaths`가 8.1에 남아 있는지 모름 → 없으면 일괄 치환 | 3.0 이동, 5.0 제거 | 문서 / 도구는 추측 |
| 3 | 패널 import 31곳 | `wagtail.admin.edit_handlers` → `wagtail.admin.panels`. `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` → `FieldPanel`. `wagtail.contrib.forms.edit_handlers` → `.panels` | 3.0 이름 변경, 5.0 제거 | 문서 |
| 4 | `search/views.py` | `Query`를 `wagtail.contrib.search_promotions.models`에서 import. `search_promotions`는 이미 INSTALLED_APPS에 있음(base.py:44). 새 마이그레이션이 생기고 옛 `wagtailsearch_query` 자료(3건)는 복사 명령이 필요 | 5.0(이동), 6.0(옛 경로 제거) | 문서. 검색 결과 화면과는 무관 |
| 5 | `settings/base.py:152` | `USE_L10N = True` 줄 삭제 | Django 5.0에서 설정 제거 | 문서 |
| 6 | `settings/dev.py:8` | `BASE_URL` → `WAGTAILADMIN_BASE_URL` (알림 메일용). API의 `detail_url`은 Site 설정에서 옴(keep.md 7번) | 3.0 이름 변경, 5.0에서 `BASE_URL` 무시 | 문서 |
| 7 | `WAGTAILSEARCH_BACKENDS`의 `'INDEX': 'bakerydemo'` | 7.2에서 `INDEX_PREFIX`로 바뀌고 8.0에서 `INDEX`가 사라진다고 적힘. database 백엔드에도 해당하는지는 못 읽음 | 7.2 | **추측** |
| 8 | StreamField 7곳 | `use_json_field`를 붙이지 않는다(6.0에서 인자가 불필요해짐). 마이그레이션에서 TextField→JSON 변환이 생기는지는 `makemigrations --check`로 본다. SQLite는 JSON을 text로 저장하므로 데이터 변환이 거의 없을 것이다 | 3.0 · 5.0 · 6.0 | **추측** — 복사본 DB로 시험한다 |
| 9 | `base/wagtail_hooks.py`, base.py:57 | `wagtail.contrib.modeladmin`은 6.0에서 제거. 관리 화면 전용이라 범위 밖. 처리 방법은 사용자 판단 | 6.0 | 문서 |
| 10 | 마이그레이션 4개 앱 | 옛 `wagtail.core.*` 참조를 새 경로로 바꾼다(그대로면 마이그레이션 자체가 import 실패). 스키마는 바꾸지 않는다 | 5.0 | 문서 |
| 11 | `base/fixtures/bakerydemo.json` | 테스트가 쓰는 `load_initial_data`의 픽스처. ① `wagtailsearch.query` · `wagtailsearch.querydailyhits` 모델 이름이 `search_promotions.*`로 바뀜 ② 페이지에 `locale_id`가 없는데 7.3부터 픽스처에 명시해야 함(픽스처 앞 50건에 `locale_id` 없음 확인). 안 고치면 테스트 DB를 못 만든다 | 5.0 · 7.3 | 문서 + 확인(grep) / 효과는 추측 |
| 12 | `templates/includes/head.html:30` · 아이콘 | 2번 표의 wagtailfontawesome 결정에 따라 바뀜 | | |

바꾸지 않는 것: `tests/`(테스트 · 기대값) · 템플릿의 부트스트랩 3 JS · API(`wagtail.api.v2`는 8.1에서 「변경 없이 지원」, 8.2부터 경고) · `/admin/`의 기능 추가.

## 4. 위험

| 위험 | 까닭 | 줄이는 법 |
|---|---|---|
| 한 번에 건너뛰기 | 공식 권고는 릴리스마다. 3.0~5.x의 DB 마이그레이션이 한꺼번에 돈다 | 복사본 DB로 `migrate`를 먼저 돌려 본다. 실제 DB는 테스트가 통과한 뒤 |
| 실제 DB 마이그레이션 | 마이그레이션 `wagtailcore 0097`(7.3)이 로그 테이블에 인덱스를 만듦, `PageRevision`→`Revision`(4.0) 등 | 사용자 백업 + 복사본 리허설 |
| 아이콘 · 디버그 툴바 · dotenv | PyPI를 못 열어 호환을 확인하지 못함 | `pip install --dry-run`으로 확인 후 사용자에게 보고 |
| 픽스처 수정 | 테스트 쪽 데이터라 기대값은 그대로지만, 앱 데이터 파일이 바뀐다 | 바뀐 줄만 `git diff`로 보고 |
| 영업 상태 · 검색 · API 값 | 새 판이 응답이나 정렬을 바꿀 수 있음 | 이미 만든 테스트 22개가 잡는다 |

## 5. 순서와 멈추는 곳

1. (사용자) 서버를 끄고 DB 백업 위치를 알려 준다 — `..\bakerydemodb.before`는 못 찾았다.
2. `.venv312` 만들기 → `requirements/base.txt` 수정 → 설치 → `pip check`. 막히면 멈추고 알린다.
3. 코드 수정 3번 표 1~10 → `manage.py check` → `makemigrations --check --dry-run`.
4. 복사본 DB로 `migrate` 리허설(`bakerydemodb`를 스크래치패드에 복사해 설정만 바꿔서) → 오류 알림.
5. 픽스처 수정(11번) → `manage.py test` 22개 모두 통과. 테스트나 기대값은 고치지 않는다. 실패하면 멈추고 원인과 근거부터 알린다.
6. 통과하면 실제 DB `migrate`(묻는 명령) → 페이지 31 · 이미지 37 · 태그 13이 그대로인지 확인.
7. (사용자) 서버를 켜서 keep.md 화면을 본다, `CONTRACT.md`의 9개 명령, 커밋. CLAUDE.md의 실행 명령을 `.venv312`로 바꾼다(묻는 파일).
