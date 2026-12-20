"""Collection progress gauge: reads the shared raw folder, writes progress.json, appends history.csv and renders progress.html.

Progress per site (fraction of the planned work that is saved in the shared folder):
  pixiv_ranking  share of the 144 months whose daily ranking was topped up past 100 (median day > 100 items)
  reddit         saved months over 16 subreddits x 144 months
  fourchan_a     step 1 (sample) months / 144 counts half, step 2 (exact counts) months / 144 the other half
  ehentai        months saved / 144 (collected newest first)
  dc             step 1 (gallery sizes) counts 10%, step 2 (monthly counts per gallery) 90%
  char_traits    characters looked up / 4,063 characters in the report
  nico           done (2026-12-20)
Status: done (100%), blocked (last line of logs/<site>.out starts with BLOCKED), running (shared files or log changed in the last 30 minutes), stopped otherwise.
ETA (KST): rate from the latest history row at least 10 minutes old with less progress, else since the first logged run.
  A stopped site's ETA assumes it resumes now at that rate.
usage: python collect_progress.py   (then: node progress_shot.js <out.png>)
"""
import csv
import glob
import json
import os
import statistics
import sys
from datetime import datetime, timedelta, timezone

RAW = "/mnt/project-files/char-popularity-raw"
OUT = "/mnt/project-files/char-popularity-progress"
KST = timezone(timedelta(hours=9))
NOW = datetime.now(timezone.utc)
M144 = 144


def load(p, default=None):
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def mtime(*paths):
    ts = [os.path.getmtime(p) for p in paths if os.path.exists(p)]
    return datetime.fromtimestamp(max(ts), timezone.utc) if ts else None


def pixiv():
    files = sorted(glob.glob(f"{RAW}/pixiv_ranking/*.json"))
    done = 0
    for f in files:
        d = load(f, {})
        if d and statistics.median(len(v) for v in d.values()) > 100:
            done += 1
    return done / M144, f"{done}/144개월 200위 보강", mtime(*files, f"{RAW}/logs/pixiv_ranking.json")


def reddit():
    subs = 16
    files = glob.glob(f"{RAW}/reddit_native/*.json")
    months = sum(len(load(f, {})) for f in files)
    return min(months / (subs * M144), 1), f"{len(files)}/{subs}개 서브레딧 진행, {months:,}/{subs * M144:,}개월", mtime(*files, f"{RAW}/logs/reddit.json")


def fourchan():
    files = glob.glob(f"{RAW}/fourchan/a.json") + glob.glob(f"{RAW}/fourchan/a_*.json")
    samp, cnt = set(), set()
    for f in files:
        a = load(f, {}) or {}
        samp |= set(a.get("sample", {}))
        cnt |= {m for m, v in a.get("count", {}).items() if v}
    s, c = len(samp), len(cnt)
    return (s + c) / (2 * M144), f"1단계 {s}/144, 2단계 {c}/144개월 (파일 {len(files)}개)", mtime(*files, f"{RAW}/logs/fourchan_a.json")


def ehentai():
    files = [f for f in glob.glob(f"{RAW}/ehentai/*.json") if not f.endswith("_cursor.json")]
    return len(files) / M144, f"{len(files)}/144개월", mtime(*glob.glob(f"{RAW}/ehentai/*.json"), f"{RAW}/logs/ehentai.json")


def dc():
    g = load(f"{RAW}/raw/dc_all_galleries.json", {}) or {}
    files = glob.glob(f"{RAW}/dc_all/*.json") + glob.glob(f"{RAW}/raw/dc_all/*.json")
    total = len(g) or 1
    done = sum(1 for f in files if (load(f, {}) or {}).get("monthly"))
    step1 = 1.0 if g else 0.0
    # step 2 covers galleries large enough to reach a monthly top 200; until the stop point is known, count against all
    return 0.1 * step1 + 0.9 * min(done / total, 1), f"1단계 갤러리 {len(g):,}개 확인, 2단계 {done:,}개 집계", mtime(f"{RAW}/raw/dc_all_galleries.json", *files)


def traits():
    d = load(f"{RAW}/char_traits.json", {}) or {}
    plan = 4063
    return min(len(d) / plan, 1), f"{len(d):,}/{plan:,}명 (Safebooru 1회 조회)", mtime(f"{RAW}/char_traits.json", f"{RAW}/logs/char_traits.json")


def first_start(key):
    log = load(f"{RAW}/logs/{key}.json", {}) or {}
    runs = [r for r in log.get("runs", []) if "--smoke" not in r.get("argv", [])]
    return datetime.fromisoformat(runs[0]["started"].replace("Z", "+00:00")) if runs else None


SITES = [("pixiv_ranking", "Pixiv 랭킹 보강", pixiv), ("reddit", "레딧 보강", reddit), ("fourchan_a", "4chan /a/", fourchan),
         ("ehentai", "e-hentai", ehentai),
         ("char_traits", "캐릭터 속성", traits),
         ("nico", "니코니코 보강", lambda: (1.0, "144/144개월", None))]


