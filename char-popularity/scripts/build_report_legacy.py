"""Embed the earlier dashboard's analysis engine into report/index.html.

The old dashboard (scripts/dashboard_template.html, data in report/data/legacy.json) covered entry/exit flow,
cohorts, survival, settled characters, IP views, character search, monthly tables and community size.
Each of its cards is mounted in its own shadow root (so its CSS and the report's CSS never collide) at a
<div class="lg-host" data-part="..."></div> placed in the report's sections. Its JS runs once, after
legacy.json is fetched, with DOM lookups redirected across the shadow roots.

Writes between markers in report/index.html:
  <!--LG:BEGIN--> ... <!--LG:END-->   (templates, style, script)
usage: python build_report_legacy.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "dashboard_template.html")
PAGE = os.path.join(ROOT, "report", "index.html")

t = open(SRC, encoding="utf-8").read()
css = t[t.index("<style>") + 7:t.index("</style>")]
body = t[t.index('<div class="viz-root" id="root">'):t.index("<script>")]
js = t[t.index("<script>") + 8:t.rindex("</script>")]


def element(html, start):
    """Return the balanced <div ...>...</div> starting at index start."""
    depth, i = 0, start
    for m in re.finditer(r"<(/?)div\b", html[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            end = html.index(">", start + m.start()) + 1
            return html[start:end]
    raise ValueError("unbalanced")


def by_id(i):
    s = body.index(f'id="{i}"')
    return element(body, body.rindex("<div", 0, s))


def card_containing(i):
    s = body.index(f'id="{i}"')
    starts = [m.start() for m in re.finditer(r'<div[^>]*class="[^"]*\bcard\b', body[:s])]
    for st in reversed(starts):
        el = element(body, st)
        if f'id="{i}"' in el:
            return el
    raise ValueError(i)


PARTS = {
    "filters": by_id("filtersBar") + '<div class="toast" id="toast"></div>',
    "hyp": by_id("hypCard"),
    "kpis": by_id("kpis"),
    "settled": card_containing("setChart"),
    "cohort": card_containing("cohort"),
    "surv": card_containing("surv"),
    "flow": card_containing("flow"),
    "ten": card_containing("ten"),
    "ci": card_containing("ciBody"),
    "extra": card_containing("exBody"),
    "cmp": by_id("cmpCard"),
    "month": by_id("mCard"),
    "trends": card_containing("ttable"),
    "comm": card_containing("cmTbl"),
    "ip": card_containing("ipTbl"),
    "stat": '<div class="view" data-view="stat" id="vStat"></div>',
    "mkt": '<div class="view" data-view="mkt" id="vMkt"></div>',
}


def paper(s):
    """Polite -습니다 style -> plain written style (-다), for the embedded texts."""
    s = s.replace("입니다", "이다").replace("습니다", "다")

    def bnida(m):
        ch = m.group(1)
        c = ord(ch) - 0xAC00
        if 0 <= c < 11172 and c % 28 == 17:      # final ㅂ -> ㄴ
            ch = chr(ord(ch) - 17 + 4)
        return ch + "다"
    s = re.sub(r"([가-힣])니다", bnida, s)
    for a, b in (("했다", "하였다"), ("됐다", "되었다"), ("나눴다", "나누었다"), ("봤다", "보았다"),
                 ("줬다", "주었다"), ("뒀다", "두었다"), ("썼다", "사용하였다"), ("됩니", "된")):
        s = s.replace(a, b)
    for a, b in FIX:
        s = s.replace(a, b)
    return s


FIX = [  # conversion slips and casual headings -> written academic Korean
    ("아닌다", "아니다"), ("보이다", "보인다"), ("공정한다", "공정하다"), ("다른다", "다르다"), ("만한다", "만하다"),
    ("움직이다", "움직인다"), ("약한다", "약하다"), ("오래 남다.", "오래 남았다."), ("로 읽다.", "로 판단하였다."),
    ("마우스를 올리면", "커서를 올리면"),
    ("IP는 점점 많아지고, 오래 가는 IP는 캐릭터 여럿이 함께 받쳐 준다", "작품 수의 증가와 장기 유지 작품의 특성"),
    ("시장이 칸코레·동방 2강에서 여러 IP가 나눠 갖는 구조로 바뀌었다.", "상위권은 함대 컬렉션과 동방 프로젝트 중심에서 여러 작품이 나누어 차지하는 구조로 바뀌었다."),
    ("오래 상위권에 남는 IP는 상위 200위 캐릭터가 많고(상관 ", "장기간 상위권에 남은 작품은 상위 200위 캐릭터가 많았고(상관계수 "),
    ("), 한 캐릭터에 쏠리지 않은 IP이다(쏠림과 지속 기간의 상관 ", "), 특정 캐릭터에 대한 쏠림이 작았다(쏠림과 지속 기간의 상관계수 "),
    ("1. IP 유형별 포트폴리오", "1. 작품 유형 분류"),
    ("2. 매체별로 장기 캐릭터가 나오는 비율", "2. 원작 매체별 장기 캐릭터 비율"),
    ("3. IP의 생애 곡선: 처음 뜬 뒤 점유율이 어떻게 변하나", "3. 작품 점유율의 생애 곡선"),
    ("4. 시장 집중도: 몇 개 IP가 인기를 나눠 갖나", "4. 작품 집중도의 변화"),
    ("5. 캐릭터 시장성 지도: 팬 창작 vs 검색 관심", "5. 팬 창작 활동과 검색 관심에 따른 캐릭터 분포"),
    ("6. 어떤 지표가 높은 캐릭터가 오래 남나", "6. 지표별 상위 50위 체류 기간과의 상관"),
    ("7. 지표끼리 얼마나 같이 움직이나", "7. 지표 간 순위 상관"),
    ("8. 해외에서도 찾는 캐릭터 (구글 트렌드 지역 비교)", "8. 일본 외 지역의 검색 순위가 높은 캐릭터(구글 트렌드)"),
    ("9. 성인 그림 수요", "9. 성인 등급 그림의 비율"),
    ("10. 인기가 식는 속도", "10. 인기 감소 속도"),
    ("가설을 여러 각도로 다시 확인하였다", "통계 검정 결과"),
    ("1. 어떤 캐릭터가 오래 남나 (로지스틱 회귀)", "1. 장기 유지 여부의 예측(로지스틱 회귀)"),
    ("2. 유난히 다른 해가 있나", "2. 진입 연도별 장기·단기 비율의 차이"),
    ("3. 다음 달에도 같은 구간에 남을 확률 (마르코프 전이)", "3. 다음 달 같은 구간에 남을 확률(마르코프 전이)"),
    ("4. 작년 12월 상위 50 중 올해 12월에도 남은 캐릭터", "4. 전년 12월 상위 50위 캐릭터의 1년 후 잔류"),
    ("5. 자리 잡은 캐릭터 수가 바뀐 시점 (변화점 탐지)", "5. 안착 캐릭터 수의 변화 시점(변화점 탐지)"),
    ("6. 장기 캐릭터는 새 IP가 많은 해에 많이 나오나", "6. 신규 작품 수와 장기 캐릭터 수의 관계"),
    ("7. 인기가 상위 몇 명에 얼마나 쏠리나 (지프 지수)", "7. 상위 캐릭터 집중도(지프 지수)"),
    ("8. 어느 쪽이 먼저 움직이나 (Danbooru vs 구글 트렌드)", "8. Danbooru와 구글 트렌드의 선후 관계"),
    ("파랑 = 같이 오름, 빨강 = 반대. 팬 창작 지표끼리, 검색 지표끼리 묶이고 두 묶음은 서로 관계가 약하다. 즉 ",
     "파란색은 양의 상관, 빨간색은 음의 상관이다. 팬 창작 지표와 검색 지표는 각각 서로 높은 상관을 보였으나 두 묶음 사이의 상관은 낮았다. 즉 "),
    ("는 한 가지가 아니다.", "는 한 가지 차원으로 설명되지 않는다."),
    ("막대가 길수록 그 지표가 높은 캐릭터가 오래 남았다.", "막대가 길수록 해당 지표가 높은 캐릭터가 오래 남았다."),
    ("진입 연도별: 몇 명이 들어와서 얼마나 남았나 (상위 50위)", "진입 연도별 신규 진입과 유지(상위 50위)"),
    ("단기·장기 기준을 바꿔도 같은가", "단기·장기 기준에 따른 민감도"),
    ("정의를 바꿔도 결론이 같은가 (민감도)", "정의에 따른 민감도"),
    ("정의 없이 보기: 진입 연도별 체류 개월 분포 (진입 후 36개월 기준)", "진입 연도별 체류 개월 분포(진입 후 36개월)"),
    ("가설 검증: 단기·장기 인기 캐릭터 수는 해마다 일정한가", "진입 연도별 단기·장기 캐릭터 수"),
    ("안착한 인기 캐릭터 수의 변화", "안착 캐릭터 수의 변화"),
    ("추가 분석", "추가 분석: 장기 유지, 다양성, 감소 속도, 진입 시기, 복귀, 자료원 일치"),
    ("누가 안착하나", "장기 유지 캐릭터의 매체"),
]


# ---- CSS for each shadow root: legacy rules, recoloured to the report's Discord palette
VARS = (":host{display:block}"
        ".viz-root{--bg:#1e2353;--card:#1e2353;--tile:#262c63;--tile2:#30377a;--line:rgba(255,255,255,.14);"
        "--line2:rgba(255,255,255,.08);--ink:#fff;--ink2:#dfe1f7;--ink3:#a9add6;--ink4:#8088c0;--dark:#5865f2;"
        "--ondark:#fff;--key:#8891f7;--r:28px;--disp:Unbounded,'Noto Sans KR',sans-serif;"
        "--surface-0:#1e2353;--surface-1:#1e2353;--text-primary:#fff;--text-secondary:#a9add6;"
        "--grid:rgba(255,255,255,.08);--axis:rgba(255,255,255,.28);"
        "--s1:#7c86f6;--s2:#e8603c;--s3:#24a95d;--s4:#c98a0a;--s5:#e24fb8;--s6:#1597d6;--s7:#a77cf0;--s8:#7f9b1d;"
        "--q1:#2a3170;--q2:#323b86;--q3:#3b459b;--q4:#4652b3;--q5:#5865f2;--q6:#6b77f4;--q7:#7e89f6;--q8:#929bf8;"
        "--q9:#a6aef9;--q10:#bac0fb;--q11:#ced3fc;--q12:#e2e5fe;"
        "color:var(--ink2);font:400 14px/1.55 'Noto Sans KR',Inter,system-ui,sans-serif;word-break:keep-all}")
c = re.sub(r"\.viz-root\{color-scheme:light;[^}]*\}", "", css, count=1)
c = re.sub(r":root\[data-theme=\"dark\"\] \.viz-root\{[^}]*\}", "", c)
c = re.sub(r"body\{[^}]*\}", "", c, count=1)
c = re.sub(r"\.viz-root\{--bg:[^}]*\}", "", c, count=1)
c = re.sub(r"\.viz-root\{background:[^}]*\}", "", c, count=1)
c = c.replace(".filters{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;position:sticky;top:0;z-index:5;background:var(--bg);",
              ".filters{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;background:var(--bg);border-radius:20px;padding:12px 20px!important;")
c = c.replace("h2::before{", "h2::before{display:none;")
c = c.replace(".card{background:var(--card);border-radius:var(--r);padding:18px 20px;border:1px solid var(--line2)}",
              ".card{background:var(--card);border-radius:var(--r);padding:28px 32px}")
c += (".sect{margin-top:0}.kpis{margin:0}.kpis.view-part.on{display:grid}.kpi{border:0;border-radius:20px;background:var(--tile)}"
      ".kpi b{font:800 34px/1.1 var(--disp);font-style:normal}.big .n{font:800 38px/1 var(--disp);font-style:normal}"
      "h2{font-size:18px}.chip.on,.seg button.on{background:#5865f2}.tip{background:#262c63}"
      "th{background:var(--card)}.verd.ok{color:#35ed7e}.verd.no{color:#ff8a8a}.verd.mid{color:#f2c14e}"
      ".find .t,.big .t{background:var(--tile)}.lead{font-size:20px}")
STYLE = VARS + c

# ---- JS: wrapped in a function of the data, DOM access redirected to the shadow roots
j = js.replace("const D=/*__DATA__*/null;", "")
j = j.replace("const $=id=>document.getElementById(id);", "const $=id=>LGQ(id);")
j = j.replace("const css=v=>getComputedStyle($('root')).getPropertyValue(v).trim();",
              "const css=v=>getComputedStyle(LGROOT()).getPropertyValue(v).trim();")
j = j.replace("try{const q=JSON.parse(decodeURIComponent(location.hash.slice(1)));Object.assign(st,q);"
              "st.sel=(q.sel||[]).map(t=>tagIdx.get(t)).filter(x=>x!=null)}catch(e){}", "")
j = j.replace("history.replaceState(null,'','#'+encodeURIComponent(JSON.stringify(o)))", "")
j = j.replace("$('reset').onclick=()=>{location.hash='';", "$('reset').onclick=()=>{")
j = re.sub(r"\{const tc=\$\('ttable'\)\.closest\('\.card'\);[^\n]*\n", "\n", j)
j = re.sub(r"function showView\(v\)\{[^\n]*\n[^\n]*\n[^\n]*\n",
           "function showView(v){st.view=v;LGQA('.view,.view-part').forEach(e=>e.classList.add('on'))}\n", j)
j = j.replace("$('nav').querySelectorAll('button').forEach(b=>b.onclick=()=>showView(b.dataset.v));", "")
j = j.replace("showView('exp');setTimeout(()=>$('cmpCard').scrollIntoView({behavior:'smooth'}),50)", "LGNAV('cmp')")
j = j.replace("showView('ci');const q=$('ipq');q.value=td.textContent;q.dispatchEvent(new Event('change'));"
              "setTimeout(()=>q.scrollIntoView({behavior:'smooth'}),60)}",
              "const q=$('ipq');q.value=td.textContent;q.dispatchEvent(new Event('change'));LGNAV('ip')}")
j = j.replace("recompute();drawComm();showView(st.view);", "showView('all');recompute();drawComm();")
j = j.replace("document.addEventListener('click',e=>{if(!$('sugg').contains(e.target)&&e.target!==$('q'))",
              "document.addEventListener('click',e=>{const tg=e.composedPath()[0];if(!$('sugg').contains(tg)&&tg!==$('q'))")
j = j.replace("e.target.dispatchEvent(new PointerEvent('pointermove'", "e.composedPath()[0].dispatchEvent(new PointerEvent('pointermove'")
j = j.replace("document.querySelectorAll(", "LGQA(").replace("document.querySelector(", "LGQ1(")
# Show full lists instead of short excerpts (user: charts must not cover only a few data points).
FULL = [
    (".sort((a,b)=>b[1]-a[1]).slice(0,30).map(([ci])=>ci)});", ".sort((a,b)=>b[1]-a[1]).slice(0,100).map(([ci])=>ci)});"),
    ("const rows=[];for(let i=0;i<30;i++)rows.push(", "const rows=[];for(let i=0;i<100;i++)rows.push("),
    (".sort((a,b)=>b[1]-a[1]).slice(0,30).map(([k,v])=>k+' '+pct(v/s))});", ".sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+pct(v/s))});"),
    ("for(let r=0;r<30;r++)rows.push([r+1,...yt.map(l=>l[r]||'')]);", "for(let r=0;r<Math.max(...yt.map(l=>l.length));r++)rows.push([r+1,...yt.map(l=>l[r]||'')]);"),
    ("const ar=AD.rows.filter(r=>r[4]>=6).slice(0,30)", "const ar=AD.rows.filter(r=>r[4]>=6)"),
    ("const rr=RR.rows.filter(r=>r[9]>=3).slice(0,40)", "const rr=RR.rows.filter(r=>r[9]>=3)"),
    ("L.top_pred.slice(0,16)", "L.top_pred"),
    ("L.surprise.slice(0,12)", "L.surprise"),
    ("const draw=()=>{host.innerHTML='';", "const draw=()=>{host.innerHTML='';if(rows.length>20){host.style.maxHeight='560px';host.style.overflowY='auto'}"),
]
for a, b in FULL:
    assert j.count(a) == 1, a
    j = j.replace(a, b)
assert "document.getElementById" not in j and "location.hash" not in j, "unpatched DOM access"

RUNTIME = r"""
const LGR=[],LGSTUB={};
function LGQ(id){for(const r of LGR){const e=r.getElementById(id);if(e)return e}return LGSTUB[id]||(LGSTUB[id]=document.createElement('div'))}
function LGQA(sel){const out=[];for(const r of LGR)out.push(...r.querySelectorAll(sel));return out}
function LGQ1(sel){for(const r of LGR){const e=r.querySelector(sel);if(e)return e}return null}
function LGROOT(){return LGR[0].querySelector('.viz-root')}
function LGNAV(part){const host=document.querySelector('.lg-host[data-part="'+part+'"]');if(!host)return;
  const sec=host.closest('.view');if(sec&&!sec.classList.contains('on'))location.hash='#'+sec.dataset.view;
  setTimeout(()=>host.scrollIntoView({behavior:'smooth',block:'start'}),120)}
