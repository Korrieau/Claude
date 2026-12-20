"""Pixiv daily illust ranking (all-ages, no login) with tags, top 50*PAGES per day.

v1 (2026-12-17): pages 1-2 (top 100). v2 (2026-12-20): pages 3-4 added (top 200) without refetching 1-2.
Saved per month: data/raw/pixiv_ranking/YYYY-MM.json
  {date: [[rank, id, tags], ...], "_meta": {date: {"pages": n, "fields": [...]}}}
Each row also keeps extra fields when present: [rank, id, tags, title, user_id, illust_type, illust_page_count,
  view_count, rating_count, yes_rank, illust_upload_timestamp]
usage: python pixiv_ranking.py [PAGES=4] [--smoke]
Month = the ranking date (JST, Pixiv's own ranking day).
"""
import os
import sys
from datetime import date, timedelta

from common import BROWSER_UA, RAW, Guarded, load_json, run_guarded, save_json

PAGES = int(next((a for a in sys.argv[1:] if a.isdigit()), 4))
SMOKE = "--smoke" in sys.argv
px = Guarded("pixiv_ranking", min_interval=1.5, ua=BROWSER_UA, headers={"Referer": "https://www.pixiv.net/"})
D = os.path.join(RAW, "pixiv_ranking")
EXTRA = ["title", "user_id", "illust_type", "illust_page_count", "view_count", "rating_count", "yes_rank",
         "illust_upload_timestamp"]


def fetch(key, p):
    r = px.get("https://www.pixiv.net/ranking.php",
               {"mode": "daily", "content": "illust", "date": key, "format": "json", "p": p})
    try:
        return [[c["rank"], c["illust_id"], c["tags"], *[c.get(k) for k in EXTRA]] for c in r.json()["contents"]]
    except Exception:
        return None  # page beyond the end of that day's ranking


def main():
    day, end = date(2014, 12, 1), date(2026, 11, 30)
    if SMOKE:
        day, end = date(2015, 1, 15), date(2015, 1, 16)
    while day <= end:
        ym, key = day.strftime("%Y-%m"), day.strftime("%Y%m%d")
        path = os.path.join(D, f"{ym}.json")
        st = load_json(path, {})
        meta = st.setdefault("_meta", {})
        done = meta.get(key, {}).get("pages", 2 if key in st else 0)
        if done < PAGES:
            rows = st.get(key, [])
            for p in range(done + 1, PAGES + 1):
                got = fetch(key, p)
                if not got:
                    break
                rows += got
            st[key] = rows
            meta[key] = {"pages": PAGES}
            save_json(path, st)
            px.log.save()
        if day.day == 1 or SMOKE:
            print(ym, key, len(st.get(key, [])), flush=True)
        day += timedelta(days=1)
    print("pixiv ranking done", px.log.requests, "requests")


run_guarded(main)
