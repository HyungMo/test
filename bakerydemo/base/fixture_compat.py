"""예제 데이터(bakerydemo/base/fixtures/bakerydemo.json)는 2022년 원본의 모양이다. 새 Wagtail 이 읽을 수 있게
읽을 때만 바꾼다(파일은 그대로 둔다). 지금 설치된 판에 해당하는 것만 바꾸므로 옛 판에서는 아무것도 안 바뀐다.

  1. wagtailsearch.query · querydailyhits → wagtailsearchpromotions.* (Wagtail 5.0 에서 이동)
  2. wagtailcore.grouppagepermission 의 permission_type → permission(권한 모델의 자연키) (Wagtail 6.0)
  3. wagtailcore.page 에 locale 이 없으면 기본 로케일을 넣는다(새 판은 NOT NULL)
"""
import contextlib
import json
import os
import tempfile

from django.apps import apps

PERMISSION_CODENAME = {
    "add": "add_page", "edit": "change_page", "publish": "publish_page",
    "lock": "lock_page", "unlock": "unlock_page", "bulk_delete": "bulk_delete_page",
}
RENAME = {
    "wagtailsearch.query": "wagtailsearchpromotions.query",
    "wagtailsearch.querydailyhits": "wagtailsearchpromotions.querydailyhits",
}


def _has_model(label):
    try:
        apps.get_model(label)
        return True
    except LookupError:
        return False


def convert(data):
    """fixture 항목 목록을 지금 설치된 판이 읽는 모양으로 바꾼다. 바뀐 것이 있으면 True 를 함께 돌려준다."""
    changed = False
    rename = {k: v for k, v in RENAME.items() if not _has_model(k) and _has_model(v)}

    perm_model = apps.get_model("wagtailcore", "GroupPagePermission")
    perm_field_names = {f.name for f in perm_model._meta.get_fields()}
    convert_permission = "permission_type" not in perm_field_names and "permission" in perm_field_names

    page_model = apps.get_model("wagtailcore", "Page")
    locale_field = next((f for f in page_model._meta.get_fields() if f.name == "locale"), None)
    default_locale = None
    if locale_field is not None and not locale_field.null and not locale_field.has_default():
        from wagtail.models import Locale
        default_locale = Locale.get_default().pk

    for obj in data:
        if obj["model"] in rename:
            obj["model"] = rename[obj["model"]]
            changed = True
        fields = obj["fields"]
        if convert_permission and obj["model"] == "wagtailcore.grouppagepermission" and "permission_type" in fields:
            fields["permission"] = [PERMISSION_CODENAME[fields.pop("permission_type")], "wagtailcore", "page"]
            changed = True
        if default_locale is not None and obj["model"] == "wagtailcore.page" and "locale" not in fields:
            fields["locale"] = default_locale
            changed = True
    return data, changed


@contextlib.contextmanager
def loadable_fixture(path):
    """loaddata 에 넘길 경로. 바꿀 것이 없으면 원래 경로, 있으면 바꾼 임시 파일."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data, changed = convert(data)
    if not changed:
        yield path
        return
    handle, tmp = tempfile.mkstemp(suffix=".json", prefix="bakerydemo-fixture-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        yield tmp
    finally:
        os.remove(tmp)
