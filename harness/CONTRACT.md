# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 것과, 「됐다」고 볼 조건의 목록이다. 이 문서는 올리기 시작하기 전에 쓴다.
- 요청: `notes/request.md` · 지킬 기능: `notes/keep.md` · 차이 분석: `notes/gap.md` · 풀 문제: `notes/problems.md` · 규칙: `CLAUDE.md`
- 기대값은 **2022년 원본이 실제로 낸 출력**이다(업무 규칙으로 계산한 값이 아니다). 올리는 중간 판이나 새 판이 낸 값에서 베끼지 않는다.
  - 원본 = 베이스라인 커밋 `e6ce35a`(레거시 시작, 원본 `64a1021` 2022-04-11 그대로)의 코드 + `bakerydemo/base/fixtures/bakerydemo.json`으로 만든 DB.
- 베이스라인 뒤에는 이 문서의 「문제 기록」 외 절, `notes/keep.md`, 테스트, 기대값을 고치지 않는다.

## 목표

| 항목 | 지금(원본) | 목표 |
|---|---|---|
| Wagtail | 2.16.3 | 8.1.x (최신 8.1.1) |
| Django | 4.0.10 | 6.0.x (Wagtail 8.1 지원표: Django 5.2 · 6.0 · 6.1) |
| Python | 3.10.22(`.venv`) · `runtime.txt` 3.10.2 · `Dockerfile` 3.9 | 3.12.x (Wagtail 8.1.1은 3.11 이상, Django 6.0은 3.12 이상) |

- 유저가 쓰는 화면과 외부 연동 API는 그대로다. 관리자 화면은 이번 기준에 넣지 않는다.
- 올리는 방법(중간 판을 거칠지 여부)은 사람이 정한다. `CLAUDE.md`는 「한 번에」, 공식 문서는 「한 번에 한 feature 릴리스씩」이라 서로 다르다.

## 유지할 기능

기능 하나는 `notes/keep.md`의 한 줄이다(요청의 여덟 줄 + 아래 영역별 줄, 모두 46줄). 줄마다 「유저가 하는 일 → 보이는 결과」다.

| 영역 | keep.md 줄 수 | 그대로여야 하는 것 |
|---|---|---|
| 요청의 여덟 줄 | 8 | 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터 |
| 메뉴 · 홈 | 6 | 홈 제목 · 메뉴 6개 · 추천 섹션 3개 · ☰ 단추 · About · Gallery(이미지 11장) |
| 블로그 | 4 | 최신순 6편 · 태그 8개 · 태그 yeast는 3편 · 없는 태그는 목록으로 돌아감 |
| 빵 | 3 | 원산지와 종류 · 상세 · 쪽 이동(2쪽) |
| 매장 | 3 | 6곳 제목순 · 요일별 영업시간 · 영업 상태 문구 |
| 검색 | 5 | bread · yeast · reykjavik · 결과 없음 · 빈 검색 |
| 문의 | 4 | 폼 5칸 · 필수 오류 · 감사 화면 · DB 저장 |
| 외부 연동 API | 8 | `/api/v2/pages/`의 항목 이름과 값 · 종류별 개수 · images 37 · 오류 응답 |
| 데이터 | 5 | 페이지 · 이미지 · 저자 · 사이트맵 등의 개수 |

### 기대값 정정이 필요한 줄 (keep.md는 고치지 않고 알린다)
- `notes/keep.md:51`(「점검 전 제출 2건」)과 `:67`(「검색어 기록 4건」)은 원본이 아니다. 원본(fixture)은 문의 제출 **1건**, 검색어 기록 **3건**이다(`chocolate` · `london` · `circus`). 지금 DB의 3건과 7건은 이 저장소를 점검하며 보낸 요청이 쌓인 것이다(문의 `test` · `check2`, 검색어 `bread` · `yeast` · `reykjavik` · `zzzz`). 이 두 줄의 숫자는 위 원본 값으로 정정해야 한다.
- 영업 상태 문구(`keep.md` 매장 3번째 줄)는 시각에 따라 바뀐다. 고정하는 방법이 아직 없다.

## 완료 기준

「됐다」는 Claude의 말이 아니라 아래 출력으로 본다. 출력이 없으면 완료로 보지 않는다.

