/* ===== RECRUIT GK-UI: in-game UI language of Gakuen iDOLM@STER + Shirakami Fubuki key colour.
   Reference and mapping: job-radar/design-notes-gakumas.md. Replaces every screen of the base app.
     home        <- game home (key art, side glass buttons, banner, big main pill, arch nav, round corner buttons)
     RECRUIT     <- ranking list (grade + thumbnail + score rows) with text tabs and section band
     job detail  <- idol commu header + produce history panel + 3-colour parameters + step indicator + 3-button row
     companies   <- idol select (art, bracket subtitle, big name, card carousel)
     company     <- popup panel with tinted head and round X
     spec        <- section bands over glass panels
     CBT         <- training (研修) cards with CLEAR-style stamp
     sub screens <- grey capsule (home / ? / back) + round menu button ===== */
function appName(){ return "RECRUIT"; }
function gIco(n){ const P={
  home:'<path d="M4 10.5 12 5l8 5.5"/><path d="M6 10v9h12v-9"/><path d="M9.5 19v-5h5v5"/><path d="M12 5V3"/>',
  rec:'<rect x="5" y="4" width="14" height="16" rx="1.5"/><path d="M8.5 9h7M8.5 12.5h7M8.5 16h4"/>',
  saved:'<path d="M12 4.2l2.3 4.8 5.2.7-3.8 3.6.9 5.2L12 16l-4.6 2.5.9-5.2-3.8-3.6 5.2-.7z"/>',
  co:'<path d="M5 20V8l7-4 7 4v12"/><path d="M9 20v-4h6v4M9 10.5h.01M15 10.5h.01M12 10.5h.01M9 13.5h.01M15 13.5h.01M12 13.5h.01"/>',
  spec:'<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
  filter:'<path d="M4 6h16M7 12h10M10 18h4"/>', menu:'<path d="M5 7h14M5 12h14M5 17h14"/>',
  dia:'<path d="M12 3l9 9-9 9-9-9z"/><path d="M12 7.5 16.5 12 12 16.5 7.5 12z"/>',
  help:'<circle cx="12" cy="12" r="8.5"/><path d="M9.8 9.6a2.3 2.3 0 1 1 3.3 2.1c-.7.4-1.1.9-1.1 1.7v.5"/><path d="M12 17h.01"/>',
  back:'<path d="M12 6l-6 6 6 6M18 6l-6 6 6 6"/>', arrow:'<path d="M5 12h13M13 6l6 6-6 6"/>',
  clock:'<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>', q:'<path d="M5 6h14v10H9l-4 3z"/><path d="M9 10h6"/>',
  beta:'<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 15h9"/>',
  info:'<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/>', link:'<path d="M14 5h5v5M19 5l-8 8"/><path d="M18 14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h4"/>',
  hide:'<path d="M4 4l16 16"/><path d="M10.6 6.1A9.6 9.6 0 0 1 12 6c5 0 8.5 4.5 9 6-.3.9-1.3 2.4-2.9 3.7M6.6 7.6C4.6 9 3.4 11 3 12c.5 1.5 4 6 9 6 1.6 0 3-.4 4.2-1"/>',
  csv:'<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>', install:'<rect x="7" y="3" width="10" height="18" rx="2"/><path d="M12 8v6M9.5 11.5 12 14l2.5-2.5"/>' };
  return `<svg viewBox="0 0 24 24" aria-hidden="true">${P[n]||""}</svg>`; }
function gGrade(t){ return t>=90?["S","s"]:t>=80?["A+","a"]:t>=70?["A","a"]:t>=60?["B+","b"]:t>=50?["B","b"]:["C","c"]; }
function gNum(n,u){ return `<b class="g-n">${n}</b>${u?`<small class="g-u">${u}</small>`:""}`; }
function gDD(j){ if(j.closed) return `<span class="g-dd end">마감</span>`; const d=daysLeft(j.deadline_date);
  if(d===null) return `<span class="g-dd">${esc(dLabel(j))}</span>`; if(d===0) return `<span class="g-dd hot">오늘 마감</span>`;
  return `<span class="g-dd ${d<=3?"hot":""}"><small>D-</small>${d}</span>`; }
