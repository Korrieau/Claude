"""Character master: union of monthly top-N base characters, main copyright, IP root."""
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, save_json

N = int(sys.argv[1]) if len(sys.argv) > 1 else 50
impl = json.load(open(os.path.join(RAW, "danbooru_implications.json")))
parents = json.load(open(os.path.join(RAW, "danbooru_copyright_parents.json")))


def root(cp, seen=()):
    ps = [p for p in parents.get(cp, []) if p not in seen]
    return root(ps[0], seen + (cp,)) if ps else cp


chars = collections.defaultdict(lambda: {"months_top": 0, "best_rank": 10 ** 9, "cps": collections.Counter()})
for f in sorted(glob.glob(os.path.join(RAW, "danbooru", "*.json"))):
    d = json.load(open(f))
    if not d.get("done"):
        continue
    tot = {c: d["safe"].get(c, 0) + d["adult"].get(c, 0)
           for c in set(d["safe"]) | set(d["adult"]) if c not in impl}
    for r, c in enumerate(sorted(tot, key=lambda c: -tot[c])[:N], 1):
        x = chars[c]
        x["months_top"] += 1
        x["best_rank"] = min(x["best_rank"], r)
        x.setdefault("first", os.path.basename(f)[:7])
        for cp, n in d["copyright"].get(c, {}).items():
            x["cps"][cp] += n
out = {}
for c, x in chars.items():
    cps = [k for k, _ in x["cps"].most_common() if k != "original"]
    main = cps[0] if cps else ("original" if x["cps"] else "")
    out[c] = {"months_top": x["months_top"], "best_rank": x["best_rank"], "first_top": x["first"],
              "copyright": main, "ip": root(main) if main else ""}
save_json(os.path.join(RAW, f"master_top{N}.json"), out)
ips = collections.Counter(v["ip"] for v in out.values())
print(len(out), "chars,", len(ips), "IPs")
print(ips.most_common(200))
