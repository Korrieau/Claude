"""e-hentai gallery list (no login): every gallery posted 2014-12 .. 2026-11 with category, language and tags.

Walks the front list newest -> oldest with the ?next=<gid> cursor (25 galleries per page), keeping only
categories where characters matter (Doujinshi, Manga, Artist CG, Game CG, Cosplay, Non-H). Western, Image Set,
Asian Porn and Misc are excluded with f_cats. Month = posted time in UTC.
Output: data/raw/ehentai/YYYY-MM.json  {gid: [posted_utc, category, [tags "ns:tag"], title]}
        data/raw/ehentai/_cursor.json  {"next": gid, "pages": n}
usage: python ehentai.py [--from YYYY-MM --to YYYY-MM] [--smoke]
Parallel runs: each --from/--to range keeps its own cursor (_cursor_<from>_<to>.json) and, because month files
do not overlap between ranges, ranges can run at the same time. A new range finds its starting gid by binary
search on the ?next= cursor. The original full-range cursor (_cursor.json) is used for the range ending 2026-11
that starts the newest-first walk, so earlier progress is kept.
Notes: translations are separate galleries (language:* and "language:translated" are kept so they can be
counted or removed later); expunged galleries are not listed.
"""
import html
import os
import re
import sys
from datetime import datetime, timezone

from common import BROWSER_UA, RAW, Guarded, load_json, run_guarded, save_json

SMOKE = "--smoke" in sys.argv
D = os.path.join(RAW, "ehentai")
URL = "https://e-hentai.org/"
# f_cats is a bitmask of EXCLUDED categories: Misc 1, Western 512, Image Set 32, Asian Porn 128
F_CATS = 1 + 512 + 32 + 128
def _arg(k, d):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


FROM, TO = _arg("--from", "2014-12"), _arg("--to", "2026-11")
_y, _m = map(int, TO.split("-"))
START = datetime(*map(int, FROM.split("-")), 1, tzinfo=timezone.utc).timestamp()
END = datetime(_y + (_m == 12), _m % 12 + 1, 1, tzinfo=timezone.utc).timestamp()
CURSOR = "_cursor.json" if TO == "2026-11" else f"_cursor_{FROM}_{TO}.json"
BANNED = ("temporarily banned", "IP address has been")
http = Guarded("ehentai", min_interval=5.0, ua=BROWSER_UA)
http.s.cookies.set("sl", "dm_l", domain=".e-hentai.org")   # compact list mode (dm_l): tags are in the row

ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
GID = re.compile(r"/g/(\d+)/([0-9a-f]+)/")
POSTED = re.compile(r'id="posted_\d+"[^>]*>([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2})<')
CAT = re.compile(r'class="cn ct\w*"[^>]*>([^<]+)<')
TAG = re.compile(r'title="([a-z]+:[^"]+)"')
TITLE = re.compile(r'class="glink">([^<]+)<')


def parse(page):
    out = []
    for row in ROW.findall(page):
        g, p = GID.search(row), POSTED.search(row)
        if not (g and p):
            continue
        t = datetime.strptime(p.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        c, ti = CAT.search(row), TITLE.search(row)
        out.append([int(g.group(1)), t.timestamp(), t.strftime("%Y-%m-%d %H:%M"),
                    c.group(1) if c else None, sorted(set(TAG.findall(row))),
                    html.unescape(ti.group(1)) if ti else None])
    return out


def page(params):
    t = http.get(URL, params).text
    if any(b in t[:2000] for b in BANNED):
        http.log.event("banned", text=t[:200])
        http.log.save()
        print("BLOCKED: e-hentai ban page:", t[:200], flush=True)
        sys.exit(3)
    return parse(t)


def find_gid(ts):
    """Smallest cursor gid whose page starts at or after ts (gids grow with posting time)."""
    first = page({"f_cats": F_CATS})
    lo, hi = 1, first[0][0] + 1
    while hi - lo > 2000:
        mid = (lo + hi) // 2
        rows = page({"f_cats": F_CATS, "next": mid})
        if rows and rows[0][1] >= ts:
            hi = mid
        else:
            lo = mid
    return hi


def main():
    cur = load_json(os.path.join(D, CURSOR), {"next": None, "pages": 0})
    if cur["next"] is None and TO != "2026-11":
        cur["next"] = find_gid(END)
        print("range", FROM, TO, "start gid", cur["next"], flush=True)
    buf, pages = {}, 0
    while True:
        params = {"f_cats": F_CATS}
        if cur["next"]:
            params["next"] = cur["next"]
        rows = page(params)
        if not rows:
            http.log.event("empty_page", next=cur["next"])
            break
        for gid, ts, posted, cat, tags, title in rows:
            if START <= ts < END:
                buf.setdefault(posted[:7], {})[str(gid)] = [posted, cat, tags, title]
        cur["next"] = min(r[0] for r in rows)
        cur["pages"] += 1
        pages += 1
        if SMOKE:
            for r in rows[:5]:
                print(r[2], r[3], [t for t in r[4] if t.startswith(("character:", "parody:", "language:"))][:6])
            print("rows", len(rows), "next", cur["next"])
            if pages >= 2:
                return
        if pages % 50 == 0 or min(r[1] for r in rows) < START:
            for m, d in buf.items():
                path = os.path.join(D, f"{m}.json")
                st = load_json(path, {})
                st.update(d)
                save_json(path, st)
            buf = {}
            save_json(os.path.join(D, CURSOR), cur)
            http.log.save()
            print(datetime.fromtimestamp(min(r[1] for r in rows), timezone.utc).strftime("%Y-%m-%d"),
                  "pages", cur["pages"], flush=True)
        if min(r[1] for r in rows) < START:
            break
    print("done", http.log.requests, "requests")


run_guarded(main)
