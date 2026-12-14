"""기능 중심 테스트의 공통 도구.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 기대값은 2022년 원본(태그 legacy-start +
원본 .venv)이 실제로 낸 출력에서 한 번만 뽑아 tests/expected/ 에 썼다. 이 파일들은 고치지 않는다.

확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML의 class · id · 태그 구조가 바뀌어도 깨지지 않게,
화면에 보이는 글자와 링크(글자, 주소)만 읽는다. (예외: ☰ 단추는 마크업을 읽는다 — test_l020)
"""
import atexit
import json
import os
import re
import shutil
import tempfile
from datetime import datetime as _real_datetime
from html.parser import HTMLParser
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

# Wagtail 판마다 모듈 경로가 달라서(3.0 에서 wagtail.core → wagtail, 5.0 에서 Query 이동) 새 경로를 먼저
# 시도하고 없으면 옛 경로를 쓴다. 원본(2.16)과 올린 판에서 같은 테스트가 돈다. (단언과 기대값은 그대로다)
try:
    from wagtail.models import Locale, Page, Site
except ImportError:  # Wagtail < 3.0
    from wagtail.core.models import Locale, Page, Site
try:
    from wagtail.contrib.search_promotions.models import Query
except ImportError:  # Wagtail < 5.0
    from wagtail.search.models import Query

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED_DIR = os.path.join(HERE, "expected")

# 데이터 줄을 일부러 깨 볼 때만(변형한 사본으로) 바꾼다. 평소에는 원본 예제 데이터다.
FIXTURE = os.environ.get("LEGACY_FIXTURE") or os.path.join(
    settings.PROJECT_DIR, "base", "fixtures", "bakerydemo.json"
)

# tests/capture_expected.py 가 켠다. 원본에서 기대값을 뽑을 때만 True.
CAPTURE = False

MENU = ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]  # keep.md 18줄


# ---------------------------------------------------------------- 화면의 글 읽기
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
SKIP_TEXT = {"head", "script", "style", "noscript", "template"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.children, self.parent = tag, attrs, [], parent


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {k: (v if v is not None else "") for k, v in attrs}, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, {k: (v if v is not None else "") for k, v in attrs}, self.cur)
        self.cur.children.append(node)

    def handle_endtag(self, tag):
        c = self.cur
        while c is not self.root:
            if c.tag == tag:
                self.cur = c.parent
                return
            c = c.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def norm(s):
    return " ".join(s.split())


def _texts(node, out):
    for c in node.children:
        if isinstance(c, str):
            out.append(c)
        elif c.tag not in SKIP_TEXT:
            _texts(c, out)


def text_of(node):
    out = []
    _texts(node, out)
    return norm(" ".join(out))


def _walk(node):
    for c in node.children:
        if not isinstance(c, str):
            yield c
            yield from _walk(c)


class View:
    """응답 한 장을 「유저가 보는 것」으로 읽는다."""

    def __init__(self, response):
        self.status = response.status_code
        html = response.content.decode("utf-8")
        b = _Builder()
        b.feed(html)
        b.close()
        self.root = b.root

    def all(self, tag):
        return [n for n in _walk(self.root) if n.tag == tag]

    def text(self):
        return text_of(self.root)

    def headings(self):
        return [text_of(n) for n in _walk(self.root) if n.tag in ("h1", "h2", "h3", "h4", "h5", "h6")]

    def links(self):
        return [(text_of(n), n.attrs["href"]) for n in self.all("a") if "href" in n.attrs]

    def first_link(self, text):
        for t, href in self.links():
            if t == text:
                return (t, href)
        return None

    def sections(self):
        """제목 아래에 이어지는 링크들(문서 순서). 추천 섹션처럼 제목별로 묶인 것을 읽는다."""
        out, cur = [], None
        for n in _walk(self.root):
            if n.tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
                cur = {"heading": text_of(n), "links": []}
                out.append(cur)
            elif n.tag == "a" and "href" in n.attrs and cur is not None:
                cur["links"].append([text_of(n), n.attrs["href"]])
        return out

    def h4_results(self):
        """검색 결과 줄: (줄의 글자, 링크 주소)."""
        out = []
        for n in self.all("h4"):
            href = None
            for a in _walk(n):
                if a.tag == "a" and "href" in a.attrs:
                    href = a.attrs["href"]
                    break
            out.append([text_of(n), href])
        return out