1. **판 번호**: `py -3.12 ..\setup\kituv.py pip list -p <올린 가상환경>`에서 wagtail 8.1.x · django 6.x. 그 환경의 `python --version`이 3.12.x. `runtime.txt` · `Dockerfile`도 3.12.
2. **시작**: 올린 환경에서 `manage.py check` 종료 코드 0, `manage.py makemigrations --check --dry-run` 종료 코드 0, `manage.py migrate`가 **DB 사본에서** 끝까지 성공.
3. **기능**: `notes/keep.md`의 46줄이 원본이 낸 출력과 같다(위 정정 줄은 정정한 값 기준). 서버를 켜고 화면 · API 응답으로 확인하고, 테스트가 생기면 `manage.py test`의 통과 개수가 원본과 같다.
4. **API**: 올리기 전에 받아 둔 `/api/v2/pages/` · `/api/v2/images/` 응답과 올린 뒤 응답이 같다(`meta.total_count` 30 · 37, 항목 이름, 오류 메시지). `detail_url`의 `127.0.0.1:8000`도 그대로다.
5. **데이터**: 올린 DB 사본의 페이지 · 이미지 · 저자 · 태그가 원본과 같다 — 페이지 31행(API 30개 + 루트 1) · 이미지 37 · 저자 4 · 태그 13 · 문의 제출 1(원본 기준) · 검색어 기록 3(원본 기준). 원본 DB는 바뀌지 않았다.
6. **문제별**: `notes/problems.md` 14개 문제의 「완료 상태」를 각 「확인 방법」으로 확인한다.
7. **리뷰**: `review-diff`의 「필수 수정」이 「없음」이다.
8. **커밋**: 사람이 한다. 커밋에 아래 「하지 말 것」의 파일이 들어 있지 않다.

지금 이 저장소에는 자동 검사 도구(`check.py` 같은 것)와 테스트가 없다. 위 3~5번은 사람이나 Claude가 명령을 돌려 출력을 보고 확인한다.

## 변경 범위

### 고칠 파일 (문제 목록에 있는 것만, 문제 번호는 `notes/problems.md`)
- `requirements/base.txt` · `requirements/production.txt` · `requirements.txt` · `runtime.txt` · `Dockerfile` (문제 2 · 3)
- `bakerydemo/settings/*.py` (문제 3 · 5 · 7 · 10)
- `bakerydemo/urls.py` · `bakerydemo/api.py` · `bakerydemo/search/views.py` (문제 4 · 7 · 12)
- `bakerydemo/base/models.py` · `blocks.py` · `wagtail_hooks.py` · `templatetags/navigation_tags.py` · `management/commands/load_initial_data.py`, `bakerydemo/blog/models.py` · `breads/models.py` · `locations/models.py` (문제 4 · 5 · 9 · 10 · 11)
- `bakerydemo/*/migrations/*.py` — 옛 `wagtail.core` import만 (문제 8)
- `bakerydemo/templates/**` — 문제 13에서 필요한 곳만
- `.claude/settings.local.json` — `fix-issue`가 고치는 동안만 더하고 뺀다

### 고치지 않을 파일
- 기대값과 검증 기준: `notes/keep.md` · `notes/request.md` · 이 문서(`harness/CONTRACT.md`)의 「문제 기록」 외 절 · 테스트와 그 데이터
- 원본 환경: **`.venv/`**(Python 3.10 · Wagtail 2.16.3) · **`bakerydemodb`**(원본 DB) · `bakerydemo/media/`
- 원본 입력: `bakerydemo/base/fixtures/**` · `bakerydemo/static/**`
- 키트: `..\setup` · `..\.tools` · `..\.claude`
- 규칙: `CLAUDE.md` · `.claude/settings.json` · `.claude/skills/**`(사람이 시킬 때만)
- git: `git add` · `commit` · `tag` · `push` · `reset --hard` · `clean`은 하지 않는다(커밋은 사람이 한다).

### 결정이 필요한 것 (아직 정해지지 않았다)
- 올린 환경을 만들 가상환경 이름과 DB 사본 위치. `.gitignore`는 `.venv*/`와 `bakerydemodb`만 무시한다. `DATABASES`의 `NAME`은 `bakerydemo/settings/base.py:119`에 `bakerydemodb`로 고정돼 있어, 사본 DB로 돌리려면 사본 폴더를 따로 두거나 설정을 바꿔야 한다.
- `notes/problems.md` 문제 2의 완료 상태는 「`.venv`가 Python 3.12.x」라서, 위의 「원본 `.venv`를 고치지 않는다」와 어긋난다. 어느 쪽을 따를지 사람이 정한다.

## 하지 말 것
- 베이스라인 커밋 뒤에 테스트 · 기대값(`notes/keep.md`) · 검증 기준 · 원본 환경(`.venv/` · `bakerydemodb`) · `fixtures`를 수정하는 것
- 기대값을 통과시키려고 값을 바꾸거나, 원본 데이터 값에 맞춘 분기 · 상수를 코드에 넣는 것
- 원본 DB에 쓰는 요청을 보내는 것(문의 제출 · 검색은 DB에 기록이 남는다). 서버로 확인할 때는 DB 사본을 쓴다.
- `.claude/settings.local.json` · `bakerydemodb` · `.venv/`를 커밋에 넣는 것(`.gitignore`가 무시하지만 `git add -f`로는 들어간다)
