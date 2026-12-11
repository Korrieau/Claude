"""Move postings that closed more than N days ago into collection jobs_archive (script only; never writes to the DB itself).

Usage: python3 job-radar/tools/collect/archive.py --export <db-export-dir> --out <dir> [--days 30] [--versions versions.json]

Reads <export>/jobs/*.json (single-doc postings). A posting counts as closed on:
  deadline_date, else the date inside `deadline` ("마감 (YYYY-MM-DD)" / "공고 내려감 (확인 YYYY-MM-DD)"), else `checked`.
Writes into --out:
  full/<id>.json   full copy  -> goes to jobs_archive/<id>
  stub/<id>.json   {archived:true, closed:true, id, company_id, title}  -> replaces jobs/<id>
  writes_N.json    batch files (12 postings = 24 writes each, under the 50-write batch limit) for ArtifactData batch
  list.txt         one line per posting
--versions: JSON {doc_id: version} read from the ArtifactData list result. The jobs/<id> write needs if_version
(existing docs are refused without it); without the file those writes have no if_version and must be completed first.
Order of use: send writes_N.json batches; jobs_archive is a new collection, so its entries need no version.
Postings inside jobpacks (pack items) are not touched.
"""
import argparse, glob, json, os, re, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(__file__))
from common import TODAY

ap = argparse.ArgumentParser()
ap.add_argument("--export", required=True); ap.add_argument("--out", default="archive"); ap.add_argument("--days", type=int, default=30)
ap.add_argument("--versions")
a = ap.parse_args()
cut = (date.fromisoformat(TODAY) - timedelta(days=a.days)).isoformat()
ver = json.load(open(a.versions)) if a.versions else {}
os.makedirs(f"{a.out}/full", exist_ok=True); os.makedirs(f"{a.out}/stub", exist_ok=True)
out = os.path.abspath(a.out)


def closed_on(j):
    d = j.get("deadline_date")
    if d:
        return d
    m = re.search(r"(\d{4}-\d{2}-\d{2})", j.get("deadline") or "")
    return m.group(1) if m else j.get("checked")


rows = []
for f in sorted(glob.glob(f"{a.export}/jobs/*.json")):
    jid = os.path.basename(f)[:-5]
    j = json.load(open(f)); j = j.get("data", j)
    if not j.get("closed") or j.get("archived"):
        continue
    d = closed_on(j)
    if d and d < cut:
        rows.append((jid, j, d))

for jid, j, d in rows:
    json.dump(j, open(f"{out}/full/{jid}.json", "w"), ensure_ascii=False)
    stub = {"archived": True, "closed": True, "id": jid, "company_id": j.get("company_id"),
            "title": j.get("title") or j.get("title_original")}
    json.dump(stub, open(f"{out}/stub/{jid}.json", "w"), ensure_ascii=False)

per = 12
for i in range(0, len(rows), per):
    w = []
    for jid, j, d in rows[i:i + per]:
        w.append({"op": "set", "collection": "jobs_archive", "doc_id": jid, "file_path": f"{out}/full/{jid}.json"})
        e = {"op": "set", "collection": "jobs", "doc_id": jid, "file_path": f"{out}/stub/{jid}.json"}
        if jid in ver:
            e["if_version"] = ver[jid]
        w.append(e)
    json.dump(w, open(f"{out}/writes_{i // per + 1}.json", "w"))
open(f"{out}/list.txt", "w").write("\n".join(f"{jid}\t{d}\t{j.get('company_id')}\t{(j.get('title') or j.get('title_original') or '')[:50]}" for jid, j, d in rows))
print(f"{len(rows)} closed before {cut} -> {out} ({(len(rows) + per - 1) // per} batch files, nothing written to the DB)")
