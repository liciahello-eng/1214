# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

내가 쓴다. 올리기가 끝나면 아래가 모두 참이어야 한다.
참고: `notes/request.md` · `notes/keep.md` · `notes/gap.md` · `notes/problems.md`

## 목표 (판 번호로)

| 항목 | 올리기 전(legacy-start) | 올린 뒤 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12 (`.venv312`, 키트 `..\.tools\python\cpython-3.12.16-*`) |
| Django | 4.0.10 | 6.x |
| Wagtail | 2.16.3 | 8.1 |

## 유지할 기능

`notes/keep.md`의 줄이 기준이다(요청 여덟 줄 + 더한 네 줄). 4부에서 줄마다 테스트가 붙는다. 한 줄 = 테스트 하나 이상.
기대값은 2022년 원본이 실제로 낸 결과이고, 원본의 버그도 지킨다(표시만 한다).

## 완료 기준 (내가 돌리는 명령과 기대하는 결과)

명령 창(PowerShell), `bakerydemo`에서. 새 가상환경은 `.venv312`.

| # | 명령 | 기대하는 결과 |
|---|---|---|
| 1 | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.x` |
| 2 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Wagtail 8.1 · Django 6 |
| 3 | `.\.venv312\Scripts\python.exe -m pip check` | 충돌 없음 |
| 4 | `.\.venv312\Scripts\python.exe manage.py check` | 오류 없음 |
| 5 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | 빠진 마이그레이션 없음 |
| 6 | `.\.venv312\Scripts\python.exe manage.py test` | 모두 통과, 건너뜀 0, 테스트 수가 기준점의 수 이상 |
| 7 | 서버를 켜고 keep.md의 화면을 다시 본다(☰ 메뉴 · 태그 단추 · 문의 보내기 포함) | 원본과 같다 |
| 8 | 실제 DB의 페이지 · 이미지 수 | 올리기 전과 같다(페이지 31 · 이미지 37, 태그 13) |
| 9 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고, 남은 변경이 없다 |

「됐다」의 기준은 위 명령의 출력이다. Claude의 말이 아니다.

## 변경 범위

| 고쳐도 되는 것 | 고치면 안 되는 것 |
|---|---|
| `bakerydemo/` 앱 코드 · 템플릿 · 설정(올리기에 필요한 것만, 계획에 적은 대로) | `tests/`의 테스트 수 줄이기, 건너뛰기 처리 |
| `requirements/` (묻고 고친다) | `tests/expected/` 기대값 — 처음 쓴 뒤로 고치지 않는다. 내가 정할 때만 바꾸고 `notes/decisions.md`에 까닭을 적는다 |
| `bakerydemo/static/`의 JS · 글꼴 교체 (문제 4, 내가 정할 때) | `.venv`(원본 가상환경) · 태그 `legacy-start` |
| `notes/` 기록 | `bakerydemodb`(실제 DB) — 내가 복사해 둔 뒤 순서를 받아들인 다음에만 올린다 |
| 새 가상환경 `.venv312` | 관리 화면(`/admin/`)의 동작을 위한 기능 추가, 새 기능 |

## 커밋 · 태그 (내가 한다)

| 때 | 하는 일 |
|---|---|
| 3부 끝 | 하네스(CLAUDE.md · .claude · harness · notes · 비어 있는 tests)를 커밋하고 태그 |
| 4부 기능 고정 후 | 테스트와 기대값을 커밋하고 태그 — 돌아올 기준점 |
| 4부 올린 뒤 | 모두 통과하면 커밋 |

커밋에 `.venv*` · `bakerydemodb` · `collect_static`이 끼지 않는지 `git status`로 본다(`.gitignore`가 막는다).
