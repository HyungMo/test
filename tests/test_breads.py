"""keep.md 「요청」 3줄(9)과 「빵」(31~33)."""
import re

from tests.support import LegacyCase, View, _walk as walk, between, text_of


def cards(view):
    return [[t, h] for t, h in view.links() if re.fullmatch(r"/breads/[^/]+/", h)]


def pager(view):
    out = []
    for nav in view.all("nav"):
        t = text_of(nav)
        if "previous" in t and "next" in t:
            hrefs = [a.attrs["href"] for a in walk(nav) if a.tag == "a" and "href" in a.attrs]
            out.append({"text": t, "links": hrefs})
    return out


class BreadTests(LegacyCase):
    area = "breads"

    def test_l009_every_bread_shows_origin_and_type(self):
        """요청 9줄: 빵마다 원산지와 종류가 보인다(목록과 상세가 같은 글자)."""
        listing = self.view("/breads/")
        result = {}
        for text, href in cards(listing):
            detail = self.view(href)
            result[href] = {"list": text, "detail": between(detail.text(), "Origin", "Copyright")}
        self.check("L9", result)

    def test_l031_list_shows_origin_and_type(self):
        """31줄: /breads/ 는 빵마다 Origin과 Type이 보인다."""
        page = self.view("/breads/")
        self.check("L31", {"status": page.status, "cards": cards(page)})

    def test_l032_detail(self):
        """32줄: 빵 한 개(/breads/bolani/)를 열면 원산지(Afghanistan)와 종류(Flatbread)가 보인다."""
        page = self.view("/breads/bolani/")
        self.check("L32", {"status": page.status, "headings": page.headings(), "text": page.text()})

    def test_l033_pager_BUG_single_page(self):
        """33줄: 목록 아래 쪽 이동. BUG: 빵이 12개 미만이라 쪽이 하나뿐인데 이동 링크가 나오고,
        ?page=2 · ?page=999 도 오류 없이 1쪽 내용을 보여 준다(원본 동작을 지킨다)."""
        first = self.view("/breads/")
        result = {"page1": {"pager": pager(first), "cards": len(cards(first))}}
        for q in ("2", "999", "abc"):
            other = self.view("/breads/?page=" + q)
            result["page_" + q] = {
                "status": other.status,
                "same_cards_as_page1": cards(other) == cards(first),
                "pager": pager(other),
            }
        self.check("L33", result)
