"""제안: 예제 데이터(fixture)를 Wagtail 8.1 이 읽는 모양으로 바꾼다. (실행하지 않았다 — fixture는 보호 파일이라 사람이 정한다)

진단에서 확인한 차이 세 가지(저장소 밖 복사본으로 테스트를 돌려 확인):
  1. wagtailsearch.query · querydailyhits → wagtailsearchpromotions.query · querydailyhits (Wagtail 5.0 이동)
  2. wagtailcore.grouppagepermission 의 permission_type → permission(권한 모델의 자연키) (Wagtail 6.0)
  3. wagtailcore.page 에 locale 이 없다 → 새 판은 NOT NULL (기본 로케일 en = pk 1)

사용:  .\\.venv\\Scripts\\python.exe notes\\proposed\\convert_fixture.py 입력.json 출력.json
"""
import json
import sys

RENAME = {
    "wagtailsearch.query": "wagtailsearchpromotions.query",
    "wagtailsearch.querydailyhits": "wagtailsearchpromotions.querydailyhits",
}
PERMISSION = {"add": "add_page", "edit": "change_page", "publish": "publish_page",
              "lock": "lock_page", "unlock": "unlock_page", "bulk_delete": "bulk_delete_page"}


def convert(data):
    for obj in data:
        obj["model"] = RENAME.get(obj["model"], obj["model"])
        fields = obj["fields"]
        if obj["model"] == "wagtailcore.grouppagepermission" and "permission_type" in fields:
            fields["permission"] = [PERMISSION[fields.pop("permission_type")], "wagtailcore", "page"]
        if obj["model"] == "wagtailcore.page" and "locale" not in fields:
            fields["locale"] = 1
    return data


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        data = json.load(f)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        json.dump(convert(data), f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("변환:", src, "→", dst)
