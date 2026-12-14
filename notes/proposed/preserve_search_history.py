"""검색어 기록(옛 wagtailsearch_query · querydailyhits)을 올리는 동안 보존한다.

2.16 에서 8.1 로 한 번에 올리면 옛 테이블이 복사 없이 지워진다(새 판의 0004_copy_queries 는 아무 일도 안 한다).
그래서 migrate 전에 덤프하고, migrate 뒤에 새 테이블(wagtailsearchpromotions_*)에 되돌려 넣는다.

    python preserve_search_history.py dump    <DB 파일> <JSON 파일>     # migrate 전
    python preserve_search_history.py restore <DB 파일> <JSON 파일>     # migrate 후
"""
import json
import sqlite3
import sys

OLD = {"query": "wagtailsearch_query", "hits": "wagtailsearch_querydailyhits"}
NEW = {"query": "wagtailsearchpromotions_query", "hits": "wagtailsearchpromotions_querydailyhits"}


def rows(con, table):
    cur = con.execute("select * from %s order by id" % table)
    cols = [d[0] for d in cur.description]
    return cols, [list(r) for r in cur.fetchall()]


def dump(db, out):
    con = sqlite3.connect(db)
    data = {}
    for k, t in OLD.items():
        cols, rs = rows(con, t)
        data[k] = {"columns": cols, "rows": rs}
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    print("덤프:", {k: len(v["rows"]) for k, v in data.items()})


def restore(db, src):
    data = json.load(open(src, encoding="utf-8"))
    con = sqlite3.connect(db)
    for k in ("query", "hits"):  # 검색어를 먼저(일별 조회수가 검색어를 가리킨다)
        new_cols = [r[1] for r in con.execute("pragma table_info(%s)" % NEW[k])]
        cols = [c for c in data[k]["columns"] if c in new_cols]
        idx = [data[k]["columns"].index(c) for c in cols]
        before = con.execute("select count(*) from %s" % NEW[k]).fetchone()[0]
        assert before == 0, "%s 가 비어 있지 않다(%d행). 멈춘다." % (NEW[k], before)
        con.executemany("insert into %s (%s) values (%s)" % (NEW[k], ",".join(cols), ",".join("?" * len(cols))),
                        [[r[i] for i in idx] for r in data[k]["rows"]])
    con.commit()
    print("복원:", {k: con.execute("select count(*) from %s" % NEW[k]).fetchone()[0] for k in NEW})


if __name__ == "__main__":
    {"dump": dump, "restore": restore}[sys.argv[1]](sys.argv[2], sys.argv[3])
