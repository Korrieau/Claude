"""Reddit via Arctic Shift archive (no key).

1) subreddit monthly post counts (work-level)
2) character title mentions per month inside the work's subreddit

inputs:  data/raw/reddit_subs.json   {work_key: [subreddit, ...]}
         data/raw/reddit_chars.json  {danbooru_tag: {"sub": subreddit, "term": "Hina"}}
outputs: data/raw/reddit/sub_{name}.json, data/raw/reddit/char_{tag}.json  {YYYY-MM: count}
"""
import os
import time

from common import RAW, UA, Polite, load_json, save_json

API = "https://arctic-shift.photon-reddit.com/api/posts/search/aggregate"
http = Polite(min_interval=3.0, ua=UA)
D = os.path.join(RAW, "reddit")


def agg(params, after, before):
    p = {"aggregate": "created_utc", "frequency": "month", "after": after, "before": before, **params}
    for attempt in range(6):
        r = http.get(API, p)
        try:
            j = r.json()
        except Exception:
            j = {"error": r.text[:80]}
        if j.get("data") is not None:
            # bucket timestamps are month starts in UTC+1 -> shift to month key
            out = {}
            for x in j["data"]:
                t = time.strptime(x["created_utc"][:10], "%Y-%m-%d")
                y, m = t.tm_year, t.tm_mon
                if t.tm_mday > 1:  # e.g. 2023-12-31T23:00 => January
                    y, m = y + (m == 12), m % 12 + 1
                out[f"{y:04d}-{m:02d}"] = int(x["count"])
            return out
        time.sleep(20 * (attempt + 1))
    return None


def series(path, params):
    st = load_json(path, {"done_years": [], "monthly": {}})
    for y in range(2014, 2027):
        if y in st["done_years"]:
            continue
        a = "2014-12-01" if y == 2014 else f"{y}-01-01"
        b = f"{y + 1}-01-01" if y < 2026 else "2026-12-01"
        res = agg(params, a, b)
        if res is None:
            # big subreddit: split the year into months
            res = {}
            for m in range(1, 13):
                ma = f"{y}-{m:02d}-01"
                mb = f"{y + (m == 12)}-{m % 12 + 1:02d}-01"
                if ma < "2014-12-01" or ma >= "2026-12-01":
                    continue
                r1 = agg(params, ma, mb)
                if r1 is None:
                    print("  gave up", params, ma, flush=True)
                    continue
                res.update(r1)
        st["monthly"].update(res)
        st["done_years"].append(y)
        save_json(path, st)
    return st


if __name__ == "__main__":
    subs = load_json(os.path.join(RAW, "reddit_subs.json"), {})
    for work, lst in subs.items():
        for s in lst:
            series(os.path.join(D, f"sub_{s}.json"), {"subreddit": s})
            print("sub", s, "done", flush=True)
    chars = load_json(os.path.join(RAW, "reddit_chars.json"), {})
    for tag, v in chars.items():
        series(os.path.join(D, f"char_{tag}.json"), {"subreddit": v["sub"], "title": v["term"]})
        print("char", tag, "done", flush=True)
    print("reddit done")
