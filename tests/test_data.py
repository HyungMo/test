"""keep.md 「요청」 8줄(14)과 「데이터」(64~68). 화면 뒤의 데이터라 DB를 읽는다(쓰지 않는다)."""
import os
import re

from tests.support import LegacyCase


class DataTests(LegacyCase):
    area = "data"

    def test_l014_pages_and_images_unchanged(self):
        """요청 14줄: DB의 페이지와 이미지가 그대로다(목록 전체)."""
        from wagtail.core.models import Page
        from wagtail.images.models import Image

        pages = [[p.id, p.title, p.content_type.model, p.live, p.url_path]
                 for p in Page.objects.order_by("path")]
        images = [[i.id, i.title, os.path.basename(i.file.name)] for i in Image.objects.order_by("id")]
        self.check("L14", {"pages": pages, "images": images})

    def test_l064_page_counts(self):
        """64줄: 페이지 수와 공개 상태(초안 0)."""
        from wagtail.core.models import Page

        self.check("L64", {
            "all": Page.objects.count(),
            "without_root": Page.objects.filter(depth__gt=1).count(),
            "live": Page.objects.filter(live=True).count(),
            "draft": Page.objects.filter(live=False).count(),
        })

    def test_l065_images_and_documents(self):
        """65줄: 이미지 수와 문서 수."""
        from wagtail.documents.models import Document
        from wagtail.images.models import Image

        self.check("L65", {"images": Image.objects.count(), "documents": Document.objects.count()})

    def test_l066_people_footer_site_locale(self):
        """66줄: 블로그 저자(People), 푸터 문구, 사이트 호스트, 로케일."""
        from bakerydemo.base.models import FooterText, People
        from wagtail.core.models import Locale, Site

        self.check("L66", {
            "people": [str(p) for p in People.objects.order_by("id")],
            "footer": [f.body for f in FooterText.objects.all()],
            "sites": [[s.hostname, s.port, s.is_default_site, s.root_page.title] for s in Site.objects.order_by("id")],
            "locales": [l.language_code for l in Locale.objects.order_by("id")],
        })

    def test_l067_queries_redirects_promotions(self):
        """67줄: 검색어 기록 · 리다이렉트 · 검색 프로모션 개수. (원본 예제 데이터의 값 — keep.md 문구와 다를 수 있다.)"""
        from wagtail.contrib.redirects.models import Redirect
        from wagtail.contrib.search_promotions.models import SearchPromotion
        from wagtail.search.models import Query

        self.check("L67", {
            "queries": [q.query_string for q in Query.objects.order_by("id")],
            "redirects": Redirect.objects.count(),
            "promotions": SearchPromotion.objects.count(),
        })

    def test_l068_sitemap(self):
        """68줄: /sitemap.xml — 200 과 주소 목록."""
        resp = self.client.get("/sitemap.xml")
        locs = re.findall(r"<loc>(.*?)</loc>", resp.content.decode("utf-8"))
        self.check("L68", {"status": resp.status_code, "count": len(locs), "locs": locs})
