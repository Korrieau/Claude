#!/usr/bin/env python3
"""Drop postings that can never score well, before they reach the phone app (user decision 2026-12-12).

Rules (no private profile needed):
  far      work place in the Americas / Europe / other far regions, unless Korea-based or a Korea office
  native   a language other than Korean or English required at native level (the user is native in both)
  years    5+ years of experience required (min_years_months from the posting body; "preferred" lines are not counted)
Open postings that match are moved from pwa/data/jobs.json to pwa/data/pruned.json (kept, with the reason).
Closed postings stay untouched.

usage: python3 job-radar/tools/pwa_prune.py [--dry]
Also imported by tools/collect/actions_collect.py (is_far for candidates, prune() after each run).
"""
import json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
DATA = R / "pwa" / "data"
FAR_CC = {"US", "CA", "MX", "BR", "AR", "CL", "CO", "PE", "UK", "GB", "IE", "FR", "DE", "ES", "PT", "IT", "NL", "BE", "LU", "CH", "AT",
          "SE", "NO", "DK", "FI", "PL", "CZ", "HU", "RO", "GR", "UA", "IS", "EE", "LV", "LT", "TR", "AU", "NZ", "ZA", "AE", "SA"}
NEAR_CC = {"KR", "JP", "CN", "SG", "TW", "HK"}
FAR_LOC_RE = re.compile(r"미국|캐나다|멕시코|브라질|유럽|영국|런던|아일랜드|프랑스|파리|독일|베를린|뮌헨|네덜란드|암스테르담|벨기에|스위스|오스트리아|"
                        r"스페인|포르투갈|이탈리아|스웨덴|노르웨이|덴마크|핀란드|폴란드|체코|튀르키예|터키|USA|United States|Canada|Europe|London|"
                        r"Berlin|Munich|Amsterdam|Paris|Madrid|Stockholm|Istanbul|Los Angeles|San Francisco|Seattle|Irvine|New York|Austin", re.I)
KO_BASE_RE = re.compile(r"한국|서울|판교|Korea|Seoul|韩国|韓国")
YEARS_MAX = 60   # months


def is_far(j):
    t = " ".join(str(j.get(k) or "") for k in ("location", "title", "title_original"))
    if KO_BASE_RE.search(t):
        return False
    cc = j.get("country") or ""
    return cc in FAR_CC or (cc not in NEAR_CC and bool(FAR_LOC_RE.search(t)))


def native_other(j):
    for r in j.get("reqs") or []:
        ru = r.get("rule") or {}
        if r.get("kind") == "must" and ru.get("type") == "lang" and (ru.get("min") or "원어민") == "원어민":
            if not {"ko", "en"} & set(ru.get("any") or []):
                return True
    return False


def why(j):
    if is_far(j):
        return "far"
    if native_other(j):
        return "native"
    if (j.get("min_years_months") or 0) >= YEARS_MAX:
        return "years"
    return None


def prune(dry=False):
    f, pf = DATA / "jobs.json", DATA / "pruned.json"
    jobs = json.loads(f.read_text("utf-8"))
    pruned = json.loads(pf.read_text("utf-8")) if pf.exists() else []
    seen = {j["id"] for j in pruned}
    keep, count = [], {"far": 0, "native": 0, "years": 0}
    for j in jobs:
        w = None if j.get("closed") else why(j)
        if not w:
            keep.append(j); continue
        count[w] += 1
        if j["id"] not in seen:
            pruned.append({**j, "pruned": w})
    if not dry:
        f.write_text(json.dumps(keep, ensure_ascii=False, separators=(",", ":")), "utf-8")
        pf.write_text(json.dumps(pruned, ensure_ascii=False, separators=(",", ":")), "utf-8")
    return {**count, "kept": len(keep)}


if __name__ == "__main__":
    print(json.dumps(prune("--dry" in sys.argv)))
