# 전후 비교 보고 — bakerydemo를 Wagtail 8.1 · Django 6.0 · Python 3.12로 올린 결과

작성: 2026-12-14. 근거는 이 날 실행한 명령의 출력이다. 받아들일지는 사용자가 정한다. 직접 확인하지 못한 줄은 「추측」 또는 「미확인」으로 적고 볼 방법을 달았다.
참고: `notes/request.md` · `notes/keep.md` · `notes/decisions.md` · `harness/CONTRACT.md`

## 결론

판 · 기능 중심 테스트 · 데이터 · 커밋은 명령 출력으로 확인했다. 화면(브라우저)은 이번에 보지 못해 사용자가 직접 볼 줄이 남아 있다. 원본과 달라진 유저 결과는 검색 한 건(Bagel)이다.

## 1. 판

| 항목 | 원본 | 지금 | 명령 · 근거 |
|---|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.16 (`.venv312`) | `.venv312\Scripts\python.exe --version` → `Python 3.12.16` / 원본은 `.venv` 같은 명령 |
| Wagtail | 2.16.3 | 8.1.1 | `pip show wagtail django` → `Version: 8.1.1` |
| Django | 4.0.10 | 6.0.11 | 같은 명령 → `Version: 6.0.11` |
| 충돌 | — | 없음 | `pip check` → `No broken requirements found.` |
| Django 점검 | — | 오류 없음 | `manage.py check` → `no issues (0 silenced)` |
| 빠진 마이그레이션 | — | 없음 | `makemigrations --check --dry-run` → `No changes detected` |

원본 Wagtail · Django 판은 `harness/CONTRACT.md`와 `notes/gap.md`(2026-12-14 읽음)의 값이다. 이번에 원본 `.venv`에서 `pip show`를 다시 돌렸을 때는 출력이 비어 있어 원본 판 번호를 다시 확인하지 못했다.

## 2. 기능 중심 테스트

| 항목 | 기준점(`baseline`) | 지금 | 근거 |
|---|---|---|---|
| 테스트 수 | 22개 (`.venv`, 통과) | 22개 | `manage.py test` → `Ran 22 tests in 5.445s` / `OK` |
| 건너뜀 | 0 | 0 | 같은 출력에 `skipped` 없음 |
| 줄어듦 | — | 없음 | 22 = 22 |
| 일부러 깨 보기 | — | 9건 모두 FAIL로 잡음 | 4부 확인(M1~M9) |
| 지원 중단 경고 | — | `Deprecation` 경고 없음. `ResourceWarning`(Wagtail 이미지 모델 `images/models.py:602`의 닫히지 않은 임시 파일)만 있음 | `-W default`로 돌려 grep |

기준점과 달라진 테스트 두 곳(둘 다 사용자 허용, `decisions.md`에 까닭):
1. `tests/test_features.py` import 한 줄: `wagtail.core.models` → `wagtail.models` (제거된 경로). 유저 결과와 무관.
2. 검색 기대값에서 Bagel 삭제(6개 → 5개) — 아래 4번.

## 3. keep.md 줄마다 (원본 → 지금)

| keep.md | 원본 기대값 | 지금 결과 | 유저가 보는 결과가 달라졌나 | 근거 |
|---|---|---|---|---|
| 1 메뉴 | 메뉴 6곳 · ☰ 마크업 | 같음 | 아니오 | `test_menu_links_open`, `test_menu_toggle_markup` |
| 1 메뉴(☰가 실제로 접힘) | — | 미확인 | 모름 | 브라우저 JS 동작이라 테스트 불가 → 직접 확인 |
| 2 블로그 | 글 6개 순서 · 태그 8개 · yeast 3글 · 없는 태그 302 | 같음 | 아니오 | `test_blog_*` 4개 |
| 2 블로그(태그 단추 클릭) | — | 미확인 | 모름 | 직접 확인 |
| 3 빵 | 11개의 원산지 · 종류 | 같음 | 아니오 | `test_breads_*` 2개 |
| 4 매장 | 6곳 · 요일별 영업시간 · "Closed" · 영업 중 문구(시각 고정) | 같음 | 아니오 | `test_locations_open`, `test_location_hours`, `test_location_open_status_frozen_time` |
| 5 검색 | `q=bread` 6개(Bagel 포함) | **5개(Bagel 없음)** | **예** (4번) | `test_search_bread_links` |
| 5 검색 | 없을 때 "No results found" · `/search`→`/search/` 301 | 같음 | 아니오 | `test_search_no_results`, `test_search_redirect` |
| 6 문의 | 필수 5개 · 선택지 3개 · 보내면 감사 문구 | 같음(테스트 DB) | 아니오 | `test_contact_required_fields`, `test_contact_thanks` |
| 6 문의(브라우저에서 보내기) | — | 미확인 | 모름 | 직접 확인 |
| 7 API | `total_count` 30 · 항목 id/meta/title · `127.0.0.1:8000` | 같음 | 아니오 | `test_api_pages_count`, `test_api_pages_items`, `test_api_detail_url_host` |
| 8 데이터 | 아래 4절 | 같음 | 아니오 | `test_data_counts` |
| 9~12 | 홈 · 갤러리 · 소개 · sitemap · images · documents API 200 | 같음 | 아니오 | `test_home`, `test_misc_pages_open` |

복사본 DB(마이그레이션한 것)에서 같은 화면 · API 응답을 원본과 대조했을 때(2026-12-14) 달랐던 것은 검색 Bagel 한 건뿐이었다.

## 4. 달라진 줄 — 받아들일지 정해 주세요

