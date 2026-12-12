/* ===== RECRUIT GK-UI v3. Reference: job-radar/design-notes-gakumas.md
   Official-site language (leaf corners, double lines, italic gradient headings with the star stroke, 0.3em labels,
   MENU tab + side drawer, notebook panel, profile fieldset, vertical name tag, ID-card carousel, accordion bars,
   geometric tile background) + in-game elements (grades, 3-colour parameters, step indicator, popup) in Fubuki colours. ===== */
function appName(){ return "RECRUIT"; }
function gIco(n){ const P={
  home:'<path d="M4 10.5 12 5l8 5.5"/><path d="M6 10v9h12v-9"/><path d="M9.5 19v-5h5v5"/>',
  rec:'<rect x="5" y="4" width="14" height="16" rx="1.5"/><path d="M8.5 9h7M8.5 12.5h7M8.5 16h4"/>',
  saved:'<path d="M12 4.2l2.3 4.8 5.2.7-3.8 3.6.9 5.2L12 16l-4.6 2.5.9-5.2-3.8-3.6 5.2-.7z"/>',
  co:'<path d="M5 20V8l7-4 7 4v12"/><path d="M9 20v-4h6v4M9 10.5h.01M15 10.5h.01M12 10.5h.01M9 13.5h.01M15 13.5h.01M12 13.5h.01"/>',
  spec:'<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
  filter:'<path d="M4 6h16M7 12h10M10 18h4"/>', arrow:'<path d="M5 12h13M13 6l6 6-6 6"/>',
  link:'<path d="M14 5h5v5M19 5l-8 8"/><path d="M18 14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h4"/>',
  hide:'<path d="M4 4l16 16"/><path d="M10.6 6.1A9.6 9.6 0 0 1 12 6c5 0 8.5 4.5 9 6-.3.9-1.3 2.4-2.9 3.7M6.6 7.6C4.6 9 3.4 11 3 12c.5 1.5 4 6 9 6 1.6 0 3-.4 4.2-1"/>',
  up:'<path d="M6 15l6-6 6 6"/>' };
  return `<svg viewBox="0 0 24 24" aria-hidden="true">${P[n]||""}</svg>`; }
function gGrade(t){ return t>=90?["S","s"]:t>=80?["A+","a"]:t>=70?["A","a"]:t>=60?["B+","b"]:t>=50?["B","b"]:["C","c"]; }
function gNum(n,u){ return `<b class="g-n">${n}</b>${u?`<small class="g-u">${u}</small>`:""}`; }
function gDD(j){ if(j.closed) return `<span class="g-dd end">마감</span>`; const d=daysLeft(j.deadline_date);
  if(d===null) return `<span class="g-dd">${esc(dLabel(j))}</span>`; if(d===0) return `<span class="g-dd hot">오늘 마감</span>`;
  return `<span class="g-dd ${d<=3?"hot":""}"><small>D-</small>${d}</span>`; }
function gLogo(id,name){ const l=logoOf(id); return `<span class="g-ic">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:`<b>${esc(shortName(name||"")).slice(0,4)}</b>`}</span>`; }
function gDateW(s){ if(!s) return ""; const d=new Date(s+"T00:00:00"); return isNaN(d)?s:`${d.getFullYear()}.${String(d.getMonth()+1).padStart(2,"0")}.${String(d.getDate()).padStart(2,"0")}`; }
function gEn(id){ return String(id||"").replace(/[-_]/g," ").toUpperCase(); }
/* double-line leaf button (site): kind 1 = gradient, 2 = white */
function gBtn(kind,attrs,label,ico){ const tag=/href=/.test(attrs)?"a":"button"; return `<${tag} class="g-b g-b${kind}" ${attrs}><span>${ico?gIco(ico):""}${label}</span></${tag}>`; }
function gMore(attrs,label){ const tag=/href=/.test(attrs)?"a":"button"; return `<${tag} class="g-more" ${attrs}><span>${label}</span><i aria-hidden="true"></i></${tag}>`; }

/* ---------- shell: wordmark + MENU tab, page head, bottom tabs, drawer ---------- */
function gCur(){ return S.route==="jobs"&&S.btab==="saved"?"saved":S.route==="job"?"jobs":S.route; }
function gTop(){ return `<header class="g-top"><a class="g-logo" href="#home" aria-label="${appName()} 홈"><b>${appName()}</b><small>SUBCULTURE GAME PM</small></a>
  <button class="g-menu" id="menuBtn" aria-label="메뉴 열기"><span>MENU</span><i aria-hidden="true"><s></s><s></s></i>${openQuestions().length?'<em class="g-dot"></em>':""}</button></header>`; }