function lgMount(){const st=document.getElementById('lg-style').content;
  document.querySelectorAll('.lg-host').forEach(host=>{const tp=document.getElementById('lg-'+host.dataset.part);if(!tp)return;
    const sr=host.attachShadow({mode:'open'});sr.appendChild(st.cloneNode(true));
    const root=document.createElement('div');root.className='viz-root';root.appendChild(tp.content.cloneNode(true));sr.appendChild(root);LGR.push(sr)})}
window.LG={ready:false,render(){if(this.ready)try{LG._render()}catch(e){console.error(e)}}};
async function lgStart(){lgMount();if(!LGR.length)return;
  const D=await (await fetch('data/legacy.json')).json();lgInit(D);LG.ready=true}
function lgInit(D){
""" + j + "\nLG._render=render;\n}\n"

out = ["<!--LG:BEGIN-->", f"<template id=\"lg-style\"><style>{STYLE}</style></template>"]
for k, v in PARTS.items():
    out.append(f'<template id="lg-{k}">{paper(v)}</template>')
out.append("<script>" + paper(RUNTIME) + "</script>")
out.append("<!--LG:END-->")
blob = "\n".join(out)

page = open(PAGE, encoding="utf-8").read()
if "<!--LG:BEGIN-->" in page:
    page = page[:page.index("<!--LG:BEGIN-->")] + blob + page[page.index("<!--LG:END-->") + len("<!--LG:END-->"):]
else:
    page = page.replace("</body>", blob + "\n</body>")
open(PAGE, "w", encoding="utf-8").write(page)
print("parts", len(PARTS), "bytes", len(blob))