| # | 달라진 것 | 유저가 보는 결과? | 까닭 · 근거 | 선택지 |
|---|---|---|---|---|
| A | `/search/?q=bread`에서 Bagel이 빠졌다(5개) | 예 | 원본(2.16)의 검색 색인이 content type 없이 object_id만 맞춰, 이미지 pk 39 「Rye Bread」가 빵 pk 39 Bagel로 잘못 매칭됐다(Bagel의 본문 · 소개에 bread가 없다). 새 판에서 고쳐졌다. 이미지 37 「Misc Breads」 ↔ 빵 37 Arepa도 같은 꼴(`breads` 검색) | 받아들임(지금 상태) / 원본 버그 재현(Wagtail 내부를 건드려야 함, 권하지 않음) |
| B | `/admin/`의 「Bread Categories」 · 「Bakery Misc」 메뉴가 없어졌다 | 관리 화면만(범위 밖) | `wagtail.contrib.modeladmin`이 6.0에서 제거돼 사용자 지시로 `base/wagtail_hooks.py`를 지웠다. 스니펫으로는 남아 있을 것으로 보이나(추측) 확인하지 못함 | 받아들임 / 나중에 `wagtail-modeladmin` 패키지로 복원 |
| C | 아이콘(FontAwesome)을 앱이 아니라 정적 파일 폴더로 불러온다 | 주소 · 파일은 그대로, 아이콘이 보이는지는 미확인 | `wagtailfontawesome` 1.1.4가 새 Wagtail에서 앱으로 못 올라가(`wagtail.core.hooks` · `pkg_resources`) 정적 파일만 쓴다 | 화면에서 푸터 · 홈 아이콘이 보이면 받아들임 |

## 5. 데이터

| 항목 | 원본(올리기 전) | 지금 | 명령 · 근거 |
|---|---|---|---|
| 페이지 | 31 | 31 | Django shell → `pages 31` |
| 이미지 | 37 | 37 | `images 37` |
| 태그 | 13 | 13 | `tags 13` |
| 사람(People) | 4 | 4 | `people 4` |
| 푸터 글 | 1 | 1 | `footer 1` |
| 문의 제출 | 1 | 1 | `submissions 1` |
| 마이그레이션 | — | 미적용 0 | `showmigrations`에 `[ ]` 0개 |

올리기 전에 실제 DB를 세션 임시 폴더에도 복사해 두었다(사용자 백업과 별개). 복사본으로 `migrate`를 먼저 돌려 같은 수 · 같은 응답을 확인한 뒤 실제 DB에 올렸다.
검색 색인은 `update_index`로 다시 만들었다(72개). 옛 검색어 기록(3건)은 `wagtailsearchpromotions.0004_copy_queries`가 복사하게 되어 있고, 복사된 수는 확인하지 못했다(미확인).

## 6. 커밋

| 항목 | 결과 | 근거 |
|---|---|---|
| 남은 변경 | 없음(보고서를 쓰기 전 기준) | `git status --short` 출력 없음 |
| 커밋 | `5bc45e7` 3부 → `663709b` 4부 기능 고정 → `293cd0e` 판올리기 → `f1ce4df` `CLAUDE.md` | `git log --oneline -5` |
| 태그 | `legacy-start` · `harness-ready` · `baseline`(이름은 `git tag`로 확인함). 판올리기 커밋에는 태그를 붙이지 않았다 | 앞선 `git tag` 출력 |
| 원격 | `origin/modernize`에 `f1ce4df`까지 | `git push origin HEAD:modernize` 출력 |
| 커밋에 끼면 안 되는 것 | `.venv*` · `bakerydemodb` · `collect_static` 없음 | `git add -A` 뒤 `git status` |

이 보고서 파일(`notes/report.md`)은 위 커밋 뒤에 만들었으므로 아직 커밋되지 않았다.

## 7. 직접 확인하지 못한 것과 볼 방법

| 줄 | 왜 못 했나 | 볼 방법 |
|---|---|---|
| 완료 기준 7번 전체 | 브라우저로 보지 못함 | 서버(8040)를 켜고 `keep.md` 화면을 본다 |
| ☰ 메뉴 접힘 · 드롭다운 | JS 동작 | 브라우저 창을 좁히고 ☰를 눌러 메뉴가 열리는지 |
| 블로그 태그 단추 클릭 | 클릭 동작 | `/blog/`에서 `yeast`를 눌러 글 3개만 남는지 |
| 문의 감사 화면 | 실제 DB에 문의가 쌓임(테스트 DB에서만 확인) | `/contact-us/`에서 Purpose를 `Comment`로 채워 보내기. 쌓인 문의 1건은 필요하면 사용자가 지운다 |
| 아이콘 · 지도 | 화면 | 푸터(GitHub · Twitter · 링크 아이콘), 홈의 빵집 소개, 매장 상세의 지도(Google 키는 원래도 데모 키) |
| 디버그 툴바 | 서버를 켜 보지 않음 | 서버를 켰을 때 화면 오른쪽에 툴바가 뜨는지(`django-debug-toolbar` 3.x → 9.0) |
| `requirements/production.txt` | 올리지 않음(로컬 범위 밖) | 배포가 필요하면 psycopg2 · uwsgi · 옛 boto3 등 따로 올려야 함 |

## 8. 내가 판단할 것

1. 4절 A(검색 Bagel)와 B(`/admin/` 메뉴)와 C(아이콘)를 받아들일지.
2. 7절의 화면 확인을 직접 한 뒤, 달라 보이는 곳이 있으면 알려 주기.
3. 이 보고서를 커밋 · push할지(사용자가 한다).
