"""유저 화면과 외부 연동 API의 「지금 동작」을 지키는 테스트.

기대값은 업무 규칙으로 계산한 값이 아니라 2022년 원본(태그 legacy-start, .venv)이
실제로 낸 출력이다: tests/expected/original_2022.json. 원본의 버그도 지킨다.
테스트 위 주석의 번호는 notes/keep.md의 줄 번호다.
"""
import datetime as dt
import json
import re
import tempfile
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED = json.loads(
    (Path(__file__).parent / "expected" / "original_2022.json").read_text(encoding="utf-8")
)

# 시각 의존 테스트용: 월요일 정오 / 토요일 정오 (locations/models.py:186의 datetime.now()를 고정)
MON_NOON = dt.datetime(2026, 12, 14, 12, 0)
SAT_NOON = dt.datetime(2026, 12, 19, 12, 0)


def plain(html):
    """태그를 지우고 공백을 한 칸으로 줄인다."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


class OriginalDataTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data)를 넣은 테스트 DB."""

    @classmethod
    def setUpClass(cls):
        # load_initial_data는 그림 파일을 MEDIA_ROOT로 복사한다 — 실제 media 폴더가 아닌 임시 폴더로
        cls._media = tempfile.TemporaryDirectory()
        cls._override = override_settings(MEDIA_ROOT=cls._media.name)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        cls._media.cleanup()

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data", verbosity=0)

    def html(self, path, status=200):
        response = self.client.get(path)
        self.assertEqual(response.status_code, status, path)
        return response.content.decode("utf-8")


class MenuTests(OriginalDataTestCase):
    # keep.md 1 — 위 메뉴로 각 화면에 간다
    def test_menu_links_open(self):
        html = self.html("/")
        items = re.findall(r'<a href="([^"]+)" role="menuitem">([^<]+)</a>', html)
        self.assertEqual(items, [tuple(i) for i in EXPECTED["menu"]["items"]])
        self.assertIn('<a href="/" class="logo">', html)
        for href, _label in items:
            self.html(href)

    # keep.md 1 — 좁은 화면의 ☰ 단추. 접히는 동작은 브라우저 JS라 테스트로 못 만든다(마크업만 지킨다)
    def test_menu_toggle_markup(self):
        html = self.html("/")
        self.assertTrue(EXPECTED["menu"]["toggle_markup"])
        self.assertIn('data-toggle="collapse" data-target="#main-navigation"', html)
        self.assertIn('id="main-navigation"', html)

    # keep.md 9 — 홈
    def test_home(self):
        self.assertIn("Welcome to the Wagtail Bakery!", self.html("/"))

    # keep.md 10 · 11 · 12 — 갤러리 · 소개 · sitemap · 이미지 · 문서 API가 열린다
    def test_misc_pages_open(self):
        for path in EXPECTED["misc"]:
            self.html(path)


class BlogTests(OriginalDataTestCase):
    # keep.md 2 — 글 순서(최신순)
    def test_blog_order(self):
        html = self.html("/blog/")
        titles = re.findall(r'class="blog-list-title">([^<]+)<', html)
        self.assertEqual(titles, EXPECTED["blog"]["titles"])
        links = re.findall(r'<a href="(/blog/[a-z0-9-]+/)">', html)
        self.assertEqual(links, EXPECTED["blog"]["links"])

    # keep.md 2 — 태그 yeast를 누르면 세 글만 남는다
    def test_blog_tag_yeast(self):
        html = self.html("/blog/tags/yeast/")
        titles = re.findall(r'class="blog-list-title">([^<]+)<', html)
        self.assertEqual(titles, EXPECTED["blog_yeast"]["titles"])
        self.assertEqual(len(titles), 3)

    # keep.md 2 — 태그 단추 8개와 그 링크
    def test_blog_tag_buttons(self):
        html = self.html("/blog/")
        buttons = re.findall(r'<li><a href="(/blog/tags/[a-z]+)">([^<]+)</a></li>', html)
        self.assertEqual(buttons, [tuple(b) for b in EXPECTED["blog"]["tag_buttons"]])
        self.assertEqual(len(buttons), 8)

    # keep.md 2 — 없는 태그는 /blog/로 302
    def test_blog_unknown_tag_redirect(self):
        response = self.client.get("/blog/tags/nope/")
        self.assertEqual(response.status_code, EXPECTED["blog_nope"]["status"])
        self.assertEqual(response["Location"], EXPECTED["blog_nope"]["location"])


