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
usage: python dc_all.py discover|sizes|count [--smoke]
  discover = list all game + manga/anime galleries; sizes = lifetime size per gallery (1 request each);
  count = monthly counts, largest lifetime first, stops when the rest cannot reach any month's top 200.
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


def position(t, rid, T, npages, cache):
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
    rid = gid.split("__", 1)[-1]
    st = load_json(path, {"type": t, "name": name, "boundaries": {}})
    if st.get("monthly") and not SMOKE:
        return st
    npages = last_page(t, rid)
    oldest = page_rows(t, rid, npages)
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
        st["boundaries"][m] = list(position(t, rid, T, npages, cache))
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


TARGET = {"21": "게임", "39": "만화/애니"}  # DCinside category numbers kept (same numbers on main, minor, mini)
LINK = re.compile(r'href="https?://gall\.dcinside\.com/(?:(mgallery|mini)/)?board/lists/?\?id=(\w+)"')


def polite_post(url, data, referer):
    import time
    wait = http.min_interval - (time.time() - http.last)
    if wait > 0:
        time.sleep(wait)
    http.last = time.time()
    r = http.s.post(url, data=data, timeout=120, headers={"X-Requested-With": "XMLHttpRequest", "Referer": referer})
    http.log.requests += 1
    return r


def discover():
    """List ALL galleries of categories 21 (game) and 39 (manga/anime): minor and mini through the
    get_under_gall ajax call (returns the full list), main from the hidden list inside the page."""
    gal = load_json(GAL, {})
    for t, ajax, ref, layer in [("mgallery", "minor_ajax", "https://gall.dcinside.com/m", "LayerM_"),
                                ("mini", "mini_ajax", "https://gall.dcinside.com/n", "LayerMI_")]:
        http.get(ref)
        for cno, cname in TARGET.items():
            r = polite_post(f"https://gall.dcinside.com/ajax/{ajax}/get_under_gall", {"under_name": layer + cno}, ref)
            found = {}
            for gid, name in re.findall(r'class="list_title" href="[^"]*?/lists/?\?id=(\w+)"[^>]*>\s*<span class="name"[^>]*>([^<]*)<', r.text):
                found[gid] = name.strip()
            print(t, cname, len(found), flush=True)
            for gid, name in found.items():
                gal.setdefault(f"{t}__{gid}", [t, name, cname, ref])
    page = http.get("https://gall.dcinside.com/").text
    for cno, cname in TARGET.items():
        i = page.find(f'data-cateno="{cno}"')
        j = page.find("data-cateno", i + 50)
        seg = page[i:j if j > 0 else i + 60000]
        ids = dict.fromkeys(re.findall(r'board/lists/?\?id=(\w+)"[^>]*>\s*([^<]*)', seg)[:0])
        for gid, name in re.findall(r'board/lists/?\?id=(\w+)"[^>]*>\s*([^<]*)', seg):
            gal.setdefault(f"board__{gid}", ["board", name.strip(), cname, "https://gall.dcinside.com/"])
        print("board", cname, len(set(re.findall(r'board/lists/?\?id=(\w+)', seg))), flush=True)
    # keep only the two target categories (drops the old uncategorised junk)
    gal = {k: v for k, v in gal.items() if v[2] in TARGET.values()}
    save_json(GAL, gal)
    http.log.save()
    print("galleries", len(gal))


def sizes():
    """Stage 1: lifetime visible size = last page number x 100, one request per gallery. Checkpointed."""
    gal = load_json(GAL, {})
    todo = [g for g, v in gal.items() if len(v) < 5]
    for n, gid in enumerate(todo, 1):
        t, name = gal[gid][0], gal[gid][1]
        try:
            gal[gid].append(last_page(t, gid.split("__", 1)[1]))
        except Exception as e:
            http.log.event("size_error", gid=gid, error=repr(e)[:150])
            gal[gid].append(0)
        if n % 200 == 0:
            save_json(GAL, gal); http.log.save(); print("sized", n, "/", len(todo), flush=True)
    save_json(GAL, gal)
    http.log.save()
    print("sized all", len(todo))


def main():
    if STEP == "discover":
        return discover()
    if STEP == "sizes":
        return sizes()
    gal = load_json(GAL, {})
    if SMOKE and not gal:
        gal = {"projectmx": ["mgallery", "블루 아카이브", "게임", "test"]}
    ranked = sorted(gal.items(), key=lambda kv: -(kv[1][4] if len(kv[1]) > 4 else 0))
    for gid, v in ranked:
        t, name, cat = v[0], v[1], v[2]
        if cat and cat not in TARGET.values() and not KEEP.search(cat):
            continue
        life = (v[4] * PER) if len(v) > 4 else 0
        if not SMOKE and stop_below() and life < stop_below():
            print("STOP: lifetime", life, "<", stop_below(), "at", gid, flush=True)
            break
        count(gid, t, name)
        if SMOKE:
            break
    print("done", http.log.requests, "requests")


def stop_below():
    """Smallest rank-200 month value over months that already have >=200 galleries counted.
    A gallery whose whole lifetime is below it can never enter any month's top 200."""
    vals = {}
    for f in os.listdir(D) if os.path.isdir(D) else []:
        d = load_json(os.path.join(D, f), {})
        for m, n in (d.get("monthly") or {}).items():
            if n and n > 0:
                vals.setdefault(m, []).append(n)
    r200 = [sorted(v, reverse=True)[199] for v in vals.values() if len(v) >= 200]
    return min(r200) if r200 else 0


run_guarded(main)
