/* ===== RECRUIT GK-UI: in-game UI language of Gakuen iDOLM@STER + Shirakami Fubuki key colour (design-notes-gakumas.md).
   Step 1: RECRUIT list screen only. Other screens still use the previous layer until this one is approved. ===== */
function gIco(n){ const P={
  home:'<path d="M4 10.5 12 5l8 5.5"/><path d="M6 10v9h12v-9"/><path d="M9.5 19v-5h5v5"/><path d="M12 5V3"/>',
  rec:'<rect x="5" y="4" width="14" height="16" rx="1.5"/><path d="M8.5 9h7M8.5 12.5h7M8.5 16h4"/>',
  saved:'<path d="M12 4.2l2.3 4.8 5.2.7-3.8 3.6.9 5.2L12 16l-4.6 2.5.9-5.2-3.8-3.6 5.2-.7z"/>',
  co:'<path d="M5 20V8l7-4 7 4v12"/><path d="M9 20v-4h6v4M9 10.5h.01M15 10.5h.01M12 10.5h.01M9 13.5h.01M15 13.5h.01M12 13.5h.01"/>',
  spec:'<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
  filter:'<path d="M4 6h16M7 12h10M10 18h4"/>', menu:'<path d="M5 7h14M5 12h14M5 17h14"/>',
  dia:'<path d="M12 3l9 9-9 9-9-9z"/><path d="M12 7.5 16.5 12 12 16.5 7.5 12z"/>', sync:'<path d="M5 12a7 7 0 0 1 12-5l2 2M19 12a7 7 0 0 1-12 5l-2-2"/><path d="M19 5v4h-4M5 19v-4h4"/>' };
  return `<svg viewBox="0 0 24 24" aria-hidden="true">${P[n]||""}</svg>`; }
function gGrade(t){ return t>=90?["S","s"]:t>=80?["A+","a"]:t>=70?["A","a"]:t>=60?["B+","b"]:t>=50?["B","b"]:["C","c"]; }
function gNum(n,u){ return `<b class="g-n">${n}</b>${u?`<small class="g-u">${u}</small>`:""}`; }
function gDD(j){ if(j.closed) return `<span class="g-dd end">마감</span>`; const d=daysLeft(j.deadline_date);
  if(d===null) return `<span class="g-dd">${esc(dLabel(j))}</span>`; if(d===0) return `<span class="g-dd hot">오늘 마감</span>`;
  return `<span class="g-dd ${d<=3?"hot":""}"><small>D-</small>${d}</span>`; }
function gThumb(j){ const a=artInfo(j).src, l=logoOf(j.company_id);
  const ic=`<span class="g-ic">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:`<b>${esc(shortName(j.company)).slice(0,4)}</b>`}</span>`;
  return `<span class="g-th">${a?`<img class="g-th-a" src="${a}" alt="" loading="lazy">`:`<span class="g-th-n"></span>`}${ic}</span>`; }
function gTitle(icon,t){ return `<h1 class="g-pill">${gIco(icon)}<span>${esc(t)}</span></h1>`; }
function gTop(icon,t){ return `<header class="g-top">${gTitle(icon,t)}<div class="g-top-r">${collectBtn()}</div></header>`; }
function gNav(){ const cur=S.route==="jobs"&&S.btab==="saved"?"saved":S.route==="job"?"jobs":S.route;
  const it=[["companies","co","회사",21],["jobs","rec","공고",10.5],["home","home","홈",0],["saved","saved","관심",-10.5],["spec","spec","스펙",-21]];
  return `<nav class="g-arc" aria-label="화면"><span class="g-arc-b" aria-hidden="true"></span>${it.map(([id,ic,l,a])=>{
    const at=`class="g-arc-i ${cur===id?"on":""}" style="--a:${a}deg" ${cur===id?'aria-current="page"':""}`;
    const inner=`${gIco(ic)}<span>${l}</span>`;
    return id==="saved"?`<button data-btabgo="saved" ${at}>${inner}</button>`:id==="jobs"?`<a href="#jobs" data-btabgo="rec" ${at}>${inner}</a>`:`<a href="#${id}" ${at}>${inner}</a>`; }).join("")}</nav>
  <button class="g-rb l" data-bfilter aria-label="조건">${gIco("filter")}</button><button class="g-rb r" id="menuBtn" aria-label="메뉴">${gIco("menu")}</button>`; }