def between(text, start, end):
    i = text.find(start)
    if i < 0:
        return None
    j = text.find(end, i + len(start))
    return norm(text[i:j] if j >= 0 else text[i:])


def after(text, start, n):
    i = text.find(start)
    return None if i < 0 else norm(text[i:i + n])


# ---------------------------------------------------------------- 예제 데이터 · 미디어 · 시각
_MEDIA = None


def media_root():
    """원본 그림 파일을 임시 폴더에 복사해 둔다(그림 크기 변환 결과가 저장소 media/ 에 쌓이지 않게)."""
    global _MEDIA
    if _MEDIA is None:
        _MEDIA = tempfile.mkdtemp(prefix="legacy-media-")
        src = os.path.join(settings.PROJECT_DIR, "base", "fixtures", "media")
        shutil.copytree(src, _MEDIA, dirs_exist_ok=True)
        atexit.register(shutil.rmtree, _MEDIA, True)
    return _MEDIA


def load_example_data():
    """원본 서버와 같은 예제 데이터를 넣는다 — load_initial_data 와 같은 순서(그림 복사만 위에서 따로)."""
    from bakerydemo.base.fixture_compat import loadable_fixture

    if Site.objects.filter(hostname="localhost").exists():
        Site.objects.get(hostname="localhost").delete()
    if Page.objects.filter(title="Welcome to your new Wagtail site!").exists():
        Page.objects.get(title="Welcome to your new Wagtail site!").delete()
    with loadable_fixture(FIXTURE) as path:  # 원본 fixture 파일은 그대로, 읽을 때만 새 판 모양으로
        call_command("loaddata", path, verbosity=0)
    call_command("update_index", verbosity=0)


class _FrozenDatetime(_real_datetime):
    _now = None

    @classmethod
    def now(cls, tz=None):
        return cls._now


def frozen(year, month, day, hour, minute=0, second=0):
    """매장 영업 상태가 읽는 시각(locations/models.py 의 datetime.now())을 고정한다."""
    _FrozenDatetime._now = _real_datetime(year, month, day, hour, minute, second)
    return mock.patch("bakerydemo.locations.models.datetime", _FrozenDatetime)


# 2026-12-14 은 월요일이다.
DAYS = {"MON": 14, "TUE": 15, "WED": 16, "THU": 17, "FRI": 18, "SAT": 19, "SUN": 20}


def at(day, hh, mm=0, ss=0):
    return frozen(2026, 12, DAYS[day], hh, mm, ss)


# ---------------------------------------------------------------- 기대값
def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def _guard_original():
    import django
    import wagtail

    if wagtail.VERSION[:2] != (2, 16) or django.VERSION[:2] != (4, 0):
        raise AssertionError(
            "기대값은 원본(Wagtail 2.16 · Django 4.0)에서만 뽑는다. 지금은 "
            "wagtail %s · django %s" % (wagtail.get_version(), django.get_version())
        )


class LegacyCase(TestCase):
    area = None  # tests/expected/<area>.json

    @classmethod
    def setUpClass(cls):
        media = override_settings(MEDIA_ROOT=media_root())
        media.enable()
        cls.addClassCleanup(media.disable)
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        load_example_data()

    # -- 기대값 읽고 쓰기
    @classmethod
    def _path(cls):
        return os.path.join(EXPECTED_DIR, cls.area + ".json")

    def check(self, line, observed):
        observed = _jsonable(observed)
        path = self._path()
        data = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        if CAPTURE:
            _guard_original()
            if line in data:
                raise AssertionError("%s 의 기대값이 이미 있다. 덮어쓰지 않는다(이번에만 쓴다)." % line)
            data[line] = observed
            os.makedirs(EXPECTED_DIR, exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
                f.write("\n")
            return
        self.assertIn(line, data, "%s 의 기대값 파일이 없다: %s" % (line, path))
        self.assertEqual(data[line], observed, "keep.md %s 줄: 원본이 낸 값과 다르다" % line)

    # -- 요청 도우미
    def view(self, path, **kw):
        return View(self.client.get(path, **kw))

    def api(self, path):
        resp = self.client.get(path)
        try:
            body = json.loads(resp.content)
        except ValueError:
            body = resp.content.decode("utf-8", "replace")[:200]
        return resp.status_code, body
