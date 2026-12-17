"""Per-character monthly counts: Safebooru, Gelbooru (HTML), Pixiv, Niconico.
Plus Wikipedia monthly pageviews.

Month boundaries for Safebooru/Gelbooru are found as post-id ranges by
binary search on post dates (both sites lack a date search).
"""
import re
import time
from datetime import datetime, timezone

from common import BROWSER_UA, RAW, Polite, load_json, month_bounds, save_json

sb = Polite(min_interval=1.0)
gb = Polite(min_interval=2.0, ua=BROWSER_UA)
px = Polite(min_interval=2.0, ua=BROWSER_UA,
            headers={"Referer": "https://www.pixiv.net/", "Accept-Language": "ja"})
nc = Polite(min_interval=1.0)
wk = Polite(min_interval=1.0)

BOUNDS = f"{RAW}/id_bounds.json"

# ---------------- id bounds ----------------

def sb_date(pid):
    """Creation date (UTC) of the first Safebooru post with id >= pid."""
    r = sb.get("https://safebooru.org/index.php", {
        "page": "dapi", "s": "post", "q": "index", "limit": 1,
        "tags": f"id:>={pid} sort:id:asc"})
    m = re.search(r'created_at="([^"]+)".*?\sid="(\d+)"', r.text, re.S)
    if not m:
        m2 = re.search(r'\sid="(\d+)".*?created_at="([^"]+)"', r.text, re.S)
        if not m2:
            return None
        ds, i = m2.group(2), m2.group(1)
    else:
        ds, i = m.group(1), m.group(2)
    return datetime.strptime(ds, "%a %b %d %H:%M:%S %z %Y").astimezone(timezone.utc)


def gb_date(pid):
    for k in range(30):
        r = gb.get("https://gelbooru.com/index.php",
                   {"page": "post", "s": "view", "id": pid + k})
        m = re.search(r"Posted: (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", r.text)
        if m:
            return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").replace(
                tzinfo=timezone.utc)
    return None


def first_id_on_or_after(datefn, day, lo, hi):
    target = datetime.fromisoformat(day).replace(tzinfo=timezone.utc)
    while hi - lo > 50:
        mid = (lo + hi) // 2
        d = datefn(mid)
        if d is None or d >= target:
            hi = mid
        else:
            lo = mid
    return hi


def id_range(site, ym):
    b = load_json(BOUNDS, {})
    key = f"{site}:{ym}"
    if key in b:
        return b[key]
    a, e = month_bounds(ym)
    y, m = map(int, ym.split("-"))
    nxt = f"{y + (m == 12):04d}-{m % 12 + 1:02d}-01"
    fn, hi = (sb_date, 6_500_000) if site == "safebooru" else (gb_date, 14_000_000)
    lo_id = first_id_on_or_after(fn, a, 1, hi)
    hi_id = first_id_on_or_after(fn, nxt, lo_id, hi)
    b = load_json(BOUNDS, {})
    b[key] = [lo_id, hi_id]
    save_json(BOUNDS, b)
    return b[key]

# ---------------- counts ----------------

def safebooru_count(tag, ym):
    lo, hi = id_range("safebooru", ym)
    r = sb.get("https://safebooru.org/index.php", {
        "page": "dapi", "s": "post", "q": "index", "limit": 0,
        "tags": f"{tag} id:>={lo} id:<{hi}"})
    m = re.search(r'count="(\d+)"', r.text)
    return int(m.group(1)) if m else None


def _gb_page(tags, pid=0):
    r = gb.get("https://gelbooru.com/index.php",
               {"page": "post", "s": "list", "tags": tags, "pid": pid})
    n = len(re.findall(r'class="thumbnail-preview"', r.text))
    pids = [int(x) for x in re.findall(r"pid=(\d+)", r.text)]
    return n, max(pids) if pids else 0


def gelbooru_count(tag, ym, rating=None):
    lo, hi = id_range("gelbooru", ym)
    tags = f"{tag} id:>={lo} id:<{hi}" + (f" {rating}" if rating else "")
    n, last = _gb_page(tags)
    if last == 0:
        return n
    n2, _ = _gb_page(tags, last)
    return last + n2


