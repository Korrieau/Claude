#!/usr/bin/env python3
"""Posting bodies for the phone app: job-radar/pwa/data/body/<job id>.json, loaded when a posting is opened.

usage: python3 job-radar/tools/pwa_bodies.py [--bodypacks DIR] [--trpacks DIR] [--ids a,b,c] [--force] [--no-fetch] [--no-mt]
  - text: app DB bodypacks (full raw) > existing body file > fetched from the site
          (GameJob/JobKorea/Saramin iframe, Greenhouse API, other sites through a browser: tools/collect/pw.js page)
  - images: GameJob/JobKorea/Saramin postings whose body is (partly) images -> original image URLs
  - Korean: Claude translations from trpacks (summary/duties/quals/prefs) when present; the original text
            and the lists are machine-translated (free Google endpoint, no key) when the posting is not Korean
Only open postings in pwa/data/jobs.json. Public data only (posting text), nothing personal.
file: {raw, raw_ko?, duties?, quals?, prefs?, tr?:{summary,duties,quals,prefs}, images?, lang, at}
"""
import argparse, concurrent.futures as cf, datetime, glob, html, json, os, re, subprocess, sys, time
from pathlib import Path

R = Path(__file__).resolve().parent.parent
DATA = R / "pwa" / "data"
OUT = Path(os.environ.get("JR_BODY_OUT") or DATA / "body")  # JR_BODY_OUT: build somewhere else, copy in later
COLLECT = R / "tools" / "collect"
RAW_MAX = 12000
KO = re.compile(r"[가-힣]")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
SKIP_IMG = re.compile(r"icon|logo|btn|button|blank|spacer|banner_|/common/|\.gif($|\?)|facebook|kakao|naver\.com/static|sns_", re.I)


def items(d):
    out = {}
    for f in sorted(glob.glob(os.path.join(d, "*.json"))):
        x = json.load(open(f))
        out.update((x.get("data", x) if isinstance(x.get("data"), dict) else x).get("items") or {})
    return out


def text_of(h):
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", h or "")
    h = re.sub(r"(?i)<br\s*/?>|</(p|div|li|tr|h\d)>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t ]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def get(url, **kw):
    import requests
    for i in range(2):
        try:
            r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=25, **kw)
            if r.ok:
                return r.text
        except Exception:
            time.sleep(1)
    return ""


def imgs_of(h, base):
    out = []
    for s in re.findall(r'<img[^>]+src=["\']([^"\']+)', h or "", re.I):
        s = html.unescape(s.strip())
        if s.startswith("//"):
            s = "https:" + s
        elif s.startswith("/"):
            s = base + s
        if s.startswith("http") and not SKIP_IMG.search(s) and s not in out:
            out.append(s)
    return out[:12]


def fetch_kr(j):
    """GameJob / JobKorea / Saramin: the posting body is an iframe page (text and/or images)."""
    u = j.get("url") or ""
    if "gamejob.co.kr" in u and (m := re.search(r"GI_No=(\d+)", u)):
        h = get(f"https://www.gamejob.co.kr/Recruit/GI_Read_Comt_Ifrm?Gno={m.group(1)}", headers={"Referer": u})
        return text_of(h), imgs_of(h, "https://www.gamejob.co.kr")
    if "jobkorea.co.kr" in u and (m := re.search(r"GI_Read/(\d+)", u)):
        h = get(f"https://www.jobkorea.co.kr/Recruit/GI_Read_Comt_Ifrm?Gno={m.group(1)}", headers={"Referer": u})
        return text_of(h), imgs_of(h, "https://www.jobkorea.co.kr")
    if "saramin.co.kr" in u and (m := re.search(r"rec_idx=(\d+)", u)):
        h = get(f"https://www.saramin.co.kr/zf_user/jobs/relay/view-detail?rec_idx={m.group(1)}&rec_seq=0", headers={"Referer": u})
        return text_of(h), imgs_of(h, "https://www.saramin.co.kr")
    return None


def fetch_gh(j):
    u = j.get("url") or ""
    m = re.search(r"greenhouse\.io/([a-z0-9_-]+)/jobs/(\d+)", u) or re.search(r"gh_jid=(\d+)", u)
    if not m:
        return None
    if m.re.pattern.startswith("gh_jid"):
        board = {"riotgames": "riotgames", "roblox": "roblox", "epicgames": "epicgames", "viz": "vizmedia", "bandainamco": "bandainamco"}
        b = next((v for k, v in board.items() if k in u), None)
        if not b:
            return None
        jid = m.group(1)
    else:
        b, jid = m.group(1), m.group(2)
    try:
        d = json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs/{jid}") or "{}")
    except Exception:
        return None
    return (text_of(html.unescape(d.get("content") or "")), []) if d.get("content") else None


