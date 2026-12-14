"""keep.md 「요청」 7줄(13)과 「외부 연동 API」(54~61)."""
from collections import Counter
from urllib.parse import urlsplit

from tests.support import LegacyCase


def origin(url):
    p = urlsplit(url)
    return "%s://%s" % (p.scheme, p.netloc)


class ApiTests(LegacyCase):
    area = "api"

    def test_l013_pages_names_and_values(self):
        """요청 13줄: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다(두 쪽 전체)."""
        first = self.api("/api/v2/pages/")
        second = self.api("/api/v2/pages/?offset=20")
        self.check("L13", {"first": first, "second": second})

    def test_l054_pages_structure(self):
        """54줄: total_count 30, 항목마다 id · meta · title 만, meta 에는 type · detail_url · html_url ·
        slug · first_published_at · locale."""
        status, body = self.api("/api/v2/pages/")
        items = body["items"]
        self.check("L54", {
            "status": status,
            "total_count": body["meta"]["total_count"],
            "item_count": len(items),
            "top_keys": sorted(body.keys()),
            "item_keys": sorted({k for i in items for k in i}),
            "meta_keys": sorted({k for i in items for k in i["meta"]}),
        })

    def test_l055_type_counts(self):
        """55줄: 종류별 개수(기본 20건 응답 기준)."""
        _, body = self.api("/api/v2/pages/")
        self.check("L55", dict(sorted(Counter(i["meta"]["type"] for i in body["items"]).items())))

    def test_l056_detail_34(self):
        """56줄: /api/v2/pages/34/ — breads.BreadPage(slug anadama-bread) 상세."""
        self.check("L56", self.api("/api/v2/pages/34/"))

    def test_l057_blog_type_filter(self):
        """57줄: ?type=blog.BlogPage — total_count 6, 제목 순서."""
        status, body = self.api("/api/v2/pages/?type=blog.BlogPage")
        self.check("L57", {"status": status, "total_count": body["meta"]["total_count"],
                           "titles": [i["title"] for i in body["items"]]})

    def test_l058_images(self):
        """58줄: /api/v2/images/ — total_count 37."""
        status, body = self.api("/api/v2/images/")
        self.check("L58", {"status": status, "total_count": body["meta"]["total_count"],
                           "items": [[i["id"], i["title"]] for i in body["items"]]})

    def test_l059_order_by_unknown_field(self):
        """59줄: order=-date_published — 400 과 메시지."""
        self.check("L59", list(self.api("/api/v2/pages/?order=-date_published")))

    def test_l060_limit_over_max(self):
        """60줄: limit=100 — 오류 응답(코드와 메시지)."""
        self.check("L60", list(self.api("/api/v2/pages/?limit=100")))

    def test_l061_urls_point_to_site_host(self):
        """61줄: detail_url · html_url 이 사이트 설정의 주소(http://127.0.0.1:8000)로 나온다."""
        _, listing = self.api("/api/v2/pages/")
        _, detail = self.api("/api/v2/pages/34/")
        found = {origin(i["meta"][k]) for i in listing["items"] for k in ("detail_url", "html_url")}
        found |= {origin(detail["meta"][k]) for k in ("detail_url", "html_url")}
        self.check("L61", sorted(found))