class BreadTests(OriginalDataTestCase):
    @staticmethod
    def _meta(html):
        return {k: v for k, v in re.findall(r"<h4>([^<]+)</h4>\s*<p>([^<]*)</p>", html)}

    # keep.md 3 — 빵 11개의 이름 · 원산지 · 종류 (원산지가 두 줄인 빵은 줄바꿈 그대로)
    def test_breads_origin_and_type(self):
        index = self.html("/breads/")
        slugs = sorted(set(re.findall(r'href="/breads/([a-z0-9-]+)/"', index)))
        # 기대값 파일은 키를 정렬해 저장해서 목록 화면의 순서까지는 지키지 않는다(keep.md도 순서를 적지 않았다)
        self.assertEqual(slugs, sorted(EXPECTED["breads"]))
        self.assertEqual(len(slugs), 11)
        for slug, expected in EXPECTED["breads"].items():
            html = self.html(f"/breads/{slug}/")
            self.assertEqual(re.search(r"<h1>([^<]*)</h1>", html).group(1), expected["title"], slug)
            meta = self._meta(html)
            self.assertEqual(meta.get("Origin"), expected["origin"], slug)
            self.assertEqual(meta.get("Type"), expected["type"], slug)

    # keep.md 3 — 종류가 빈 빵은 없다(keep.md를 2026-12-14에 바로잡음). 빠지면 알린다
    def test_breads_all_have_type(self):
        for slug in EXPECTED["breads"]:
            self.assertTrue(self._meta(self.html(f"/breads/{slug}/")).get("Type"), slug)


class LocationTests(OriginalDataTestCase):
    @staticmethod
    def _hours(html):
        return [
            [day, plain(rest)]
            for day, rest in re.findall(r'<span class="day">([A-Z]+)</span>:\s*(.*?)</time>', html, re.S)
        ]

    def _html_at(self, slug, when):
        with mock.patch("bakerydemo.locations.models.datetime") as fake:
            fake.now.return_value = when
            return self.html(f"/locations/{slug}/")

    # keep.md 4 — 매장 6곳이 열리고 이름이 보인다 (원본 데이터: new-york = "Hof" 등)
    def test_locations_open(self):
        index = self.html("/locations/")
        slugs = sorted(set(re.findall(r'href="/locations/([a-z0-9-]+)/"', index)))
        self.assertEqual(slugs, sorted(EXPECTED["locations"]))
        for slug, expected in EXPECTED["locations"].items():
            html = self.html(f"/locations/{slug}/")
            self.assertEqual(re.search(r"<h1>([^<]*)</h1>", html).group(1), expected["title"], slug)

    # keep.md 4 — 요일별 영업시간과 쉬는 날 "Closed"
    def test_location_hours(self):
        for slug, expected in EXPECTED["locations"].items():
            got = self._hours(self.html(f"/locations/{slug}/"))
            want = [[day, plain(text)] for day, text in expected["hours"]]
            self.assertEqual(got, want, slug)
        self.assertIn("Closed", plain(self.html("/locations/new-york/")))

    # keep.md 4 — "This location is currently open": 시각을 고정해 켜짐 / 꺼짐을 지킨다
    def test_location_open_status_frozen_time(self):
        phrase = "This location is currently open"
        for slug, expected in EXPECTED["locations"].items():
            self.assertEqual(phrase in self._html_at(slug, MON_NOON), expected["mon_noon"], slug)
            self.assertEqual(phrase in self._html_at(slug, SAT_NOON), expected["sat_noon"], slug)
        # 토요일 정오에 new-york만 닫힌다
        self.assertNotIn(phrase, self._html_at("new-york", SAT_NOON))
        self.assertIn(phrase, self._html_at("new-york", MON_NOON))


class SearchTests(OriginalDataTestCase):
    # keep.md 5 — q=bread: 빵 1 + 글 4 = 링크 5개.
    # 2022년 원본은 Bagel도 냈다(원본 버그: 검색 색인이 content type 없이 object_id만 맞춰 이미지 pk 39 「Rye Bread」가 빵 pk 39 Bagel로 잘못 매칭).
    # 새 판은 이 버그가 고쳐져 Bagel이 나오지 않는다. 사용자가 새 판 결과를 정답으로 정함(notes/decisions.md).
    def test_search_bread_links(self):
        html = self.html("/search/?q=bread")
        links = re.findall(r'<a href="(/(?:breads|blog|locations)/[a-z0-9-]+/)">([^<]+)</a>', html)
        self.assertEqual(links, [tuple(l) for l in EXPECTED["search_bread"]["links"]])
        self.assertEqual(len(links), 5)
        self.assertNotIn(("/breads/bagel/", "Bagel"), links)

    # keep.md 5 — 맞는 게 없으면 "No results found"
    def test_search_no_results(self):
        self.assertIn("No results found", self.html("/search/?q=zzzzqq"))

    # keep.md 5 — 상단 검색창의 /search(슬래시 없음)는 /search/로 이동한다(301)
    def test_search_redirect(self):
        response = self.client.get("/search?q=bread")
        self.assertEqual(response.status_code, EXPECTED["search_noslash"]["status"])
        self.assertEqual(response["Location"], EXPECTED["search_noslash"]["location"])
        self.assertIn('<form action="/search" method="get"', self.html("/"))


