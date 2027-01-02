"""Niconico-native monthly top videos (independent of Danbooru).

v2 (2026-12-20): top TOP=3000 videos posted in each UTC month, by view count, with tags and metadata
(Snapshot Search API, keyword-free). v1 (top 1000, JST months) stays in nico_native.json for comparison.
Output: data/raw/nico_native_v2.json
  {month: [[contentId, views, comments, mylists, likes, tags, startTime, lengthSeconds, genre, title], ...]}
usage: python nico_native.py [TOP=3000] [--smoke]
"""
import os
import sys
from datetime import datetime, timezone

from common import RAW, Guarded, load_json, months, run_guarded, save_json, utc_month_range

TOP = int(next((a for a in sys.argv[1:] if a.isdigit()), 3000))
SMOKE = "--smoke" in sys.argv
OUT = os.path.join(RAW, "nico_native_v2.json")
API = "https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search"
FIELDS = "contentId,tags,viewCounter,commentCounter,mylistCounter,likeCounter,startTime,lengthSeconds,genre,title"
http = Guarded("nico", min_interval=1.0)


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def main():
    st = load_json(OUT, {})
    todo = ["2020-01"] if SMOKE else list(reversed(months()))
    for m in todo:
        if len(st.get(m, [])) >= TOP and not SMOKE:
            continue
        a, b = utc_month_range(m)
        rows = []
        for off in range(0, TOP if not SMOKE else 200, 100):
            r = http.get(API, {
                "q": "", "targets": "tagsExact", "fields": FIELDS,
                "filters[startTime][gte]": iso(a), "filters[startTime][lt]": iso(b),
                "_sort": "-viewCounter", "_offset": off, "_limit": 100, "_context": "char-popularity-research",
            })
            data = r.json().get("data") or []
            rows += [[d["contentId"], d.get("viewCounter"), d.get("commentCounter"), d.get("mylistCounter"),
                      d.get("likeCounter"), (d.get("tags") or "").split(), d.get("startTime"),
                      d.get("lengthSeconds"), d.get("genre"), d.get("title")] for d in data]
            if len(data) < 100:
                break
        if not SMOKE:
            st[m] = rows
            save_json(OUT, st)
            http.log.save()
        print(m, len(rows), rows[0][:2] if rows else None, flush=True)
    print("done", http.log.requests, "requests")


run_guarded(main)
