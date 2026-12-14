# 풀 문제 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

notes/gap.md에서 「막음」 줄과 notes/keep.md 기능을 깨뜨릴 수 있는 줄만 골랐다. 문제 하나에 넷을 적는다: 문제, 근거, 완료 상태, 확인 방법.
근거의 ID(P1, C1 …)는 gap.md 표의 ID다. 모든 명령은 `modernize\bakerydemo`에서 PowerShell로 실행한다.
서버 확인은 `.\.venv\Scripts\python.exe manage.py runserver 8040`을 켜고, 끝나면 Ctrl+C로 끈다.

권장 순서: 1 → 2 → 3 → (4~6은 올리는 중간마다) → 7~12 → 13. 공식 문서 권고대로 한 번에 한 feature 릴리스씩 올리고, 단계마다 keep.md 줄을 다시 확인한다.

## 1. 되돌릴 길이 없다 (데이터를 잃을 수 있다)
- 문제: DB가 파일 하나(`bakerydemodb`)이고 git에 없어서, 올리다 망가지면 페이지 30개와 이미지 37장의 연결을 되돌릴 수 없다. 이미지 원본은 `media/`에 있다.
- 근거: gap.md D6 — `bakerydemo/settings/base.py:119`(`'NAME': ...'bakerydemodb'`), `.gitignore`의 `bakerydemodb` 줄
- 완료 상태: 올리기 전에 `bakerydemodb`와 media 폴더의 복사본이 따로 있고, 복사본으로 서버를 켜면 keep.md 「데이터」 5줄의 숫자(페이지 30, 이미지 37, 사이트맵 주소 30)가 나온다.
- 확인 방법: `Get-Item bakerydemodb | Select-Object Length`로 복사본과 크기를 비교한다. 복사본 DB로 서버를 켜고 `curl.exe -s http://127.0.0.1:8040/api/v2/pages/` 응답의 `total_count`가 30인지 본다.

## 2. 파이썬이 3.10과 3.9다
- 문제: 목표 3.12에 못 미치고 Wagtail 8.1.1(3.11 이상), Django 6.0(3.12 이상)이 설치되지 않는다.
- 근거: gap.md P3 — `.venv`는 Python 3.10.22(kituv 출력), `runtime.txt:1`(`python-3.10.2`), `Dockerfile:1`(`FROM python:3.9-slim`), `Dockerfile:33`(`python3.9 -m venv`)
- 완료 상태: `.venv`가 Python 3.12.x이고 `runtime.txt`, `Dockerfile`이 3.12를 가리킨다.
- 확인 방법: `.\.venv\Scripts\python.exe --version`이 3.12.x를 출력한다. `git grep -n -E "python.?3\.(9|10)" -- runtime.txt Dockerfile`이 아무것도 출력하지 않는다.

## 3. 패키지 판이 Django 4.0과 Wagtail 2.16에 묶여 있다
- 문제: 지금 핀 그대로는 목표 판이 설치되지 않는다. Wagtail 8.1.1은 `Django>=5.2`, `django-modelcluster>=6.5`, `django-taggit>=5.0`, `djangorestframework>=3.18.0`, `django-treebeard>=4.8`, `django-filter>=23.3`, `draftjs_exporter>=7.3.0`, `beautifulsoup4>=4.13.3`, `Willow>=1.11.0`을 요구하고 `django-ninja`, `pydantic`, `modelsearch` 같은 새 패키지가 필요하다. django-debug-toolbar도 `<4` 핀이라 최신 9.0.0(Django 5.2 이상)과 어긋난다.
- 근거: gap.md P1, P2, P4, P5 — `requirements/base.txt:1`(`Django>=4.0,<4.1`), `:3`(`wagtail>=2.16,<2.17`), `:5`(`django-debug-toolbar>=3.2,<4`), `urls.py:5,24`(debug_toolbar를 조건 없이 불러옴)
- 완료 상태: `requirements/base.txt`가 Wagtail 8.1.x와 Django 6.0.x(또는 6.1.x)를 가리키고, 설치된 하위 패키지가 모두 8.1.1의 요구 범위 안이다. 중간 단계(3.0, 4.x, 5.x, 6.x, 7.x)를 거쳤다.
- 확인 방법: `py -3.12 ..\setup\kituv.py pip list -p .venv`로 wagtail 8.1.x, django 6.x, django-modelcluster 6.5 이상, django-taggit 5.0 이상을 본다. `.\.venv\Scripts\python.exe manage.py check`가 오류 없이 끝난다.

