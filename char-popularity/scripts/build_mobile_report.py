"""Mobile interim report: one-column HTML page built from the analysis outputs.
out: dashboard/mobile-report.html
"""
import datetime
import html
import json
import os
import statistics
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, load_json  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
HY = load_json(os.path.join(RAW, "hypothesis.json"), {})
ST = load_json(os.path.join(RAW, "stats.json"), {})
MK = load_json(os.path.join(RAW, "market.json"), {})
EX = load_json(os.path.join(RAW, "extra.json"), {})
dash = open(os.path.join(ROOT, "dashboard", "character-popularity-dashboard.html"), encoding="utf-8").read()
i = dash.index("const D=") + 8
D = json.loads(dash[i:dash.index("\n", i)].rstrip(";"))
NAME = {c[0]: (c[6] or c[1]) for c in D["chars"]}
nm = lambda t: html.escape(NAME.get(t, t))  # noqa: E731
e = html.escape
pct = lambda x: f"{x * 100:.0f}%"  # noqa: E731


def test(band, pre):
    return next((t for t in HY.get("tests", []) if t["basis"] == "danbooru" and t["band"] == band
                 and t["approach"] == "A cohort" and t["series"].startswith(pre)), None)


def yearly(band):
    return [r for r in HY.get("yearly", []) if r["basis"] == "danbooru" and r["band"] == band and r["approach"] == "A cohort"]


e1, s1, l1 = test("1-50", "entrants"), test("1-50", "short"), test("1-50", "long(")
Y = yearly("1-50")
import collections  # noqa: E402
import build_outputs as bo  # noqa: E402
_M, _MI = bo.M, bo.MI
_have = sorted(_MI[m] for m in bo.DM)
_rk = {c: {_MI[m]: r for m, r in d.items()} for c, d in bo.rank.items()}
_in = {c: sorted(i for i, r in d.items() if r <= 50) for c, d in _rk.items()}
_in = {c: v for c, v in _in.items() if v}
_first = _have[0] + 12
REP = []
for y in sorted({_M[i][:4] for i in _have if i >= _first and _M[i].endswith("-01")}):
    ent = [c for c, v in _in.items() if _M[v[0]][:4] == y and v[0] >= _first]
    best = {c: min(_rk[c][i] for i in _in[c]) for c in ent}
    star = sorted([c for c in ent if best[c] <= 10], key=lambda c: best[c])
    flash = sorted([c for c in ent if len(_in[c]) <= 2], key=lambda c: best[c])
    ipt = collections.Counter()
    for i in _have:
        if _M[i][:4] == y:
            for c, n, *_ in bo.dan[_M[i]]:
                if _rk[c].get(i, 9999) <= 1000:
                    ipt[bo.ip.get(c) or "-"] += n
    tot = sum(ipt.values()) or 1
    REP.append((y, {"n": len(ent), "star": star, "flash": flash, "ips": [(k, v / tot) for k, v in ipt.most_common(5)]}))
_last = _have[-1]
_rec = [c for c, v in _in.items() if _M[v[0]][:4] == _M[_last][:4] and v[0] >= _first]
REC = {"n": len(_rec), "still": sum(1 for c in _rec if _rk[c].get(_last, 999) <= 50),
       "top": sorted([c for c in _rec if _rk[c].get(_last, 999) <= 50], key=lambda c: _rk[c][_last])[:10]} if _rec else None
parts = []
A = parts.append

# ---- status
st = subprocess.run([os.path.join(os.path.dirname(__file__), "status.sh")], capture_output=True, text=True).stdout.strip().splitlines()
st = st[-1] if st else ""
kv = dict(x.split("=", 1) for x in st.split() if "=" in x)


def prog(k, total=145):
    v = kv.get(k, "")
    try:
        n = int(v.split("/")[0])
    except ValueError:
        return None
    return min(1, n / total)


SRC = [("Danbooru (메인)", 1.0), ("Pixiv 일간 랭킹", 1.0), ("AniList", 1.0), ("구글 트렌드", 1.0 if "done" in st and "WORLD youtube" in st else 0.9),
       ("Pixiv·니코니코·DLsite", prog("jp")), ("빌리빌리·Pixiv 중국어", prog("cn")), ("Pixiv 한국어", prog("kr")),
       ("디시 갤러리", min(1, int(kv.get("dc", "0")) / 135)), ("레딧", None)]

