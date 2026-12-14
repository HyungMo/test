# 결정과 막힌 곳 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

작성 2026-12-14. 브랜치 `upgrade-wip`(올리는 작업), `main`은 기준점까지. 테스트와 기대값은 기준점(`baseline-tests` 태그) 그대로다.
**목표는 아직 이루지 못했다.** 새 환경에서 테스트가 시작조차 안 되는 문제가 있어 멈췄고, 아래에 막힌 곳과 해 본 것을 적는다.

## 해 둔 것
- 새 가상환경 `.venv312`(Python 3.12.16)를 만들고 `requirements/base.txt`를 목표 판으로 바꿔 설치했다. 설치된 판: Wagtail 8.1 · Django 6.0.11 · wagtail-modeladmin 2.5.0 · wagtailfontawesome 1.2.1 · django-debug-toolbar 8.0.0. 원본 `.venv`와 `bakerydemodb`는 건드리지 않았다(DB는 `..\bakerydemodb.before`에 백업, 원본과 동일).
- 앱 코드를 새 판에 맞게 고쳤다: `wagtail.core`→`wagtail`, `edit_handlers`→`panels`, 제거된 패널 클래스→`FieldPanel`, `modeladmin`→`wagtail_modeladmin`, `Query` 위치, `USE_L10N` 삭제, `BASE_URL`→`WAGTAILADMIN_BASE_URL`, 옛 마이그레이션의 import, 새 마이그레이션 2개(`base 0007`, `blog 0004`).
- 새 환경에서 `manage.py check` 통과, `makemigrations --check --dry-run` 종료 코드 0.

## 막힌 곳 (사람이 정해야 한다)
1. **테스트가 새 판에서 시작하지 못한다 — 테스트 자신의 import 때문.** `tests/support.py:186`과 `tests/test_data.py:13,23,42,55`가 `wagtail.core.models`(5.0에서 제거)와 `wagtail.search.models.Query`(이동)를 직접 부른다. 제 기준점 테스트의 설계 결함이다. 「테스트는 고치지 않는다」 규칙 때문에 고치지 않았다(고치려던 시도는 승인 단계에서 거부됨). 고칠 것은 import뿐이다: 새 경로를 먼저 시도하고 없으면 옛 경로를 쓰게 한다.
2. **예제 데이터(`bakerydemo/base/fixtures/bakerydemo.json`)를 새 판이 읽지 못한다.** 차이 세 가지는 `notes/proposed/convert_fixture.py` 머리말에 있다(검색어 모델 이름, 권한 필드, 페이지 `locale`). fixture는 보호 파일이라 고치지 않았다. 이 파일은 `load_initial_data`와 테스트가 같이 쓴다.
3. **기대값과 달라지는 동작 세 가지(새 판의 동작).** 저장소 밖 복사본에서 위 둘을 맞춰 돌린 결과 46개 중 42개는 통과했고 나머지는 아래와 같다.
   - `L41` · `L11`(검색 `bread`): 원본은 결과에 `Bagel`이 나온다. **원본의 버그**다. 원본의 검색은 색인의 번호만 보고 종류를 구분하지 않아서, 번호가 같은 이미지(`Rye Bread`, id 39)가 있는 Bagel(id 39)을 잘못 돌려줬다(`breads`로 Arepa가 나오는 것도 같은 원인). 새 판은 바르게 `Black bread`만 돌려준다. 「원본의 버그도 지킨다」를 이 경우에도 지킬지(새 판에서 일부러 틀린 결과를 흉내 낼 수는 없다) 사람이 정한다.
   - `L59`: 잘못된 정렬의 오류 문구가 `'date_published'`에서 `'-date_published'`로 바뀌었다(Wagtail의 문구 변경, 앱 쪽에서 고칠 곳 없음).
   - `L51`: 저장된 문의 값(`form_data`)을 새 판은 문자열이 아니라 딕셔너리로 돌려준다. 값은 같다. 테스트가 `json.loads`를 쓰는 것이 문제다(막힌 곳 1과 같은 종류).
4. **실제 DB를 올리면 검색어 기록이 사라진다.** 저장소 전체를 복사해(복사본 안의 DB 사본으로) `migrate`를 돌렸더니 끝까지 성공했고 페이지 31 · 이미지 37 · 문의 3건은 그대로였다. 그러나 옛 검색어 기록(7건)은 0건이 됐다. 새 판의 `wagtailsearchpromotions 0004_copy_queries`가 Wagtail 6.0에서 아무 일도 안 하게 바뀌어서, 2.16에서 한 번에 올리면 옛 테이블이 복사 없이 지워진다(공식 문서가 한 단계씩 올리라는 이유 중 하나). 막으려면 올리기 전에 옛 `wagtailsearch_query`·`querydailyhits`를 새 테이블로 따로 복사하거나 5.x를 한 번 거쳐야 한다. 그래서 **실제 DB는 올리지 않았다.**

## 이번에 풀지 않은 것
- 운영 요구사항과 설정(`production.txt/py`, `Dockerfile`, `runtime.txt`, `Procfile`): 시험할 수 없고 운영 패키지가 3.12와 맞는지 확인하지 못했다. 그대로 두었다.
- `wagtailfontawesome`: 1.2.1이 Wagtail 8과 맞지 않아(`wagtail.core.hooks`를 불러옴) 앱으로 켜지 않고 CSS·글꼴 파일만 쓴다. 같은 이름의 템플릿 태그와 관리자 훅은 저장소 안에 두었다(`base/templatetags/wagtailfontawesome.py`, `base/wagtail_hooks.py`). 또 이 패키지가 `pkg_resources`를 쓰므로 `setuptools<82`를 요구사항에 넣었다.
- `keep.md` 51줄(문의 2건), 67줄(검색어 4건)은 원본 값이 아니다(원본: 1건, 3건). 고치지 않았다.

## 다음에 정할 것
1. 테스트의 import와 `form_data` 읽기를 바꿔도 되는가(바꾸는 것은 위 두 가지뿐, 단언과 기대값 파일은 그대로)
2. fixture를 변환해도 되는가(`notes/proposed/convert_fixture.py`)
3. `L41` · `L11` · `L59`의 기대값을 새 판의 동작으로 받아들일 것인가
4. 실제 DB를 올리기 전에 검색어 기록을 어떻게 옮길 것인가

위 1~3이 정해지면 새 환경에서 46개 테스트를 돌려 통과를 확인하고 실제 DB를 올린다.