def main():
    os.makedirs(OUT, exist_ok=True)
    hist_p = f"{OUT}/history.csv"
    hist = list(csv.DictReader(open(hist_p))) if os.path.exists(hist_p) else []
    rows = []
    for key, name, fn in SITES:
        frac, detail, last = fn()
        frac = round(frac, 4)
        if frac >= 1:
            status = "done"
        elif last and NOW - last < timedelta(minutes=30):
            status = "running"
        else:
            status = "stopped"
        outp = f"{RAW}/logs/{key}.out"
        if status != "done" and os.path.exists(outp):
            tail = [l for l in open(outp, encoding="utf-8", errors="ignore").read().splitlines() if l.strip()][-1:]
            if tail and tail[0].startswith("BLOCKED"):
                status = "blocked"
        eta = None
        rate = None
        prev = [h for h in hist if h["site"] == key and float(h["frac"]) < frac
                and (NOW - datetime.fromisoformat(h["t"])).total_seconds() >= 600]
        if prev:  # rate from the latest earlier snapshot with less progress
            p = prev[-1]
            rate = (frac - float(p["frac"])) / (NOW - datetime.fromisoformat(p["t"])).total_seconds()
        elif frac > 0 and first_start(key):  # no usable history yet: rate since the first real run
            rate = frac / max((NOW - first_start(key)).total_seconds(), 1)
        if key == "char_traits" and not rate:  # planned pace before any history: about 2 requests of 1 s per character
            rate = 1 / (4063 * 2.0)
            status = "running" if status == "stopped" else status
        if status != "done" and rate and rate > 0:
            eta = (NOW + timedelta(seconds=(1 - frac) / rate)).astimezone(KST).strftime("%m-%d %H:%M")
            if status in ("stopped", "blocked"):
                eta += " (재개 시)"
        log = load(f"{RAW}/logs/{key}.json", {}) or {}
        errs = [e for e in log.get("events", []) if e.get("t") and NOW - datetime.fromisoformat(e["t"].replace("Z", "+00:00")) < timedelta(hours=2)]
        if errs:
            e = errs[-1]
            detail += f" · 최근 2시간 오류 {len(errs)}건 (마지막 {e.get('kind')} {datetime.fromisoformat(e['t'].replace('Z', '+00:00')).astimezone(KST):%H:%M})"
        rows.append(dict(site=key, name=name, frac=frac, detail=detail, status=status, eta=eta,
                         last=last.astimezone(KST).strftime("%m-%d %H:%M") if last else None))
    with open(hist_p, "a", newline="") as fh:
        w = csv.writer(fh)
        if not hist:
            w.writerow(["t", "site", "frac", "status"])
        for r in rows:
            w.writerow([NOW.isoformat(timespec="seconds"), r["site"], r["frac"], r["status"]])
    res = dict(t=NOW.astimezone(KST).strftime("%Y-%m-%d %H:%M KST"), sites=rows)
    json.dump(res, open(f"{OUT}/progress.json", "w"), ensure_ascii=False, indent=1)
    open(f"{OUT}/progress.html", "w").write(html(res))
    for r in rows:
        print(f'{r["name"]}\t{r["frac"] * 100:.1f}%\t{r["status"]}\t{r["eta"] or "-"}\t{r["detail"]}')


def html(res):
    ST = {"done": ("완료", "#35ed7e"), "running": ("수집 중", "#7c86f6"), "stopped": ("멈춤", "#ec48bd"), "blocked": ("차단됨", "#ec48bd")}
    bars = []
    for r in res["sites"]:
        lab, col = ST[r["status"]]
        eta = "완료" if r["status"] == "done" else (f"예상 완료 {r['eta']}" if r["eta"] else "아직 진척 없음, 시작 후 계산")
        bars.append(f'''<div class="row"><div class="nm">{r["name"]}<small>{r["detail"]}</small></div>
<div class="g"><i style="width:{r["frac"] * 100:.1f}%;background:{col}"></i></div>
<div class="pc">{r["frac"] * 100:.1f}%</div><div class="st" style="color:{col}">{lab}<small>{eta}</small></div></div>''')
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
body{{margin:0;background:#0a0d3a;font-family:"Noto Sans KR","Apple SD Gothic Neo",sans-serif;color:#fff}}
.w{{width:960px;padding:28px 32px;box-sizing:border-box}}h1{{font-size:22px;margin:0 0 4px}}.t{{color:#a9add6;font-size:13px;margin-bottom:20px}}
.row{{display:grid;grid-template-columns:260px 1fr 70px 150px;gap:16px;align-items:center;padding:12px 0;border-top:1px solid rgba(255,255,255,.08)}}
.nm{{font-size:15px;font-weight:700}}.nm small,.st small{{display:block;font-weight:400;color:#a9add6;font-size:12px;margin-top:3px}}
.g{{height:16px;border-radius:8px;background:#262c63;overflow:hidden}}.g i{{display:block;height:100%;border-radius:8px}}
.pc{{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}}.st{{font-size:14px;font-weight:700}}
</style></head><body><div class="w"><h1>데이터 수집 현황</h1><div class="t">{res["t"]} 기준 · 공유 폴더에 저장된 양</div>{"".join(bars)}</div></body></html>'''


if __name__ == "__main__":
    sys.exit(main())