class ContactTests(OriginalDataTestCase):
    FORM = {"subject": "S", "your_name": "N", "your_email": "a@b.co", "purpose": "Comment", "body": "B"}

    # keep.md 6 — 항목 다섯이 모두 필수이고 Purpose 선택지는 세 개
    def test_contact_required_fields(self):
        html = self.html("/contact-us/")
        self.assertEqual(re.findall(r'name="(subject|your_name|your_email|purpose|body)"', html), EXPECTED["contact"]["fields"])
        self.assertEqual(re.findall(r'<option value="([^"]+)"', html), EXPECTED["contact"]["purposes"])
        self.assertEqual(html.count('class="required"'), EXPECTED["contact"]["required_count"])
        # 비운 채 보내면 감사 화면이 아니라 폼이 다시 그려진다
        response = self.client.post("/contact-us/", {})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Thanks! We've received your message", response.content.decode("utf-8"))

    # keep.md 6 — 올바르게 보내면 감사 화면 (같은 주소에서 200으로 바뀐다)
    def test_contact_thanks(self):
        response = self.client.post("/contact-us/", self.FORM)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Thanks! We've received your message", plain(response.content.decode("utf-8")))


class ApiTests(OriginalDataTestCase):
    def _pages(self):
        response = self.client.get("/api/v2/pages/")
        self.assertEqual(response.status_code, 200)
        return response.json()

    # keep.md 7 — total_count 30
    def test_api_pages_count(self):
        self.assertEqual(self._pages()["meta"]["total_count"], EXPECTED["api_pages"]["total_count"])
        self.assertEqual(EXPECTED["api_pages"]["total_count"], 30)

    # keep.md 7 — 항목마다 id · meta(type, detail_url, html_url, slug, first_published_at, locale) · title
    # 첫 쪽은 20개만 온다
    def test_api_pages_items(self):
        items = self._pages()["items"]
        self.assertEqual(len(items), len(EXPECTED["api_pages"]["items"]))
        self.assertEqual(items, EXPECTED["api_pages"]["items"])
        for item in items:
            self.assertEqual(set(item), {"id", "meta", "title"})
            self.assertEqual(
                set(item["meta"]),
                {"type", "detail_url", "html_url", "slug", "first_published_at", "locale"},
            )

    # keep.md 7 — 원본 버그(표시만): detail_url · html_url이 127.0.0.1:8000으로 나온다(사이트 설정의 호스트·포트)
    def test_api_detail_url_host(self):
        for item in self._pages()["items"]:
            self.assertTrue(item["meta"]["detail_url"].startswith("http://127.0.0.1:8000/api/v2/pages/"), item["id"])
            self.assertTrue(item["meta"]["html_url"].startswith("http://127.0.0.1:8000/"), item["id"])


class DataTests(OriginalDataTestCase):
    # keep.md 8 — 페이지 31 · 이미지 37 · 태그 13 · 사람 4 · 푸터 글 1 · 문의 제출 1건(2019-02-15)
    def test_data_counts(self):
        from taggit.models import Tag
        from wagtail.contrib.forms.models import FormSubmission
        from wagtail.models import Page
        from wagtail.images.models import Image

        from bakerydemo.base.models import FooterText, People

        counts = EXPECTED["counts"]
        self.assertEqual(Page.objects.count(), counts["pages"])
        self.assertEqual(Image.objects.count(), counts["images"])
        self.assertEqual(Tag.objects.count(), counts["tags"])
        self.assertEqual(People.objects.count(), counts["people"])
        self.assertEqual(FooterText.objects.count(), counts["footer"])
        self.assertEqual((counts["pages"], counts["images"], counts["tags"], counts["people"], counts["footer"]), (31, 37, 13, 4, 1))
        submissions = list(FormSubmission.objects.all())
        self.assertEqual(len(submissions), 1)
        self.assertEqual(submissions[0].submit_time.date(), dt.date(2019, 2, 15))