## 4. `wagtail.core`와 제거된 패널 클래스 때문에 앱이 시작되지 않는다
- 문제: `wagtail.core`는 5.0에서 제거됐고, `wagtail.admin.edit_handlers`와 `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`도 5.0에서 제거됐다. 이대로면 모델을 못 불러와 모든 화면이 열리지 않는다.
- 근거: gap.md C1, C2 — `base/blocks.py:3`, `base/models.py:8,13-14,16-17,19`, `blog/models.py:13-16,18`, `breads/models.py:7-8,10-11,14`, `locations/models.py:9-11,13`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `urls.py:9`, `settings/base.py:60`(`'wagtail.core'`)
- 완료 상태: 코드와 설정에 `wagtail.core`, `edit_handlers`, 위 세 패널 클래스 이름이 남아 있지 않고(옛 마이그레이션은 문제 8), 관리자의 페이지 편집 화면이 열린다.
- 확인 방법: `git grep -n -E "wagtail\.core|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- "*.py"`가 마이그레이션 파일 외에는 아무것도 출력하지 않는다. 서버를 켜고 `/admin/pages/3/edit/`(Breads 목록)를 연다.

## 5. `modeladmin`이 제거됐다
- 문제: `wagtail.contrib.modeladmin`은 6.0에서 제거됐다. 이대로면 앱 시작이 실패하고, 빵 원산지·종류, 저자, 푸터 문구를 고치는 관리자 메뉴가 사라진다. 대체 패키지는 `wagtail-modeladmin` 2.5.0(Wagtail 7.0 이상)이고, 불러오는 이름은 아직 확인하지 못했다.
- 근거: gap.md C3 — `base/wagtail_hooks.py:1-5,24-72`, `settings/base.py:57`(`'wagtail.contrib.modeladmin'`)
- 완료 상태: 설정에 옛 앱 이름이 없고, 관리자 왼쪽 메뉴에 `Bread Categories`와 `Bakery Misc`(People, Footer Text)가 보인다.
- 확인 방법: `/admin/`을 열어 위 두 메뉴를 누르고 목록이 열리는지 본다. `git grep -n "contrib.modeladmin" -- "*.py"`가 아무것도 출력하지 않는다.

## 6. 아이콘과 부가 패키지가 새 판과 맞는지 모른다
- 문제: wagtailfontawesome(핀 `<1.2`)이 8.1에서 도는지 확인하지 못했다. 안 맞으면 푸터 아이콘과 이동 경로의 집 모양이 안 보이고, 헤드 템플릿이 모든 화면에 들어가 있어 화면 전체에 영향이 갈 수 있다. django-dotenv, django_cache_url, dj-database-url도 Django 6 분류가 없다(운영 설정 불러오기).
- 근거: gap.md P6, F2, P10 — `requirements/base.txt:2,4`, `templates/includes/head.html:30-31`, `templates/includes/footer.html:11,19,27`, `templates/tags/breadcrumbs.html:11`, `settings/production.py:5-6,36,45`, `manage.py:5`
- 완료 상태: 홈이 오류 없이 열리고 푸터 아이콘 3개와 이동 경로의 집 모양이 보인다. 개발 설정으로 서버가 시작된다.
- 확인 방법: `/`와 `/breads/bolani/`를 열어 맨 아래 아이콘 3개와 이동 경로 맨 앞의 집 모양을 눈으로 본다. 서버 창에 `ImportError`나 `ModuleNotFoundError`가 없는지 본다.

## 7. 검색 기록 모델의 위치와 검색 설정이 바뀌었다
- 문제: `Query`가 5.0에서 `wagtail.contrib.search_promotions.models`로 옮겨졌고, 검색 설정 `'INDEX'`는 8.0에서 `INDEX_PREFIX`가 됐다. 8.1.1은 검색 엔진을 별도 패키지 `modelsearch`로 요구한다. 검색 화면이 열리지 않거나, 검색어 기록(`add_hit`)이 끊기거나, 기록된 조회수가 새 구조로 안 옮겨질 수 있다. 검색 색인 72행을 다시 만들어야 하는지는 모른다.
- 근거: gap.md C4, C5, D3 — `search/views.py:6,26-32,38-41`, `settings/base.py:44,179-183`, DB의 `wagtailsearch_indexentry` 72행·`wagtailsearch_query`·`wagtailsearch_querydailyhits` 테이블
- 완료 상태: keep.md 「검색」 5줄이 그대로이고(bread, yeast, reykjavik, zzzz, 빈 검색), 검색할 때마다 검색어 기록이 쌓인다.
- 확인 방법: `/search/?q=bread`, `?q=yeast`, `?q=reykjavik`, `?q=zzzz`, `?q=`를 열어 keep.md 문구와 비교한다. 검색 전후로 `.\.venv\Scripts\python.exe manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print(Query.objects.count())"`의 숫자가 늘어난다(불러오는 경로는 5.0 릴리스 노트 기준이며 직접 실행해 보지는 않았다).

