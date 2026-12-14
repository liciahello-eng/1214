"""기능 · 테스트 ID 검사에 쓰는 공통 로직.

notes/FEATURE_MAP.md(매핑)와 테스트 파일 주석의 ID가 규칙대로인지 본다. 규칙은 CLAUDE.md 「이름 규칙」의 ID 규칙이다.
테스트 파일(test_2_ids.py · test_3_ids.py)이 이 모듈의 함수를 불러 쓴다. 각 함수는 어긋난 곳을 글로 담은 목록을 돌려준다
(빈 목록 = 문제 없음). 테스트 칸이 빈 행(테스트 전 기능)은 건너뛴다.
"""

import re
from collections import Counter
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = APP_ROOT / "notes" / "FEATURE_MAP.md"
TEST_DIRS = (APP_ROOT / "catalog" / "tests", APP_ROOT / "reservations" / "tests")

DOMAINS = "CATALOG|PRICING|PICKUP|COMMON"
TYPES = "FUNC|REG|INT|PERF"
FEATURE_ID = re.compile(rf"^F-({DOMAINS})-(\d{{3}})$")
TEST_ID = re.compile(rf"^T-({DOMAINS})-(\d{{3}})-({TYPES})-(\d{{3}})$")
# F- 나 T- 로 시작하는 ID처럼 보이는 낱말(형식이 틀린 것도 잡으려고 느슨하게 찾는다)
LOOSE_ID = re.compile(r"\b[FT]-[A-Za-z]+-[A-Za-z0-9-]+")
EMPTY_CELLS = {"", "-", "—", "없음"}


def read_map(path=MAP_PATH):
    """매핑의 기능 행을 읽는다. 돌려주는 값: [{"line", "feature", "name", "code", "tests": [(테스트 ID, 이름)], "bad": [글]}]."""
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not line.lstrip().startswith("|") or len(cells) < 5 or not cells[0].startswith("F-"):
            continue  # 표 머리 · 구분선 · 설명 줄 · 공용 코드 표는 기능 행이 아니다
        row = {"line": number, "feature": cells[0], "name": cells[1], "code": cells[2], "tests": [], "bad": []}
        if cells[3] not in EMPTY_CELLS:
            for part in cells[3].split(" · "):
                test_id, arrow, name = (piece.strip() for piece in part.partition("→"))
                if not arrow or not name:
                    row["bad"].append(f"{path.name}:{number} 테스트 칸 「{part.strip()}」이 `테스트 ID → 이름` 꼴이 아니다")
                else:
                    row["tests"].append((test_id, name))
        rows.append(row)
    return rows


def read_comments(files):
    """테스트 파일의 주석에 붙은 테스트 ID를 읽는다.

    [{"file", "line", "test_id", "feature_id", "function"}] — 주석에 T- ID가 있으면 그 뒤에 처음 나오는 `def test_…`가 짝이다.
    """
    found = []
    for file in files:
        pending = None
        for number, line in enumerate(Path(file).read_text(encoding="utf-8").splitlines(), start=1):
            text = line.strip()
            if text.startswith("#"):
                ids = LOOSE_ID.findall(text)
                tests = [i for i in ids if i.startswith("T-")]
                feats = [i for i in ids if i.startswith("F-")]
                if tests or feats:
                    pending = {"file": Path(file).name, "line": number,
                               "test_id": tests[0] if tests else None, "feature_id": feats[0] if feats else None}
                continue
            match = re.match(r"def (test_\w+)\(", text)
            if match and pending:
                found.append({**pending, "function": match.group(1)})
            if text and not text.startswith("@"):
                pending = None
    return found


def defined_tests():
    """모든 테스트 폴더의 `def test_…` 이름 → 그 이름이 있는 파일 이름 목록."""
    names = {}
    for folder in TEST_DIRS:
        for file in sorted(folder.glob("test_*.py")):
            for name in re.findall(r"^\s+def (test_\w+)\(", file.read_text(encoding="utf-8"), re.M):
                names.setdefault(name, []).append(file.name)
    return names


def problem_files(problem):
    """문제 N의 테스트 파일(회귀 · 재현). ID 검사 파일 자신은 뺀다."""
    files = []
    for folder in TEST_DIRS:
        for kind in ("features", "problem"):
            path = folder / f"test_{problem}_{kind}.py"
            if path.exists():
                files.append(path)
    return files


