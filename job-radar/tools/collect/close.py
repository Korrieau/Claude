"""Find postings to close without opening each one (fast, no tokens).

Usage: python3 job-radar/tools/collect/close.py --export <db-export-dir> --listed <dir>/listed.json --out <dir>/close
Rules:
  1. deadline_date < today                       -> closed, deadline "마감 (YYYY-MM-DD)"
  2. source fully listed this run (GameJob full list, HRMOS orgs, and every source run.py marks "full" in listed.json: Greenhouse, Lever, Smilegate, GreetingHR, axol, HERP, jobcan, Wantedly, LEVEL-5) and the posting is
     no longer in that list                        -> closed, deadline "공고 내려감 (확인 YYYY-MM-DD)"
Writes one full single-doc JSON per closed posting into --out and prints batch files of 25
(writes_N.json) ready for ArtifactData batch. Only sources listed in full are used for rule 2.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import Index, TODAY

ap = argparse.ArgumentParser(); ap.add_argument("--export"); ap.add_argument("--listed"); ap.add_argument("--out", default="close")
a = ap.parse_args()
idx = Index(a.export)
L = json.load(open(a.listed))["listed"] if a.listed and os.path.exists(a.listed) else {}
gj = {k for k in L.get("gamejob", [])}
hr = set(L.get("hrmos", []))
FULL = json.load(open(a.listed)).get('full', {}) if a.listed and os.path.exists(a.listed) else {}
hr_orgs = {re.search(r"/pages/([^/]+)/", u).group(1) for u in hr if "/pages/" in u}
os.makedirs(a.out, exist_ok=True)
closed = []
for jid, j in idx.jobs.items():
    if j.get("closed"):
        continue
    why = None
    dd = j.get("deadline_date")
    if dd and dd < TODAY:
        why = f"마감 ({dd})"
    elif gj and jid.startswith("gj-") and jid not in gj:
        why = f"공고 내려감 (확인 {TODAY})"
    elif hr:
        u = (j.get("url") or "").rstrip("/")
        m = re.search(r"hrmos\.co/pages/([^/]+)/jobs/", u)
        if m and m.group(1) in hr_orgs and u not in hr:
            why = f"공고 내려감 (확인 {TODAY})"
    if not why and FULL and not jid.startswith("gj-"):
        u = (j.get("url") or "").rstrip("/")
        for f in FULL.values():
            if j.get("company_id") in f["cids"] and re.sub(r"^https?://([^/]+).*", r"\1", u) in f["hosts"] and u and u not in f["urls"] and not any(t in u for t in f["tokens"] if len(t) >= 5):
                why = f"공고 내려감 (확인 {TODAY})"; break
    if why:
        d = dict(j); d.pop("id", None); d.update(closed=True, deadline=why, checked=TODAY)
        json.dump(d, open(os.path.join(a.out, f"{jid}.json"), "w"), ensure_ascii=False)
        closed.append(jid)
out = os.path.abspath(a.out)
for i in range(0, len(closed), 25):
    w = [{"op": "set", "collection": "jobs", "doc_id": k, "file_path": f"{out}/{k}.json"} for k in closed[i:i + 25]]
    json.dump(w, open(os.path.join(out, f"writes_{i // 25 + 1}.json"), "w"))
print(f"{len(closed)} to close -> {out} ({(len(closed) + 24) // 25} batch files). Existing single docs need if_version: add it from the export before sending.")
