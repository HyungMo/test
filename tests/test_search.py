"""keep.md 「요청」 5줄(11)과 「검색」(41~45)."""
from tests.support import LegacyCase, between


class SearchTests(LegacyCase):
    area = "search"

    def search(self, q):
        page = self.view("/search/", data={"q": q})
        return {
            "status": page.status,
            "body": between(page.text(), "Search results", "Copyright"),
            "results": page.h4_results(),
        }

    def test_l011_finds_posts_breads_and_locations(self):
        """요청 11줄: 검색하면 맞는 글 · 빵 · 매장이 나온다(여러 검색어)."""
        queries = ["bread", "yeast", "reykjavik", "chocolate", "london", "circus", "iceland", "baking"]
        self.check("L11", {q: self.search(q) for q in queries})

    def test_l041_bread(self):
        """41줄: bread — 빵과 글이 `Bread` / `Blog post:` 접두어와 함께 나온다."""
        self.check("L41", self.search("bread"))

    def test_l042_yeast(self):
        """42줄: yeast — `Blog post: Tracking Wild Yeast`."""
        self.check("L42", self.search("yeast"))

    def test_l043_reykjavik(self):
        """43줄: reykjavik — `Location: Reykjavik`."""
        self.check("L43", self.search("reykjavik"))

    def test_l044_no_match(self):
        """44줄: 맞는 게 없는 말(zzzz) — `No results found`."""
        self.check("L44", self.search("zzzz"))

    def test_l045_empty_query(self):
        """45줄: 아무것도 넣지 않으면 `You didn’t search for anything!`."""
        self.check("L45", self.search(""))
