"""Danbooru: enumerate every post uploaded in a month, count character tags.

Counts are split by rating: general/sensitive (g,s) = all-ages,
questionable/explicit (q,e) = adult. Resumable via per-month checkpoint.
Danbooru `date:` uses upload time (created_at, US Eastern).

usage: python danbooru_monthly.py 2024-01 [2024-02 ...]   or  all
"""
import os
import sys
from collections import Counter

from common import RAW, Polite, load_json, month_bounds, months, save_json

BASE = "https://danbooru.donmai.us/posts.json"
http = Polite(min_interval=0.7)


def collect_month(ym):
    path = os.path.join(RAW, "danbooru", f"{ym}.json")
    st = load_json(path, {"done": False, "cursor": None, "posts": 0,
                          "safe": {}, "adult": {}, "copyright": {}})
    if st["done"]:
        print(f"{ym} already done")
        return st
    a, b = month_bounds(ym)
    safe, adult = Counter(st["safe"]), Counter(st["adult"])
    copy = {k: Counter(v) for k, v in st["copyright"].items()}
    if "lo" not in st:
        q = lambda extra: http.get(BASE, {"tags": f"date:{a}...{b}{extra}",
                                          "limit": 1, "only": "id"}).json()
        st["hi"], st["lo"] = q("")[0]["id"], q(" order:id")[0]["id"]
    pages = 0
    while not st["cursor"] or st["cursor"] > st["lo"]:
        params = {"tags": f"id:{st['lo']}..{st['hi']}", "limit": 200,
                  "only": "id,rating,tag_string_character,tag_string_copyright"}
        if st["cursor"]:
            params["page"] = f"b{st['cursor']}"
        r = http.get(BASE, params)
        posts = r.json()
        if not posts:
            break
        for p in posts:
            chars = p["tag_string_character"].split()
            tgt = adult if p["rating"] in ("q", "e") else safe
            for c in chars:
                tgt[c] += 1
                cc = copy.setdefault(c, Counter())
                for cp in p["tag_string_copyright"].split():
                    cc[cp] += 1
        st["posts"] += len(posts)
        st["cursor"] = min(p["id"] for p in posts)
        pages += 1
        if pages % 25 == 0:
            st.update(safe=safe, adult=adult, copyright=copy)
            save_json(path, st)
            print(f"  {ym}: {st['posts']} posts, cursor {st['cursor']}")
    # keep only top-5 copyrights per character to save space
    st.update(safe=safe, adult=adult, done=True,
              copyright={c: dict(v.most_common(5)) for c, v in copy.items()})
    save_json(path, st)
    print(f"{ym} done: {st['posts']} posts, {len(set(safe) | set(adult))} characters, {http.n} requests")
    return st


if __name__ == "__main__":
    args = sys.argv[1:]
    for ym in (months() if args == ["all"] else args):
        collect_month(ym)
