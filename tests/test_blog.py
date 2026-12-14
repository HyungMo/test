"""keep.md 「요청」 2줄(8)과 「블로그」(25~28)."""
import re

from tests.support import LegacyCase, View


def cards(view):
    """글 카드: (카드의 글자 = 제목·소개·날짜·저자, 주소)."""
    return [[t, h] for t, h in view.links()
            if re.fullmatch(r"/blog/[^/]+/", h) and not h.startswith("/blog/tags/")]


def tag_buttons(view):
    return [[t, h] for t, h in view.links() if re.fullmatch(r"/blog/tags/[^/]+/?", h)]


class BlogTests(LegacyCase):
    area = "blog"

    def test_l008_order_and_tag_filter(self):
        """요청 8줄: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다."""
        listing = self.view("/blog/")
        result = {"list_order": [h for _, h in cards(listing)], "by_tag": {}}
        for text, href in tag_buttons(listing):
            page = View(self.client.get(href, follow=True))
            result["by_tag"][text] = [h for _, h in cards(page)]
        self.check("L8", result)

    def test_l025_list_order_newest_first(self):
        """25줄: /blog/ 는 최신 발행일 순으로 여섯 글, 글마다 날짜와 저자가 붙는다."""
        page = self.view("/blog/")
        self.check("L25", {"status": page.status, "cards": cards(page)})

    def test_l026_tag_buttons(self):
        """26줄: 태그 단추 여덟 개. 단추 주소는 슬래시가 없어 누르면 한 번 이동한다(원본 동작, BUG)."""
        page = self.view("/blog/")
        buttons = tag_buttons(page)
        pressed = [self.client.get(h).status_code for _, h in buttons]
        self.check("L26", {"buttons": buttons, "status_when_pressed": pressed})

    def test_l027_tag_yeast_BUG_order(self):
        """27줄: 태그 yeast. BUG: 남은 글이 최신순이 아니라 페이지 트리 순서(wild-yeast, bread-circuses,
        joy-baking-soda)로 나와 /blog/ 목록의 순서와 다르다(원본 동작을 지킨다)."""
        page = self.view("/blog/tags/yeast/")
        m = re.search(r"Viewing all blog posts by \S+", page.text())
        self.check("L27", {
            "status": page.status,
            "notice": m.group(0) if m else None,
            "cards": cards(page),
        })

    def test_l028_unknown_tag(self):
        """28줄: 없는 태그(/blog/tags/nope/)는 목록으로 돌아가고 안내가 뜬다."""
        resp = self.client.get("/blog/tags/nope/", follow=True)
        page = View(resp)
        m = re.search(r'There are no blog posts tagged with "[^"]*"', page.text())
        self.check("L28", {
            "redirect_chain": [list(x) for x in resp.redirect_chain],
            "final_status": page.status,
            "notice": m.group(0) if m else None,
            "cards_after": [h for _, h in cards(page)],
        })
