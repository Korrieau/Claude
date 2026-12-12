"""Job Radar candidate finder.

Usage (from repo root):
  python3 job-radar/tools/collect/run.py --export <db-export-dir> [--only hrmos,netease,...] [--out cand.json]

<db-export-dir>: folder written by ArtifactData list ... out_dir (jobs/, jobpacks/, profile/).
Runs every source, keeps in-scope titles, drops known/hidden/excluded ones, and writes a SHORT
candidate list (one line per posting) for the agent to review, translate and pack.
Korean-language hits (ko=true) are kept even when the title filter is unsure.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import Index, in_scope, EXCL_CO, KO_RE, OUT_RE, strip_tags
import sources, sources2, sources3

HERE = os.path.dirname(os.path.abspath(__file__))
JK_QUERIES = ["넥슨", "넥슨게임즈", "네오플", "서브컬처 게임", "게임 사업PM", "게임 마케팅 인턴", "게임 운영 신입", "일본어 게임 사업",
              "중국어 게임 사업", "스마일게이트", "시프트업", "카카오게임즈", "쿠로게임즈", "호요버스", "요스타", "빌리빌리", "하이퍼그리프",
              "레벨인피니트", "에피드게임즈", "디나미스원", "컨트롤나인", "빅게임스튜디오", "슈퍼크리에이티브", "라이온하트", "코그노스피어", "미호요", "그리프라인", "엘리멘타", "페이퍼게임즈", "인폴드", "넷이즈", "선본", "릴리스게임즈", "퍼펙트월드", "텐센트", "37게임즈", "4399", "엑스디글로벌", "즈롱", "펀플러스", "블루포치", "문톤", "하오플레이", "룽청", "클로버게임즈", "그리프", "만쥬", "반다이남코", "세가퍼블리싱코리아", "코에이테크모", "스퀘어에닉스", "캡콤", "닌텐도", "소니인터랙티브", "유비소프트", "블리자드", "사이게임즈", "애니메이트", "무빅", "굿스마일", "대원미디어", "대원씨아이", "학산문화사", "서울미디어코믹스", "디앤씨미디어", "애니플렉스", "크런치롤", "엔픽셀", "플레이위드", "펄어비스", "컴투스", "위메이드", "엔씨소프트", "NHN", "데브시스터즈", "라인게임즈", "님블뉴런", "조이시티", "쿡앱스", "하이브IM", "이엔피게임즈", "나딕게임즈", "스튜디오비사이드", "네오위즈", "그라비티", "웹젠", "넷마블", "라프텔", "애니맥스", "투니버스", "카카오엔터테인먼트", "네이버웹툰", "레드브릭", "원스토어"]
MOKA = {"pwrd": "https://app.mokahr.com/social-recruitment/pwrd/142341#/jobs",
        "yostar": "https://app.mokahr.com/social-recruitment/yostar/145292#/jobs",
        "hypergryph": "https://jobs.hypergryph.com/apply/hypergryph/26325/#/jobs",
        "sunborn": "https://jobs.sunborngame.com/social-recruitment/micateam/142158/#/jobs"}
# papergames (Infinity Nikki) dropped on purpose (user decision 2026-12-01)
FEISHU = {"kuro": ("kurogame.jobs.feishu.cn", "kuro", "쿠로게임즈"), "xd": ("xd-legacy.jobs.feishu.cn", "xd", "XD (심동)"),
          "manjuu": ("ooia5293gn.jobs.feishu.cn", "manjuu", "만쥬 (Manjuu)")}
MOKA_ALL = {"bluepoch": ("https://app.mokahr.com/social-recruitment/blueinteractive/38433#/jobs", "c-bluepoch", "블루포치 (Bluepoch)")}
KW = ["韩语", "韩国"]
# reviewed-and-rejected postings (url or key) so later runs don't show them again
SKIP_FILE = os.path.join(HERE, "..", "..", "data", "skip.json")
SKIP = set(json.load(open(SKIP_FILE))) if os.path.exists(SKIP_FILE) else set()


def pw(*a):
    for attempt in range(2):  # one retry when a browser source comes back empty (flaky under load)
        r = subprocess.run(["node", os.path.join(HERE, "pw.js"), *a], capture_output=True, text=True, timeout=900)
        try:
            got = json.loads(r.stdout or "[]")
        except Exception:
            print("pw failed", a[:2], r.stderr[-300:], file=sys.stderr); got = []
        if not got and r.stderr.strip():
            print("pw", a[0], "stderr:", r.stderr.strip()[-400:], file=sys.stderr)
        if got or a[0] not in ("feishu", "mokaall", "mihoyo", "anycolor", "wanted"):
            return got
    return got


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--export"); ap.add_argument("--only"); ap.add_argument("--out", default="cand.json")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None
    want = lambda k: not only or k in only
    idx = Index(a.export)
    C = []
    steps = [("hrmos", lambda: sources.hrmos()), ("netease", sources.netease), ("tencent", sources.tencent),
             ("famitsu", sources.famitsu), ("hoyoverse", sources.ashby_hoyoverse),
             ("gamejob", lambda: pw("gamejob")), ("jobkorea", lambda: pw("jobkorea", *JK_QUERIES))]
    steps += [("greenhouse", sources2.greenhouse), ("lever", sources2.lever_neowiz), ("shiftup", sources2.shiftup),
              ("smilegate", sources2.smilegate), ("greeting", sources2.greeting), ("saramin", sources2.saramin),
              ("greenjp", sources2.green_japan), ("levelinfinite", sources2.levelinfinite), ("level5", sources2.level5),
              ("atlus", sources2.atlus), ("axol", sources2.axol), ("herp", sources2.herp), ("jobcan", sources2.jobcan_donuts),
              ("wantedly", sources2.wantedly)]
    steps += [(f"moka:{k}", (lambda u: lambda: pw("moka", u, *KW))(u)) for k, u in MOKA.items()]
    # Feishu: whole board (keyword URL param is ignored by the API); Korean hits are flagged by KO_RE on the posting text
    steps += [(f"feishu:{k}", (lambda h, c, n: lambda: sources3.feishu_items(pw("feishu", h), c, n))(h, c, n)) for k, (h, c, n) in FEISHU.items()]
    steps += [(f"mokaall:{k}", (lambda u, c, n: lambda: sources3.moka_items(pw("mokaall", u), c, n))(u, c, n)) for k, (u, c, n) in MOKA_ALL.items()]
    steps += [("mihoyo", lambda: sources3.mihoyo_items(pw("mihoyo"))), ("ninehire", sources3.ninehire), ("anycolor", lambda: sources3.anycolor_items(pw("anycolor")))]
    from concurrent.futures import ThreadPoolExecutor
    run = [(n, f) for n, f in steps if want(n.split(":")[0])]
    def go(nf):
        n, f = nf
        try:
            return n, f()
        except Exception as e:
            print(n, "ERR", e, file=sys.stderr); return n, []
    # browser sources are heavier: 3 at a time is enough for this container
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(go, run))
    RAW = {}
    listed = {}  # every key/url seen per source, for close.py
    for name, got in results:
        print(f"{name}: {len(got)} raw", file=sys.stderr)
        RAW[name] = len(got)
        listed[name] = sorted({c.get("key") or c.get("url") for c in got if c.get("key") or c.get("url")})
        for c in got:
            c.setdefault("src", name)
            C.append(c)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    # sources whose list is complete (every open posting): close.py may treat a missing posting as taken down
    FULL = {"greenhouse", "lever", "smilegate", "greeting", "axol", "herp", "jobcan", "wantedly", "level5", "ninehire", "anycolor", "mihoyo"}
    full = {}
    for name, got in results:
        if name in FULL and got:
            full[name] = {"cids": sorted({c.get("company_id") for c in got if c.get("company_id")}),
                          "urls": sorted({c["url"] for c in got}),
                          "hosts": sorted({re.sub(r"^https?://([^/]+).*", r"\1", c["url"]) for c in got}),
                          "tokens": sorted({re.sub(r"^[a-z]+-", "", str(c["key"])) for c in got if c.get("key")})}
    json.dump({"date": __import__("common").TODAY, "listed": listed, "full": full}, open(os.path.join(os.path.dirname(os.path.abspath(a.out)), "listed.json"), "w"))
    # Job boards (Saramin, Green Japan) return many non-game jobs: keep only titles/companies with game/subculture context.
    GAME_CTX = __import__("re").compile(r"게임|game|ゲーム|游戏|서브컬|アニメ|애니|IP|VTuber|버튜버|ライセンス|라이선|굿즈|グッズ|エンタメ|엔터|퍼블리싱|パブリッシ|넥슨|스마일게이트|카카오게임즈|쿠로|호요|요스타|미호요", __import__("re").I)
    C = [c for c in C if c.get("src") not in ("Saramin", "GreenJP") or GAME_CTX.search(" ".join(str(c.get(k) or "") for k in ("title_original", "company", "ctx")))]
    keep, seen = [], set()
    for c in C:
        cid = c.get("company_id")
        if cid in EXCL_CO or cid in idx.hidden_cos or c.get("key") in idx.hidden_jobs:
            continue
        ko = c.get("ko") or bool(KO_RE.search(c.get("title_original", "")))
        t = c.get("title_original", "")
        if OUT_RE.search(strip_tags(t)) or not (in_scope(t) or ko):
            continue
        if c.get("url") in SKIP or c.get("key") in SKIP:
            continue
        if idx.known(c):
            continue
        k = c.get("url")
        if k in seen:
            continue
        seen.add(k); c["ko"] = ko; keep.append(c)
    json.dump(keep, open(a.out, "w"), ensure_ascii=False, indent=0)
    for c in keep:  # compact listing for the agent
        print(f"{'KO ' if c['ko'] else ''}{c['src']} | {c.get('company') or ''} | {c['title_original'][:70]} | {c['url']}")
    from collections import Counter
    print("candidates per source:", dict(Counter(c['src'] for c in keep)), file=sys.stderr)
    print(f"{len(keep)} candidates -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
