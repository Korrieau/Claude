"""Reddit-native posts from general anime-art subreddits (independent of Danbooru).

Every post per month (title, score) from subreddits where posts are about one character:
r/awwnime, r/AnimeART, r/Animewallpaper. Characters are recognised later by build_native.py.
Source: Arctic Shift archive (no key). Output: data/raw/reddit_native/{sub}.json {month: [[title, score], ...]}
"""
import calendar
import os
import sys

from common import RAW, Guarded, load_json, months, run_guarded, save_json

# v1: awwnime, AnimeART, Animewallpaper. v2 (2026-12-20): general anime/game/VTuber subreddits added.
# Rule: no subreddit dedicated to one work (that would be choosing candidates).
SUBS = [a for a in sys.argv[1:] if not a.startswith("--")] or [
    "awwnime", "AnimeART", "Animewallpaper",                       # v1
    "anime", "manga", "AnimeSketch", "moescape", "animegifs",       # v2 general anime
    "Animemes", "anime_irl", "cosplay", "VirtualYoutubers",
    "gachagaming", "visualnovels", "OtomeIsekai", "Fanart"]
SMOKE = "--smoke" in sys.argv
API = "https://arctic-shift.photon-reddit.com/api/posts/search"
D = os.path.join(RAW, "reddit_native")
os.makedirs(D, exist_ok=True)
http = Guarded("reddit", min_interval=1.5, ua="CharPopularityResearch/0.1 (personal non-commercial research)")


def ts(m):
    y, mo = map(int, m.split("-"))
    return calendar.timegm((y, mo, 1, 0, 0, 0))


def main():
  for sub in (SUBS[3:4] if SMOKE else SUBS):
    out = os.path.join(D, f"{sub}.json")
    st = load_json(out, {})
    for m in (["2020-01"] if SMOKE else reversed(months())):
        if m in st:
            continue
        y, mo = map(int, m.split("-"))
        end = calendar.timegm((y + (mo == 12), mo % 12 + 1, 1, 0, 0, 0))
        after, rows = ts(m), []
        while True:
            r = http.get(API, {"subreddit": sub, "after": after, "before": end, "limit": 100,
                               "sort": "asc", "fields": "id,title,score,created_utc,num_comments,link_flair_text,over_18"})
            data = r.json().get("data") or []
            rows += [[d["title"], d.get("score"), d.get("id"), d.get("created_utc"), d.get("num_comments"),
                      d.get("link_flair_text"), d.get("over_18")] for d in data]
            if len(data) < 100:
                break
            after = int(data[-1]["created_utc"])
        if not SMOKE:
            st[m] = rows
            save_json(out, st)
            http.log.save()
        print(sub, m, len(rows), flush=True)
  print("done", http.log.requests, "requests")


run_guarded(main)
