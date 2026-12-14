# bakerydemo 현대화 — Wagtail 2.16 · Django 4.0 · Python 3.10 → Wagtail 8.1 · Django 6 · Python 3.12

2022-04-11 원본(태그 `legacy-start`)을 목표 판으로 한 번에 올린다. 유저가 쓰는 기능은 그대로여야 한다.

## 목표

- 목표: Wagtail 8.1 · Django 6 · Python 3.12
- 지킬 것: `notes/request.md`(유지할 기능 여덟 줄)와 `notes/keep.md`(체크리스트). 범위는 유저 화면과 외부 연동 API(`/api/v2/pages/`)뿐이다. 관리 화면(`/admin/`)은 범위 밖
- 완료 기준: `harness/CONTRACT.md`
- 자료: `notes/gap.md`(차이 분석) · `notes/problems.md`(풀 문제). 기록하지 않은 판단은 `notes/decisions.md`에 까닭과 함께 한 줄씩

## 실행 명령

가상환경은 활성화하지 않고 앱 Python을 경로로 부른다. 명령은 저장소 맨 위(`bakerydemo`)에서 실행한다. 판을 올렸으므로 앱 Python은 `.venv312`다(원본 `.venv`는 2022년 판으로 남겨 둔다).

| 하는 일 | Windows PowerShell | Git Bash |
|---|---|---|
| 서버(8040) | `.\.venv312\Scripts\python.exe manage.py runserver 8040` | `.venv312/Scripts/python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test` | `.venv312/Scripts/python.exe manage.py test` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` | `.venv312/Scripts/python.exe manage.py check` |
| 빠진 마이그레이션 | `... manage.py makemigrations --check --dry-run` | 같음 |
| 판 확인 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | 같은 꼴 |

- 서버는 사람이 켠다. 시험용으로 켰으면 내가 켠 것만, 끝나면 끈다
- 원본 `.venv`는 판을 올릴 가상환경이 아니다. 새 판은 `.venv312`에 설치한다

## 폴더 규칙

| 폴더 | Claude가 해도 되는 일 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/` | 테스트는 쓴다. `tests/expected/`(기대값)는 고치지 않는다. 처음 한 번 쓸 때만 내가 규칙을 풀어 준다 |
| `harness/` | 읽는다. `CONTRACT.md`는 내가 쓴다 |
| `requirements/` · `.claude/` · `CLAUDE.md` | 고칠 때마다 묻는다 |
| `bakerydemo/`(앱 코드) | 목표 판으로 올리는 데 필요한 곳만, 계획에 적은 대로 고친다 |
| `.venv` · `bakerydemodb` | 건드리지 않는다. DB는 내가 복사해 둔 뒤에만 올린다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다. 판을 나누는 것은 내가 정할 때만 한다
- 테스트가 실패하면 테스트와 기대값은 두고 멈춘다. 원인과 근거부터 알린다
- 지금 동작이 정답이다. 원본의 버그도 지킨다(표시만 한다)
- 커밋 · 태그 · push는 내가 한다. 커밋할 때가 되면 멈추고 알린다
- 없어진 기능을 되살리거나 새 기능을 더하지 않는다. 올리기에 필요한 변경만 한다
- 직접 확인하지 못한 것은 「추측」이라고 쓴다. 새 판의 동작은 공식 문서(docs.wagtail.org · docs.djangoproject.com)로 확인한다
- 답과 보고는 한국어로 쓴다

## 보고 형식

1. 결론 한 줄
2. 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것 1~3줄