function gLogo(id,name){ const l=logoOf(id); return `<span class="g-ic">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:`<b>${esc(shortName(name||"")).slice(0,4)}</b>`}</span>`; }
function gThumb(j){ const a=artInfo(j).src;
  return `<span class="g-th">${a?`<img class="g-th-a" src="${a}" alt="" loading="lazy">`:`<span class="g-th-n"></span>`}${gLogo(j.company_id,j.company)}${isNew(j)?`<em class="g-tag">NEW</em>`:""}</span>`; }
function gBg(src){ return `<div class="g-kv" aria-hidden="true">${src?`<img src="${src}" alt="">`:""}</div>`; }
function gDateW(s){ if(!s) return ""; const d=new Date(s+"T00:00:00"); return isNaN(d)?s:`${d.getFullYear()}/${String(d.getMonth()+1).padStart(2,"0")}/${String(d.getDate()).padStart(2,"0")}`; }

/* ---------- shell ---------- */
function gCur(){ return S.route==="jobs"&&S.btab==="saved"?"saved":S.route==="job"?"jobs":S.route; }
function gTop(icon,t){ return `<header class="g-top"><h1 class="g-pill">${gIco(icon)}<span>${esc(t)}</span></h1><div class="g-top-r">${collectBtn()}</div></header>`; }
function gArc(){ const cur=gCur();
  const it=[["home","home","홈"],["jobs","rec","공고"],["saved","saved","관심"],["companies","co","회사"],["spec","spec","스펙"]];
  return `<nav class="g-nav" aria-label="화면">${it.map(([id,ic,l])=>{
    const at=`class="g-nav-i ${cur===id?"on":""}" ${cur===id?'aria-current="page"':""}`, inner=`${gIco(ic)}<span>${l}</span>`;
    return id==="saved"?`<button data-btabgo="saved" ${at}>${inner}</button>`:id==="jobs"?`<a href="#jobs" data-btabgo="rec" ${at}>${inner}</a>`:`<a href="#${id}" ${at}>${inner}</a>`; }).join("")}</nav>${gMenuBtn()}`; }
function gMenuBtn(){ const dot=openQuestions().length>0; return `<button class="g-rb r" id="menuBtn" aria-label="메뉴">${gIco("menu")}${dot?'<i class="g-dot"></i>':""}</button>`; }
function gCap(back){ return `<nav class="g-cap" aria-label="이동"><a href="#home" aria-label="홈">${gIco("home")}</a><i></i><a href="#install" aria-label="도움말">${gIco("help")}</a><i></i><a href="${esc(back||"#jobs")}" aria-label="뒤로">${gIco("back")}</a></nav>${gMenuBtn()}`; }
/* base views (spec, install, hidden) still call these */
function topbar(){ const T={install:["install","홈 화면에 추가"],hidden:["hide","제외 목록"],spec:["spec","스펙"],tests:["beta","CBT 모집"]}[S.route]||["dia",appName()]; return gTop(T[0],T[1]); }
function secHead(){ return ""; }
function tabbar(){ return ""; }
function baFoot(){ return ""; }
function menuHtml(){
  const it=[["#tests","beta","CBT 모집","베타 테스트 신청"],["#install","install","홈 화면에 추가","앱처럼 쓰기"],["#hidden","hide","제외 목록","숨긴 공고 · 회사"]];
  return `<div class="g-mn"><div class="g-pop-h"><h2>메뉴</h2><i></i></div><ul>${it.map(([h,ic,l,s])=>`<li><a href="${h}">${gIco(ic)}<span>${l}<small>${s}</small></span></a></li>`).join("")}<li><button id="menuCsv">${gIco("csv")}<span>CSV 내보내기<small>공고 목록 저장</small></span></button></li></ul></div>`;
}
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