def pixiv_count(word, ym):
    a, e = month_bounds(ym)
    r = px.get(f"https://www.pixiv.net/ajax/search/artworks/{word}", {
        "word": word, "s_mode": "s_tag_full", "scd": a, "ecd": e, "p": 1,
        "ai_type": 1})  # exclude AI-generated works (flag exists since 2022-10)
    try:
        return r.json()["body"]["illustManga"]["total"]
    except Exception:
        return None


def nico_count(word, ym):
    a, e = month_bounds(ym)
    y, m = map(int, ym.split("-"))
    nxt = f"{y + (m == 12):04d}-{m % 12 + 1:02d}-01"
    r = nc.get("https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search", {
        "q": word, "targets": "tagsExact", "fields": "contentId",
        "filters[startTime][gte]": f"{a}T00:00:00+09:00",
        "filters[startTime][lt]": f"{nxt}T00:00:00+09:00",
        "_sort": "-startTime", "_limit": 1, "_context": "char-popularity-research"})
    try:
        return r.json()["meta"]["totalCount"]
    except Exception:
        return None


def wiki_views(lang, title, start="20150701", end="20261130"):
    t = title.replace(" ", "_")
    from urllib.parse import quote
    r = wk.get(
        f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
        f"{lang}.wikipedia/all-access/user/{quote(t, safe='')}/monthly/{start}00/{end}00")
    if r.status_code != 200:
        return {}
    return {it["timestamp"][:4] + "-" + it["timestamp"][4:6]: it["views"]
            for it in r.json().get("items", [])}


# ---------------- added sources ----------------

def pixiv_novel_count(word, ym):
    a, e = month_bounds(ym)
    r = px.get(f"https://www.pixiv.net/ajax/search/novels/{word}", {
        "word": word, "s_mode": "s_tag_full", "scd": a, "ecd": e, "p": 1,
        "ai_type": 1})  # exclude AI-generated works (flag exists since 2022-10)
    try:
        return r.json()["body"]["novel"]["total"]
    except Exception:
        return None


dl = Polite(min_interval=2.0, ua=BROWSER_UA)


def dlsite_count(word, ym, floor="maniax"):
    """DLsite doujin works registered in month whose text matches the name."""
    from urllib.parse import quote
    a, e = month_bounds(ym)
    r = dl.get(f"https://www.dlsite.com/{floor}/fsr/ajax/=/language/jp/keyword/"
               f"{quote(word, safe='')}/regist_date_start/{a}/regist_date_end/{e}"
               f"/per_page/30/show_type/1")
    try:
        return r.json()["page_info"]["count"]
    except Exception:
        return None


class Bili:
    def __init__(self):
        self.h = Polite(min_interval=2.0, ua=BROWSER_UA,
                        headers={"Referer": "https://search.bilibili.com/"})
        self.h.get("https://www.bilibili.com/")

    def n(self, kw, a, b):
        r = self.h.get("https://api.bilibili.com/x/web-interface/search/type", {
            "search_type": "video", "keyword": kw,
            "pubtime_begin_s": a, "pubtime_end_s": b})
        try:
            return r.json()["data"]["numResults"]
        except Exception:
            return None

    def month(self, kw, ym, days=(1, 8, 15, 22)):
        """Estimate monthly videos from 4 sampled days (Beijing time).
        Returns (estimate, saturated_days)."""
        import calendar
        y, m = map(int, ym.split("-"))
        ndays = calendar.monthrange(y, m)[1]
        vals = []
        for d in days:
            a = calendar.timegm((y, m, d, 0, 0, 0)) - 8 * 3600
            v = self.n(kw, a, a + 86399)
            if v is None:
                return None, None
            vals.append(v)
        return round(sum(vals) / len(vals) * ndays), sum(v >= 1000 for v in vals)

    def month_weekly(self, kw, ym):
        """Sum of weekly counts (Beijing time). Returns (count, saturated_weeks)."""
        import calendar
        y, m = map(int, ym.split("-"))
        start = calendar.timegm((y, m, 1, 0, 0, 0)) - 8 * 3600
        ny, nm = y + (m == 12), m % 12 + 1
        end = calendar.timegm((ny, nm, 1, 0, 0, 0)) - 8 * 3600
        tot, sat, t = 0, 0, start
        while t < end:
            b = min(t + 7 * 86400, end) - 1
            v = self.n(kw, t, b)
            if v is None:
                return None, None
            tot += v
            sat += v >= 1000
            t = b + 1
        return tot, sat
