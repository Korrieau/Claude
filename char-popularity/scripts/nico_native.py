"""Niconico-native monthly top videos (independent of Danbooru).

For each month: the top TOP videos posted that month, by view count, with their tags
(Snapshot Search API, keyword-free). Character ranking is built later by build_native.py.
Output: data/raw/nico_native.json {month: [[contentId, views, comments, mylists, tags], ...]}
"""
import os
import sys

from common import RAW, Polite, load_json, months, save_json

TOP = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
OUT = os.path.join(RAW, "nico_native.json")
API = "https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search"
http = Polite(1.0)

st = load_json(OUT, {})
for m in reversed(months()):
    if len(st.get(m, [])) >= TOP:
        continue
    y, mo = map(int, m.split("-"))
    nxt = f"{y + (mo == 12):04d}-{mo % 12 + 1:02d}"
    rows = []
    for off in range(0, TOP, 100):
        r = http.get(API, {
            "q": "", "targets": "tagsExact",
            "fields": "contentId,tags,viewCounter,commentCounter,mylistCounter",
            "filters[startTime][gte]": f"{m}-01T00:00:00+09:00",
            "filters[startTime][lt]": f"{nxt}-01T00:00:00+09:00",
            "_sort": "-viewCounter", "_offset": off, "_limit": 100, "_context": "char-popularity-research",
        })
        data = r.json().get("data") or []
        rows += [[d["contentId"], d.get("viewCounter"), d.get("commentCounter"), d.get("mylistCounter"),
                  (d.get("tags") or "").split()] for d in data]
        if len(data) < 100:
            break
    st[m] = rows
    save_json(OUT, st)
    print(m, len(rows), flush=True)
print("done")