function gHead(jp,en,sub,right){ return `<div class="g-head"><span class="g-wm" aria-hidden="true">${en}</span><h1 class="g-h1">${esc(jp)}</h1>${sub?`<p class="g-sub">${sub}</p>`:""}${right!==undefined?right:`<div class="g-head-r">${collectBtn()}</div>`}</div>`; }
function gArc(){ const cur=gCur();
  const it=[["home","home","홈"],["jobs","rec","공고"],["saved","saved","관심"],["companies","co","회사"],["spec","spec","스펙"]];
  return `<nav class="g-nav" aria-label="화면"><span class="g-nav-in">${it.map(([id,ic,l])=>{
    const at=`class="g-nav-i ${cur===id?"on":""}" ${cur===id?'aria-current="page"':""}`, inner=`${gIco(ic)}<span>${l}</span>`;
    return id==="saved"?`<button data-btabgo="saved" ${at}>${inner}</button>`:id==="jobs"?`<a href="#jobs" data-btabgo="rec" ${at}>${inner}</a>`:`<a href="#${id}" ${at}>${inner}</a>`; }).join("")}</span></nav>`; }
function gMenuBtn(){ return ""; }
function gCap(back){ return `<a class="g-back" href="${esc(back||"#jobs")}" aria-label="목록으로"><i aria-hidden="true"></i><span>BACK</span></a>`; }
function gPageTop(){ return `<button class="g-pt" id="gPageTop" aria-label="맨 위로">${gIco("up")}</button>`; }
function topbar(){ const T={install:["홈 화면에 추가","Install","앱처럼 쓰는 방법"],hidden:["제외 목록","Hidden","숨긴 회사와 공고"]}[S.route]; return gTop()+(T?gHead(T[0],T[1],T[2],""):""); }
function secHead(){ return ""; }
function tabbar(){ return ""; }
function baFoot(){ return ""; }
function menuHtml(){ const cur=gCur();
  const it=[["#home","홈","Home","home"],["#jobs","공고","Recruit","jobs"],["saved","관심","Saved","saved"],["#companies","회사","Company","companies"],["#spec","스펙","Profile","spec"],["#tests","CBT 모집","Beta Test","tests"]];
  return `<div class="g-dr"><button class="g-close" id="menuClose" aria-label="메뉴 닫기"><span>CLOSE</span><i aria-hidden="true"></i></button>
    <p class="g-dr-logo">${appName()}<small>SUBCULTURE GAME PM</small></p>
    <ul>${it.map(([h,jp,en,id])=>`<li class="${cur===id?"on":""}">${h==="saved"?`<button data-btabgo="saved">`:`<a href="${h}">`}<b>${jp}</b><small>${en}</small>${h==="saved"?"</button>":"</a>"}</li>`).join("")}</ul>
    <p class="g-dr-h">Tools</p>
    <div class="g-dr-t"><a href="#install">홈 화면에 추가</a><a href="#hidden">제외 목록</a><button id="menuCsv">CSV 내보내기</button></div>
    <span class="g-dr-wm" aria-hidden="true">${appName()}</span></div>`; }
function renderDesk(){ const side=$("#side"), pane=$("#pane"), bg=$("#paneBg"); document.body.classList.remove("dk","dock","split"); [side,pane,bg].forEach(el=>{ if(el){ el.hidden=true; el.innerHTML=""; } }); }