# ---- hero
short_ok, long_ok = s1 and s1["cv"] < 0.2, l1 and l1["cv"] < 0.2
lead = ("반짝 캐릭터 수는 해마다 비슷하고, 오래 남는 캐릭터 수는 해마다 크게 다릅니다." if short_ok and not long_ok else
        "반짝·장기 캐릭터 수 모두 해마다 비슷합니다." if short_ok and long_ok else "해마다 구성이 달라집니다.")
today = datetime.date.today().isoformat()
A(f'<header><p class="k">중간보고 · {today}</p><h1>{e(lead)}</h1>')
if e1 and s1 and l1:
    A(f'<p>Danbooru 월별 상위 50위에 해마다 약 <b>{e1["mean"]:.0f}명</b>이 새로 들어오고, 그중 약 <b>{s1["mean"]:.0f}명</b>이 2개월 안에 빠집니다(변동 ±{s1["cv"] * 100:.0f}%). '
      f'24개월 중 12개월 이상 남는 캐릭터는 평균 <b>{l1["mean"]:.1f}명</b>인데 해마다 {min(int(r["long"]) for r in Y)}~{max(int(r["long"]) for r in Y)}명으로 크게 흔들립니다(±{l1["cv"] * 100:.0f}%).</p>')
A("</header>")

# ---- tiles
tiles = []
if e1:
    tiles.append((f'{e1["mean"]:.0f}', "해마다 새로 상위 50 진입", "거의 일정" if e1["cv"] < 0.2 else "변함", e1["cv"] < 0.2))
if s1:
    tiles.append((f'{s1["mean"]:.0f}', "그중 2개월 안에 빠짐", "거의 일정" + (" (최근 증가)" if s1["verdict"] == "trend up" else "") if s1["cv"] < 0.2 else "변함", s1["cv"] < 0.2))
if l1:
    tiles.append((f'{l1["mean"]:.1f}', "12개월 이상 남음", "크게 변함" if l1["cv"] >= 0.4 else "조금 변함", l1["cv"] < 0.2))
cp = ST.get("stats-settled-changepoints", {}).get("rows", [])
if cp:
    tiles.append((f'{cp[-1][2]:.0f}', f"지금 자리 잡은 캐릭터 ({cp[0][0][:4]}년엔 {cp[0][2]:.0f})", "줄어듦" if cp[-1][2] < cp[0][2] else "늘어남", False))
A('<div class="tiles">' + "".join(f'<div class="t"><div class="n">{n}</div><div class="l">{e(l)}</div><span class="v {"ok" if ok else "no"}">{e(v)}</span></div>' for n, l, v, ok in tiles) + "</div>")

# ---- year cards
if Y:
    mx = max(int(r["entrants"]) for r in Y)
    A('<h2>진입 연도별로 보면</h2><p class="s">막대 = 그해 새로 상위 50에 든 캐릭터. 파랑 반짝(≤2개월), 주황 중간, 초록 장기(≥12개월, 진입 후 24개월 기준). 아래 이름은 오래 남은 캐릭터.</p><div class="yrs">')
    for r in Y:
        segs = "".join(f'<i class="{c}" style="width:{100 * int(r[k]) / mx:.1f}%"></i>' for k, c in (("short", "b1"), ("mid", "b2"), ("long", "b3")))
        names = ", ".join(nm(t) for t in (r.get("long_names") or [])[:8])
        A(f'<div class="yr"><div class="yh"><b>{r["year"]}</b><span>{r["entrants"]}명 · 반짝 {r["short"]} · 장기 {r["long"]}</span></div><div class="bar">{segs}</div>'
          + (f'<div class="nm">{names}</div>' if names else "") + "</div>")
    A("</div>")

