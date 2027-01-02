"""Resolve per-IP targets: verify subreddits (Arctic Shift) and pick DC galleries.

in : data/ip_meta.json
out: data/raw/reddit_subs.json  {ip: [sub, ...]}   (subs with posts in the archive)
     data/raw/dc_galleries.json {ip: [[type, id, name, max_no]]}  (largest matching non-character gallery)
"""
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
import dc_gallery as dcg
import reddit
from common import RAW, load_json, save_json

ROOT = os.path.dirname(RAW)
meta = load_json(os.path.join(ROOT, "ip_meta.json"), {})
subs_path = os.path.join(RAW, "reddit_subs.json")
dc_path = os.path.join(RAW, "dc_galleries.json")
subs = load_json(subs_path, {})
gals = load_json(dc_path, {})

MODE = sys.argv[1] if len(sys.argv) > 1 else "all"
for ip, m in meta.items():
    if MODE == "dc":
        break
    if ip not in subs:
        ok = []
        for s in m.get("sub", []):
            r = reddit.agg({"subreddit": s}, "2024-06-01", "2024-07-01")
            if r and sum(r.values()) > 0:
                ok.append(s)
            else:
                # try any year: small/old subreddits
                r = reddit.agg({"subreddit": s}, "2018-06-01", "2018-07-01")
                if r and sum(r.values()) > 0:
                    ok.append(s)
        subs[ip] = ok
        save_json(subs_path, subs)
        print("reddit", ip, ok, flush=True)

GAL = re.compile(r'href="https://gall\.dcinside\.com/(mgallery/board|board|mini/board)/lists/\?id=([\w]+)"[^>]*>([^<]+)')
for ip, m in meta.items():
    if MODE == "reddit":
        break
    if ip in gals or not m.get("ko"):
        continue
    r = dcg.http.get("https://search.dcinside.com/gallery/q/" + urllib.parse.quote(m["ko"]))
    key = re.sub(r"\s", "", m["ko"])[:4]
    cands = []
    for path, gid, name in dict.fromkeys(GAL.findall(r.text)):
        nm = re.sub(r"\s", "", name)
        if "(" in name or key not in nm:  # skip character galleries / unrelated
            continue
        gtype = {"board": "board", "mgallery/board": "mgallery", "mini/board": "mini"}[path]
        cands.append((gtype, gid, name))
    best = []
    for gtype, gid, name in cands[:6]:
        mx = dcg.max_no(gtype, gid, attempts=1) or 0
        best.append([gtype, gid, name, mx])
    best.sort(key=lambda x: -x[3])
    gals[ip] = best[:1] if best and best[0][3] > 1000 else []
    save_json(dc_path, gals)
    print("dc", ip, gals[ip], [b[:3] for b in best[1:4]], flush=True)
print("resolve done", MODE)
