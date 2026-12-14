# CLAUDE.md — bakerydemo 현대화 규칙

## 목표
- 이 저장소를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 목표 판으로 한 번에 올리고, 중간 판을 최종 목표로 삼지 않는다.
- 유저가 쓰는 기능은 그대로 둔다. 「그대로」의 기준은 `notes/keep.md`다.
- 근거와 할 일은 `notes/gap.md`(차이 분석)와 `notes/problems.md`(풀 문제)에 있다. 문제 목록에 없는 것은 고치지 않는다.

## 실행 명령 (이 폴더 `modernize\bakerydemo`에서, PowerShell)
- 앱 Python(올린 판 · Python 3.12 · Wagtail 8.1): `.\.venv312\Scripts\python.exe` (시스템 `python`을 쓰지 않는다)
- 원본 판(기준점 · Python 3.10 · Wagtail 2.16): `.\.venv\Scripts\python.exe` — 고치거나 지우지 않는다
- 서버: `.\.venv312\Scripts\python.exe manage.py runserver 8040` (기본 설정은 `bakerydemo.settings.dev`)
- 점검: `.\.venv312\Scripts\python.exe manage.py check`
- 설치된 판 보기: `py -3.12 ..\setup\kituv.py pip list -p .venv`
- 테스트: `.\.venv312\Scripts\python.exe manage.py test tests` (46개, 기준점 `baseline-tests`). 원본 판에서는 `.\.venv\Scripts\python.exe`로 같은 명령.
- 내가 켠 서버나 프로세스만, 그 프로세스 번호로 끈다.

## 폴더 규칙 (Claude가 해도 되는 일)
- `bakerydemo/` 앱 코드·템플릿: 문제 목록에 있는 것만 고친다. `static/`과 `base/fixtures/`는 고치지 않는다.
- `bakerydemo/*/migrations/`: 문제 8(옛 마이그레이션)에서만 고친다. 새 마이그레이션은 만들기 전에 나에게 묻는다.
- `requirements/`, `requirements.txt`, `runtime.txt`, `Dockerfile`: 문제 2, 3에서만 고친다.
- `notes/`: 읽는다. 내가 시킨 파일만 쓴다.
- `bakerydemodb`(DB)와 `.venv/`: 직접 고치거나 지우지 않는다. DB는 읽기만 하고, 패키지 설치와 DB 변경(`migrate` 등)은 내가 시킬 때만 한다.
- `..\setup`, `..\.tools`, `..\.claude`: 건드리지 않는다.

## 공통 규칙
- 테스트와 기대값(`notes/keep.md`의 값 포함)은 고치지 않는다. 통과하지 않으면 코드를 고친다. 기대값을 바꿔야 할 것 같으면 멈추고 나에게 묻는다.
- 커밋 · tag · push는 Claude가 해도 된다(사용자가 허락했다). 단, `git add`는 파일 이름을 하나씩 지정해서만 하고(`-A` · `--all` · `-f` · `.` 금지), 커밋 전에 `git status`로 올라갈 파일을 확인한다. `push --force`와 `reset --hard` · `clean`은 하지 않는다. push는 공개 저장소로 나가니 보내기 직전에 올라가는 파일에 비밀 값이 없는지 본다.
- 고치기 전에 무엇을 왜 고치는지 말하고, 문제 하나가 끝날 때마다 `notes/problems.md`의 확인 방법으로 확인한다.
- 직접 확인하지 못한 것은 「추측」이라고 적는다.
- 비밀 값(키, 토큰)은 코드나 응답에 새로 쓰지 않는다.

## 보고 형식
1. 결론: 한두 줄.
2. 근거: 파일:줄 또는 명령 출력.
3. 내가 판단할 것: 내가 정해야 하는 것만.