# ---- 2025-2026 (shorter follow-up)
s12 = {(x["kind"], x["threshold"]): x for x in HY.get("sensitivity", []) if x["band"] == "1-50" and x["window"] == 12}
a, b = s12.get(("short", 2)), s12.get(("long", 9))
if a and b:
    ys = list(range(int(a["years"][:4]), int(a["years"][5:9]) + 1))
    va, vb = a["values"].split("|"), b["values"].split("|")
    A('<h2>최근 연도까지 (12개월 기준)</h2><p class="s">24개월을 지켜봐야 해서 위 표는 2024년 진입까지만 있습니다(데이터 끝 2026-11). '
      '추적 기간을 12개월로 줄이면 2025년 진입까지 볼 수 있습니다. 반짝 = 12개월 중 2개월 이하, 장기 = 12개월 중 9개월 이상.</p>'
      '<table><tr><th>진입 연도</th><th>반짝</th><th>장기</th></tr>' +
      "".join(f'<tr><td>{y}</td><td>{x1}</td><td>{x2}</td></tr>' for y, x1, x2 in zip(ys, va, vb)) + "</table>")
    if REC:
        A(f'<p class="s">2026년 진입(1~11월, 아직 추적 중): {REC["n"]}명 진입, 지금도 상위 50 안 {REC["still"]}명 — ' + ", ".join(nm(t) for t in REC["top"]) + "</p>")

# ---- yearly representative characters and IPs
if REP:
    A('<h2>해마다 누가 떴나</h2><p class="s">신규 스타 = 그해 처음 상위 50에 들어와 10위 안까지 오른 캐릭터. 반짝 = 그해 처음 들어와 상위 50에 2개월 이하 머문 캐릭터 중 순위가 높았던 순. IP = 그해 상위 1000 투고 점유율 상위 5.</p><div class="yrs">')
    for y, rp in REP:
        A(f'<div class="yr"><div class="yh"><b>{y}</b><span>신규 {rp["n"]}명</span></div>'
          f'<div class="nm"><b>신규 스타</b> {", ".join(nm(t) for t in rp["star"][:6]) or "–"}</div>'
          f'<div class="nm"><b>반짝{" (아직 추적 중)" if int(y) >= int(_M[_last][:4]) - 1 else ""}</b> {", ".join(nm(t) for t in rp["flash"][:6]) or "–"}</div>'
          f'<div class="nm"><b>IP</b> {", ".join(f"{e(k)} {v:.0%}" for k, v in rp["ips"])}</div></div>')
    A("</div>")

# ---- settled trend sparkline
ser = ST.get("stats-settled-changepoints", {}).get("series", [])
if ser:
    W2, H2 = 600, 140
    vals = [v for _, v in ser]
    mx2 = max(vals) * 1.1
    pts = " ".join(f"{W2 * k / (len(vals) - 1):.1f},{H2 - H2 * v / mx2:.1f}" for k, v in enumerate(vals))
    labs = "".join(f'<text x="{W2 * k / (len(vals) - 1):.0f}" y="{H2 + 14}" font-size="11" fill="currentColor" text-anchor="middle">{m[:4]}</text>'
                   for k, (m, _) in enumerate(ser) if m.endswith("-01") and int(m[:4]) % 2 == 0)
    A(f'<h2>자리 잡은 캐릭터 수 (매달)</h2><p class="s">최근 12개월 중 9개월 이상 상위 50에 있던 캐릭터 수. {ser[0][0][:4]}년 {vals[0]}명 → 최근 {vals[-1]}명.</p>'
      f'<svg viewBox="0 -6 {W2} {H2 + 22}" width="100%" style="color:var(--ink2)"><polyline points="{pts}" fill="none" stroke="#3B7BEA" stroke-width="2.5"/>{labs}</svg>')