/* ---------- job pools ---------- */
function bBase(){
  let L=S.jobs.map(j=>({j,sc:score(j)}));
  const q=(S.q||"").trim().toLowerCase();
  if(q) L=L.filter(x=>[x.j.title,x.j.title_original,x.j.company,x.j.game,x.j.location].join(" ").toLowerCase().includes(q));
  if(S.cof) L=L.filter(x=>x.j.company_id===S.cof);
  if(S.jtype) L=L.filter(x=>(TYPES[x.j.job_type]?x.j.job_type:"service")===S.jtype);
  if(S.country==="etc") L=L.filter(x=>!MAIN_C.includes(x.j.country)); else if(S.country&&S.country!=="all") L=L.filter(x=>x.j.country===S.country);
  if(S.ko) L=L.filter(x=>x.sc.koWanted);
  return L;
}
function bTabs(){ return [["rec","추천"],["soon","마감 임박"],["new","새 공고"],["all","전체"]]; }
function bPool(tab){
  const base=bBase(), open=base.filter(x=>!x.j.closed), weekAgo=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  if(tab==="saved") return (S.allJobs||S.jobs).filter(j=>S.status[j.id]).map(j=>({j,sc:score(j)})).sort((a,b)=>(a.j.closed-b.j.closed)||(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999"));
  if(tab==="soon") return open.filter(x=>{const d=daysLeft(x.j.deadline_date);return d!==null&&d>=0&&d<=21}).sort((a,b)=>a.j.deadline_date.localeCompare(b.j.deadline_date)||b.sc.total-a.sc.total);
  if(tab==="new") return open.filter(x=>(x.j.added||"")>=weekAgo).sort((a,b)=>(b.j.added||"").localeCompare(a.j.added||"")||b.sc.total-a.sc.total);
  if(tab==="rec") return open.filter(x=>x.sc.mustNo===0&&S.status[x.j.id]?.status!=="종료").sort((a,b)=>b.sc.total-a.sc.total);
  const s=S.sort||"fit";
  return base.sort(s==="new"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.j.added||"").localeCompare(a.j.added||"")
    :s==="deadline"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999")
    :(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.sc.total-a.sc.total));
}

/* ---------- HOME: KV frame + text labels, Pick Up cards, menu cards, info list ---------- */
function gCard(x){ const j=x.j, a=artInfo(j).src, [g,gc]=gGrade(x.sc.total);
  return `<a class="g-mc" href="#job-${esc(j.id)}"><span class="g-mc-t">${a?`<img src="${a}" alt="" loading="lazy">`:`<span class="g-mc-n">${gLogo(j.company_id,j.company)}</span>`}<span class="g-gr ${gc}"><b>${g}</b><small>${x.sc.total}</small></span></span>
    <span class="g-mc-i"><span class="g-mc-d">${gDD(j)}<i>${esc(shortName(j.company))}</i></span><span class="g-mc-h">${esc(j.title)}</span></span></a>`; }
function gNavCard(attrs,jp,sub,en,n,hot){ const tag=/href=/.test(attrs)?"a":"button";
  return `<${tag} class="g-fc ${hot?"hot":""}" ${attrs}><span class="g-fc-in"><span class="g-fc-l">${jp}${n!=null?`<b>${n}</b>`:""}</span><span class="g-fc-s">${sub}</span><span class="g-fc-wm" aria-hidden="true">${en}</span></span></${tag}>`; }
function gHome(){
  const open=S.jobs.filter(j=>!j.closed), t=today();
  const nToday=open.filter(j=>(j.added||"")>=t).length, nWeek=bPool("new").length;
  const nSoon=bPool("soon").filter(x=>daysLeft(x.j.deadline_date)<=7).length;
  const savedL=bPool("saved"), qs=openQuestions().length, nTest=S.tests.filter(x=>{const d=daysLeft(x.end);return d===null||d>=0;}).length;
  const rec=bPool("rec"), picks=rec.slice(0,8), hero=rec.find(x=>artInfo(x.j).src);
  const due=savedL.filter(x=>{const d=daysLeft(x.j.deadline_date);return !x.j.closed&&d!==null&&d>=0&&d<=7;}).length;
  const d=new Date(), wd=["일","월","화","수","목","금","토"][d.getDay()];
  return `<div class="g-root g-home">${gTop()}
  <main class="g-main">${stateNote()}
    ${hero?`<a class="g-kv" href="#job-${esc(hero.j.id)}"><span class="g-kv-f"><img src="${artInfo(hero.j).src}" alt=""></span>
      <span class="g-kv-tx"><span class="g-lb">${d.getMonth()+1}월 ${d.getDate()}일 ${wd}요일, 오늘의 추천</span><span class="g-lb big"><em>${esc(shortName(hero.j.company))}</em></span><span class="g-lb">${esc(hero.j.title)}</span></span></a>`:""}
    <p class="g-copy"><span>오늘 새로 올라온 공고 <em>${nToday}</em>건,</span><span>이번 주 <em>${nWeek}</em>건이 기다리고 있습니다.</span></p>
    <div class="g-more-r">${gMore('data-btabgo="rec"',"MORE")}</div>
    ${picks.length?`<section class="g-sec">${gHead("추천 공고","Pick Up","적합도가 높은 순서","")}
      <div class="g-pick" data-sx="pick">${picks.map(gCard).join("")}</div></section>`:""}
    <section class="g-sec">${gHead("오늘 할 일","Today","눌러서 바로 이동","")}
      <div class="g-fcs">
        ${gNavCard('data-btabgo="new"',"새 공고",`오늘 ${nToday}건 추가`,"New",nWeek)}
        ${gNavCard('data-btabgo="soon"',"마감 임박","7일 안에 마감","Deadline",nSoon,nSoon>0)}
        ${gNavCard('data-btabgo="saved"',"관심 공고",due?`${due}건이 7일 안에 마감`:"저장한 공고","Saved",savedL.length,due>0)}
        ${gNavCard('href="#spec"',"답할 질문","답하면 적합도가 정확해집니다","Question",qs,qs>0)}
        ${gNavCard('href="#tests"',"CBT 모집","베타 테스트 신청","Beta Test",nTest)}
      </div></section>
    <section class="g-foot"><p class="g-foot-l">${appName()}<small>SUBCULTURE GAME PM</small></p>
      <dl class="g-info"><dt>열린 공고</dt><dd>${gNum(open.length,"건")}</dd><dt>추적 회사</dt><dd>${gNum(S.watch.length,"곳")}</dd><dt>자동 수집</dt><dd>매일 08:43</dd><dt>최근 수집</dt><dd>${collectBtn()}</dd></dl></section>
  </main>${gArc()}</div>`;
}

/* ---------- RECRUIT list ---------- */
function gRow(x){ const j=x.j, sc=x.sc, st=S.status[j.id]?.status, lang=langTexts(j)[0], [g,gc]=gGrade(sc.total), a=artInfo(j).src;
  return `<li class="g-row ${j.closed?"closed":""} ${READ.has(j.id)?"read":""}"><a href="#job-${esc(j.id)}">
    <span class="g-ri ${a?"":"no"}">${a?`<img src="${a}" alt="" loading="lazy">`:""}
      <span class="g-gr ${gc}" aria-label="적합도 ${sc.total}점"><b>${g}</b><small>${sc.total}</small></span>
      ${gLogo(j.company_id,j.company)}${isNew(j)?`<em class="g-tag">NEW</em>`:""}</span>
    <span class="g-bd"><span class="g-co">${esc(shortName(j.company))}<i>${esc(locText(j))}</i></span>
      <span class="g-tt">${esc(j.title)}</span>
      <span class="g-mt"><span class="g-chip">${esc(typeOf(j).label)}</span>${gDD(j)}${lang?`<span class="g-lg">${esc(lang)}</span>`:""}</span></span></a>
    <button class="g-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${gIco("saved")}</button></li>`; }
function gPop(title,body,foot,close){ return `<div class="g-pop" role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="g-pop-in">
    <div class="g-pop-h"><h2>${esc(title)}</h2></div><div class="g-pop-b">${body}</div>${foot?`<div class="g-pop-f">${foot}</div>`:""}
  </div><button class="g-x" ${close} aria-label="닫기"></button></div>`; }
function gFilter(tab){ const opt=(attr,val,on,l)=>`<button ${attr}="${val}" aria-pressed="${on}">${l}</button>`;
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko,S.showIntern,S.showNonSub,S.showMinor].filter(Boolean).length;
  return gPop("조건",`
      <p class="g-pl">검색</p><div class="g-srch"><input id="qInput" type="search" placeholder="회사 · 게임 · 제목" value="${esc(S.q||"")}" autocomplete="off">${sugHtml()}</div>
      <p class="g-pl">국가</p><div class="g-opts">${COUNTRIES.map(([c,l])=>opt("data-country",c,(S.country||"all")===c,l)).join("")}</div>
      <p class="g-pl">직군</p><div class="g-opts">${[["","전체"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>opt("data-gotype",k,(S.jtype||"")===k,l)).join("")}</div>
      <p class="g-pl">포함</p><div class="g-opts"><button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button>${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사</button>`:""}</div>
      ${tab==="all"?`<p class="g-pl">정렬</p><div class="g-opts">${[["fit","적합도"],["new","최신"],["deadline","마감"]].map(([k,l])=>opt("data-sort",k,(S.sort||"fit")===k,l)).join("")}</div>`:""}`,
    `${nf?gBtn(2,"data-fsreset","초기화"):""}${gBtn(1,"data-bfilter",gNum(S.listIds.length,"건 보기"),"arrow")}`,"data-bfilter"); }
function gBand(label,count,extra){ return `<div class="g-band"><span class="g-band-t">${label}</span><i class="g-band-l" aria-hidden="true"></i>${count!=null?`<span class="g-band-c">${gNum(count,"건")}</span>`:""}${extra||""}</div>`; }
function gJobs(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  const lim=S.blimit||20, saved=tab==="saved", label=saved?"관심 공고":bTabs().find(x=>x[0]===tab)[1];
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko].filter(Boolean).length, cof=S.cof&&S.watch.find(w=>w.id===S.cof);
  return `<div class="g-root">${gTop()}${gHead(saved?"관심":"공고",saved?"Saved":"Recruit",saved?"저장한 공고를 마감 순으로 모았습니다":`열린 공고 ${S.jobs.filter(j=>!j.closed).length}건`)}
  <nav class="g-lt" aria-label="분류">${saved?`<span class="g-lt-t">관심 공고</span>`:bTabs().map(([k,l])=>`<button data-btab="${k}" aria-pressed="${tab===k}"><span>${l}</span></button>`).join("")}<button class="g-fb ${nf?"on":""}" data-bfilter aria-label="조건">${gIco("filter")}${nf?`<b>${nf}</b>`:""}</button></nav>
  <main class="g-main">${stateNote()}
    ${gBand(esc(label),pool.length,cof?`<button class="g-band-f" data-cofx>${esc(shortName(cof.name))} ✕</button>`:"")}
    ${pool.length?`<ul class="g-list">${pool.slice(0,lim).map(gRow).join("")}</ul>${pool.length>lim?`<div class="g-more-s" data-more aria-hidden="true"></div>`:""}`
      :`<p class="g-empty">${saved?"관심 공고가 없습니다.<br>공고의 ☆를 누르면 여기에 모입니다.":"조건에 맞는 공고가 없습니다."}</p>`}
  </main>${S.bfilter?gFilter(tab):""}${gPageTop()}${gArc()}</div>`;
}

/* ---------- job detail: framed art + vertical tag, profile fieldset, steps, notebook ---------- */
function gJob(){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param), back=_baseHash&&!_baseHash.startsWith("#job")?_baseHash:"#jobs";
  if(!j) return `<div class="g-root">${gTop()}<main class="g-main">${stateNote()}${S.ready?`<p class="g-empty">공고를 찾을 수 없습니다</p>`:""}</main>${gCap(back)}</div>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id);
  const bd=(S.bodies||{})[j.id]||{}; const J0={...j,raw:bd.raw||j.raw,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]; const needTr=!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  const J2=tr?{...J0,duties:tr.duties||[],quals:tr.quals||[],prefs:tr.prefs||[],summary:tr.summary||j.summary}:J0;
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, w=S.watch.find(x=>x.id===j.company_id), nv=navInfo(), [g,gc]=gGrade(sc.total);
  const lines=a=>(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<li>${esc(x)}</li>`).join("");
  const sec=(h,a)=>(a||[]).length?`<h3 class="g-nh">${h}</h3><ul class="g-ul">${lines(a)}</ul>`:"";
  const miss=sc.reqs.filter(r=>r.kind==="must"&&r.status==="no"), ask=sc.reqs.filter(r=>r.status==="ask"||r.answered);
  const d=daysLeft(j.deadline_date), art=artInfo(j).src, langs=langTexts(j), posted=j.added||j.posted;
  const steps=["관심","지원 예정","지원함","결과 대기","종료"], si=steps.indexOf(st);
  return `<div class="g-root g-jobv">${gTop()}
  <main class="g-main">
    <figure class="g-fr">${art?`<span class="g-fr-i"><img src="${art}" alt=""></span>`:`<span class="g-fr-i g-fr-n">${gLogo(j.company_id,j.company)}</span>`}
      <figcaption class="g-vt"><b>${esc(shortName(j.company))}</b><small>${esc(gEn(j.company_id))}</small></figcaption>
      ${nv?`<span class="g-fr-x">${gNum(nv.i+1)}<small> / ${nv.n}</small></span>`:""}</figure>
    <section class="g-id"><p class="g-id-r">${esc(j.title_original&&j.title_original!==j.title?j.title_original:gEn(j.company_id))}</p>
      <h2 class="g-id-n">${esc(j.title)}</h2>
      <p class="g-id-p"><span>회사</span>${esc(j.company)}</p></section>
    <fieldset class="g-prof"><legend>공고 정보</legend>
      <div class="g-prof-s"><span class="g-gr big ${gc}"><b>${g}</b></span><span class="g-score">${gNum(sc.total,"점")}<small>적합도</small></span>
        <span class="g-prof-ic" ${w?`data-comodal="${esc(w.id)}" role="button" tabindex="0" aria-label="회사 정보"`:""}>${gLogo(j.company_id,j.company)}</span></div>
      <div class="g-par">
        <div class="p1"><small>마감</small><b>${j.closed?"마감":d===null?esc(dLabel(j)):d===0?"오늘":gNum(d,"일")}</b><i>${j.deadline_date?esc(gDateW(j.deadline_date).slice(5)):"&nbsp;"}</i></div>
        <div class="p2"><small>언어</small><b class="t">${esc(langs[0]||"조건 없음")}</b><i>${langs.length>1?`외 ${langs.length-1}개`:"&nbsp;"}</i></div>
        <div class="p3"><small>경력</small><b class="t">${esc(yearsText(j))}</b><i>${sc.gap>0?`<span class="red">${Math.ceil(sc.gap/12)}년 부족</span>`:"&nbsp;"}</i></div>
      </div>
      <dl class="g-info"><dt>직군</dt><dd>${esc(t.label)}</dd><dt>근무지</dt><dd>${esc(j.location||locText(j))}</dd><dt>게시</dt><dd>${esc(gDateW(posted)||"-")}</dd><dt>출처</dt><dd>${esc(j.source||"-")}</dd></dl>
      ${miss.length?`<p class="g-warn">필수 조건 ${miss.length}개가 부족합니다</p>`:""}
    </fieldset>
    <div class="g-step" role="group" aria-label="지원 단계">${steps.map((s,i)=>`<button data-setst="${s}" class="${i<=si?"on":""} ${i===si?"cur":""}" aria-pressed="${i===si}"><b>${i+1}</b><span>${s}</span></button>`).join("")}</div>
    <article class="g-note"><div class="g-note-in">
      ${needTr&&!tr?`<p class="g-note-tr">${gBtn(2,`id="trBtn" data-id="${esc(j.id)}" ${S.trBusy===j.id?"disabled":""}`,S.trBusy===j.id?"번역 중…":"한국어로 번역")}</p>`:""}
      ${sec("담당 업무",J2.duties)}${sec("지원 자격",J2.quals)}${sec("우대 사항",J2.prefs)}${sec("근무 조건",j.conditions)}
      ${!(J2.duties||[]).length&&J2.summary?`<h3 class="g-nh">요약</h3><p class="g-p">${esc(J2.summary)}</p>`:""}
      ${miss.length?`<h3 class="g-nh">부족한 조건</h3><ul class="g-ul">${miss.map(r=>`<li class="red">${esc(r.text)}</li>`).join("")}</ul>`:""}
      ${ask.length?`<h3 class="g-nh">답할 질문</h3>${ask.map(r=>`<p class="g-askq">${esc(r.text)}</p>${ansBtns(r)}`).join("")}`:""}
      ${J0.raw?`<details class="g-raw"><summary>원문 펼치기</summary><pre>${esc(J0.raw)}</pre></details>`:""}
      <p class="g-note-x"><button data-x="${esc(j.id)}">${gIco("hide")}${hidJ?"제외됨":"이 공고 제외"}</button></p>
    </div></article>
  </main>
  <div class="g-act">${gBtn(2,`id="saveBtn" data-on="${st?1:0}"`,st?"저장됨":"관심","saved")}${gBtn(1,`href="${esc(j.url)}" target="_blank" rel="noopener"`,"원문 보기","arrow")}${w?gBtn(2,`data-comodal="${esc(w.id)}"`,"회사","co"):""}</div>
  ${gCap(back)}${S.comodal?gCoModal():""}</div>`;
}

/* ---------- company popup ---------- */
function gCoModal(){
  const w=S.watch.find(x=>x.id===S.comodal); if(!w) return "";
  const c=S.companies.find(x=>x.id===w.id), js=S.jobs.filter(j=>j.company_id===w.id&&!j.closed), art=js.map(j=>artInfo(j).src).find(Boolean);
  return gPop(w.name,`${art?`<div class="g-pop-img"><img src="${art}" alt="">${gLogo(w.id,w.name)}</div>`:""}
      <p class="g-p">${esc(coI(w).summary||w.category_label||"")}</p><div class="g-ci">${coInfo(w)}${c?companyCard(c):w.info?infoCard(w):""}</div>`,
    `${w.careers_url?gBtn(2,`href="${esc(w.careers_url)}" target="_blank" rel="noopener"`,"채용 페이지","link"):""}${js.length?gBtn(1,`data-cof="${esc(w.id)}" data-btabgo="all"`,gNum(js.length,"건 보기"),"arrow"):""}
     <button class="g-b3" data-hide="co" data-hid="${esc(w.id)}">이 회사 제외</button>`,'data-comodal=""');
}

/* ---------- companies: ID-card carousel, framed art + vertical tag ---------- */
function gCo(){
  let list=[...S.watch];
  if(S.wcat&&S.wcat!=="all") list=list.filter(w=>w.category===S.wcat);
  const wq=(S.wq||"").trim().toLowerCase(); if(wq) list=list.filter(w=>(w.name+" "+(w.id||"")).toLowerCase().includes(wq));
  const jobsOf=id=>S.jobs.filter(j=>j.company_id===id&&!j.closed);
  list.sort((a,b)=>(jobsOf(b.id).length-jobsOf(a.id).length)||a.name.localeCompare(b.name));
  let i=list.findIndex(w=>w.id===S.cosel); if(i<0) i=0; const sel=list[i];
  const js=sel?jobsOf(sel.id).map(j=>({j,sc:score(j)})).sort((a,b)=>b.sc.total-a.sc.total):[], ci=sel?coI(sel):{};
  const art=js.map(x=>artInfo(x.j).src).find(Boolean), lim=S.wlimit||60;
  return `<div class="g-root g-cov">${gTop()}${gHead("회사","Company",`추적 중인 회사 ${S.watch.length}곳`)}
  <main class="g-main">${stateNote()}
    <div class="g-cof"><input id="wqInput" type="search" placeholder="회사 검색" value="${esc(S.wq||"")}" autocomplete="off"></div>
    <nav class="g-lt sm" aria-label="회사 분류">${WCAT.map(([k,l])=>`<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}"><span>${l}</span></button>`).join("")}</nav>
    <div class="g-ids" data-sx="cards">${list.slice(0,lim).map(w=>{ const n=jobsOf(w.id).length; return `<button data-cosel="${esc(w.id)}" aria-pressed="${sel&&sel.id===w.id}" class="g-idc"><span class="g-idc-p">${gLogo(w.id,w.name)}${n?`<em>${n}</em>`:""}</span><b>${esc(shortName(w.name))}</b><small>${esc(gEn(w.id)).slice(0,18)}</small></button>`; }).join("")}${list.length>lim?`<button id="wMore" class="g-idc more"><b>+${list.length-lim}</b></button>`:""}</div>
    ${sel?`<figure class="g-fr co">${art?`<span class="g-fr-i"><img src="${art}" alt=""></span>`:`<span class="g-fr-i g-fr-n">${gLogo(sel.id,sel.name)}</span>`}
      <figcaption class="g-vt"><b>${esc(shortName(sel.name))}</b><small>${esc(gEn(sel.id))}</small></figcaption></figure>
    <section class="g-id"><p class="g-id-r">${esc(sel.category_label||"게임사")}</p><h2 class="g-id-n">${esc(sel.name)}</h2>
      <dl class="g-info"><dt>공고</dt><dd>${gNum(js.length,"건")}</dd><dt>국가</dt><dd>${esc(CNAME[sel.country]||sel.country||"-")}</dd>${coHQ(ci)?`<dt>본사</dt><dd>${esc(coHQ(ci))}</dd>`:""}${ci.size?`<dt>규모</dt><dd>${esc(ci.size)}</dd>`:""}</dl>
      <div class="g-more-r">${gMore(`data-comodal="${esc(sel.id)}"`,"회사 정보")}</div></section>
    ${js.length?`${gBand(esc(shortName(sel.name))+" 공고",js.length)}<ul class="g-list">${js.slice(0,8).map(gRow).join("")}</ul>${js.length>8?`<div class="g-more-r">${gMore(`data-cof="${esc(sel.id)}" data-btabgo="all"`,`공고 ${js.length}건 모두 보기`)}</div>`:""}`:`<p class="g-empty">지금 열린 공고가 없습니다</p>`}`
    :`<p class="g-empty">조건에 맞는 회사가 없습니다</p>`}
  </main>${S.comodal?gCoModal():""}${gArc()}</div>`;
}

/* ---------- spec: accordion bars ---------- */
function gSpec(){
  const full=viewSpec(), cut=full.indexOf("<main"); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="g-main g-spec">');
  const KO={LANGUAGE:"언어",PRIORITY:"회사 우선순위",CONDITIONS:"근무 조건",CAREER:"게임 경력",NOTES:"이력 메모",THEME:"화면 테마",PWA:"폰 앱"};
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>{ const sub=b.replace(/^\/\/\s*/,""); return `<details class="g-acc" data-k="spec-${a}" ${a==="LANGUAGE"?"open":""}><summary><span class="g-acc-t">${KO[a]||sub}</span><small>${a}</small><i class="g-plus" aria-hidden="true"></i></summary><div class="g-acc-b">`; });
  h=h.replace(/<details( open)?><summary class="gh"[^>]*>[\s\S]*?<\/summary>/,'<div class="g-sync">').replace(/<\/details>\s*<\/section>/,'</div></section>');
  h=h.replace(/<section class="grp">/g,'<details class="g-acc" data-k="spec-sync"><summary><span class="g-acc-t">동기화</span><small>SYNC</small><i class="g-plus" aria-hidden="true"></i></summary><div class="g-acc-b">');
  h=h.replace(/<\/section>/g,'</div></details>');
  return `<div class="g-root">${gTop()}${gHead("스펙","Profile","적합도를 계산하는 기준입니다")}${h}${gArc()}</div>`;
}

/* ---------- CBT: movie cards ---------- */
function gTests(){
  const all=[...S.tests].sort((a,b)=>(a.end||"9999").localeCompare(b.end||"9999"));
  const on=S.ttab||"open", isOpen=x=>{ const d=daysLeft(x.end); return d===null||d>=0; };
  const list=all.filter(x=>on==="open"?isOpen(x):!isOpen(x));
  return `<div class="g-root">${gTop()}${gHead("CBT 모집","Beta Test","베타 테스트 신청 모집")}
  <nav class="g-lt" aria-label="분류"><button data-ttab="open" aria-pressed="${on==="open"}"><span>모집 중</span></button><button data-ttab="end" aria-pressed="${on==="end"}"><span>마감</span></button></nav>
  <main class="g-main">${stateNote()}${gBand(on==="open"?"모집 중":"마감",list.length)}
    ${list.length?`<div class="g-tc">${list.map(x=>{ const d=daysLeft(x.end), end=d!==null&&d<0;
      return `<a class="g-mc t" ${x.url?`href="${esc(x.url)}" target="_blank" rel="noopener"`:""}><span class="g-mc-t"><span class="g-mc-n"><b class="g-tl">${esc((x.game||"?").slice(0,1))}</b></span>${end?`<span class="g-stamp">END</span>`:""}</span>
        <span class="g-mc-i"><span class="g-mc-d">${end?`<span class="g-dd end">마감</span>`:d===null?`<span class="g-dd">상시</span>`:`<span class="g-dd ${d<=3?"hot":""}"><small>D-</small>${d}</span>`}<i>${esc(x.kind||"CBT")}</i></span><span class="g-mc-h">${esc(x.game)}</span><span class="g-mc-s">${esc(x.company||"")} · ${x.start?esc(x.start.slice(5)):"?"}~${x.end?esc(x.end.slice(5)):"미정"}</span></span></a>`; }).join("")}</div>`
      :S.ready?`<p class="g-empty">${on==="open"?"모집 중인 테스트가 없습니다":"마감된 테스트가 없습니다"}</p>`:""}
  </main>${gArc()}</div>`;
}

/* ---------- routing ---------- */
function viewFor(r){ return r==="companies"?gCo():r==="spec"?gSpec():r==="tests"?gTests():r==="jobs"?gJobs()
  :r==="install"?`<div class="g-root g-sub">${viewInstall()}${gArc()}</div>`:r==="hidden"?`<div class="g-root g-sub">${viewHidden()}${gArc()}</div>`:gHome(); }
var _bio=null;
function render(){
  if(_rq){ cancelAnimationFrame(_rq); _rq=0; }
  const app=$("#app"), key=S.route+":"+(S.param||"")+":"+(S.btab||""), same=key===S.lastRoute, st=same?uiSnap(app):null;
  if(!same){ S.lastRoute=key; S.comodal=""; S.bfilter=false; if(S.route==="jobs") S.blimit=20; }
  app.className="app g-app r-"+S.route;
  app.innerHTML=S.route==="job"?gJob():viewFor(S.route);
  if(st) uiRestore(app,st); else if(!same) window.scrollTo(0,0);
  renderDesk();
  if(S.route==="job"&&S.param&&(S.allJobs||[]).some(x=>x.id===S.param)) markRead(S.param);
  if(_bio) _bio.disconnect();
  const sen=app.querySelector("[data-more]");
  if(sen&&"IntersectionObserver" in window){ _bio=new IntersectionObserver(es=>{ if(es.some(e=>e.isIntersecting)){ _bio.disconnect(); S.blimit=(S.blimit||20)+20; render(); } },{rootMargin:"600px"}); _bio.observe(sen); }
}
function bGo(tab){ S.btab=tab; S.blimit=20; S.reach="all"; S.bfilter=false; if(location.hash!=="#jobs") location.hash="#jobs"; else render(); }
document.addEventListener("click",e=>{
  const b=e.target.closest("button,a,[data-comodal]"); if(!b) return;
  const d=b.dataset;
  if(b.id==="menuClose"){ e.preventDefault(); e.stopPropagation(); closeMenu(); return; }
  if(b.id==="gPageTop"){ e.preventDefault(); window.scrollTo({top:0,behavior:"smooth"}); return; }
  if(d.btabgo){ e.preventDefault(); e.stopPropagation(); S.cof=d.cof||null; try{ closeMenu(); }catch(_){} S.comodal=""; bGo(d.btabgo); return; }
  if(d.comodal!==undefined){ e.preventDefault(); e.stopPropagation(); S.comodal=d.comodal; render(); return; }
  if(b.tagName!=="BUTTON") return;
  if(d.cofx!==undefined){ S.cof=null; render(); return; }
  if(d.btab){ S.btab=d.btab; S.blimit=20; render(); window.scrollTo(0,0); return; }
  if(d.bfilter!==undefined){ S.bfilter=!S.bfilter; render(); return; }
  if(d.cosel){ e.stopPropagation(); S.cosel=d.cosel; render(); return; }
  if(d.ttab){ S.ttab=d.ttab; render(); return; }
  if(d.setst&&S.param){ e.stopPropagation(); setStatus(S.param,d.setst); return; }
},true);
document.addEventListener("keydown",e=>{ if(e.key!=="Escape") return; if(S.comodal){ S.comodal=""; render(); } else if(S.bfilter){ S.bfilter=false; render(); } else { try{ closeMenu(); }catch(_){} } });
window.addEventListener("scroll",()=>{ const p=document.getElementById("gPageTop"); if(p) p.classList.toggle("on",window.scrollY>600); },{passive:true});
/* loading: app name + tips */
(function(){ const tips=["공고의 ☆를 누르면 관심 공고로 모입니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 다시 계산됩니다.","공고 목록은 내리면 계속 나옵니다.","공고 화면에서 옆으로 밀면 다음 공고로 넘어갑니다.","공고는 매일 아침 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)];
  const lg=document.querySelector(".x-boot .lg b"); if(lg) lg.textContent=appName(); })();