/* RECRUIT list: text tabs + section band + ranking-style rows */
function gRow(x){ const j=x.j, sc=x.sc, st=S.status[j.id]?.status, lang=langTexts(j)[0], [g,gc]=gGrade(sc.total);
  return `<li class="g-row ${j.closed?"closed":""} ${READ.has(j.id)?"read":""}"><a href="#job-${esc(j.id)}">
    <span class="g-gr ${gc}" aria-label="적합도 ${sc.total}점"><b>${g}</b><small>${sc.total}</small></span>
    ${gThumb(j)}
    <span class="g-bd"><span class="g-co">${esc(shortName(j.company))}<i>${esc(locText(j))}</i></span>
      <span class="g-tt">${isNew(j)?`<em class="g-new">NEW</em>`:""}${esc(j.title)}</span>
      <span class="g-mt"><span class="g-chip">${esc(typeOf(j).label)}</span>${gDD(j)}${lang?`<span class="g-lg">${esc(lang)}</span>`:""}</span></span></a>
    <button class="g-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${gIco("saved")}</button></li>`; }
function gFilter(tab){ const opt=(attr,val,on,l)=>`<button ${attr}="${val}" aria-pressed="${on}">${l}</button>`;
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko,S.showIntern,S.showNonSub,S.showMinor].filter(Boolean).length;
  return `<div class="g-pop" role="dialog" aria-modal="true" aria-label="조건"><div class="g-pop-in">
    <div class="g-pop-h"><h2>조건</h2><i></i></div>
    <div class="g-pop-b">
      <p class="g-pl">검색</p><div class="g-srch"><input id="qInput" type="search" placeholder="회사 · 게임 · 제목" value="${esc(S.q||"")}" autocomplete="off">${sugHtml()}</div>
      <p class="g-pl">국가</p><div class="g-opts">${COUNTRIES.map(([c,l])=>opt("data-country",c,(S.country||"all")===c,l)).join("")}</div>
      <p class="g-pl">직군</p><div class="g-opts">${[["","전체"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>opt("data-gotype",k,(S.jtype||"")===k,l)).join("")}</div>
      <p class="g-pl">포함</p><div class="g-opts"><button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button>${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사</button>`:""}</div>
      ${tab==="all"?`<p class="g-pl">정렬</p><div class="g-opts">${[["fit","적합도"],["new","최신"],["deadline","마감"]].map(([k,l])=>opt("data-sort",k,(S.sort||"fit")===k,l)).join("")}</div>`:""}
    </div>
    <div class="g-pop-f">${nf?`<button class="g-btn2" data-fsreset>초기화</button>`:""}<button class="g-btn1" data-bfilter><span>${gNum(S.listIds.length,"건 보기")}</span></button></div>
  </div><button class="g-x" data-bfilter aria-label="닫기"></button></div>`; }
function gJobs(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  const lim=S.blimit||20, saved=tab==="saved", label=saved?"관심 공고":bTabs().find(x=>x[0]===tab)[1];
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko].filter(Boolean).length;
  return `<div class="g-root">${gTop(saved?"saved":"rec",saved?"관심":"공고")}
  ${saved?"":`<nav class="g-tabs" aria-label="분류">${bTabs().map(([k,l],i)=>`${i?'<i aria-hidden="true">✦</i>':""}<button data-btab="${k}" aria-pressed="${tab===k}">${l}</button>`).join("")}</nav>`}
  <main class="g-main">${stateNote()}
    <h2 class="g-band"><span>${esc(label)}</span><span class="g-band-c">${gNum(pool.length,"건")}</span>${nf?`<button class="g-band-f" data-bfilter>조건 ${nf}</button>`:""}</h2>
    ${pool.length?`<ul class="g-list">${pool.slice(0,lim).map(gRow).join("")}</ul>${pool.length>lim?`<div class="g-more" data-more aria-hidden="true"></div>`:""}`
      :`<p class="g-empty">${saved?"관심 공고가 없습니다.<br>공고의 ☆를 누르면 여기에 모입니다.":"조건에 맞는 공고가 없습니다."}</p>`}
  </main>${S.bfilter?gFilter(tab):""}${gNav()}</div>`;
}
(function(){ const v0=viewFor; viewFor=function(r){ return r==="jobs"?gJobs():v0(r); }; })();