def fetch_pages(urls):
    """other sites: rendered page text through the collector's browser (pw.js page), 15 urls per browser"""
    res = {}
    chunks = [urls[i:i + 15] for i in range(0, len(urls), 15)]
    def run(ch):
        try:
            r = subprocess.run(["node", str(COLLECT / "pw.js"), "page", *ch], capture_output=True, text=True, timeout=1200)
            return json.loads(r.stdout or "[]")
        except Exception:
            return []
    with cf.ThreadPoolExecutor(4) as ex:
        for got in ex.map(run, chunks):
            for x in got:
                t = (x.get("text") or "").strip()
                if len(t) > 200:
                    res[x["url"]] = t
    return res


BODY_START = re.compile(r"^(?:포지션 상세|상세 ?내용|모집 ?요강|主要业务|职位描述|岗位职责|工作职责|Job Description|About the [Rr]ole|What [Yy]ou'?ll [Dd]o|募集要項|仕事内容|業務内容|職務内容|【業務内容】|【職務内容】)\s*$", re.M)


def clean(t):
    """page text: drop zero-width chars and the site menu above the posting body"""
    t = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", t or "").replace("\r", "")
    m = BODY_START.search(t)
    if m and m.start() < len(t) * 0.5:
        t = t[m.start():]
    return re.sub(r"\n{3,}", "\n\n", t).strip()


MT_EP = [("https://translate.googleapis.com/translate_a/single", {"client": "gtx", "sl": "auto", "tl": "ko", "dt": "t"}),
         ("https://clients5.google.com/translate_a/t", {"client": "dict-chrome-ex", "sl": "auto", "tl": "ko"})]
_mt_i = [0]


def _mt_call(chunk):
    """one chunk through the free endpoints; on 429 switch endpoint, then back off"""
    import requests
    for attempt in range(6):
        url, params = MT_EP[_mt_i[0] % len(MT_EP)]
        try:
            r = requests.post(url, params=params, data={"q": chunk}, timeout=25)
            if r.status_code == 429:
                _mt_i[0] += 1
                time.sleep(2 if attempt < 2 else 30)
                continue
            r.raise_for_status()
            d = r.json()
            time.sleep(0.25)
            if "clients5" in url:  # [[translated, lang]] or [translated]
                x = d[0]
                return x[0] if isinstance(x, list) else x
            return "".join(x[0] for x in d[0] if x and x[0])
        except Exception:
            time.sleep(3)
    return None


def mt(text):
    """free Google MT, ~1800-char chunks on line boundaries; returns '' when it fails"""
    if not (text or "").strip():
        return ""
    parts, buf = [], ""
    for line in text.split("\n"):
        if len(buf) + len(line) + 1 > 1800:
            parts.append(buf); buf = ""
        buf += line[:1800] + "\n"
    parts.append(buf)
    out = []
    for p in parts:
        if not p.strip():
            continue
        x = _mt_call(p)
        if x is None:
            return ""
        out.append(x)
    return fix_ko("\n".join(s.strip("\n") for s in out).strip())


# MT slips in recruiting phrases: "非母语者TOPIK 5级" means non-native speakers need TOPIK 5, not "non-native wanted"
FIXES = [(re.compile(r"\(TOPIK ?(\d)급 ?이상, ?비원어민\)"), r"(비원어민은 TOPIK \1급 이상)"),
         (re.compile(r"비원어민(?:의 경우)? ?TOPIK ?(\d)급"), r"비원어민은 TOPIK \1급"),
         # glossary: industry terms the free MT gets wrong or spells inconsistently
         (re.compile(r"2차원(?= ?(게임|IP|문화|장르|콘텐츠|유저|시장|분야|애니))"), "서브컬처"), (re.compile(r"이차원(?= ?(게임|IP|문화|장르|콘텐츠))"), "서브컬처"),
         (re.compile(r"비즈니스 ?PM"), "사업PM"), (re.compile(r"비즈니스 개발(?! ?\()"), "사업개발(BD)"),
         (re.compile(r"라이브 방송 운영(?= ?(게임|버전))"), "라이브 서비스 운영"), (re.compile(r"상업화"), "수익화(BM)"),
         (re.compile(r"플레이어 커뮤니티"), "유저 커뮤니티")]


def fix_ko(t):
    for rx, rep in FIXES:
        t = rx.sub(rep, t)
    return t


