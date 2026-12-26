"""Quality report for the trial month."""
import json
import os
import sys

import pandas as pd

from common import RAW

ym = sys.argv[1]
T = os.path.join(RAW, "trial")
mp = json.load(open(os.path.join(T, "mapping.json")))
cnt = json.load(open(os.path.join(T, f"{ym}-counts.json")))
d = json.load(open(os.path.join(RAW, "danbooru", f"{ym}.json")))
tot = {c: d["safe"].get(c, 0) + d["adult"].get(c, 0) for c in set(d["safe"]) | set(d["adult"])}
top = sorted(tot, key=lambda c: -tot[c])[:200]

df = pd.DataFrame({"danbooru": [tot[c] for c in top],
                   "danbooru_adult": [d["adult"].get(c, 0) for c in top]}, index=top)
for k in ("safebooru", "gelbooru", "gelbooru_adult", "pixiv", "nico"):
    if k in cnt:
        df[k] = pd.Series(cnt[k])
df["has_ja"] = [bool(mp[c].get("pixiv_tag") or mp[c]["name_ja"]) for c in top]
df["has_anilist"] = [bool(mp[c]["anilist_id"]) for c in top]
df["has_wiki"] = [bool(mp[c].get("wiki_ja") or mp[c].get("wiki_en")) for c in top]
df.to_csv(os.path.join(T, f"{ym}-trial-table.csv"))

print("== coverage (top 200)")
print(df[["has_ja", "has_anilist", "has_wiki"]].mean().round(3).to_string())
print("== non-null / zero counts")
for k in ("safebooru", "gelbooru", "pixiv", "nico"):
    if k in df:
        print(f"{k}: null={df[k].isna().sum()} zero={(df[k] == 0).sum()} median={df[k].median()}")
print("== Spearman rank correlation with danbooru")
print(df.drop(columns=["has_ja", "has_anilist", "has_wiki"]).corr(method="spearman")["danbooru"].round(3).to_string())
print("== adult share danbooru / gelbooru (median)")
print(round((df.danbooru_adult / df.danbooru).median(), 3),
      round((df.gelbooru_adult / df.gelbooru).median(), 3) if "gelbooru_adult" in df else "-")
print("== biggest danbooru-vs-pixiv rank gaps")
if "pixiv" in df:
    r = df[["danbooru", "pixiv"]].rank(ascending=False)
    gap = (r.danbooru - r.pixiv).sort_values()
    print(gap.head(5).to_string()); print(gap.tail(5).to_string())
changed = [(c, mp[c]["name_ja"], mp[c].get("pixiv_tag")) for c in top
           if mp[c].get("pixiv_tag") and mp[c]["pixiv_tag"] != mp[c]["name_ja"]]
print(f"== pixiv tag differs from first ja name: {len(changed)}", changed[:8])
