"""문제 3(픽업 예약) ID 검사 — 기능 · 테스트 ID가 매핑(notes/FEATURE_MAP.md)과 테스트 주석에서 규칙대로 이어지는가.

규칙: CLAUDE.md 「이름 규칙」의 ID 규칙. 공통 로직: catalog/tests/ids.py. 테스트 칸이 빈 행(테스트 전 기능)은 건너뛴다.
"""

from django.test import SimpleTestCase

from catalog.tests import ids

PROBLEM = 3


class IdConsistencyTest(SimpleTestCase):
    def check(self, kind):
        errors = ids.run_all_checks(PROBLEM)[kind]
        self.assertEqual(errors, [], "\n" + "\n".join(errors))

    def test_id_format(self):
        self.check("형식")

    def test_id_not_duplicated(self):
        self.check("중복")

    def test_map_and_test_comments_agree(self):
        self.check("매핑과 주석 일치")
