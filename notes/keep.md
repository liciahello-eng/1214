# 지킬 기능 체크리스트

한 줄 = 유저가 하는 일 → 보이는 결과. 값은 2022년 원본(.venv, 예제 데이터)에서 실제로 읽은 것이다.
확인: `curl`/Django shell로 2026-12-14에 읽음 = [서버] / 브라우저로 직접 봐야 함 = [화면 확인 필요]

## request.md의 여덟 줄

1. 메뉴 — 위 메뉴(Breads · Locations · Blog · Gallery · Contact Us · About)로 각 화면에 간다 [서버]
   - 좁은 화면에서 ☰ 단추(`data-toggle="collapse"`, header.html:5)로 메뉴가 열린다 [화면 확인 필요]
2. 블로그 — `/blog/` 글 순서: Icelandic Baking Show(2019-03-21) → Desserts with Benefits → Bread and Circuses → Joy of (Baking) Soda → Sliced Bread → Tracking Wild Yeast(2019-01-12), 최신순 [서버]
   - 태그 `yeast`를 누르면 Tracking Wild Yeast · Bread and Circuses · Joy of (Baking) Soda 세 글만 남는다 [서버]
   - 태그 단추 8개: baking dessert fermentation fire grain sandwich soda yeast [서버]
   - 없는 태그(`/blog/tags/nope/`)는 `/blog/`로 302 이동한다 [서버]
3. 빵 — 빵마다 원산지·종류가 보인다. 예: anadama-bread = United States (New England) / Yeast bread, anpan = Japan / Sweet bun, bagel = Polish/Ashkenazi Jewish / Yeast bread. 빵 11개 [서버]
   - 원본 데이터에는 종류가 빈 빵도 있다(appam-hoppers 등) — 빈 채로 그대로 두는 것이 "지금 동작"
4. 매장 — 매장 6곳(new-york, reykjavik, london, wellington, hofn, akranes). 상세 화면에 요일별 영업시간과 "This location is currently open" 문구, 쉬는 날은 "Closed"가 보인다 [서버]
   - 영업 상태는 서버 현재 시각(`datetime.now()`, locations/models.py:186)에 따라 바뀐다 → 테스트는 시각을 고정해야 한다
5. 검색 — `/search/?q=bread`는 글 · 빵 · 매장 결과 링크가 나온다(링크 9개). 맞는 게 없으면 "No results found" [서버]
   - 상단 검색창은 `/search`(슬래시 없음)로 보내고 `/search/`로 이동한다(header.html:13)
6. 문의 — `/contact-us/` 폼: Subject · Your Name · Your Email · Purpose(Comment, Question, Feedback) · Body 모두 필수. 보내면 "Thanks! We've received your message…" 감사 화면 [감사 화면: 화면 확인 필요 — 아래 참고]
7. 외부 연동 API — `/api/v2/pages/`는 `meta.total_count` 30, 항목마다 id · meta(type, detail_url, html_url, slug, first_published_at, locale) · title [서버]
   - 단, `detail_url`/`html_url`이 `127.0.0.1:8000`으로 나온다(사이트 설정의 호스트·포트) — 그대로 지킬 값인지 4부에서 정한다
8. 데이터 — 페이지 31개(루트 포함, API는 30개) · 이미지 37개 · 태그 13개 · 사람(People) 4 · 푸터 글 1 · 문의 제출 1건(2019-02-15) [서버]

## 화면을 둘러보며 더한 줄 (request.md에 없던 것)

9. 홈 — `/`에 "Welcome to the Wagtail Bakery!" [서버]
10. 갤러리 `/gallery/`, 소개 `/about/`가 열린다 [서버: 메뉴 링크 존재, 화면 내용은 확인 필요]
11. `/sitemap.xml`이 열린다 (urls.py:19) [화면 확인 필요]
12. API `/api/v2/images/`, `/api/v2/documents/`도 열린다 (api.py:15-17) — request.md는 pages만 말한다 [화면 확인 필요]

## 아직 직접 확인하지 못한 것 (솔직히)

- 문의 감사 화면: 시험 POST는 Purpose 값이 틀려(`Other`는 선택지에 없음) 다시 그려진 폼만 받았다. 올바른 값(`Comment`)으로 보내면 DB에 문의 1건이 쌓여서 일부러 하지 않았다. 브라우저에서 직접 보내 보거나, 4부 테스트 DB에서 확인한다
- ☰ 메뉴 접기와 태그 단추 클릭은 브라우저에서 직접 눌러 봐야 한다