# ---- band table
A('<h2>순위 구간별</h2><table><tr><th>구간</th><th>신규</th><th>반짝</th><th>장기</th></tr>')
for b in ("1-50", "51-200", "201-1000"):
    cells = []
    for pre in ("entrants", "short", "long("):
        t = test(b, pre)
        cells.append(f'{t["mean"]:.0f}<small> ±{t["cv"] * 100:.0f}%</small>' if t else "–")
    A(f'<tr><td>{b.replace("-", "~")}위</td>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
A('</table><p class="s">±는 해마다 평균에서 벗어나는 정도. 20% 안쪽이면 거의 일정.</p>')

# ---- sensitivity
sens = [x for x in HY.get("sensitivity", []) if x["band"] == "1-50"]
if sens:
    so = [x for x in sens if x["kind"] == "short"]
    lo = [x for x in sens if x["kind"] == "long"]
    A(f'<div class="note">단기·장기 기준을 {len(sens)}가지로 바꿔 계산해도 결론이 같습니다. 반짝 기준 {len(so)}개 중 <b>{sum(1 for x in so if x["cv"] is not None and x["cv"] < 0.2)}개</b>가 거의 일정, 장기 기준 {len(lo)}개 중 <b>{sum(1 for x in lo if x["cv"] is not None and x["cv"] < 0.2)}개</b>만 거의 일정.</div>')

# ---- stats findings
A("<h2>통계로 확인한 것</h2><ol>")
L = ST.get("stats-long-stay-logit")
if L:
    rows = {r[0]: r for r in L["rows"]}
    v = rows.get("VTuber")
    ck = rows.get("Chinese or Korean IP")
    pr = rows.get("share of prior 6 months in top 1000")
    A(f'<li><b>누가 오래 남나:</b> 진입 때 정보만으로 {pct(L["auc"])} 확률로 구분됩니다. 버튜버 ×{v[3]:.0f}배, 중국·한국 IP ×{ck[3]:.1f}배, 진입 전부터 1000위 안에 있던 캐릭터 ×{pr[3]:.0f}배. 게임 여부와 성인 그림 비율은 영향 없음.</li>' if v and ck and pr else "")
U = ST.get("stats-unusual-years")
if U:
    hi = sorted(U["rows"], key=lambda r: -r[3])[:2]
    A("<li><b>장기 캐릭터가 몰린 해:</b> " + ", ".join(f'{r[0]}년({e(r[8].split(";")[0])} 등 {r[2]}명)' for r in hi) + ". IP 하나가 크게 터진 해에 몰립니다.</li>")
T = ST.get("stats-transition-tests")
if T and T["rows"]:
    a = T["rows"][0]
    A(f'<li><b>자리 잡기 쉬운 정도는 일정:</b> 상위 50 캐릭터가 다음 달에도 남을 확률은 평균 {pct(a[2])}, 해마다 ±{a[3] * 100:.0f}%만 변합니다.</li>')
NI = ST.get("stats-long-vs-new-ips", {}).get("rel")
if NI:
    A(f'<li><b>새 IP 수와는 무관:</b> 새 IP가 많은 해에 장기 캐릭터가 많지 않습니다(상관 {NI["spearman"]}, p={NI["p_spearman"]}).</li>')
Z = ST.get("stats-zipf")
if Z and Z.get("yearly"):
    A(f'<li><b>인기 쏠림 감소:</b> 지프 지수 {Z["yearly"][0][1]:.2f} → {Z["yearly"][-1][1]:.2f}(p={Z["trend_p"]}). 1위 독주가 약해지고 고르게 퍼집니다.</li>')
if cp:
    A("<li><b>자리 잡은 캐릭터 수의 단계 변화:</b> " + " → ".join(f'{r[0][:7]}~ {r[2]:.0f}명' for r in cp) + "</li>")
A("</ol>")

# ---- market
PF = MK.get("market-ip-portfolio")
if PF:
    hm = {r[0]: r for r in PF["hit_by_media"]}
    CO = MK.get("market-ip-concentration", {}).get("trend", {})
    DS = {r[0]: r for r in MK.get("market-decline-speed", {}).get("rows", [])}
    CI = MK.get("market-character-index", {})
    sc = sorted(CI.get("stay_corr", []), key=lambda r: -r[2])
    A("<h2>IP·시장성</h2><ol>")
    if CO.get("ips_for_half"):
        A(f'<li><b>시장이 넓어짐:</b> 투고 절반을 차지하는 IP 수 {CO["ips_for_half"]["first"]:.0f}개 → {CO["ips_for_half"]["last"]:.0f}개. 칸코레·동방 2강에서 여러 IP 분산 구조로.</li>')
    A(f'<li><b>오래 가는 IP:</b> 상위 200 캐릭터가 많고(상관 {PF["size_vs_years"][0]}), 한 캐릭터에 쏠리지 않은 IP(상관 {PF["hhi_vs_years"][0]}).</li>')
    if hm:
        A("<li><b>장기 캐릭터가 나오는 비율:</b> " + ", ".join(f'{ {"vtuber": "버튜버", "game": "게임", "anime/manga/novel": "애니·만화", "other": "기타"}.get(k, k)} {pct(v[3])}' for k, v in sorted(hm.items(), key=lambda x: -x[1][3])) + f' (p={PF["p_hit_by_media"]})</li>')
    if sc:
        A(f'<li><b>오래 남는 캐릭터의 신호:</b> Pixiv 랭킹·Danbooru·DLsite 동인 판매가 높은 캐릭터가 오래 남고, 검색량만 높은 캐릭터는 오히려 짧습니다. 팬이 직접 만들고 사고파는 캐릭터가 오래 갑니다.</li>')
    if DS.get("game"):
        A(f'<li><b>식는 속도:</b> 최고치의 절반까지 게임 {DS["game"][2]:.0f}개월, 애니·만화 {DS.get("anime/manga/novel", [0, 0, 0])[2]:.0f}개월.</li>')
    A("</ol>")
    types = [r for r in PF["rows"] if r[3] == "장수 앙상블형"][:8]
    if types:
        A('<p class="s">장수 앙상블형 IP: ' + ", ".join(e(r[0]) for r in types) + "</p>")

# ---- IP types
if PF:
    A('<h2>IP 유형</h2>')
    for ty, desc in [("장수 앙상블형", "6년 이상 유지, 캐릭터 여럿이 고르게 인기"), ("안정형", "꾸준함"), ("단일 스타형", "투고 절반 이상이 1명"),
                     ("반짝형", "크게 떴지만 2년 이하"), ("신흥 성장형", "최근 3년 등장, 성장 중"), ("하락형", "최근 1년 30% 이상 감소")]:
        rs = [r for r in PF["rows"] if r[3] == ty][:6]
        if rs:
            A(f'<div class="nm" style="margin:6px 0"><b>{ty}</b> <span class="s">({desc}, {sum(1 for r in PF["rows"] if r[3] == ty)}개)</span><br>' +
              ", ".join(f'{e(r[0])}' + (f' (대표 {nm(r[14])})' if ty == "단일 스타형" else "") for r in rs) + "</div>")
CI = MK.get("market-character-index")
if CI:
    srcs = CI["sources"]
    fan = [k for k in ("pixiv", "pixiv_novel", "nico", "pixiv_ranking", "dlsite") if k in srcs]
    sea = [k for k in ("trends_jp_web", "trends_jp_youtube") if k in srcs]

    def avg(r, ks):
        v = [r[5 + srcs.index(k)] for k in ks if r[5 + srcs.index(k)] is not None]
        return sum(v) / len(v) if v else None
    rows = [(r[0], avg(r, fan), avg(r, sea)) for r in CI["rows"]]
    both = sorted([x for x in rows if x[1] is not None and x[2] is not None], key=lambda x: -(x[1] + x[2]))[:10]
    fanonly = sorted([x for x in rows if x[1] is not None and x[2] is not None and x[2] < 0.4], key=lambda x: -x[1])[:10]
    A('<h2>시장성: 팬 창작과 검색 관심</h2><p class="s">같은 달 상위 50 캐릭터끼리 비교한 백분위 평균. 팬 창작 = Pixiv·소설·니코니코·Pixiv 랭킹·DLsite, 검색 = 일본 구글 웹·유튜브.</p>'
      f'<div class="nm"><b>둘 다 강함</b> {", ".join(nm(t) for t, _, _ in both)}</div>'
      f'<div class="nm" style="margin-top:6px"><b>팬 창작은 강하지만 검색은 약함</b> {", ".join(nm(t) for t, _, _ in fanonly)}</div>')

A('<h2>방법과 한계</h2><ul><li>메인 순위: Danbooru 월별 캐릭터 태그 투고 수(업로드일, 의상 변형 태그 합침). 사이트가 커지므로 순위로 비교.</li>'
  '<li>교차 확인: Pixiv(일본, AI 제외, R-18 제외), 니코니코, DLsite, 빌리빌리(중국), 구글 트렌드(일·한·미·대만), 디시(한국), 레딧(영어권).</li>'
  '<li>첫 12개월(2014-12~2015-11)에 처음 보인 캐릭터는 "신규"에서 뺌. 이전부터 인기였을 수 있어서.</li>'
  '<li>Danbooru는 영어권·남성 팬 비중이 높음. 한국 지표는 캐릭터 단위가 약함(트렌드만).</li></ul>')

# ---- status
A('<h2>수집 현황</h2><div class="prog">')
for n, p in SRC:
    if p is None:
        A(f'<div class="pr"><span>{e(n)}</span><b>진행 중</b></div>')
    else:
        A(f'<div class="pr"><span>{e(n)}</span><div class="pb"><i style="width:{p * 100:.0f}%"></i></div><b>{p * 100:.0f}%</b></div>')
A('</div><p class="s">교차 소스(Pixiv·빌리빌리·레딧·디시)가 끝나면 국가별 비교와 시장성 지표를 다시 계산합니다. 전체 상세는 PC 대시보드에 있습니다.</p>')

CSS = """:root{color-scheme:light dark;--bg:light-dark(#DDDEE8,#0b0b0d);--card:light-dark(#F1F1F3,#17171b);--ink:light-dark(#0B0B0B,#f2f2f4);--ink2:light-dark(#4a4a52,#b5b5bd);--key:#3B7BEA;--line:light-dark(#d2d3dc,#2a2a30)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 'Noto Sans KR',system-ui,sans-serif;overflow-x:clip}
main{max-width:640px;margin:0 auto;padding:20px 16px 40px}
header h1{font-size:28px;line-height:1.25;margin:4px 0 10px}.k{color:var(--key);font-weight:700;font-size:13px;margin:0}
h2{font-size:19px;margin:28px 0 8px}p{margin:0 0 10px}.s{font-size:13px;color:var(--ink2)}
.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:14px 0}
.t{background:var(--card);border-radius:14px;padding:12px 14px}.n{font:italic 700 36px/1 'Bebas Neue',system-ui;color:var(--ink)}.l{font-size:13px;color:var(--ink2);margin:6px 0}
.v{font-size:12px;font-weight:700;border-radius:6px;padding:2px 7px}.v.ok{background:#2FB46322;color:#1d8a47}.v.no{background:#DD353A22;color:#c42a2f}
.yrs{display:flex;flex-direction:column;gap:8px}.yr{background:var(--card);border-radius:12px;padding:10px 12px}
.yh{display:flex;justify-content:space-between;gap:8px;font-size:13px}.yh span{color:var(--ink2)}
.bar{display:flex;gap:2px;height:12px;margin:6px 0}.bar i{display:block;border-radius:3px}.b1{background:#3B7BEA}.b2{background:#F08A24}.b3{background:#1FAF6B}
.nm{font-size:13px;color:var(--ink2)}
table{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;font-size:14px}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line)}th:first-child,td:first-child{text-align:left}small{color:var(--ink2)}
.note{background:var(--card);border-left:4px solid var(--key);border-radius:8px;padding:10px 12px;font-size:14px;margin:12px 0}
ol{padding-left:20px;margin:0}li{margin:0 0 10px;font-size:15px}
.prog{background:var(--card);border-radius:12px;padding:6px 12px}.pr{display:grid;grid-template-columns:minmax(0,1fr) 90px 44px;gap:8px;align-items:center;padding:6px 0;font-size:14px;border-bottom:1px solid var(--line)}
.pr:last-child{border:0}.pb{height:8px;background:var(--line);border-radius:4px}.pb i{display:block;height:100%;background:var(--key);border-radius:4px}.pr b{text-align:right;font-size:13px}
a{color:var(--key)}"""
page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>캐릭터 인기도 중간보고</title>
<meta name="claude:search" content="Mobile interim report on monthly anime and game character popularity 2014 to 2026: key conclusion, yearly entry cohorts with long-staying character names, statistical findings, IP and market findings, and data collection progress. Single column, light gray cards with blue accents.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Noto+Sans+KR:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main>{"".join(parts)}<p class="s">PC 대시보드: <a href="https://claude.ai/artifact/XqECHdnDSjE8AMrsR3xaXX">https://claude.ai/artifact/XqECHdnDSjE8AMrsR3xaXX</a></p></main></body></html>"""
out = os.path.join(ROOT, "dashboard", "mobile-report.html")
open(out, "w", encoding="utf-8").write(page)
print(out, round(len(page) / 1024), "KB")
