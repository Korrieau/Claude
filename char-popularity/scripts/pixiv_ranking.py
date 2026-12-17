"""Pixiv daily illust ranking (all-ages, no login), top 100 per day with tags.
Saved per month: data/raw/pixiv_ranking/YYYY-MM.json  {date: [[rank, id, tags], ...]}
"""
import os
from datetime import date, timedelta

from common import BROWSER_UA, RAW, Polite, load_json, save_json

px = Polite(min_interval=1.5, ua=BROWSER_UA, headers={"Referer": "https://www.pixiv.net/"})
D = os.path.join(RAW, "pixiv_ranking")

day, end = date(2014, 12, 1), date(2026, 11, 30)
while day <= end:
    ym = day.strftime("%Y-%m")
    path = os.path.join(D, f"{ym}.json")
    st = load_json(path, {})
    key = day.strftime("%Y%m%d")
    if key not in st:
        rows = []
        for p in (1, 2):
            r = px.get("https://www.pixiv.net/ranking.php", {
                "mode": "daily", "content": "illust", "date": key, "format": "json", "p": p})
            try:
                rows += [[c["rank"], c["illust_id"], c["tags"]] for c in r.json()["contents"]]
            except Exception:
                break
        st[key] = rows
        save_json(path, st)
    if day.day == 1:
        print(ym, len(st.get(key, [])), flush=True)
    day += timedelta(days=1)
print("pixiv ranking done")