/* ---------- HOME ---------- */
function gHome(){
  const open=S.jobs.filter(j=>!j.closed), t=today();
  const nToday=open.filter(j=>(j.added||"")>=t).length, nWeek=bPool("new").length;
  const nSoon=bPool("soon").filter(x=>daysLeft(x.j.deadline_date)<=7).length;
  const savedL=bPool("saved"), qs=openQuestions().length, nTest=S.tests.filter(x=>{const d=daysLeft(x.end);return d===null||d>=0;}).length;
  const picks=bPool("rec").filter(x=>artInfo(x.j).src).slice(0,5), hero=picks[0];
  const bi=Math.min(S.hbi||0,Math.max(picks.length-1,0)), bn=picks[bi];
  const due=savedL.filter(x=>{const d=daysLeft(x.j.deadline_date);return !x.j.closed&&d!==null&&d>=0&&d<=7;}).length;
  const side=(href,attr,ic,l,n,hot)=>`<${href?`a href="${href}"`:"button"} ${attr||""} class="g-sb">${gIco(ic)}${n?`<em class="${hot?"hot":""}">${n}</em>`:""}<span>${l}</span></${href?"a":"button"}>`;
  return `<div class="g-root g-home">${gBg(hero?artInfo(hero.j).src:"")}
    <div class="g-home-t">
      <a class="g-lv" href="#jobs" data-btabgo="new" aria-label="이번 주 새 공고 ${nWeek}건"><small>NEW</small><b>${nWeek}</b></a>
      <div class="g-res">${collectBtn()}<span class="g-res-p">${gIco("saved")}${gNum(savedL.length)}</span></div>
    </div>
    ${bn?`<a class="g-bn" href="#job-${esc(bn.j.id)}"><img src="${artInfo(bn.j).src}" alt=""><span class="g-bn-l">추천</span><span class="g-bn-t">${esc(shortName(bn.j.company))}</span></a>
      ${picks.length>1?`<div class="g-bn-d">${picks.map((_,i)=>`<button data-hbi="${i}" aria-label="${i+1}번 배너" aria-pressed="${i===bi}"></button>`).join("")}</div>`:""}`:""}
    <div class="g-side l">${side(null,'data-btabgo="soon"',"clock","마감 임박",nSoon,nSoon>0)}${side("#spec","","q","답할 질문",qs,qs>0)}</div>
    <div class="g-side r">${side(null,'data-btabgo="new"',"rec","새 공고",nWeek)}${side("#tests","","beta","CBT",nTest)}${side(null,'data-btabgo="saved"',"saved","관심 마감",due,due>0)}</div>
    ${hero?`<a class="g-hero-c" href="#job-${esc(hero.j.id)}"><span>${esc(shortName(hero.j.company))}</span><b>${esc(hero.j.title)}</b></a>`:""}
    <div class="g-main-b">${nToday?`<em class="g-tag">오늘 +${nToday}</em>`:""}<button class="g-big" data-btabgo="rec"><span>공고 보기</span><i aria-hidden="true"></i></button></div>
    ${stateNote()?`<div class="g-home-n">${stateNote()}</div>`:""}
    ${gArc()}</div>`;
}

/* ---------- RECRUIT list ---------- */
function gRow(x){ const j=x.j, sc=x.sc, st=S.status[j.id]?.status, lang=langTexts(j)[0], [g,gc]=gGrade(sc.total), a=artInfo(j).src;
  return `<li class="g-row ${j.closed?"closed":""} ${READ.has(j.id)?"read":""}"><a href="#job-${esc(j.id)}">
    <span class="g-ri ${a?"":"no"}">${a?`<img src="${a}" alt="" loading="lazy">`:""}<span class="g-ri-s"></span>
      <span class="g-gr ${gc}" aria-label="적합도 ${sc.total}점"><b>${g}</b><small>${sc.total}</small></span>
      ${gLogo(j.company_id,j.company)}${isNew(j)?`<em class="g-tag">NEW</em>`:""}</span>
    <span class="g-bd"><span class="g-co">${esc(shortName(j.company))}<i>${esc(locText(j))}</i></span>
      <span class="g-tt">${esc(j.title)}</span>
      <span class="g-mt"><span class="g-chip">${esc(typeOf(j).label)}</span>${gDD(j)}${lang?`<span class="g-lg">${esc(lang)}</span>`:""}</span></span></a>
    <button class="g-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${gIco("saved")}</button></li>`; }
