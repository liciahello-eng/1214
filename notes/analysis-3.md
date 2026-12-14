# 문제 3 원인 분석 — 픽업 예약 (휴무 요일 · 하루 한도)

2단계(원인 · 범위) 결과다. 코드는 고치지 않았다. 담당 서브에이전트가 `diagnosing-bugs` 절차로 분석한 보고를 옮겼다. 추천안과 「영향 범위」 앞 세 칸은 `harness/CONTRACT-3.md`에 있다.

## 자료

- 읽은 것: `docs/request-3.md` · `docs/rules-3.md`(RP1~RP6, 제약 1~3, E1~E9) · `harness/CONTRACT-3.md` 「문제 기록」 · `notes/keep-3.md` · `notes/problems.md` 「요청 3」(한 줄뿐: 「휴무일인 월요일 예약이 받아진다」. 일요일 거절과 한도 초과는 적혀 있지 않다) · `reservations/views.py` · `models.py` · `status.py` · `urls.py` · `templates/reservations/*` · `bakery/settings.py`(`TIME_ZONE="Asia/Seoul"`, `USE_TZ=True`, `RESERVATION_*`) · `reservations/tests/flow.py`(읽기)
- 되풀이할 신호: `.\.venv\Scripts\python.exe harness\measure.py 3 --label diag1`. 두 번 실행해 같은 값(규칙과 같은 경우 2/5)이 나왔다. 결과: `harness/results/3/measure-diag1.json`

## 결과별 코드 근거와 잰 값

| 결과 | 코드 따라가기 | 잰 값 |
|---|---|---|
| 월요일이 받아짐 | `views.py:51` `int(pickup_date.strftime("%w")) == setting.closed_weekday`. `%w`는 0=일요일 … 1=월요일 … 6=토요일이다. 12-07(월)은 `%w`=1이고 본점의 `closed_weekday`는 0(`models.py:14` 「0=월 … 6=일」, seed · `flow.py`도 월요일=0)이다. 1≠0이라 휴무 분기를 건너뛰고 RP2 → RP3 → RP6을 통과해 저장된다 | 「예약 완료: 확인 번호 P00001」 (규칙과 다름) |
| 일요일이 「월요일 휴무」로 거절됨 | 12-06(일)은 `%w`=0이다. 0==0이라 `views.py:51`이 참이 된다. 문구는 `views.py:52`의 `WEEKDAYS[setting.closed_weekday]` = `WEEKDAYS[0]` = "월"이라 「선택한 날(월요일)은 본점 휴무일입니다.」가 된다. 문구의 요일은 날짜가 아니라 설정에서 오므로, 일요일에 「월요일」이 찍히는 것이 이 원인의 지문이다 | 「선택한 날(월요일)은 본점 휴무일입니다.」 (규칙과 다름) |
| 한도 초과가 받아짐 | `views.py:65-68`이 `Reservation.objects.filter(store=store, product=product, pickup_at=pickup_at)`로 합계를 낸다. `pickup_at=` 등호는 날짜와 시각이 모두 같은 예약만 센다. 12-02 11:00에 10개가 있어도 12:00 예약의 `already`는 0이라 0 + 3 ≤ 12로 통과한다(`views.py:69`). 시각을 바꾸면 한도 12가 시각마다 따로 적용된다 | 12:00에 3개 → 「예약 완료: 확인 번호 P00002」 (규칙은 「남은 수량 2개」 거절, 다름) |

- `views.py:70`의 안내 문구와 `max(daily_limit - already, 0)`은 맞는 코드다. 합계(`already`)만 틀리다.
- 맞게 나온 두 경우도 같은 코드로 설명된다. 10 + 2는 `already`가 0이라 통과해 규칙의 완료와 우연히 같다. 12-03에 10개가 있고 12-02에 10개는 `pickup_at`이 달라 세지 않으므로 완료이며 규칙(다른 날은 세지 않음)과 같다. 이 둘은 고쳐도 그대로여야 한다.

## 두 증상이 한 원인인가 — 아니다, 원인이 둘이다

- 갈리는 곳: 한 함수의 서로 다른 두 줄이다. 휴무는 `views.py:51`(요일 번호 비교), 한도는 `views.py:66`(`pickup_at=` 등호).
- 서로 독립인 근거: 휴무 줄은 `closed_weekday`와 `%w`의 번호 체계가 어긋난 것이고, 한도 줄은 「그날」을 시각까지 좁게 읽은 것이다. 한쪽을 고쳐도 다른 쪽 결과는 바뀌지 않는다. 휴무는 `pickup_date`의 요일 번호를, 한도는 `pickup_at`의 일시를 쓴다.
- 한 코드로 둘 다 설명되지 않는다. 날짜를 다루는 줄이 두 곳이라 한 군데만 고치면 다른 증상이 남는다.

## 원인 후보와 버린 이유

1. (채택) `%w` vs `closed_weekday` 번호 체계 불일치. `views.py:51`을 따라가면 월요일 받음과 일요일 「월요일」 거절이 모두 나온다.
2. (채택) 한도 합계의 `pickup_at=` 등호. `views.py:66`을 따라가면 한도 초과 통과가 나온다.
3. (버림) 시간대(UTC 저장 vs 서울) 문제. 휴무 요일은 `pickup_date`가 입력 날짜 그대로라 시간대와 무관하다. 한도는 시각이 같을 때 같은 값이 합쳐지므로 시간대가 아니라 등호 때문이다. 다만 고칠 때 「그날」의 범위는 서울 날짜로 만들어야 한다.
4. (버림) 설정값 오류(seed `closed_weekday`, `DailyCapacity`). 모델 · `flow.py`의 약속은 0=월요일이고 한도 12는 `status.py` 표에도 12로 나온다. 틀린 값은 못 찾았다.
5. (버림) 우선순위(제약 1) 순서 문제. 두 증상 모두 해당 분기 자체의 판단이 틀렸고, `views.py:47-70`의 elif 사슬 순서는 업무 규칙과 같다.

