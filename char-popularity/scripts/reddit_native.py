"""Reddit-native posts from general anime-art subreddits (independent of Danbooru).

Every post per month (title, score) from subreddits where posts are about one character:
r/awwnime, r/AnimeART, r/Animewallpaper. Characters are recognised later by build_native.py.
Source: Arctic Shift archive (no key). Output: data/raw/reddit_native/{sub}.json {month: [[title, score], ...]}
"""
import calendar
import os
import sys

from common import RAW, Polite, load_json, months, save_json

SUBS = sys.argv[1:] or ["awwnime", "AnimeART", "Animewallpaper"]
API = "https://arctic-shift.photon-reddit.com/api/posts/search"
D = os.path.join(RAW, "reddit_native")
os.makedirs(D, exist_ok=True)
http = Polite(1.5, ua="CharPopularityResearch/0.1 (personal non-commercial research)")


def ts(m):
    y, mo = map(int, m.split("-"))
    return calendar.timegm((y, mo, 1, 0, 0, 0))


for sub in SUBS:
    out = os.path.join(D, f"{sub}.json")
    st = load_json(out, {})
    for m in reversed(months()):
        if m in st:
            continue
        y, mo = map(int, m.split("-"))
        end = calendar.timegm((y + (mo == 12), mo % 12 + 1, 1, 0, 0, 0))
        after, rows = ts(m), []
        while True:
            r = http.get(API, {"subreddit": sub, "after": after, "before": end, "limit": 100,
                               "sort": "asc", "fields": "title,score,created_utc"})
            data = r.json().get("data") or []
            rows += [[d["title"], d.get("score")] for d in data]
            if len(data) < 100:
                break
            after = int(data[-1]["created_utc"])
        st[m] = rows
        save_json(out, st)
        print(sub, m, len(rows), flush=True)
print("done")
