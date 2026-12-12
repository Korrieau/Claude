"""More curl collectors (no browser). Same candidate shape as sources.py.
Every function returns a list; run.py wraps each in try/except. Pages are fetched once, retried once on empty."""
import json, re, html
from urllib.parse import quote
from common import curl, html_text, KO_RE


def _get(url, **kw):
    return curl(url, **kw) or curl(url, **kw)  # one retry


def _c(src, cid, company, title, url, country, key=None, raw="", **extra):
    d = {"src": src, "company_id": cid, "company": company, "title_original": re.sub(r"\s+", " ", html.unescape(title or "")).strip(),
         "url": url, "key": key or url, "country": country, "raw": (raw or "")[:3000]}
    d["ko"] = bool(KO_RE.search(d["title_original"] + " " + d["raw"]))
    if extra:
        d["extra"] = extra
    return d


GH = {"crunchyroll": ("crunchyroll", "Crunchyroll", "US"), "ncamerica": ("ncamerica", "NC America", "US"),
      "neteasegames": ("netease", "NetEase Games", "US"), "vizmedia": ("viz", "VIZ Media", "US"),
      "bandainamco": ("c-bnea", "Bandai Namco Entertainment America", "US"),
      # added 2026-12-12: companies already in the DB whose postings had been collected by hand only
      "riotgames": ("riotgames", "라이엇 게임즈 (Riot Games)", "US"), "scopely": ("scopely", "스코플리 (Scopely)", "US"),
      "hasbro": ("hasbro", "해즈브로 (Hasbro)", "US"), "2k": ("2k", "2K Games", "US"), "krafton": ("krafton", "크래프톤", "KR"),
      "epicgames": ("epicgames", "에픽게임즈 (Epic Games)", "US"), "roblox": ("roblox", "로블록스 (Roblox)", "US"),
      "bungie": ("bungie", "번지 (Bungie)", "US"), "twitch": ("twitch", "트위치 (Twitch)", "US")}
# multinational boards: country from the posting's location, the board default otherwise
PLACE_CC = [(r"Seoul|Korea|서울|판교|Pangyo|Seongnam", "KR"), (r"Tokyo|Japan|Osaka|東京|日本", "JP"), (r"Shanghai|Beijing|Shenzhen|Guangzhou|Hangzhou|China|中国", "CN"),
            (r"Singapore", "SG"), (r"Taipei|Taiwan", "TW"), (r"Hong Kong", "HK"), (r"London|United Kingdom|\bUK\b|Guildford|Brighton|Leamington", "UK"),
            (r"Dublin|Ireland", "IE"), (r"Berlin|Germany|Hamburg|Munich", "DE"), (r"Paris|France", "FR"), (r"Canada|Vancouver|Toronto|Montreal", "CA"),
            (r"Barcelona|Madrid|Spain", "ES"), (r"Mexico", "MX"), (r"Brazil|São Paulo", "BR"), (r"India|Bangalore|Bengaluru", "IN")]


def place_cc(place, default):
    for rx, cc in PLACE_CC:
        if re.search(rx, place or "", re.I):
            return cc
    return default


