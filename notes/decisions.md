# 판단 기록

기록하지 않은 판단은 까닭과 함께 한 줄씩 적는다.

- 2026-12-14 · keep.md 5번 「검색 링크 9개」를 6개(빵 2 · 글 4, 매장 없음)로 고쳤다 — 까닭: 원본(`.venv`, DB 복사본)에 `/search/?q=bread`를 요청해 읽은 실제 응답이 6개였다. 처음 값은 잘못 읽은 것이다.
- 2026-12-14 · keep.md 3번 「종류가 빈 빵이 있다」를 「없다」로 고쳤다 — 까닭: 빵 상세 11곳을 읽으니 모두 종류가 있었다(appam-hoppers = "Varies widely"). 원산지가 두 줄인 빵(appam-hoppers · bhakri)은 줄바꿈 그대로 지킨다.
- 2026-12-14 · `tests/expected/original_2022.json`을 원본에서 한 번 썼다(규칙을 `deny`에서 `ask`로 옮겨 사용자가 풀어 줌). 끝나면 `.claude/settings.json`의 5줄을 `deny`로 되돌린다. 기대값은 읽을 때 실제 DB 대신 스크래치패드의 복사본 DB를 써서 실제 `bakerydemodb`는 건드리지 않았다.
- 2026-12-14 · API `detail_url`/`html_url`의 `127.0.0.1:8000`은 지금 동작이라 그대로 지키는 테스트를 둔다(원본 버그, 표시만). 값은 사이트 설정(Site 호스트·포트)에서 온다.
- 2026-12-14 · 매장 영업 상태는 `bakerydemo.locations.models.datetime`을 고정해 시험한다(월요일 정오 = 6곳 모두 열림, 토요일 정오 = new-york만 닫힘).
