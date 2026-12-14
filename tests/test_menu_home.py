"""keep.md 「요청」 첫 줄(7)과 「메뉴 · 홈」(17~22). 한 줄이 테스트 하나다."""
from tests.support import MENU, LegacyCase, View, _walk as walk, after, text_of


def menu_first_links(home):
    """위 메뉴 이름마다 홈 화면에서 처음 나오는 링크(순서는 화면에 나온 순서)."""
    first = {}
    for i, (t, h) in enumerate(home.links()):
        if t in MENU and t not in first:
            first[t] = (i, h)
    return first


class MenuHomeTests(LegacyCase):
    area = "menu_home"

    def test_l007_menu_reaches_every_screen(self):
        """요청 7줄: 홈과 위 메뉴로 모든 화면에 간다."""
        home = self.view("/")
        first = menu_first_links(home)
        seen = {"logo": home.first_link("The Wagtail Bakery"), "screens": []}
        for name in MENU:
            href = first[name][1]
            page = View(self.client.get(href))
            seen["screens"].append(
                {"menu": name, "href": href, "status": page.status, "first_heading": page.headings()[:1]}
            )
        self.check("L7", seen)

    def test_l017_home_title(self):
        """17줄: 홈에 `Welcome to the Wagtail Bakery!` 제목이 보인다."""
        home = self.view("/")
        self.check("L17", {
            "status": home.status,
            "headings": home.headings()[:1],
            "lead": after(home.text(), "Welcome to the Wagtail Bakery!", 110),
        })

    def test_l018_menu_order_and_open(self):
        """18줄: 위 메뉴가 Breads, Locations, Blog, Gallery, Contact Us, About 순서로 있고 각각 열린다."""
        home = self.view("/")
        first = menu_first_links(home)
        order = sorted(first, key=lambda n: first[n][0])
        items = [[n, first[n][1], self.client.get(first[n][1]).status_code] for n in order]
        self.check("L18", {"order": order, "items": items})

    def test_l019_home_featured_sections(self):
        """19줄: 홈 아래쪽에 추천 섹션 세 개(Breads, Locations, Blog)가 보인다."""
        self.check("L19", self.view("/").sections())

    def test_l020_burger_button_markup(self):
        """20줄: 좁은 화면의 ☰ 단추. 눌러서 펼쳐지는 동작(JS)은 여기서 못 본다 — 마크업만 읽는다."""
        home = self.view("/")
        found = []
        for b in home.all("button"):
            label = b.attrs.get("aria-label") or text_of(b)
            if "menu" not in label.lower() and "navigation" not in label.lower():
                continue
            target = b.attrs.get("data-target", "").lstrip("#")
            menu_names = None
            for n in walk(home.root):
                if target and n.attrs.get("id") == target:
                    menu_names = [t for t, _ in View_links(n)]
            found.append({
                "label": label,
                "expanded": b.attrs.get("aria-expanded"),
                "target_exists": menu_names is not None,
                "menu_in_target": menu_names,
            })
        self.check("L20", found)

    def test_l021_about(self):
        """21줄: About을 열면 `Welcome to the Wagtail Demo Site!` 소개 글이 보인다."""
        page = self.view("/about/")
        self.check("L21", {"status": page.status, "headings": page.headings(), "text": page.text()})

    def test_l022_gallery_figures(self):
        """22줄: Gallery에 이미지 11장이 보인다."""
        page = self.view("/gallery/")
        figures = []
        for f in page.all("figure"):
            caps = [text_of(c) for c in walk(f) if c.tag == "figcaption"]
            imgs = len([c for c in walk(f) if c.tag == "img"])
            figures.append({"caption": caps, "images": imgs})
        self.check("L22", {"status": page.status, "count": len(figures), "figures": figures})


def View_links(node):
    return [(text_of(n), n.attrs["href"]) for n in walk(node) if n.tag == "a" and "href" in n.attrs]