function gPop(title,body,foot,close){ return `<div class="g-pop" role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="g-pop-in">
    <div class="g-pop-h"><h2>${esc(title)}</h2><i></i></div><div class="g-pop-b">${body}</div>${foot?`<div class="g-pop-f">${foot}</div>`:""}
  </div><button class="g-x" ${close} aria-label="닫기"></button></div>`; }
function gFilter(tab){ const opt=(attr,val,on,l)=>`<button ${attr}="${val}" aria-pressed="${on}">${l}</button>`;
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko,S.showIntern,S.showNonSub,S.showMinor].filter(Boolean).length;
  return gPop("조건",`
      <p class="g-pl">검색</p><div class="g-srch"><input id="qInput" type="search" placeholder="회사 · 게임 · 제목" value="${esc(S.q||"")}" autocomplete="off">${sugHtml()}</div>
      <p class="g-pl">국가</p><div class="g-opts">${COUNTRIES.map(([c,l])=>opt("data-country",c,(S.country||"all")===c,l)).join("")}</div>
      <p class="g-pl">직군</p><div class="g-opts">${[["","전체"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>opt("data-gotype",k,(S.jtype||"")===k,l)).join("")}</div>
      <p class="g-pl">포함</p><div class="g-opts"><button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button>${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사</button>`:""}</div>
      ${tab==="all"?`<p class="g-pl">정렬</p><div class="g-opts">${[["fit","적합도"],["new","최신"],["deadline","마감"]].map(([k,l])=>opt("data-sort",k,(S.sort||"fit")===k,l)).join("")}</div>`:""}`,
    `${nf?`<button class="g-btn2" data-fsreset>초기화</button>`:""}<button class="g-btn1" data-bfilter>${gIco("arrow")}<span>${gNum(S.listIds.length,"건 보기")}</span></button>`,"data-bfilter"); }
function gBand(label,count,extra){ return `<h2 class="g-band"><span>${label}</span>${count!=null?`<span class="g-band-c">${gNum(count,"건")}</span>`:""}${extra||""}</h2>`; }
function gJobs(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  const lim=S.blimit||20, saved=tab==="saved", label=saved?"관심 공고":bTabs().find(x=>x[0]===tab)[1];
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko].filter(Boolean).length, cof=S.cof&&S.watch.find(w=>w.id===S.cof);
  return `<div class="g-root">${gTop(saved?"saved":"rec",saved?"관심":"공고")}
  <nav class="g-tabs ft" aria-label="분류">${saved?`<span class="g-tabs-t">관심 공고</span>`:bTabs().map(([k,l],i)=>`${i?'<i aria-hidden="true">✦</i>':""}<button data-btab="${k}" aria-pressed="${tab===k}">${l}</button>`).join("")}<button class="g-fb ${nf?"on":""}" data-bfilter aria-label="조건">${gIco("filter")}${nf?`<b>${nf}</b>`:""}</button></nav>
  <main class="g-main">${stateNote()}
    ${gBand(esc(label),pool.length,(nf||cof)?`<button class="g-band-f" ${cof?'data-cofx':'data-bfilter'}>${cof?esc(shortName(cof.name))+" ✕":"조건 "+nf}</button>`:"")}
    ${pool.length?`<ul class="g-list">${pool.slice(0,lim).map(gRow).join("")}</ul>${pool.length>lim?`<div class="g-more" data-more aria-hidden="true"></div>`:""}`
      :`<p class="g-empty">${saved?"관심 공고가 없습니다.<br>공고의 ☆를 누르면 여기에 모입니다.":"조건에 맞는 공고가 없습니다."}</p>`}
  </main>${S.bfilter?gFilter(tab):""}${gArc()}</div>`;
}

/* ---------- job detail ---------- */
function gJob(){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param), back=_baseHash&&!_baseHash.startsWith("#job")?_baseHash:"#jobs";
  if(!j) return `<div class="g-root">${gTop("rec","공고")}<main class="g-main">${stateNote()}${S.ready?`<p class="g-empty">공고를 찾을 수 없습니다</p>`:""}</main>${gCap(back)}</div>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id);
  const bd=(S.bodies||{})[j.id]||{}; const J0={...j,raw:bd.raw||j.raw,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]; const needTr=!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  const J2=tr?{...J0,duties:tr.duties||[],quals:tr.quals||[],prefs:tr.prefs||[],summary:tr.summary||j.summary}:J0;
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, w=S.watch.find(x=>x.id===j.company_id), nv=navInfo(), [g,gc]=gGrade(sc.total);
  const lines=a=>(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<li>${esc(x)}</li>`).join("");
  const sec=(h,a)=>(a||[]).length?`<h3 class="g-h3">${h}</h3><ul class="g-ul">${lines(a)}</ul>`:"";
  const miss=sc.reqs.filter(r=>r.kind==="must"&&r.status==="no"), ask=sc.reqs.filter(r=>r.status==="ask"||r.answered);
  const d=daysLeft(j.deadline_date), art=artInfo(j).src, langs=langTexts(j);
  const steps=["관심","지원 예정","지원함","결과 대기","종료"], si=steps.indexOf(st);
  const posted=j.added||j.posted, tl=[posted?["게시",gDateW(posted),0]:null,["오늘",gDateW(today()),1],j.deadline_date?["마감",gDateW(j.deadline_date),d!==null&&d>=0&&d<=3?2:0]:null].filter(Boolean);
  return `<div class="g-root g-jobv">${gBg(art)}${gTop("rec","공고")}
  <main class="g-main">
    <section class="g-id">
      <p class="g-id-s">${esc(j.company)}</p>
      <h2 class="g-id-n">${esc(j.title)}</h2>
      ${j.title_original&&j.title_original!==j.title?`<p class="g-id-r">${esc(j.title_original)}</p>`:""}
      <p class="g-id-p"><span>근무지</span>${esc(j.location||locText(j))}</p>
      ${nv?`<p class="g-id-x">${gNum(nv.i+1)}<small> / ${nv.n}</small></p>`:""}
    </section>
    <article class="g-panel g-hist">
      <div class="g-hist-h"><span>${esc(t.label)}</span>${isNew(j)?`<em class="g-pp">NEW</em>`:""}<time>${gDateW(posted)}</time></div>
      <div class="g-hist-s"><span class="g-gr big ${gc}"><b>${g}</b></span><span class="g-score">${gNum(sc.total,"점")}<small>적합도</small></span>
        <span class="g-hist-ic" ${w?`data-comodal="${esc(w.id)}" role="button" tabindex="0" aria-label="회사 정보"`:""}>${gLogo(j.company_id,j.company)}</span></div>
      <div class="g-par">
        <div class="p1"><small>마감</small><b>${j.closed?"마감":d===null?esc(dLabel(j)):d===0?"오늘":gNum(d,"일")}</b><i>${j.deadline_date?esc(j.deadline_date.slice(5).replace("-","/")):"&nbsp;"}</i></div>
        <div class="p2"><small>언어</small><b class="t">${esc(langs[0]||"조건 없음")}</b><i>${langs.length>1?`외 ${langs.length-1}개`:"&nbsp;"}</i></div>
        <div class="p3"><small>경력</small><b class="t">${esc(yearsText(j))}</b><i>${sc.gap>0?`<span class="red">${Math.ceil(sc.gap/12)}년 부족</span>`:"&nbsp;"}</i></div>
      </div>
      ${miss.length?`<p class="g-warn">필수 조건 ${miss.length}개가 부족합니다</p>`:""}
    </article>
    <div class="g-step" role="group" aria-label="지원 단계">${steps.map((s,i)=>`<button data-setst="${s}" class="${i<=si?"on":""} ${i===si?"cur":""}" aria-pressed="${i===si}"><b>${i+1}</b><span>${s}</span></button>`).join("")}</div>
    ${tl.length>1?`<article class="g-panel"><h3 class="g-h3 first">일정</h3><ol class="g-tl">${tl.map(([l,v,k])=>`<li class="${k===1?"now":k===2?"hot":""}"><b>${l}</b><span>${v}</span></li>`).join("")}</ol></article>`:""}
    <article class="g-panel g-doc">
      ${needTr&&!tr?`<p><button class="g-btn2 sm" id="trBtn" data-id="${esc(j.id)}" ${S.trBusy===j.id?"disabled":""}>${S.trBusy===j.id?"번역 중…":"한국어로 번역"}</button></p>`:""}
      ${sec("담당 업무",J2.duties)}${sec("지원 자격",J2.quals)}${sec("우대 사항",J2.prefs)}${sec("근무 조건",j.conditions)}
      ${!(J2.duties||[]).length&&J2.summary?`<h3 class="g-h3">요약</h3><p class="g-p">${esc(J2.summary)}</p>`:""}
      ${miss.length?`<h3 class="g-h3">부족한 조건</h3><ul class="g-ul">${miss.map(r=>`<li class="red">${esc(r.text)}</li>`).join("")}</ul>`:""}
      ${ask.length?`<h3 class="g-h3">답할 질문</h3>${ask.map(r=>`<p class="g-askq">${esc(r.text)}</p>${ansBtns(r)}`).join("")}`:""}
      <h3 class="g-h3">출처</h3><p class="g-p sub">${esc(j.source||"")} · 확인 ${esc(j.checked||"")}</p>
      ${J0.raw?`<details class="g-raw"><summary>원문 펼치기</summary><pre>${esc(J0.raw)}</pre></details>`:""}
      <p class="g-doc-x"><button data-x="${esc(j.id)}">${gIco("hide")}${hidJ?"제외됨":"이 공고 제외"}</button></p>
    </article>
  </main>
  <div class="g-act"><button class="g-btn2 ${st?"on":""}" id="saveBtn">${gIco("saved")}<span>${st?"저장됨":"관심"}</span></button><a class="g-btn1" href="${esc(j.url)}" target="_blank" rel="noopener">${gIco("arrow")}<span>원문 보기</span></a>${w?`<button class="g-btn2" data-comodal="${esc(w.id)}">${gIco("co")}<span>회사</span></button>`:`<span></span>`}</div>
  ${gCap(back)}${S.comodal?gCoModal():""}</div>`;
}

/* ---------- company popup ---------- */
function gCoModal(){
  const w=S.watch.find(x=>x.id===S.comodal); if(!w) return "";
  const c=S.companies.find(x=>x.id===w.id), js=S.jobs.filter(j=>j.company_id===w.id&&!j.closed), art=js.map(j=>artInfo(j).src).find(Boolean);
  return gPop(w.name,`${art?`<div class="g-pop-img"><img src="${art}" alt="">${gLogo(w.id,w.name)}</div>`:""}
      <p class="g-p">${esc(coI(w).summary||w.category_label||"")}</p><div class="g-ci">${coInfo(w)}${c?companyCard(c):w.info?infoCard(w):""}</div>`,
    `${w.careers_url?`<a class="g-btn2" href="${esc(w.careers_url)}" target="_blank" rel="noopener">${gIco("link")}<span>채용 페이지</span></a>`:""}${js.length?`<button class="g-btn1" data-cof="${esc(w.id)}" data-btabgo="all">${gIco("arrow")}<span>${gNum(js.length,"건 보기")}</span></button>`:""}
     <button class="g-btn3" data-hide="co" data-hid="${esc(w.id)}">이 회사 제외</button>`,'data-comodal=""');
}

/* ---------- companies: idol-select layout ---------- */
function gCo(){
  let list=[...S.watch];
  if(S.wcat&&S.wcat!=="all") list=list.filter(w=>w.category===S.wcat);
  const wq=(S.wq||"").trim().toLowerCase(); if(wq) list=list.filter(w=>(w.name+" "+(w.id||"")).toLowerCase().includes(wq));
  const jobsOf=id=>S.jobs.filter(j=>j.company_id===id&&!j.closed);
  list.sort((a,b)=>(jobsOf(b.id).length-jobsOf(a.id).length)||a.name.localeCompare(b.name));
  let i=list.findIndex(w=>w.id===S.cosel); if(i<0) i=0; const sel=list[i];
  const js=sel?jobsOf(sel.id).map(j=>({j,sc:score(j)})).sort((a,b)=>b.sc.total-a.sc.total):[], ci=sel?coI(sel):{};
  const art=js.map(x=>artInfo(x.j).src).find(Boolean), lim=S.wlimit||60;
  return `<div class="g-root g-cov">${gBg(art)}${gTop("co","회사")}
  <main class="g-main">${stateNote()}
    ${sel?`<section class="g-id r">
      <p class="g-id-s">[${esc(sel.category_label||"게임사")}]</p>
      <h2 class="g-id-n" data-comodal="${esc(sel.id)}" role="button" tabindex="0">${esc(sel.name)}</h2>
      <p class="g-id-m"><span>${gIco("rec")}${gNum(js.length,"건")}</span><span>${esc(CNAME[sel.country]||sel.country||"")}</span>${ci.size?`<span>${esc(ci.size)}</span>`:""}</p>
      <button class="g-btn2 sm" data-comodal="${esc(sel.id)}">${gIco("info")}<span>회사 정보</span></button>
    </section>`:""}
    <div class="g-cof"><input id="wqInput" type="search" placeholder="회사 검색" value="${esc(S.wq||"")}" autocomplete="off">
      <div class="g-tabs sm">${WCAT.map(([k,l],n)=>`${n?'<i aria-hidden="true">✦</i>':""}<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}">${l}</button>`).join("")}</div></div>
    <div class="g-cards" data-sx="cards">${list.slice(0,lim).map(w=>{ const n=jobsOf(w.id).length; return `<button data-cosel="${esc(w.id)}" aria-pressed="${sel&&sel.id===w.id}" class="g-cc">${gLogo(w.id,w.name)}<span>${esc(shortName(w.name))}</span>${n?`<em>${n}</em>`:""}</button>`; }).join("")}${list.length>lim?`<button id="wMore" class="g-cc more"><span>+${list.length-lim}</span></button>`:""}</div>
    ${sel?(js.length?`${gBand(esc(shortName(sel.name))+" 공고",js.length)}<ul class="g-list">${js.slice(0,8).map(gRow).join("")}</ul>${js.length>8?`<button class="g-btn2 wide" data-cof="${esc(sel.id)}" data-btabgo="all"><span>공고 ${js.length}건 모두 보기</span></button>`:""}`:`<p class="g-empty">지금 열린 공고가 없습니다</p>`):`<p class="g-empty">조건에 맞는 회사가 없습니다</p>`}
  </main>${S.comodal?gCoModal():""}${gArc()}</div>`;
}

/* ---------- spec: section bands over glass panels ---------- */
function gSpec(){
  const full=viewSpec(), cut=full.indexOf("<main"); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="g-main g-spec">');
  const KO={LANGUAGE:"언어",PRIORITY:"회사 우선순위",CONDITIONS:"근무 조건",CAREER:"게임 경력",NOTES:"이력 메모",THEME:"화면 테마",PWA:"폰 앱"};
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>{ const sub=b.replace(/^\/\/\s*/,""); return `<details class="g-sec" data-k="spec-${a}" ${a==="LANGUAGE"?"open":""}><summary class="g-band"><span>${KO[a]||sub}</span><small>${KO[a]&&sub!==KO[a]?sub:""}</small><i class="g-chev"></i></summary><div class="g-panel">`; });
  h=h.replace(/<details( open)?><summary class="gh"[^>]*>[\s\S]*?<\/summary>/,'<div class="g-sync">').replace(/<\/details>\s*<\/section>/,'</div></section>');
  h=h.replace(/<section class="grp">/g,'<details class="g-sec" data-k="spec-sync"><summary class="g-band"><span>동기화</span><small>선택</small><i class="g-chev"></i></summary><div class="g-panel">');
  h=h.replace(/<\/section>/g,'</div></details>');
  return `<div class="g-root">${gTop("spec","스펙")}${h}${gArc()}</div>`;
}

/* ---------- CBT: training cards ---------- */
function gTests(){
  const all=[...S.tests].sort((a,b)=>(a.end||"9999").localeCompare(b.end||"9999"));
  const on=S.ttab||"open", isOpen=x=>{ const d=daysLeft(x.end); return d===null||d>=0; };
  const list=all.filter(x=>on==="open"?isOpen(x):!isOpen(x));
  return `<div class="g-root">${gTop("beta","CBT 모집")}
  <nav class="g-tabs" aria-label="분류"><button data-ttab="open" aria-pressed="${on==="open"}">모집 중</button><i aria-hidden="true">✦</i><button data-ttab="end" aria-pressed="${on==="end"}">마감</button></nav>
  <main class="g-main">${stateNote()}${gBand(on==="open"?"모집 중":"마감",list.length)}
    ${list.length?`<div class="g-tc">${list.map(x=>{ const d=daysLeft(x.end), end=d!==null&&d<0;
      return `<article class="g-tcc ${end?"end":""}"><span class="g-tcc-a">${esc((x.game||"?").slice(0,1))}</span><h3>【${esc(x.kind||"CBT")}】${esc(x.game)}</h3>
        <p>${esc(x.company||"")}${x.platform?` · ${esc(x.platform)}`:""}</p><p class="sub">모집 ${x.start?esc(x.start.slice(5)):"?"} ~ ${x.end?esc(x.end.slice(5)):"미정"}</p>
        ${end?`<span class="g-stamp">END</span>`:`<span class="g-tcc-d">${d===null?"상시":gNum(d,"일")}</span>`}
        ${x.url?`<a class="g-btn1 sm" href="${esc(x.url)}" target="_blank" rel="noopener"><span>${end?"보기":"신청하기"}</span></a>`:""}</article>`; }).join("")}</div>`
      :S.ready?`<p class="g-empty">${on==="open"?"모집 중인 테스트가 없습니다":"마감된 테스트가 없습니다"}</p>`:""}
  </main>${gCap("#home")}</div>`;
}

/* ---------- routing ---------- */
function viewFor(r){ return r==="companies"?gCo():r==="spec"?gSpec():r==="tests"?gTests():r==="jobs"?gJobs()
  :r==="install"?`<div class="g-root g-sub">${viewInstall()}${gCap("#home")}</div>`:r==="hidden"?`<div class="g-root g-sub">${viewHidden()}${gCap("#spec")}</div>`:gHome(); }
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
  if(d.btabgo){ e.preventDefault(); e.stopPropagation(); S.cof=d.cof||null; try{ closeMenu(); }catch(_){} S.comodal=""; bGo(d.btabgo); return; }
  if(d.comodal!==undefined){ e.preventDefault(); e.stopPropagation(); S.comodal=d.comodal; render(); return; }
  if(b.tagName!=="BUTTON") return;
  if(d.cofx!==undefined){ S.cof=null; render(); return; }
  if(d.hbi!==undefined){ S.hbi=+d.hbi; render(); return; }
  if(d.btab){ S.btab=d.btab; S.blimit=20; render(); window.scrollTo(0,0); return; }
  if(d.bfilter!==undefined){ S.bfilter=!S.bfilter; render(); return; }
  if(d.cosel){ e.stopPropagation(); S.cosel=d.cosel; render(); return; }
  if(d.ttab){ S.ttab=d.ttab; render(); return; }
  if(d.setst&&S.param){ e.stopPropagation(); setStatus(S.param,d.setst); return; }
},true);
document.addEventListener("keydown",e=>{ if(e.key!=="Escape") return; if(S.comodal){ S.comodal=""; render(); } else if(S.bfilter){ S.bfilter=false; render(); } });
/* loading: app name + tips */
(function(){ const tips=["공고의 ☆를 누르면 관심 공고로 모입니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 다시 계산됩니다.","공고 목록은 내리면 계속 나옵니다.","공고 화면에서 옆으로 밀면 다음 공고로 넘어갑니다.","공고는 하루 세 번 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)];
  const lg=document.querySelector(".x-boot .lg b"); if(lg) lg.textContent=appName(); })();
