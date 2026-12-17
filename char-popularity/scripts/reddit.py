"""Reddit via Arctic Shift archive (no key).

1) subreddit monthly post counts (work-level)
2) character title mentions per month inside the work's subreddit

inputs:  data/raw/reddit_subs.json   {work_key: [subreddit, ...]}
         data/raw/reddit_chars.json  {danbooru_tag: {"sub": subreddit, "term": "Hina"}}
outputs: data/raw/reddit/sub_{name}.json, data/raw/reddit/char_{tag}.json  {YYYY-MM: count}
"""
import os
import sys
import time

from common import RAW, UA, Polite, load_json, save_json

API = "https://arctic-shift.photon-reddit.com/api/posts/search/aggregate"
http = Polite(min_interval=3.0, ua=UA)
D = os.path.join(RAW, "reddit")


def agg(params, after, before, tries=3):
    p = {"aggregate": "created_utc", "frequency": "month", "after": after, "before": before, **params}
    for attempt in range(tries):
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
        time.sleep(10 * (attempt + 1))
    return None


def _next(ym, k=1):
    y, m = int(ym[:4]), int(ym[5:]) - 1 + k
    return f"{y + m // 12:04d}-{m % 12 + 1:02d}"


def series(path, params):
    """Quarter chunks (archive times out on long ranges); failed chunks split into months.
    Months that still fail are recorded in 'failed' and retried on the next run."""
    st = load_json(path, {"done": [], "monthly": {}, "failed": []})
    st.setdefault("done", []); st.setdefault("failed", [])
    ym = "2014-12"
    while ym <= "2026-11":
        nx = min(_next(ym, 3), "2026-12")
        if ym not in st["done"]:
            res = agg(params, ym + "-01", nx + "-01", tries=2)
            if res is None:
                res = {}
                m = ym
                while m < nx:
                    r1 = agg(params, m + "-01", _next(m) + "-01")
                    if r1 is None:
                        if m not in st["failed"]:
                            st["failed"].append(m)
                    else:
                        res.update(r1)
                        res.setdefault(m, 0)
                        if m in st["failed"]:
                            st["failed"].remove(m)
                    m = _next(m)
            else:
                m = ym
                while m < nx:
                    res.setdefault(m, 0)
                    m = _next(m)
            st["monthly"].update(res)
            st["done"].append(ym)
            save_json(path, st)
        ym = nx
    for m in list(st["failed"]):
        r1 = agg(params, m + "-01", _next(m) + "-01")
        if r1 is not None:
            st["monthly"].update(r1); st["monthly"].setdefault(m, 0); st["failed"].remove(m)
            save_json(path, st)
    return st


if __name__ == "__main__":
    k, n = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
    subs = load_json(os.path.join(RAW, "reddit_subs.json"), {})
    chars = load_json(os.path.join(RAW, "reddit_chars.json"), {})
    jobs = [("sub", lst[0], {"subreddit": lst[0]}) for lst in subs.values() if lst]  # main subreddit per IP
    jobs += [("char", tag, {"subreddit": v["sub"], "title": v["term"]}) for tag, v in chars.items()]
    for kind, name, params in jobs[k::n]:
        series(os.path.join(D, f"{kind}_{name}.json"), params)
        print(kind, name, "done", flush=True)
    print("reddit done")