def greenhouse(boards=None):
    out = []
    for b in boards or GH:
        cid, name, cc = GH[b]
        d = json.loads(_get(f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs?content=true") or "{}")
        for j in d.get("jobs", []):
            place = (j.get("location") or {}).get("name")
            out.append(_c("Greenhouse", cid, name, j["title"], j["absolute_url"], place_cc(place, cc), key=str(j["id"]),
                          raw=html_text(html.unescape(j.get("content") or "")), place=place))
    return out


def lever_neowiz():
    out = []
    for j in json.loads(_get("https://api.lever.co/v0/postings/neowiz?mode=json") or "[]"):
        out.append(_c("Lever", "neowiz", "네오위즈", j["text"], j["hostedUrl"], "KR", key=j["id"], raw=j.get("descriptionPlain")))
    return out


def shiftup():
    h = _get("https://shiftup.co.kr/recruit/recruit.php?searchkey=&category=0", timeout=60)
    out = []
    for i, blk in enumerate(h.split('<div class="recruit_list">')[1:]):
        if "status end" in blk[:600]:
            continue
        m = re.search(r"<h4>(.*?)</h4>", blk, re.S)
        if not m:
            continue
        t = html_text(m.group(1))
        meta = " / ".join(html_text(x) for x in re.findall(r"<li>(.*?)</li>", blk.split("recruit_desc")[0], re.S))
        raw = html_text(blk.split("recruit_desc", 1)[-1])
        out.append(_c("ShiftUp", "shiftup", "시프트업", t, "https://shiftup.co.kr/recruit/recruit.php", "KR",
                      key="shiftup:" + t, raw=meta + "\n" + raw))
    return out


def smilegate():
    out, seen = [], set()
    for pg in range(1, 6):
        d = json.loads(_get("https://careers.smilegate.com/api/apply/announce/guest") if False else
                       curl("https://careers.smilegate.com/api/apply/announce/guest", data={"pageIndex": pg, "pageSize": 50},
                            headers={"Referer": "https://careers.smilegate.com/apply/announce"}) or "{}")
        L = d.get("announce") or []
        for x in L:
            s = str(x["announceSeq"])
            if s in seen:
                continue
            seen.add(s)
            out.append(_c("Smilegate", "smilegate", x.get("companyNm") or "스마일게이트", x["title"],
                          f"https://careers.smilegate.com/apply/announce/view?seq={s}", "KR", key=f"sg-{s}",
                          raw=f"{x.get('jobMainNm','')} {x.get('jobDtlNm','')} {x.get('careerTypeNm','')} {x.get('hireTypeNm','')} ~{x.get('endDate','')}",
                          deadline=x.get("endDate")))
        if len(L) < 50:
            break
    return out


GREETING = {"recruit.kakaogames.com": ("kakaogames", "카카오게임즈"), "antstudio.career.greetinghr.com": ("c-3b5f695d", "더앤트"),
            "epidgames.career.greetinghr.com": ("epid", "에피드게임즈")}


def greeting():
    out = []
    for host, (cid, name) in GREETING.items():
        h = _get(f"https://{host}/ko/")
        m = re.search(r'__NEXT_DATA__[^>]*>(.*?)</script>', h, re.S)
        if not m:
            continue
        for q in json.loads(m.group(1))["props"]["pageProps"].get("dehydratedState", {}).get("queries", []):
            if q["queryKey"] == ["openings"]:
                for o in q["state"]["data"] or []:
                    if not o.get("deploy", True):
                        continue
                    out.append(_c("GreetingHR", cid, name, o["title"], f"https://{host}/ko/o/{o['openingId']}", "KR",
                                  key=f"gh-{o['openingId']}", deadline=(o.get("dueDate") or "")[:10]))
    return out


def saramin(queries=("스마일게이트", "카카오게임즈", "반다이남코", "세가퍼블리싱", "코에이테크모", "스퀘어에닉스", "닌텐도", "소니인터랙티브", "애니메이트", "대원미디어", "학산문화사", "굿스마일", "무빅", "애니플렉스", "펄어비스", "컴투스", "데브시스터즈", "코그노스피어", "그리프라인", "엘리멘타", "페이퍼게임즈", "넷이즈", "요스타", "쿠로게임즈", "빌리빌리", "릴리스게임즈", "퍼펙트월드", "37게임즈", "하오플레이", "클로버게임즈", "블루포치", "서브컬처 게임 사업", "게임 일본어", "게임 중국어", "게임 현지화", "게임 퍼블리싱 PM", "게임 운영 CM")):
    out, seen = [], set()
    for q in queries:
        h = _get(f"https://www.saramin.co.kr/zf_user/search/recruit?searchword={quote(q)}&recruitPageCount=100")
        for blk in h.split('class="item_recruit"')[1:]:
            m = re.search(r'rec_idx=(\d+)', blk)
            t = re.search(r'class="job_tit">.*?title="([^"]*)"', blk, re.S)
            if not m or not t or m.group(1) in seen:
                continue
            seen.add(m.group(1))
            co = re.search(r'class="corp_name">.*?<a[^>]*>(.*?)</a>', blk, re.S)
            cond = " ".join(html_text(x) for x in re.findall(r'<span>(.*?)</span>', blk.split('job_condition')[-1][:800], re.S))
            out.append(_c("Saramin", None, html_text(co.group(1)) if co else "", t.group(1),
                          f"https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx={m.group(1)}", "KR", key=f"sr-{m.group(1)}", raw=cond))
    return out


def green_japan(queries=("ゲーム 海外", "ゲーム プロデューサー", "ゲーム 運営", "ゲーム マーケティング", "ゲーム ローカライズ", "IP ライセンス"), pages=2):
    out, seen, cos = [], set(), {}
    for q in queries:
        for pg in range(1, pages + 1):
            h = _get(f"https://www.green-japan.com/search?keyword={quote(q)}&page={pg}")
            cos.update(green_companies(h))
            for m in re.finditer(r'"jobOfferUrl":"(/company/\d+/job/(\d+))","labelName":"([^"]*)".*?"title":"([^"]*)"', h):
                if m.group(2) in seen:
                    continue
                seen.add(m.group(2))
                t = (m.group(4) + " " + m.group(3)).strip()
                out.append(_c("GreenJP", None, "", t, "https://www.green-japan.com" + m.group(1), "JP", key=f"grj-{m.group(2)}"))
    for c in out:  # company name from the search payload ("company":{"id":..,"name":..})
        cm = re.search(r"/company/(\d+)/", c["url"])
        if cm and cos.get(cm.group(1)):
            c["company"] = c["ctx"] = cos[cm.group(1)]
    return out


def green_companies(h):
    return {m.group(1): re.sub(r"^株式会社\s*|\s*株式会社$", "", html.unescape(m.group(2))).strip()
            for m in re.finditer(r'"company":\{"id":(\d+),"name":"([^"]*)"', h or "")}


def levelinfinite():
    h = _get("https://www.levelinfinite.com/careers/", timeout=60)
    out = []
    for blk in re.split(r'class="career-item"', h)[1:]:
        t = re.search(r'class="lg-body">(.*?)</div>', blk, re.S)
        c = re.search(r'class="mn-body">(.*?)</div>', blk, re.S)
        if t:
            tt = html_text(t.group(1))
            out.append(_c("LevelInfinite", "levelinfinite", "레벨 인피니트", tt, "https://www.levelinfinite.com/careers/", "CN",
                          key="li:" + tt, raw=html_text(c.group(1)) if c else ""))
    return out


def level5():
    h = _get("https://www.level5.co.jp/recruit/")
    out, seen = [], set()
    for m in re.finditer(r'href="(/recruit/[^"#]+?)"[^>]*>(.*?)</a>', h, re.S):
        u, t = m.group(1), html_text(m.group(2)).split("\n")[0]
        if u.rstrip("/") == "/recruit" or u in seen or len(t) < 4:
            continue
        seen.add(u)
        out.append(_c("Level5", "c-level5", "레벨5 (LEVEL-5)", t, "https://www.level5.co.jp" + u, "JP"))
    return out


def atlus():
    h = _get("https://atlus-recruit.snar.jp/index.aspx?id=OxnbAIS-2P8", timeout=60)
    out = []
    for m in re.finditer(r'<h3 class="tit">\s*<a[^>]*>(.*?)</a>\s*</h3>\s*<p>(.*?)</p>', h, re.S):
        t = html_text(m.group(1))
        out.append(_c("Atlus", "c-a6eb0891", "아틀라스 (ATLUS)", t, "https://atlus-recruit.snar.jp/index.aspx?id=OxnbAIS-2P8", "JP",
                      key="atlus:" + t, raw=html_text(m.group(2))))
    return out


def axol():
    cfg = [("bx", "toho", "toho", "東宝 (TOHO animation)", "/public/job/list", "/public/job/detail/"),
           ("hy", "sonymusic", "sonymusic", "소니뮤직 그룹", "/job/list", "/job/detail/"),
           ("jn", "kadokawa", "kadokawa", "KADOKAWA", "/job/list", "/job/detail/")]
    out = []
    for x, slug, cid, name, lp, dp in cfg:
        base = f"https://job.axol.jp/{x}/c/{slug}"
        h = _get(base + lp, timeout=40)
        seen = set()
        for m in re.finditer(r'href="(%s[^"?#]*)"[^>]*>(.*?)</a>' % re.escape(base + dp), h, re.S):
            if m.group(1) in seen:
                continue
            seen.add(m.group(1))
            t = html_text(m.group(2)).split("\n")[0]
            if t and "社員紹介" not in t:
                out.append(_c("axol", cid, name, t, m.group(1), "JP"))
    return out


def herp(slugs=(("goodsmile", "goodsmile", "굿스마일 컴퍼니"), ("mixigroup", "mixi", "MIXI"), ("dgtrecruit", "dena", "DeNA Games Tokyo"))):
    out = []
    for slug, cid, name in slugs:
        h = _get(f"https://herp.careers/v1/{slug}", timeout=40)
        for m in re.finditer(r'href="(/v1/%s/[^"]+)"[^>]*><h2[^>]*>(.*?)</h2>' % slug, h, re.S):
            out.append(_c("HERP", cid, name, html_text(m.group(2)), "https://herp.careers" + m.group(1), "JP"))
    return out


JOBCAN = [("donuts", "donuts", "Donuts"), ("arcsy", "arcsystemworks", "アークシステムワークス (Arc System Works)")]


def jobcan_donuts(pages=6):
    """All jobcan boards in JOBCAN (name kept for run.py)."""
    out = []
    for slug, cid, name in JOBCAN:
        seen = set()
        for pg in range(1, pages + 1):
            h = _get(f"https://recruit.jobcan.jp/{slug}/list/all/all/{pg}")
            n = 0
            for blk in h.split('class="job-offer-box"')[1:]:
                m = re.search(r'href="(/%s/job_offers/(\d+))' % re.escape(slug), blk)
                t = re.search(r'class="job-offer-title"[^>]*>(.*?)</h2>', blk, re.S)
                if not m or not t or m.group(2) in seen:
                    continue
                seen.add(m.group(2)); n += 1
                out.append(_c("Jobcan", cid, name, html_text(t.group(1)), "https://recruit.jobcan.jp" + m.group(1), "JP",
                              key=f"jc-{m.group(2)}", raw=html_text(blk)[:1500]))
            if not n:
                break
    return out


def wantedly(slug="thinkr", cid="kamitsubaki", name="KAMITSUBAKI STUDIO (THINKR)"):
    h = _get(f"https://www.wantedly.com/companies/{slug}/projects")
    out, seen = [], set()
    for m in re.finditer(r'href="(/projects/(\d+))[^"]*"[^>]*>(.*?)</a>', h, re.S):
        if m.group(2) in seen:
            continue
        seen.add(m.group(2))
        t = html_text(m.group(3)).split("\n")[0]
        if len(t) > 4:
            out.append(_c("Wantedly", cid, name, t, "https://www.wantedly.com" + m.group(1), "JP", key=f"wl-{m.group(2)}"))
    return out


FULL = ["greenhouse", "lever", "shiftup", "smilegate", "greeting", "levelinfinite", "level5", "axol", "herp", "jobcan", "wantedly", "atlus"]
