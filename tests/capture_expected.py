"""기대값을 원본에서 한 번만 뽑는다 (이번에만).

    .\\.venv\\Scripts\\python.exe manage.py test tests.capture_expected

- 원본(Wagtail 2.16 · Django 4.0 · 태그 legacy-start 의 코드)에서만 돈다. 다른 판이면 거부한다.
- tests/expected/ 에 이미 있는 줄은 덮어쓰지 않는다.
- 이 파일은 test*.py 가 아니라서 평소 `manage.py test tests` 에서는 돌지 않는다.
"""
from tests import support

support.CAPTURE = True

from tests.test_api import ApiTests  # noqa: E402,F401
from tests.test_blog import BlogTests  # noqa: E402,F401
from tests.test_breads import BreadTests  # noqa: E402,F401
from tests.test_contact import ContactTests  # noqa: E402,F401
from tests.test_data import DataTests  # noqa: E402,F401
from tests.test_locations import LocationTests  # noqa: E402,F401
from tests.test_menu_home import MenuHomeTests  # noqa: E402,F401
from tests.test_search import SearchTests  # noqa: E402,F401
