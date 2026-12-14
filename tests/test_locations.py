"""keep.md 「요청」 4줄(10)과 「매장」(36~38). 영업 상태는 시각을 고정해서 본다."""
import re

from tests.support import LegacyCase, View, at, norm, text_of

STATUS = r"This location is currently open|Sorry, this location is currently closed"


def location_links(view):
    return [[t, h] for t, h in view.links() if re.fullmatch(r"/locations/[^/]+/", h)]


def hours(view):
    return [text_of(t) for t in view.all("time")]


def status(view):
    m = re.search(STATUS, view.text())
    return m.group(0) if m else None


def map_script(view):
    return any("maps.googleapis.com" in n.attrs.get("src", "") for n in view.all("script"))


class LocationTests(LegacyCase):
    area = "locations"

    def test_l010_every_location_hours_and_status(self):
        """요청 10줄: 매장마다 영업시간과 영업 상태 문구가 보인다(두 시각)."""
        result = {}
        for _, href in location_links(self.view("/locations/")):
            entry = {"hours": hours(self.view(href))}
            for label, (day, hh) in {"mon_noon": ("MON", 12), "sun_noon": ("SUN", 12)}.items():
                with at(day, hh):
                    entry[label] = status(self.view(href))
            result[href] = entry
        self.check("L10", result)

    def test_l036_list(self):
        """36줄: /locations/ 는 여섯 곳이 제목순으로, 주소와 `Map` 단추가 있다.
        (원본 데이터 특이점: 제목과 주소(slug)가 어긋난다 — Hof 는 /locations/new-york/, Selfoss 는
        /locations/wellington/, Vik 는 /locations/london/. 그대로 지킨다.)"""
        page = self.view("/locations/")
        self.check("L36", {
            "status": page.status,
            "locations": location_links(page),
            "addresses": [text_of(a) for a in page.all("address")],
            "maps": [[t, h] for t, h in page.links() if "google.com/maps" in h],
        })

    def test_l037_hours_table(self):
        """37줄: 매장 한 곳(/locations/akranes/)의 요일별 영업시간, 주소, 지도 스크립트."""
        page = self.view("/locations/akranes/")
        self.check("L37", {
            "status": page.status,
            "hours": hours(page),
            "address": [text_of(a) for a in page.all("address")],
            "map_script": map_script(page),
        })

    def test_l038_open_status_at_fixed_times(self):
        """38줄: 영업 상태 문구. 시각을 고정해 요일마다 정오와 문 열고 닫는 경계를 본다."""
        moments = [(d, 12, 0, 0) for d in ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")]
        moments += [
            ("MON", 8, 59, 59), ("MON", 9, 0, 0), ("MON", 18, 0, 0), ("MON", 18, 0, 1),
            ("WED", 5, 59, 59), ("WED", 6, 0, 0),
            ("SAT", 12, 59, 59), ("SAT", 13, 0, 0), ("SAT", 13, 0, 1),
            ("SUN", 3, 0, 0),
        ]
        out = []
        for day, hh, mm, ss in moments:
            with at(day, hh, mm, ss):
                out.append(["%s %02d:%02d:%02d" % (day, hh, mm, ss), status(self.view("/locations/akranes/"))])
        self.check("L38", out)
