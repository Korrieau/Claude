"""DCinside: monthly post counts for EVERY gallery in the animation and game categories (work-level ranking).

Step 1 discover: build data/raw/dc_all_galleries.json {id: [type, name, category, source_url]} from the
  category directory pages of main, minor and mini galleries. Category names kept: anything containing
  애니, 만화, 게임, 버튜버/VTuber, 서브컬처 (configurable below). Single-character galleries are kept in the
  list but flagged later; the ranking is per gallery (= per work).
Step 2 count: exact monthly counts from list pages (100 posts per page, newest first). For each UTC month
  boundary T (converted to KST, the site's time), binary search the list for the position of the first post
  older than T. count(month) = pos(start) - pos(end) = posts still visible (deleted posts are not counted).
  Also stored: post number at each boundary (number difference includes deleted posts).
Output: data/raw/dc_all/<id>.json {"type","name","boundaries": {T: [pos, post_no]}, "monthly": {month: n},
        "first_post": date, "fetched": utc}
usage: python dc_all.py discover|count [--smoke]
"""
import os
import re
import sys
from datetime import datetime, timedelta, timezone

from common import BROWSER_UA, RAW, Guarded, load_json, months, now_utc, run_guarded, save_json

STEP = sys.argv[1] if len(sys.argv) > 1 else "count"
SMOKE = "--smoke" in sys.argv
D = os.path.join(RAW, "dc_all")
GAL = os.path.join(RAW, "dc_all_galleries.json")
KEEP = re.compile(r"애니|만화|게임|버튜버|VTuber|vtuber|서브컬|코믹|라노벨|라이트 ?노벨|보컬로이드")
http = Guarded("dcinside", min_interval=1.0, ua=BROWSER_UA)
KST = timezone(timedelta(hours=9))
ROW = re.compile(r'<tr[^>]*data-no="(\d+)"[^>]*>(.*?)</tr>', re.S)
DATE = re.compile(r'class="gall_date" title="([0-9: -]+)"')
PER = 100


def base(t):
    return {"board": "board", "mgallery": "mgallery/board", "mini": "mini/board"}[t]


def page_rows(t, gid, page):
    r = http.get(f"https://gall.dcinside.com/{base(t)}/lists/", {"id": gid, "page": page, "list_num": PER})
    out = []
    for no, body in ROW.findall(r.text):
        m = DATE.search(body)
        if m and 'icon_notice' not in body:
            out.append((int(no), datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").replace(tzinfo=KST)))
    return out


def last_page(t, gid):
    """Out-of-range pages redirect to the last page: read its number from the redirect."""
    r = http.get(f"https://gall.dcinside.com/{base(t)}/lists/",
                 {"id": gid, "page": 10 ** 7, "list_num": PER}, allow_redirects=False)
    m = re.search(r"page=(\d+)", r.headers.get("Location", "")) or re.search(r"page=(\d+)[^0-9]*\"[^>]*>끝", r.text)
    return int(m.group(1)) if m else 1


def position(t, gid, T, npages, cache):
    """Number of visible posts newer than T (posts sorted newest first) and the post no at the boundary."""
    def rows(p):
        if p not in cache:
            cache[p] = page_rows(t, gid, p)
        return cache[p]
    lo, hi = 1, npages
    while lo < hi:                      # first page whose oldest row is older than T
        mid = (lo + hi) // 2
        rs = rows(mid)
        if rs and rs[-1][1] >= T:
            lo = mid + 1
        else:
            hi = mid
    rs = rows(lo)
    k = sum(1 for _, d in rs if d >= T)
    no = next((n for n, d in rs if d < T), None)
    return (lo - 1) * PER + k, no


def count(gid, t, name):
    path = os.path.join(D, f"{gid}.json")
    st = load_json(path, {"type": t, "name": name, "boundaries": {}})
    if st.get("monthly") and not SMOKE:
        return st
    npages = last_page(t, gid)
    oldest = page_rows(t, gid, npages)
    st["first_post"] = oldest[-1][1].isoformat() if oldest else None
    cache = {}
    ms = months() + ["2026-12"]
    if SMOKE:
        ms = ["2020-01", "2020-02", "2026-11", "2026-12"]
    for m in reversed(ms):              # newest boundary first, so drift from new posts stays small
        y, mo = map(int, m.split("-"))
        T = datetime(y, mo, 1, tzinfo=timezone.utc)
        if st["first_post"] and T < datetime.fromisoformat(st["first_post"]):
            st["boundaries"][m] = [None, None]
            continue
        st["boundaries"][m] = list(position(t, gid, T, npages, cache))
    b = st["boundaries"]
    st["monthly"] = {}
    for i, m in enumerate(ms[:-1]):
        p0, p1 = b.get(m, [None])[0], b.get(ms[i + 1], [None])[0]
        st["monthly"][m] = None if p0 is None and p1 is None else (p0 or 0) - (p1 or 0)
    st["fetched"] = now_utc()
    if not SMOKE:
        save_json(path, st)
        http.log.save()
    print(gid, name, "pages", npages, "first", st["first_post"],
          {m: st["monthly"][m] for m in list(st["monthly"])[-3:]}, flush=True)
    return st


DIRECTORY = [  # category directory pages to try; the collection thread fixes these if the site differs
    ("board", "https://gall.dcinside.com/"),
    ("mgallery", "https://gall.dcinside.com/m"),
    ("mini", "https://gall.dcinside.com/n"),
]


def discover():
    gal = load_json(GAL, {})
    for t, url in DIRECTORY:
        page = http.get(url).text
        for gid, name in re.findall(r'href="[^"]*?/lists/?\?id=([A-Za-z0-9_]+)"[^>]*>([^<]{1,40})<', page):
            gal.setdefault(gid, [t, name.strip(), None, url])
    save_json(GAL, gal)
    print("galleries", len(gal), "- categories still need to be filled and filtered with KEEP")


def main():
    if STEP == "discover":
        return discover()
    gal = load_json(GAL, {})
    if SMOKE and not gal:
        gal = {"projectmx": ["mgallery", "블루 아카이브", "게임", "test"]}
    for gid, (t, name, cat, _src) in gal.items():
        if cat and not KEEP.search(cat):
            continue
        count(gid, t, name)
        if SMOKE:
            break
    print("done", http.log.requests, "requests")


run_guarded(main)