## 8. 옛 마이그레이션이 `wagtail.core`를 불러온다
- 문제: `wagtail.core`가 제거되면 마이그레이션 파일이 로드되지 않아 `migrate`와 `makemigrations`가 실패한다.
- 근거: gap.md D2 — `base/migrations/0001_initial.py:8-11`, `base/migrations/0002_auto_20170329_0055.py:6-9`, `blog/migrations/0001_initial.py:9-13`, `blog/migrations/0003_auto_20170329_0055.py:6-9`, `breads/migrations/0001_initial.py:8-11`, `breads/migrations/0003_auto_20170329_0055.py:6-7`, `locations/migrations/0001_initial.py`, `locations/migrations/0003_auto_20170329_0055.py`
- 완료 상태: `manage.py migrate`가 끝까지 성공하고 `makemigrations --check`가 변경 없음으로 끝난다.
- 확인 방법: `.\.venv\Scripts\python.exe manage.py migrate`가 오류 없이 끝난다. `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`이 종료 코드 0이다. `git grep -n "wagtail\.core" -- "*.py"`가 아무것도 출력하지 않는다.

## 9. 본문 데이터(StreamField)의 저장 형식이 바뀐다
- 문제: 본문 열이 TEXT에 JSON 문자열로 저장돼 있다. 3.0~5.x에서 JSON 필드로 옮기는 단계를 거쳐야 하고 6.0부터 TextField 기반 StreamField 지원이 끝난다. 이 단계를 건너뛰거나 잘못하면 블로그, 빵, 매장, 홈, 문의 본문이 빈 채로 나올 수 있다. StreamField 정의에 `use_json_field`도 없다.
- 근거: gap.md C6, D1 — `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, DB의 `base_homepage.body`, `blog_blogpage.body`(TEXT, 값이 `[{"type": "paragraph_block"…`로 시작)
- 완료 상태: 올린 뒤에도 같은 글들의 본문이 그대로 보인다. 페이지 30개, 이미지 37장이 그대로다.
- 확인 방법: `/blog/icelandic-baking/`, `/breads/bolani/`, `/locations/akranes/`, `/`, `/about/`를 열어 올리기 전과 본문 글이 같은지 본다(올리기 전 화면을 캡처해 두면 비교가 쉽다). `curl.exe -s http://127.0.0.1:8040/api/v2/images/`의 `total_count`가 37이다.

## 10. 날짜와 시간 표기, 블로그 태그가 달라질 수 있다
- 문제: `USE_L10N`이 Django 5.0에서 제거됐다. 지금 값은 True라 같을 것으로 보이나 직접 비교하지 못했다. 블로그 태그 주소는 `@route` 두 개와 문자열 조립으로 만들어지는데, 8.1에서 그대로 도는지 확인하지 못했다.
- 근거: gap.md C8, C10 — `settings/base.py:152`, `templates/blog/blog_index_page.html:39`, `templates/blog/blog_page.html:28`, `templates/locations/location_page.html:52,55`, `blog/models.py:118,181-182`
- 완료 상태: keep.md 「블로그」 4줄과 「매장」 영업시간 줄의 표기가 그대로다. 예: `March 21, 2019`, `Feb. 24, 2019`, `MON : 9 a.m. - 6 p.m.`, `SUN : Closed`.
- 확인 방법: `/blog/`에서 글 순서와 날짜를 본다. `/blog/tags/yeast/`에서 `Viewing all blog posts by yeast`와 세 글(Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda)만 보이는지, `/blog/tags/nope/`가 `/blog/`로 돌아가고 안내 문구가 뜨는지 본다. `/locations/akranes/`에서 요일별 시간이 같은지 본다.

## 11. 문의가 깨질 수 있다 (화면은 같아도 저장과 메일이 다르다)
- 문제: 문의 폼은 `AbstractEmailForm`을 쓰고, 3.0에서 받는 사람·보내는 사람 주소 검증이 생겼다. 보낸 문의는 `form_data` TEXT에 JSON 문자열로 저장돼 있어 새 판에서 같은 형식으로 읽히는지 모른다.
- 근거: gap.md C11, D4 — `base/models.py:342-363`, `base/migrations/0005_formfield_clean_name.py`, DB의 `wagtailforms_formsubmission.form_data`(TEXT)
- 완료 상태: keep.md 「문의」 4줄이 그대로이고, 올리기 전에 들어 있던 문의가 관리자 화면에서 그대로 읽힌다.
- 확인 방법: `/contact-us/`에서 필수 칸을 비우고 보내면 `This field is required`, 모두 채워 보내면 `Thanks! We've received your message…`가 뜬다. 서버 창에 `Subject: Contact message from Wagtail Demo site`, `To: us@example.com`이 찍힌다. `/admin/forms/`에서 이전 문의가 열린다.

## 12. 외부 연동 API의 응답이 달라질 수 있다
- 문제: API v2는 8.1에서 그대로이지만(8.2부터 경고, 9.0에서 제거) 8.0에서 v2에 서식 있는 글의 HTML 직렬화가 추가됐다. DRF 최소 판도 3.18.0으로 올라간다. 응답의 항목 이름이나 값이 달라지면 외부 연동이 깨진다.
- 근거: gap.md C12, P4 — `api.py:1-4,20-21`, `bakerydemo/urls.py:23`
- 완료 상태: keep.md 「외부 연동 API」 8줄이 그대로다.
- 확인 방법: 올리기 전에 `curl.exe -s http://127.0.0.1:8040/api/v2/pages/ > before-pages.json`을 받아 두고 올린 뒤 같은 명령으로 `after-pages.json`을 받아 `fc.exe`로 비교한다(`detail_url`의 `127.0.0.1:8000`은 그대로여야 한다). `total_count`가 30, `?type=blog.BlogPage`가 6, `/api/v2/images/`가 37, `?order=-date_published`가 400 `cannot order by 'date_published' (unknown field)`인지 본다.

## 13. 템플릿이 새 판에서 같게 그려지는지 모른다
- 문제: 템플릿이 `self`로 현재 페이지를 받는다(메뉴 활성 표시, 이동 경로). 8.1에서 `self`가 그대로 주어지는지, 태그 라이브러리와 `{% image %}`가 그대로인지 릴리스 노트에서 변경 항목을 못 찾았다. 화면마다 이미지 크기도 정해져 있다.
- 근거: gap.md T1, T2, T3 — `templates/base.html:1,8,12`, `base/templatetags/navigation_tags.py:80-86`, `templates/base/home_page.html:7`, `templates/blog/blog_index_page.html:30`, `templates/breads/breads_index_page.html:20`, `templates/locations/locations_index_page.html:21`
- 완료 상태: keep.md 「메뉴 · 홈」 6줄과 「빵」 3줄, 「매장」 목록이 그대로이고 모든 화면이 200이다. 이미지가 모두 보인다.
- 확인 방법: `/`, `/breads/`, `/locations/`, `/blog/`, `/gallery/`, `/about/`, `/contact-us/`를 열어 오류 화면이 없는지 본다. `/breads/bolani/` 이동 경로가 `Home > Breads > Bolani`로 나오고 현재 메뉴가 활성 표시되는지 본다. 좁은 창에서 ☰ 단추를 눌러 메뉴가 펼쳐지는지 눈으로 본다(keep.md에서 아직 눈으로 확인하지 못한 줄이다).

## 14. 올리는 동안 같은 확인을 반복할 수단이 없다
- 문제: 자동 테스트가 없어서 단계마다 사람이 화면을 눌러 봐야 한다. 단계가 많아서(2.16에서 8.1까지) 놓치기 쉽다.
- 근거: gap.md C15 — 추적 중인 파일 목록에서 이름에 `test`가 들어간 파일을 찾았으나(`git ls-files` 뒤 `grep -i test`) 출력이 비어 있음
- 완료 상태: keep.md의 줄이 명령 하나로 돌아가는 확인이 되어, 올리기 전 원본에서 통과하고 단계마다 같은 결과가 나온다(4부의 기능 테스트가 이 문제를 푼다).
- 확인 방법: 확인 명령을 원본(8040)에 돌려 모두 통과하는지 본다. 그 뒤 단계마다 같은 명령을 돌려 통과 개수가 같은지 본다.

## 이번에 풀지 않는 것 (gap.md에서 뺀 줄과 이유)
- P12, T4, F1, D7, D8 — 확인해 보니 영향 없음. 예: 부트스트랩 3.3.7과 jQuery 1.12.4는 저장소 안 정적 파일이라 ☰ 메뉴가 안전하다.
- C7(`BASE_URL`), C9(`serve_preview`) — 관리자 쪽 기능이라 keep.md 기능이 아니다.
- C13(영업 상태 계산) — 올려서 새로 생기는 문제가 아니라 기존 위험이다.
- C14(번역·리다이렉트) — 릴리스 노트에서 깨짐을 못 찾았고 데이터도 거의 없다(D7).
- F3(구글 지도 키) — 올리는 것과 무관하다. 다만 키가 공개 저장소에 노출돼 있으니 별도로 다룰지 정한다.
- P7, P8, P9, P11, D5(Elasticsearch, 저장소, 클라우드 패키지, uwsgi, 운영 저장 위치) — 운영 배포에서만 걸린다. 이 실습이 SQLite 개발 환경까지만이라면 풀지 않는다. 운영까지 간다면 별도 문제로 추가해야 한다. 미리 알려 둘 점은 `DEFAULT_FILE_STORAGE`가 Django 5.1에서 제거돼 이대로 두면 운영에서 이미지가 로컬로 저장될 수 있다는 것이다(추측).
