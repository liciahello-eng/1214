# 판단 기록

기록하지 않은 판단은 까닭과 함께 한 줄씩 적는다.

- 2026-12-14 · keep.md 5번 「검색 링크 9개」를 6개(빵 2 · 글 4, 매장 없음)로 고쳤다 — 까닭: 원본(`.venv`, DB 복사본)에 `/search/?q=bread`를 요청해 읽은 실제 응답이 6개였다. 처음 값은 잘못 읽은 것이다.
- 2026-12-14 · keep.md 3번 「종류가 빈 빵이 있다」를 「없다」로 고쳤다 — 까닭: 빵 상세 11곳을 읽으니 모두 종류가 있었다(appam-hoppers = "Varies widely"). 원산지가 두 줄인 빵(appam-hoppers · bhakri)은 줄바꿈 그대로 지킨다.
- 2026-12-14 · `tests/expected/original_2022.json`을 원본에서 한 번 썼다(규칙을 `deny`에서 `ask`로 옮겨 사용자가 풀어 줌). 끝나면 `.claude/settings.json`의 5줄을 `deny`로 되돌린다. 기대값은 읽을 때 실제 DB 대신 스크래치패드의 복사본 DB를 써서 실제 `bakerydemodb`는 건드리지 않았다.
- 2026-12-14 · API `detail_url`/`html_url`의 `127.0.0.1:8000`은 지금 동작이라 그대로 지키는 테스트를 둔다(원본 버그, 표시만). 값은 사이트 설정(Site 호스트·포트)에서 온다.
- 2026-12-14 · 매장 영업 상태는 `bakerydemo.locations.models.datetime`을 고정해 시험한다(월요일 정오 = 6곳 모두 열림, 토요일 정오 = new-york만 닫힘).
- 2026-12-14 · `wagtail.contrib.modeladmin`을 지웠다(`base/wagtail_hooks.py` 삭제, INSTALLED_APPS에서 제거) — 까닭: 6.0에서 패키지가 빠졌고 관리 화면 전용이라 범위 밖. 사용자가 지우라고 정함.
- 2026-12-14 · `wagtailfontawesome`을 앱에서 빼고 정적 파일 폴더만 쓴다(`settings/base.py` STATICFILES_DIRS, `head.html`의 `<link>`) — 까닭: 1.1.4·1.2.1 모두 `wagtail_hooks.py`가 제거된 `wagtail.core.hooks`와 3.12에 없는 `pkg_resources`를 불러 앱으로는 못 올린다. 화면에 나가는 주소(`/static/wagtailfontawesome/css/fontawesome.css`)는 그대로다.
- 2026-12-14 · 픽스처 `base/fixtures/bakerydemo.json`을 고쳤다 — 까닭: ① `wagtailsearch.query(dailyhits)` → `wagtailsearchpromotions.*`(5.0에서 이동) ② `grouppagepermission.permission_type` → `permission`(자연키, 새 판 모델) ③ 페이지 31건에 `"locale": 1`(7.3부터 픽스처에 명시). 값은 그대로다.
- 2026-12-14 · 새 마이그레이션 2개 생성(`base/0007`, `blog/0004`) — 까닭: Wagtail 8의 추상 부모 클래스 필드가 바뀌어 `makemigrations --check`(완료 기준 5번)가 요구함. 스키마가 아니라 필드 옵션 변경만이다.
- 2026-12-14 · **멈춤: 새 판에서 테스트 2개 실패, 테스트와 기대값은 고치지 않았다.** ① `test_data_counts`: 테스트 파일이 `wagtail.core.models`를 import한다(제거된 경로) — 테스트 쪽 결함. ② `test_search_bread_links`: 원본은 `bread` 검색에 Bagel을 냈지만 새 판은 내지 않는다. 원인: 원본(2.16)의 검색 색인이 content type 없이 object_id만 맞춰, 이미지 pk 39 「Rye Bread」가 빵 pk 39 Bagel로 잘못 매칭됐다(이미지 37 「Misc Breads」↔빵 37 Arepa도 같은 꼴, `breads` 검색에서 확인). 새 판은 고쳐져 있다. 사용자가 정한다.
- 2026-12-14 · `tests/test_features.py`의 import 한 줄을 `wagtail.core.models` → `wagtail.models`로 고쳤다 — 까닭: 새 판에서 `wagtail.core`가 제거돼 `test_data_counts`가 import 오류로 실패했다. 기대값(`tests/expected/`)과 확인 내용(페이지 31 · 이미지 37 · 태그 13 · 사람 4 · 푸터 1 · 문의 1건)은 그대로다. 사용자가 허용함.
- 2026-12-14 · `tests/expected/original_2022.json`의 `search_bread.links`에서 Bagel을 뺐다(6개 → 5개)고, `test_search_bread_links`와 keep.md 5번을 5개로 고쳤다 — 까닭: 2022년 원본은 `bread` 검색에 Bagel도 냈지만(Bagel의 본문 · 소개 어디에도 bread가 없다), 원본 검색 색인이 content type 없이 object_id만 맞춰 이미지 pk 39 「Rye Bread」와 충돌한 버그였다(이미지 37 「Misc Breads」 ↔ 빵 37 Arepa도 같은 꼴). 새 판은 이를 고쳐 Bagel이 나오지 않는다. 버그를 재현하려면 Wagtail 내부를 건드려야 해서 새 판 결과를 정답으로 하기로 사용자가 정함. 기대값 수정이라 규칙을 잠시 `ask`로 풀었고 끝나면 `deny`로 되돌린다.
- 2026-12-14 · 실제 `bakerydemodb`를 새 판으로 올렸다(`.venv312`에서 `migrate` 후 `update_index`) — 까닭: 테스트 22개 통과 + 복사본 리허설(페이지 31 · 이미지 37 · 태그 13 · 사람 4 · 푸터 1, 화면 · API 응답이 원본과 같고 검색의 Bagel 한 건만 다름) 뒤에 교안 순서대로 했다. 올린 뒤 같은 수, 미적용 마이그레이션 0, `check` · `makemigrations --check` 통과. 올리기 전 DB 사본: 사용자 백업과 별도로 스크래치패드 `bakerydemodb.before_migrate`에 한 벌 더 둠(세션 임시 폴더라 오래 두지 않는다).