## 두 방법 견줌 (제약으로 막힌 방법은 뺌)

| 방법 | 내용 | 제약 1 순서 | 제약 2 저장 | 제약 3 문구 · 숫자 | 변경 크기 | 판단 |
|---|---|---|---|---|---|---|
| A (추천) | `reservation_new` 안에서 (a) 요일 비교를 `pickup_date.weekday()`로, (b) 한도 합계를 그 서울 날짜 하루 범위(그날 00:00 이상 ~ 다음날 00:00 미만, aware)로 바꾼다 | 유지 | 유지 | 유지 | 파일 1개, 두 줄 안팎 | 추천. 모델 · seed의 약속(0=월요일)과 `status.py:30`의 `weekday()` · `localtime().date()` 기준과 같아 화면끼리도 맞는다 |
| B | 규칙 판단을 새 모듈(예: `reservations/rules.py`)로 빼고 거기서 고친다 | 옮기다 어긋날 위험 | 유지 | 유지 | 새 파일 1개와 `views.py` | 이번 수정에는 크다. 두 줄이면 되는 것을 옮기면 `[범위]` · 매핑만 늘고 순서가 바뀔 위험이 커진다 |

- 막힌 방법으로 뺀 것: `closed_weekday` 값을 seed에서 바꾸기(seed는 고치지 않는 파일이고 값은 맞다), 안내 문구 · 숫자 바꾸기(제약 3), 규칙 순서 바꾸기(제약 1).
- 한도 합계의 하위 선택: DB `__date` 조회도 가능하다(`TIME_ZONE="Asia/Seoul"`, `USE_TZ=True`). 하루 범위를 서울 시각 aware로 직접 만드는 쪽이 읽기 쉽고 `status.py`의 서울 날짜 묶기와 맞는다.

## 추천

방법 A. `reservations/views.py`의 `reservation_new`만 고친다.

- (a) 휴무: `pickup_date.weekday() == setting.closed_weekday`. `weekday()`는 0=월요일이라 `closed_weekday`와 같은 체계다.
- (b) 한도: `already`를 `pickup_at`이 그 서울 날짜 하루 안인 예약의 수량 합으로 센다.
- 안내 문구 · 우선순위(제약 1) · 저장과 알림(제약 2) · 문구와 숫자(제약 3)는 손대지 않는다. 수량 · 날짜 · 영업시간 · 2시간 규칙의 코드도 그대로 둔다.

## 바꿀 파일 · 건드리지 않을 파일

- 바꿀 파일: `reservations/views.py`
- 건드리지 않을 파일: `reservations/models.py` · `reservations/status.py` · `reservations/seeding.py` · `reservations/urls.py` · `templates/reservations/new.html` · `done.html` · `_status.html` · `bakery/settings.py` · `catalog/` 전체

## 함께 영향받는 화면

- 없음. 바꿀 코드(`reservation_new`)는 `/reservations/new/`(`urls.py:8`)에서만 쓴다.
- 같은 화면 아래 「예약 현황」 표(`views.py:26`, `74`, `84` → `status.py:daily_status` → `_status.html`)는 판단하지 않고 보여 주기만 한다. 서울 날짜로 이미 묶으므로 바뀌지 않는다. 고친 뒤 이 표의 「한도 초과」 표시가 새 예약으로 달라지지 않는지는 회귀로 지킬 만하다(새 기능).
- 예약 완료 화면(`done.html`)은 같은 뷰가 그린다. 문구는 바뀌지 않는다.

## 영향 요약

파일 1개를 바꾸면 픽업 예약 화면의 휴무 요일 판단과 하루 한도 판단이 영향을 받고, 같은 함수 안의 나머지 규칙(영업시간 · 2시간 · 7일 · 수량), 안내 우선순위, 예약 저장과 매장 알림은 그대로여야 한다.

## 지킬 기능 체크리스트(`notes/keep-3.md`)에 없는 기능

`notes/keep-3.md`에는 예시 하나(영업시간, RP2)뿐이다. CONTRACT-3 「지킬 기능」 표의 OK · RP3~RP6 · PRIO와 「예약 현황」 표(새 기능)는 체크리스트에 없다. 이 기능도 테스트로 지켜야 한다. 휴무 요일(C1)과 하루 합계 한도(C2)는 재현 테스트로 다룬다.

## 추측

- 한도 하루 범위를 만드는 구체적인 코드(aware 변환)와 경계(24:00 직전 예약)는 코드를 고치지 않아 실행해 보지 못했다. 서울은 일광절약이 없어 범위 계산이 단순하다고 본다.
- `notes/problems.md`에는 일요일 거절과 한도 초과가 없고 월요일 한 줄뿐이다(식별 메모 보강은 사람 몫).
- seed 값(본점 `closed_weekday=0`, 한도 12)은 측정 결과와 `status.py` 표 코드로 간접 확인했다. seed 파일은 읽지 않았다.
