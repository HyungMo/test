# 지킬 기능 — 올린 뒤에도 그대로여야 하는 것

한 줄은 「유저가 하는 일 → 보이는 결과」다. 4부의 기능 테스트가 이 줄에서 나온다.
확인 표시: [확인] = 원본 서버(8040)를 켜고 응답을 직접 확인함 / [마크업만] = HTML에 있는 것만 확인함, 눈으로 확인 필요

## 요청의 유지할 기능 (notes/request.md 여덟 줄)
- 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- 빵: 빵마다 원산지와 종류가 보인다
- 매장: 영업시간과 영업 상태 문구가 보인다
- 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
- 문의: 문의를 보내면 감사 화면이 뜬다
- 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- 데이터: DB의 페이지와 이미지가 그대로다

## 메뉴 · 홈
- 홈(/)을 연다 → `Welcome to the Wagtail Bakery!` 제목이 보인다 [확인]
- 위 메뉴를 본다 → Breads, Locations, Blog, Gallery, Contact Us, About 순서로 있고 각각 열린다(전부 200) [확인]
- 홈 아래쪽을 본다 → 추천 섹션 세 개(Breads, Locations, Blog)가 보인다 [확인]
- 좁은 화면에서 ☰ 단추(`Mobile menu`)를 누른다 → 메뉴가 펼쳐진다 [마크업만]
- About을 연다 → `Welcome to the Wagtail Demo Site!` 소개 글이 보인다 [확인]
- Gallery를 연다 → 이미지 11장이 보인다 [확인]

## 블로그
- /blog/를 연다 → 최신 발행일 순으로 The Great Icelandic Baking Show(2019-03-21), Desserts with Benefits, Bread and Circuses, The Joy of (Baking) Soda, The Greatest Thing Since Sliced Bread, Tracking Wild Yeast 여섯 글이 나온다. 글마다 날짜와 저자가 붙는다 [확인]
- 태그 단추를 본다 → baking, dessert, fermentation, fire, grain, sandwich, soda, yeast 여덟 개가 나온다 [확인]
- 태그 yeast를 누른다 → `Viewing all blog posts by yeast`와 함께 Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda 세 글만 남는다 [확인]
- 없는 태그 주소(/blog/tags/nope/)를 연다 → 블로그 목록으로 돌아가고 `There are no blog posts tagged with "nope"` 안내가 뜬다 [확인]

## 빵
- /breads/를 연다 → 빵마다 Origin과 Type이 보인다. 예: Bolani — Afghanistan / Flatbread, Black bread — Scandinavia / Rye bread [확인]
- 빵 한 개(/breads/bolani/)를 연다 → 원산지(Afghanistan)와 종류(Flatbread)가 보인다 [확인]
- 목록 아래 페이지 이동을 쓴다 → previous / next 링크가 있고 2쪽(?page=2)이 열린다 [확인]

## 매장
- /locations/를 연다 → Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik 여섯 곳이 제목순으로 보이고 각각 `Map` 단추가 있다 [확인]
- 매장 한 곳(/locations/akranes/)을 연다 → 요일별 영업시간이 보이고(MON 9 a.m. - 6 p.m. … SUN Closed) 지도 스크립트가 붙는다 [확인]
- 같은 화면에서 영업 상태를 본다 → 지금 영업 중이면 `This location is currently open`, 아니면 `Sorry, this location is currently closed`가 뜬다 (확인한 때는 월요일 오후, 영업 중 문구) [확인]

## 검색
- 검색창에 bread를 넣는다 → 빵(Bagel, Black bread …)과 글(Bread and Circuses, The Joy of (Baking) Soda)이 `Bread` / `Blog post:` 접두어와 함께 나온다 [확인]
- yeast를 검색한다 → `Blog post: Tracking Wild Yeast`가 나온다 [확인]
- reykjavik을 검색한다 → `Location: Reykjavik`이 나온다 [확인]
- 맞는 게 없는 말(zzzz)을 검색한다 → `No results found`가 뜬다 [확인]
- 아무것도 넣지 않고 검색한다 → `You didn’t search for anything!`가 뜬다 [확인]

## 문의
- /contact-us/를 연다 → Subject, Your Name, Your Email, Purpose(Comment/Question/Feedback), Body 폼이 보인다 [확인]
- 필수 칸을 비우고 보낸다 → `This field is required`가 뜬다 [확인]
- 모두 채워 보낸다 → `Thanks! We've received your message and will get back to you shortly.` 감사 화면이 뜬다 [확인]
- 보낸 문의가 DB에 남는다 → 점검 전 제출 2건이 있었고 이번 확인으로 1건 더 늘었다 (관리자 화면에서 열어 보기는 못 함) [DB만 확인]

## 외부 연동 API
- /api/v2/pages/를 부른다 → `meta.total_count`가 30이고, 항목마다 `id`, `meta`, `title`만 있다. `meta`에는 `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`이 있다 [확인]
- 종류별 개수가 같다 → 빵 11, 매장 6, 홈 1, 빵 목록 1, 매장 목록 1 등 (기본 20건 응답 기준) [확인]
- /api/v2/pages/34/를 부른다 → `breads.BreadPage`(slug `anadama-bread`) 상세가 나온다 [확인]
- /api/v2/pages/?type=blog.BlogPage를 부른다 → `total_count` 6이다 [확인]
- /api/v2/images/를 부른다 → `total_count`가 37이다 [확인]
- 정렬에 없는 필드(`order=-date_published`)를 쓴다 → 400 `cannot order by 'date_published' (unknown field)` [확인]
- `limit=100`을 쓴다 → 오류가 난다(응답에 `items`가 없음. 메시지 내용은 읽지 않음) [확인]
- 응답 안의 `detail_url`/`html_url`을 본다 → `http://127.0.0.1:8000/…`로 나온다. 포트 8000은 사이트 설정 값이다 [확인]

## 데이터
- 페이지는 30개이고 모두 공개 상태다 (초안 0) [DB 확인]
- 이미지는 37장, 문서는 0건이다 [DB 확인]
- 블로그 저자(People) 4명, 푸터 문구 1건, 사이트 호스트 `127.0.0.1:8000`, 로케일 `en` 하나 [DB 확인]
- 검색어 기록 4건, 리다이렉트 0건, 검색 프로모션 0건이다 [DB 확인]
- /sitemap.xml을 연다 → 200이고 주소 30개가 들어 있다 [확인]