def translate_missing(limit=None):
    """fill raw_ko / tr in existing files of foreign postings that were written without a translation"""
    n = 0
    for f in sorted(OUT.glob("*.json")):
        d = json.loads(f.read_text("utf-8"))
        if d.get("lang") == "ko" or d.get("raw_ko") or not d.get("raw"):
            continue
        rk, fails = mt(d["raw"]), 0
        while not rk and fails < 6:  # rate limited: wait and try again before giving up
            fails += 1; time.sleep(90 * fails); rk = mt(d["raw"])
        if not rk:
            print("MT unavailable, stopped after", n, file=sys.stderr); break
        d["raw_ko"] = rk
        if not d.get("tr"):
            tr = {}
            for k in ("duties", "quals", "prefs"):
                if d.get(k):
                    x = mt("\n".join(map(str, d[k])))
                    if x:
                        tr[k] = [s for s in x.split("\n") if s.strip()]
            if tr:
                d["tr"] = tr
        f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8")
        n += 1
        if limit and n >= limit:
            break
    print("translated", n, file=sys.stderr)


def build_titles():
    """data/titles_ko.json {id: Korean title} for open postings whose title is not Korean; one MT call per ~40 titles"""
    f = DATA / "titles_ko.json"
    have = json.loads(f.read_text("utf-8")) if f.exists() else {}
    jobs = json.loads((DATA / "jobs.json").read_text("utf-8"))
    ids = {j["id"] for j in jobs}
    need = [j for j in jobs if not j.get("closed") and j["id"] not in have and len(re.findall("[가-힣]", j.get("title") or "")) < 2]
    for i in range(0, len(need), 40):
        grp = need[i:i + 40]
        out = mt("\n".join((j["title"] or "").replace("\n", " ") for j in grp)).split("\n")
        if len(out) == len(grp):
            for j, t in zip(grp, out):
                if t.strip():
                    have[j["id"]] = t.strip()
    # batch MT sometimes leaves a line in English: retry those one by one (short acronyms like IPX/APM stay as they are)
    titles = {j["id"]: j.get("title") or "" for j in jobs}
    for k in [k for k, v in have.items() if len(re.findall("[가-힣]", v)) < 2 and len(titles.get(k, "")) > 6]:
        t = mt(titles[k])
        if len(re.findall("[가-힣]", t)) >= 2:
            have[k] = t.strip()
    have = {k: v for k, v in have.items() if k in ids}
    f.write_text(json.dumps(have, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print("titles", len(have), "new", len(need), file=sys.stderr)


def ocr_images(ids=None):
    """image-only postings: OCR the first images, keep them, store the text as raw (+ Korean translation)"""
    import shutil, tempfile, hashlib
    if not shutil.which("tesseract"):
        print("tesseract not installed: skip OCR", file=sys.stderr); return
    done = 0
    for f in sorted(OUT.glob("*.json")):
        if ids and f.stem not in ids:
            continue
        d = json.loads(f.read_text("utf-8"))
        if d.get("ocr_done") or not d.get("images") or len((d.get("raw") or "").strip()) >= 300:
            continue
        texts = []
        with tempfile.TemporaryDirectory() as td:
            for u in d["images"][:4]:
                img = os.path.join(td, hashlib.md5(u.encode()).hexdigest())
                subprocess.run(["curl", "-sL", "-m", "30", "-A", "Mozilla/5.0", "-o", img, u])
                if not os.path.exists(img) or os.path.getsize(img) < 2000:
                    continue
                r = subprocess.run(["tesseract", img, "-", "-l", "kor+jpn+chi_sim+eng", "--psm", "4"], capture_output=True, text=True, timeout=180)
                t = "\n".join(l.strip() for l in r.stdout.splitlines() if len(l.strip()) > 1)
                if t:
                    texts.append(t)
        txt = clean("\n".join(texts)) if texts else ""
        d["ocr_done"] = True
        if len(txt) >= 60:
            d["raw"] = ((d.get("raw") or "").strip() + "\n" + txt).strip()[:12000]; d["ocr"] = True
            d["lang"] = "ko" if is_ko(d["raw"]) else "xx"
            if d["lang"] != "ko":
                rk = mt(d["raw"])
                if rk:
                    d["raw_ko"] = rk
            done += 1
        f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print("ocr", done, file=sys.stderr)


def is_ko(t):
    t = (t or "")[:1500]
    return len(KO.findall(t)) > max(30, len(t) * 0.15)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--bodypacks"); a.add_argument("--trpacks"); a.add_argument("--ids"); a.add_argument("--force", action="store_true")
    a.add_argument("--no-fetch", action="store_true"); a.add_argument("--no-mt", action="store_true")
    a.add_argument("--translate-missing", action="store_true", help="only add translations to existing files")
    a.add_argument("--titles", action="store_true", help="only build data/titles_ko.json (Korean titles for non-Korean postings)")
    a.add_argument("--ocr", action="store_true", help="read the text of image-only postings with tesseract (kor+jpn+chi_sim+eng), then translate")
    a = a.parse_args()
    if a.ocr:
        return ocr_images(set(a.ids.split(",")) if a.ids else None)
    if a.titles:
        return build_titles()
    if a.translate_missing:
        return translate_missing()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [j for j in json.loads((DATA / "jobs.json").read_text("utf-8")) if not j.get("closed")]
    if a.ids:
        want = set(a.ids.split(","))
        jobs = [j for j in jobs if j["id"] in want]
    B = items(a.bodypacks) if a.bodypacks else {}
    T = items(a.trpacks) if a.trpacks else {}
    if not a.ids:  # drop files of postings that left jobs.json
        keep = {j["id"] for j in json.loads((DATA / "jobs.json").read_text("utf-8"))}
        for f in OUT.glob("*.json"):
            if f.stem not in keep:
                f.unlink()
    todo = [j for j in jobs if a.force or not (OUT / f"{j['id']}.json").exists()]
    print("open", len(jobs), "to build", len(todo), file=sys.stderr)
    docs = {}
    for j in todo:
        b = B.get(j["id"]) or {}
        raw = b.get("raw") or (j.get("raw") if len(j.get("raw") or "") > 600 else "") or ""
        docs[j["id"]] = {"raw": raw, "duties": b.get("duties") or j.get("duties") or [], "quals": b.get("quals") or j.get("quals") or [],
                         "prefs": b.get("prefs") or j.get("prefs") or [], "images": [], "ocr": bool(b.get("ocr"))}
    if not a.no_fetch:
        kr = [j for j in todo if re.search(r"gamejob|jobkorea|saramin", j.get("url") or "")]
        with cf.ThreadPoolExecutor(6) as ex:
            for j, r in zip(kr, ex.map(fetch_kr, kr)):
                if r:
                    t, im = r
                    d = docs[j["id"]]
                    if len(t) > len(d["raw"]):
                        d["raw"] = t
                    d["images"] = im
        gh = [j for j in todo if not docs[j["id"]]["raw"] and re.search(r"greenhouse|gh_jid", j.get("url") or "")]
        with cf.ThreadPoolExecutor(6) as ex:
            for j, r in zip(gh, ex.map(fetch_gh, gh)):
                if r:
                    docs[j["id"]]["raw"] = r[0]
        rest = [j for j in todo if not docs[j["id"]]["raw"] and (j.get("url") or "").startswith("http")]
        if rest:
            got = fetch_pages([j["url"] for j in rest])
            for j in rest:
                if got.get(j["url"]):
                    docs[j["id"]]["raw"] = got[j["url"]]
    # fall back to the stored excerpt
    for j in todo:
        d = docs[j["id"]]
        if not d["raw"]:
            d["raw"] = j.get("raw") or (j.get("bx") or {}).get("raw") or ""

    def finish(j):
        d = docs[j["id"]]
        d["raw"] = clean(d["raw"])[:RAW_MAX]
        ko = is_ko(d["raw"]) if len(d["raw"]) > 150 else is_ko(d["raw"] + " " + " ".join(map(str, d["duties"] + d["quals"])))
        out = {"raw": d["raw"], "lang": "ko" if ko else "xx", "at": datetime.date.today().isoformat()}
        for k in ("duties", "quals", "prefs"):
            if d[k]:
                out[k] = [str(x)[:400] for x in d[k][:30]]
        if d["images"]:
            out["images"] = d["images"]
        if d["ocr"]:
            out["ocr"] = True
        t = T.get(j["id"])
        if t:
            out["tr"] = {k: t[k] for k in ("summary", "duties", "quals", "prefs") if t.get(k)}
        if not ko and not a.no_mt:
            rk = mt(d["raw"])
            if rk:
                out["raw_ko"] = rk
            if not t:
                tr = {}
                for k in ("duties", "quals", "prefs"):
                    if out.get(k):
                        x = mt("\n".join(out[k]))
                        if x:
                            tr[k] = [s for s in x.split("\n") if s.strip()]
                if tr:
                    out["tr"] = tr
        (OUT / f"{j['id']}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), "utf-8")
        return out
    n = {"ko": 0, "translated": 0, "images": 0, "empty": 0}
    with cf.ThreadPoolExecutor(2) as ex:
        for o in ex.map(finish, todo):
            n["ko" if o["lang"] == "ko" else "translated"] += 1
            n["images"] += bool(o.get("images"))
            n["empty"] += not o["raw"]
    print(json.dumps(n), file=sys.stderr)


if __name__ == "__main__":
    main()
