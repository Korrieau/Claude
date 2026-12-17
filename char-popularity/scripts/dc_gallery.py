"""DCinside gallery monthly post counts (Korean community activity).

Post numbers are sequential per gallery, so the monthly count is the
difference of post numbers at month boundaries. We sample ~K post dates
across the gallery's number range and interpolate the boundaries.

galleries file: data/raw/dc_galleries.json  {work_key: [[type, id, name], ...]}
  type: "board" (main), "mgallery", "mini"
output: data/raw/dc/{id}.json  {"samples": {no: "YYYY-MM-DD HH:MM:SS"}, "monthly": {...}}
usage: python dc_gallery.py [K=200]
"""
import bisect
import os
import re
import time
import sys
from datetime import datetime

from common import BROWSER_UA, RAW, Polite, load_json, months, save_json

K = int(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else 60
http = Polite(min_interval=1.0, ua=BROWSER_UA)
D = os.path.join(RAW, "dc")
DATE = re.compile(r'class="gall_date" title="([0-9: -]+)"')


def base(gtype):
    return {"board": "board", "mgallery": "mgallery/board", "mini": "mini/board"}[gtype]


def max_no(gtype, gid, attempts=4):
    import time
    for attempt in range(attempts):
        r = http.get(f"https://gall.dcinside.com/{base(gtype)}/lists/", {"id": gid})
        nos = [int(x) for x in re.findall(r'data-no="(\d+)"', r.text)]
        if nos:
            return max(nos)
        if attempt + 1 < attempts:
            time.sleep(60 * (attempt + 1))  # temporary block: wait and retry
    return None


OFFSETS = [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377]


def post_date(gtype, gid, no, tries=None):
    """Date of post `no`, or of a nearby later post (deleted posts skipped)."""
    for k in OFFSETS[:tries] if tries else OFFSETS:
        r = http.get(f"https://gall.dcinside.com/{base(gtype)}/view/", {"id": gid, "no": no + k})
        m = DATE.search(r.text)
        if m:
            return no + k, m.group(1)
    return None, None


ROW = re.compile(r'<tr[^>]*data-no="(\d+)".*?class="gall_date" title="([0-9: -]+)"', re.S)


def list_page(gtype, gid, page):
    """(post_no, date) pairs of one list page (50 posts, newest first)."""
    r = http.get(f"https://gall.dcinside.com/{base(gtype)}/lists/",
                 {"id": gid, "page": page, "list_num": 100})
    return [(int(n), d) for n, d in ROW.findall(r.text)]


def collect_pages(gtype, gid, k=K):
    """Sample k list pages evenly across the gallery (no deleted-post issue)."""
    path = os.path.join(D, f"{gid}.json")
    st = load_json(path, {"type": gtype, "samples": {}, "method": "pages"})
    if st.get("monthly"):
        return st
    first = list_page(gtype, gid, 1)
    rows = [x for x in first if x[0] > 0]
    if not rows:
        print("  no posts / bad id", gid)
        return None
    top = max(n for n, _ in rows)
    st["max"] = top
    # out-of-range pages redirect to the last page: read its number from the redirect
    last_pg = None
    for _ in range(3):
        try:
            r = http.s.get(f"https://gall.dcinside.com/{base(gtype)}/lists/",
                           params={"id": gid, "page": 10 ** 7, "list_num": 100}, allow_redirects=False, timeout=60)
            m = re.search(r"page=(\d+)", r.headers.get("Location", ""))
            if m:
                last_pg = int(m.group(1))
                break
        except Exception:
            pass
        time.sleep(10)
    if not last_pg:
        last_pg = max(1, top // 100)
    lo = last_pg
    last = lo
    st["pages"] = last
    pages = st.setdefault("page_samples", {})  # page -> [[no, date], ...]

    def sample(p):
        if str(p) not in pages:
            rows = list_page(gtype, gid, p)
            pages[str(p)] = [list(x) for x in rows[::max(1, len(rows) - 1)]] if rows else []
        return pages[str(p)]

    for i in range(k):
        sample(max(1, round(1 + (last - 1) * i / (k - 1))))
        if i % 10 == 0:
            save_json(path, st)
    # refine: where two neighbouring sampled pages are > 40 days apart, add the middle page
    def ts(d):
        return datetime.strptime(d, "%Y-%m-%d %H:%M:%S").timestamp()
    for _ in range(12):
        ps = sorted(int(p) for p in pages if pages[p])
        added = 0
        for p0, p1 in zip(ps, ps[1:]):
            if p1 - p0 > 1 and ts(pages[str(p0)][-1][1]) - ts(pages[str(p1)][0][1]) > 40 * 86400:
                sample((p0 + p1) // 2)
                added += 1
        save_json(path, st)
        if not added:
            break
    for rows in pages.values():
        for n, d in rows:
            st["samples"][str(n)] = d
    st["fetched"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st["samples"][str(top)] = st["fetched"]
    st["monthly"] = monthly(st["samples"], top)
    save_json(path, st)
    print(f"{gid}: max {top}, pages {last}, {len(st['samples'])} samples", flush=True)
    return st


def monthly(samples, last_no):
    pts = sorted((datetime.strptime(d, "%Y-%m-%d %H:%M:%S").timestamp(), n)
                 for n, d in ((int(n), d) for n, d in samples.items()))
    ts = [p[0] for p in pts]
    ns = [p[1] for p in pts]

    def no_at(t):  # interpolated post number at time t
        if t <= ts[0]:
            return ns[0] if t >= ts[0] - 1 else 0
        if t >= ts[-1]:
            return ns[-1]
        i = bisect.bisect_left(ts, t)
        t0, t1, n0, n1 = ts[i - 1], ts[i], ns[i - 1], ns[i]
        return n0 + (n1 - n0) * (t - t0) / max(t1 - t0, 1)

    out = {}
    for ym in months():
        y, m = map(int, ym.split("-"))
        a = datetime(y, m, 1).timestamp()
        b = datetime(y + (m == 12), m % 12 + 1, 1).timestamp()
        if b <= ts[0]:
            out[ym] = 0
            continue
        out[ym] = round(max(no_at(b) - max(no_at(a), 0), 0))
    return out


def collect(gtype, gid):
    path = os.path.join(D, f"{gid}.json")
    st = load_json(path, {"type": gtype, "samples": {}})
    if st.get("monthly"):
        return st
    if "max" not in st:
        st["max"] = max_no(gtype, gid)
        if not st["max"]:
            print("  no posts / bad id", gid)
            return None
    top = st["max"]
    targets = sorted({max(1, round(1 + (top - 1) * i / (K - 1))) for i in range(K)})
    for i, no in enumerate(targets):
        if str(no) in st["samples"] or any(
                int(n) >= no and int(n) < no + 378 for n in st["samples"]):
            continue
        n, d = post_date(gtype, gid, no)
        if n:
            st["samples"][str(n)] = d
        if i % 20 == 0:
            save_json(path, st)
    # anchor the newest post number at fetch time so recent months are counted
    st["samples"][str(top)] = st.setdefault(
        "fetched", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    st["monthly"] = monthly(st["samples"], top)
    save_json(path, st)
    print(f"{gid}: max {top}, {len(st['samples'])} samples", flush=True)
    return st


if __name__ == "__main__":
    gal = load_json(os.path.join(RAW, "dc_galleries.json"), {})
    for work, lst in gal.items():
        for g in lst:
            collect_pages(g[0], g[1])
    print("dc done")