def check_format(rows, comments):
    """ID 형식: 기능 ID · 테스트 ID가 규칙대로이고, 테스트 ID의 앞부분이 그 행의 기능 ID와 같은가."""
    errors = []
    for row in rows:
        errors += row["bad"]
        match = FEATURE_ID.match(row["feature"])
        if not match:
            errors.append(f"FEATURE_MAP.md:{row['line']} 기능 ID 형식 오류 「{row['feature']}」 (F-{{DOMAIN}}-{{NNN}})")
        for test_id, _ in row["tests"]:
            test_match = TEST_ID.match(test_id)
            if not test_match:
                errors.append(f"FEATURE_MAP.md:{row['line']} 테스트 ID 형식 오류 「{test_id}」 (T-{{DOMAIN}}-{{NNN}}-{{TYPE}}-{{NNN}})")
            elif match and test_match.groups()[:2] != match.groups():
                errors.append(f"FEATURE_MAP.md:{row['line']} 테스트 ID 「{test_id}」의 앞부분이 기능 ID 「{row['feature']}」와 다르다")
    for item in comments:
        where = f"{item['file']}:{item['line']}"
        if item["test_id"] and not TEST_ID.match(item["test_id"]):
            errors.append(f"{where} 주석의 테스트 ID 형식 오류 「{item['test_id']}」")
        if item["feature_id"] and not FEATURE_ID.match(item["feature_id"]):
            errors.append(f"{where} 주석의 기능 ID 형식 오류 「{item['feature_id']}」")
    return errors


def check_duplicates(rows, comments):
    """중복: 기능 ID · 테스트 ID가 매핑에서 겹치거나, 한 테스트 ID가 주석 둘 이상에 붙지 않았는가."""
    errors = []
    for label, ids in (
        ("기능 ID", [row["feature"] for row in rows]),
        ("매핑의 테스트 ID", [test_id for row in rows for test_id, _ in row["tests"]]),
        ("주석의 테스트 ID", [item["test_id"] for item in comments if item["test_id"]]),
    ):
        errors += [f"{label} 중복: {key} ({count}번)" for key, count in Counter(ids).items() if count > 1]
    names = [name for row in rows for _, name in row["tests"]]
    errors += [f"매핑에서 테스트 이름 중복: {key} ({count}번)" for key, count in Counter(names).items() if count > 1]
    return errors


def check_sync(rows, comments, files):
    """매핑과 테스트 주석이 어긋나는 곳.

    - 매핑이 가리킨 테스트 이름이 어느 테스트 파일에도 없다.
    - 이 문제의 테스트 파일(files)에 있는 테스트가 매핑에 없거나, 주석의 ID가 매핑과 다르다.
    - 주석의 ID가 붙은 테스트가 매핑에 없다.
    """
    errors = []
    defined = defined_tests()
    mapped = {}  # 테스트 이름 → (테스트 ID, 기능 ID, 행 번호)
    by_test_id = {}
    for row in rows:
        for test_id, name in row["tests"]:
            mapped[name] = (test_id, row["feature"], row["line"])
            by_test_id[test_id] = (row["feature"], name)
            if name not in defined:
                errors.append(f"FEATURE_MAP.md:{row['line']} 매핑의 테스트 「{name}」이 테스트 파일에 없다")
    mine = {Path(file).name for file in files}
    comment_by_function = {(item["file"], item["function"]): item for item in comments}
    for item in comments:
        where = f"{item['file']}:{item['line']}"
        if item["test_id"] and item["test_id"] not in by_test_id:
            errors.append(f"{where} 주석의 {item['test_id']}가 매핑에 없다")
        elif item["test_id"]:
            feature, name = by_test_id[item["test_id"]]
            if name != item["function"]:
                errors.append(f"{where} {item['test_id']}는 매핑에서 {name}인데 주석은 {item['function']} 위에 있다")
            if item["feature_id"] and item["feature_id"] != feature:
                errors.append(f"{where} 주석의 기능 ID {item['feature_id']}가 매핑의 {feature}와 다르다")
    for name, (test_id, feature, line) in mapped.items():
        for file in defined.get(name, []):
            if file not in mine:
                continue  # 다른 문제의 테스트 파일은 그 문제의 ID 검사가 본다
            item = comment_by_function.get((file, name))
            if not item or item["test_id"] != test_id:
                errors.append(f"{file}의 {name} 위 주석에 {test_id}가 없다(매핑 FEATURE_MAP.md:{line})")
    for file in files:
        for name in re.findall(r"^\s+def (test_\w+)\(", Path(file).read_text(encoding="utf-8"), re.M):
            if name not in mapped:
                errors.append(f"{Path(file).name}의 {name}이 매핑에 없다(테스트 칸이 빈 행이 아니라 매핑에 행이 없는 테스트)")
    return errors


def run_all_checks(problem):
    """문제 N의 ID 검사 세 가지를 모두 돌려 {검사 이름: [어긋난 곳]}을 돌려준다."""
    rows = read_map()
    files = problem_files(problem)
    comments = read_comments(files)
    return {
        "형식": check_format(rows, comments),
        "중복": check_duplicates(rows, comments),
        "매핑과 주석 일치": check_sync(rows, comments, files),
    }
