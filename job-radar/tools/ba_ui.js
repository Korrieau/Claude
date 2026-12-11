/* ===== RECRUIT (BA-UI v4): mobile job tool in the bluearchive.jp visual language (job-radar/design-notes-bluearchive.md).
   Site elements are reused for what they do best, adapted to the job workflow:
     top bar + bottom tab bar (site nav: navy, cyan top marker)       -> moving between screens with one tap
     home key art + button stack + comic entries                       -> today's tasks (new / deadline / saved / questions) + top picks
     marquee + category tabs + fankit cards (title strip + art)        -> RECRUIT list with the facts needed to choose (company, place, D-day, language, fit), endless scroll
     student-ID card + news article paper                              -> job detail: key facts first, posting text below, fixed action bar
     character page / fankit modal / FAQ / fankit                      -> companies / company info / my spec / CBT */
function appName(){ return "RECRUIT"; }
function baNav(){ return [["home","HOME","홈"],["jobs","RECRUIT","공고"],["saved","SAVED","관심"],["companies","COMPANY","회사"],["spec","SPEC","스펙"]]; }
function baCur(){ if(S.route==="job") return "jobs"; if(S.route==="jobs"&&S.btab==="saved") return "saved"; return S.route; }
function baBg(desk,mob,blur){ return `<div class="b-bg ${blur?"blur":""}" aria-hidden="true"><picture>${mob?`<source media="(max-width:899px)" srcset="${mob}">`:""}<img src="${desk}" alt=""></picture><i></i></div>`; }
function bLink(id,attr,inner){ return id==="saved"?`<button data-btabgo="saved" ${attr}>${inner}</button>`:`<a href="#${id}" ${id==="jobs"?'data-btabgo="rec"':""} ${attr}>${inner}</a>`; }
function topbar(){
  const cur=baCur(), back=S.route==="job";
  return `<header class="b-hd">${back?`<a class="b-backb" href="${esc(_baseHash&&!_baseHash.startsWith("#job")?_baseHash:"#jobs")}" aria-label="목록으로"></a>`:`<button class="b-burger" id="menuBtn" aria-label="메뉴"><i></i><i></i><i></i></button>`}
  <a class="b-logo" href="#home">${appName()}</a>
  <nav class="b-nav" aria-label="메뉴">${baNav().map(([id,en])=>bLink(id,cur===id?'aria-current="page"':"",en)).join("")}<a href="#tests" ${cur==="tests"?'aria-current="page"':""}>BETA</a></nav>
  <div class="b-hr">${collectBtn()}</div></header>`;
}
function tabbar(){ if(S.route==="job") return ""; const cur=baCur();
  return `<nav class="b-tab" aria-label="화면">${baNav().map(([id,en,ko])=>bLink(id,cur===id?'aria-current="page"':"",`<small>${en}</small><span>${ko}</span>`)).join("")}</nav>`; }
function menuHtml(){
  return `<ul class="b-mn"><li><a href="#tests"><small>BETA</small><span>CBT 모집</span></a></li><li><a href="#install"><small>APP</small><span>홈 화면에 추가</span></a></li><li><a href="#hidden"><small>HIDDEN</small><span>제외 목록</span></a></li><li><button id="menuCsv"><small>EXPORT</small><span>CSV 내보내기</span></button></li></ul>`;
}
function secHead(en,num,cap,ko){ const T={Spec:"내 스펙",Install:"홈 화면에 추가",Hidden:"제외 목록"}; return `<div class="b-title"><h1>${T[en]||esc(en)}</h1><p>${esc(en.toUpperCase())}</p></div>`; }
function baFoot(){ return `<footer class="b-ft"><nav><a href="#jobs" data-btabgo="rec">공고</a><a href="#companies">회사</a><a href="#spec">내 스펙</a><a href="#tests">CBT 모집</a></nav><p>${appName()}</p></footer>`; }

/* posting visuals */
function bIcon(j,cls){ const l=logoOf(j.company_id), a=artInfo(j).src;
  return `<span class="b-ic ${cls||""}">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:a?`<img class="cov" src="${a}" alt="" loading="lazy">`:`<b>${esc(shortName(j.company)).slice(0,4)}</b>`}</span>`; }
function bArt(j){ const a=artInfo(j).src; return a?`<img src="${a}" alt="" loading="lazy">`:`<span class="b-noart">${bIcon(j)}</span>`; }
function bDD(j){ const d=daysLeft(j.deadline_date), hot=d!==null&&d>=0&&d<=3; return `<em class="b-dd ${hot?"hot":""}">${esc(j.closed?"마감":dLabel(j))}</em>`; }
function bDateW(s){ if(!s) return ""; const d=new Date(s+"T00:00:00"); return isNaN(d)?s:`${d.getFullYear()}-${d.getMonth()+1}-${d.getDate()}(${["일","월","화","수","목","금","토"][d.getDay()]})`; }

/* job pools */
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
function bStrip(){
  const news=[...S.news].sort((a,b)=>String(b.date||b.added||"").localeCompare(String(a.date||a.added||""))).slice(0,5);
  const s=news.length?news.map(n=>`【${n.kind==="hiring"?"채용":"소식"}】${esc(n.title||"")}`).join("　　　　"):`【공고】전체 ${S.jobs.length}건`;
  return `<div class="b-strip"><div class="b-strip-in"><span>${s}</span><span aria-hidden="true">${s}</span></div></div>`;
}

/* ---------- HOME: today's tasks on the key art ---------- */
function baHome(){
  const open=S.jobs.filter(j=>!j.closed), t=today();
  const nToday=open.filter(j=>(j.added||"")>=t).length, nWeek=bPool("new").length;
  const nSoon=bPool("soon").filter(x=>daysLeft(x.j.deadline_date)<=7).length;
  const savedL=bPool("saved"), qs=openQuestions().length;
  const dueSaved=savedL.filter(x=>{const d=daysLeft(x.j.deadline_date);return !x.j.closed&&d!==null&&d>=0&&d<=7;});
  const picks=bPool("rec").slice(0,6);
  const d=new Date(), wd=["일","월","화","수","목","금","토"][d.getDay()];
  return `${topbar()}${baBg("ba/classroom.webp","ba/hero-m.webp")}
  <main class="b-page b-home">${stateNote()}
    <div class="b-home-c"><b>${appName()}</b><small>${d.getMonth()+1}월 ${d.getDate()}일 ${wd}요일</small></div>
    <p class="b-slogan" aria-hidden="true"><span>오늘의 공고를</span><span>작은 기회로</span></p>
    <div class="b-stack">
      <button class="b-st-a" data-btabgo="new"><span>새 공고</span><b>${nWeek}</b><small>오늘 ${nToday}건 추가</small></button>
      <button class="b-st-b" data-btabgo="soon"><span>마감 임박</span><b>${nSoon}</b><small>7일 안</small></button>
      <div class="b-st-c"><button data-btabgo="saved"><span>관심</span><b>${savedL.length}</b></button><a href="#spec"><span>답할 질문</span><b>${qs}</b></a></div>
    </div>
    ${dueSaved.length?`<a class="b-due" href="#job-${esc(dueSaved[0].j.id)}"><span class="b-tag">관심 마감</span><span class="b-due-t">${esc(dueSaved[0].j.company)} · ${esc(dueSaved[0].j.title)}</span>${bDD(dueSaved[0].j)}</a>`:""}
    ${picks.length?`<section class="b-picks"><h2>추천 공고</h2><div class="b-picks-l">${picks.map(x=>`<a class="b-entry" href="#job-${esc(x.j.id)}"><span class="b-entry-a">${bArt(x.j)}${bIcon(x.j,"sm")}</span><em>${esc(shortName(x.j.company))}</em><span class="b-entry-t">${esc(x.j.title)}</span></a>`).join("")}</div></section>`:""}
  </main>${tabbar()}`;
}

/* ---------- RECRUIT: tabs + cards, endless scroll ---------- */
function bCard(x){ const j=x.j, sc=x.sc, st=S.status[j.id]?.status, langs=langTexts(j);
  return `<article class="b-jc ${j.closed?"closed":""} ${READ.has(j.id)?"read":""}"><a href="#job-${esc(j.id)}">
    <header>${esc(j.title)}</header>
    <span class="b-jc-a">${bArt(j)}${bIcon(j,"sm")}${isNew(j)?`<i class="b-new">NEW</i>`:""}</span>
    <span class="b-jc-b"><span class="b-jc-co"><b>${esc(j.company)}</b><small>${esc(locText(j))}</small></span>
      <span class="b-jc-m"><span class="b-tag">${esc(typeOf(j).label)}</span>${bDD(j)}${langs[0]?`<span class="b-lang">${esc(langs[0])}</span>`:""}</span>
      <span class="b-fit"><small>FIT</small>${sc.total}</span></span></a>
    <button class="b-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${st?"★":"☆"}</button></article>`; }
function baJobs(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  const lim=S.blimit||20, saved=tab==="saved";
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko,S.showIntern,S.showNonSub,S.showMinor].filter(Boolean).length;
  const opt=(attr,val,on,l)=>`<button ${attr}="${val}" aria-pressed="${on}">${l}</button>`;
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}${saved?"":bStrip()}
  <div class="b-sub">${saved?`<div class="b-sub-t">관심 공고 <b>${pool.length}</b></div>`:`<nav class="b-tabs">${bTabs().map(([k,l])=>`<button data-btab="${k}" aria-pressed="${tab===k}">${l}</button>`).join("")}</nav>`}
    <button class="b-fbtn ${nf?"on":""}" data-bfilter aria-expanded="${!!S.bfilter}">${nf?`조건 ${nf}`:"조건"}</button></div>
  ${S.bfilter?`<div class="b-filter">
      <p class="b-q">Q：검색</p><div class="b-a"><input id="qInput" type="search" placeholder="회사·게임·제목" value="${esc(S.q||"")}" autocomplete="off">${sugHtml()}</div>
      <p class="b-q">Q：국가</p><div class="b-a b-opts">${COUNTRIES.map(([c,l])=>opt("data-country",c,(S.country||"all")===c,l)).join("")}</div>
      <p class="b-q">Q：직군</p><div class="b-a b-opts">${[["","전체"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>opt("data-gotype",k,(S.jtype||"")===k,l)).join("")}</div>
      <p class="b-q">Q：포함</p><div class="b-a b-opts"><button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button>${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사</button>`:""}</div>
      ${tab==="all"?`<p class="b-q">Q：정렬</p><div class="b-a b-opts">${[["fit","적합도"],["new","최신"],["deadline","마감"]].map(([k,l])=>opt("data-sort",k,(S.sort||"fit")===k,l)).join("")}</div>`:""}
      <div class="b-a b-opts end">${nf?`<button data-fsreset>초기화</button>`:""}<button class="go" data-bfilter>닫기</button></div></div>`:""}
  <main class="b-page b-rec">${stateNote()}
    <p class="b-count">${saved?"":esc(bTabs().find(x=>x[0]===tab)[1])+" "}<b>${pool.length}</b>건</p>
    ${pool.length?`<div class="b-jcs">${pool.slice(0,lim).map(bCard).join("")}</div>${pool.length>lim?`<div class="b-sentinel" data-more aria-hidden="true"></div>`:""}`
      :`<p class="b-empty">${saved?"관심 공고가 없습니다. 공고의 ☆를 누르세요.":"조건에 맞는 공고가 없습니다."}</p>`}
  </main>${tabbar()}`;
}

/* ---------- job detail: banner + student card + article paper + action bar ---------- */
function baJob(){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param);
  if(!j) return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}<main class="b-page">${stateNote()}${S.ready?`<p class="b-empty">공고를 찾을 수 없습니다</p>`:""}</main>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id);
  const bd=(S.bodies||{})[j.id]||{}; const J0={...j,raw:bd.raw||j.raw,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]; const needTr=!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  const J2=tr?{...J0,duties:tr.duties||[],quals:tr.quals||[],prefs:tr.prefs||[],summary:tr.summary||j.summary}:J0;
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, w=S.watch.find(x=>x.id===j.company_id), nv=navInfo();
  const lines=a=>(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<li>${esc(x)}</li>`).join("");
  const sec=(h,a)=>(a||[]).length?`<h3>【${h}】</h3><ul>${lines(a)}</ul>`:"";
  const miss=sc.reqs.filter(r=>r.kind==="must"&&r.status==="no"), ask=sc.reqs.filter(r=>r.status==="ask"||r.answered);
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}
  <main class="b-page b-job">
    <figure class="b-jb">${bArt(j)}${nv?`<span class="b-jn">${nv.i+1} / ${nv.n}</span>`:""}</figure>
    <article class="b-card">
      <p class="b-card-n"><i></i>${esc(j.company)}</p>
      <h1 class="b-card-t">${esc(j.title)}</h1>
      <p class="b-card-l">마감:<b class="${(()=>{const d=daysLeft(j.deadline_date);return d!==null&&d>=0&&d<=3?"hot":"";})()}">${esc(j.closed?"마감":dLabel(j))}</b>${j.deadline_date?` (${esc(j.deadline_date)})`:""}</p>
      <p class="b-card-l">적합도:<b>${sc.total}</b>${miss.length||sc.gap>0?` <span class="red">${esc([miss.length?`필수 ${miss.length}개 부족`:"",sc.gap>0?`경력 ${Math.ceil(sc.gap/12)}년 부족`:""].filter(Boolean).join(", "))}</span>`:""}</p>
      <p class="b-card-l">언어:${esc(langTexts(j).join(", ")||"조건 없음")}</p>
      <p class="b-card-l">경력:${esc(yearsText(j))}</p>
      <p class="b-card-l">근무지:${esc(j.location||locText(j))}</p>
      <span class="b-card-e" ${w?`data-comodal="${esc(w.id)}" role="button" aria-label="회사 정보"`:""}>${bIcon(j)}</span>
    </article>
    ${st?`<div class="b-sts">${["관심","지원 예정","지원함","결과 대기","종료"].map(s=>`<button data-setst="${s}" aria-pressed="${st===s}">${s}</button>`).join("")}</div>`:""}
    <article class="b-paper">
      <h2>【${esc(t.label)}】${esc(j.title)}</h2><p class="b-paper-d">${bDateW(j.added||j.posted)}</p><hr>
      ${needTr&&!tr?`<p><button class="b-dl sm" id="trBtn" data-id="${esc(j.id)}" ${S.trBusy===j.id?"disabled":""}>${S.trBusy===j.id?"번역 중…":"한국어로 번역"}</button></p>`:""}
      ${sec("담당 업무",J2.duties)}${sec("지원 자격",J2.quals)}${sec("우대 사항",J2.prefs)}${sec("근무 조건",j.conditions)}
      ${!(J2.duties||[]).length&&J2.summary?`<h3>【요약】</h3><p>${esc(J2.summary)}</p>`:""}
      ${ask.length?`<h3>【답할 질문】</h3>${ask.map(r=>`<p class="b-askq">${esc(r.text)}</p>${ansBtns(r)}`).join("")}`:""}
      ${miss.length?`<h3>【부족한 조건】</h3><ul>${miss.map(r=>`<li class="red">${esc(r.text)}</li>`).join("")}</ul>`:""}
      <h3>【출처】</h3><p>${esc(j.source||"")} · 확인 ${esc(j.checked||"")}</p>
      ${J0.raw?`<details class="b-raw"><summary>원문 펼치기</summary><pre>${esc(J0.raw)}</pre></details>`:""}
      <p class="b-paper-x">${w?`<button data-comodal="${esc(w.id)}">회사 정보</button>`:""}<button data-x="${esc(j.id)}">${hidJ?"제외됨":"이 공고 제외"}</button></p>
    </article>
  </main>
  <div class="b-act"><a class="b-dl" href="${esc(j.url)}" target="_blank" rel="noopener">원문 보기</a><button class="b-dl ${st?"on":""}" id="saveBtn">${st?"★ 저장됨":"☆ 관심 저장"}</button></div>
  ${S.comodal?bCoModal():""}`;
}

/* ---------- company info: fankit modal ---------- */
function bCoModal(){
  const w=S.watch.find(x=>x.id===S.comodal); if(!w) return "";
  const c=S.companies.find(x=>x.id===w.id), js=S.jobs.filter(j=>j.company_id===w.id&&!j.closed);
  const art=js.map(j=>artInfo(j).src).find(Boolean);
  return `<div class="b-modal" role="dialog" aria-modal="true" aria-label="${esc(w.name)}"><div class="b-modal-in">
    <div class="b-modal-h">${esc(w.name)}<button class="b-x" data-comodal="" aria-label="닫기"></button></div>
    <div class="b-modal-b"><div class="b-modal-img">${art?`<img src="${art}" alt="">`:`<span class="b-noart">${logoOf(w.id)?`<span class="b-ic"><img src="${esc(logoOf(w.id))}" alt=""></span>`:""}</span>`}</div>
      <div class="b-modal-r"><p>${esc(coI(w).summary||w.category_label||"")}</p>${coInfo(w)}${c?companyCard(c):w.info?infoCard(w):""}
        ${w.careers_url?`<a class="b-dl" href="${esc(w.careers_url)}" target="_blank" rel="noopener">채용 페이지</a>`:""}
        ${js.length?`<button class="b-dl" data-cof="${esc(w.id)}" data-btabgo="all">공고 ${js.length}건 보기</button>`:""}
        <button class="b-dl dim" data-hide="co" data-hid="${esc(w.id)}">이 회사 제외</button></div></div></div></div>`;
}

/* ---------- CHARACTER: companies ---------- */
function baCo(){
  let list=[...S.watch];
  if(S.wcat&&S.wcat!=="all") list=list.filter(w=>w.category===S.wcat);
  const wq=(S.wq||"").trim().toLowerCase(); if(wq) list=list.filter(w=>(w.name+" "+(w.id||"")).toLowerCase().includes(wq));
  const jobsOf=id=>S.jobs.filter(j=>j.company_id===id&&!j.closed);
  list.sort((a,b)=>(jobsOf(b.id).length-jobsOf(a.id).length)||a.name.localeCompare(b.name));
  let i=list.findIndex(w=>w.id===S.cosel); if(i<0) i=0; const sel=list[i];
  const js=sel?jobsOf(sel.id).map(j=>({j,sc:score(j)})).sort((a,b)=>b.sc.total-a.sc.total):[]; const ci=sel?coI(sel):{};
  const art=js.map(x=>artInfo(x.j).src).find(Boolean);
  const lg=id=>logoOf(id)?`<img src="${esc(logoOf(id))}" alt="">`:"";
  return `${topbar()}${baBg("ba/char.webp","ba/char-m.webp")}
  <main class="b-page b-co">${stateNote()}
    <aside class="b-embs" aria-label="회사">
      <div class="b-embs-f"><input id="wqInput" type="search" placeholder="회사 검색" value="${esc(S.wq||"")}" autocomplete="off">
        <div class="b-tabs sm">${WCAT.map(([k,l])=>`<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}">${l}</button>`).join("")}</div></div>
      <div class="b-embs-l" data-sx="embs">${list.slice(0,S.wlimit||60).map(w=>`<button data-cosel="${esc(w.id)}" aria-pressed="${sel&&sel.id===w.id}"><span class="b-emb">${lg(w.id)||`<b>${esc(shortName(w.name)).slice(0,5)}</b>`}</span><small>${esc(shortName(w.name))}</small></button>`).join("")}${list.length>(S.wlimit||60)?`<button id="wMore" class="more"><span class="b-emb">+${list.length-(S.wlimit||60)}</span></button>`:""}</div>
    </aside>
    ${sel?`<section class="b-co-c">
      ${art?`<img class="b-co-art" src="${art}" alt="">`:""}
      <article class="b-card" data-comodal="${esc(sel.id)}" role="button" tabindex="0" aria-label="${esc(sel.name)} 회사 정보">
        <p class="b-card-n"><i></i>${esc(sel.name)}</p>
        <p class="b-card-t">${esc(sel.category_label||"")}</p>
        <p class="b-card-l">국가:${esc(CNAME[sel.country]||sel.country||"")}</p>
        <p class="b-card-l">공고:<b>${js.length}</b>건</p>
        ${coHQ(ci)?`<p class="b-card-l">본사:${esc(coHQ(ci))}</p>`:""}
        ${ci.size?`<p class="b-card-l">규모:${esc(ci.size)}</p>`:""}
        <span class="b-card-e">${lg(sel.id)?`<span class="b-ic">${lg(sel.id)}</span>`:""}</span>
      </article>
      ${js.length?`<div class="b-jcs">${js.slice(0,6).map(bCard).join("")}</div>${js.length>6?`<button class="b-dl" data-cof="${esc(sel.id)}" data-btabgo="all">공고 ${js.length}건 모두 보기</button>`:""}`:`<p class="b-empty">지금 열린 공고가 없습니다</p>`}
    </section>`:`<p class="b-empty">조건에 맞는 회사가 없습니다</p>`}
  </main>${S.comodal?bCoModal():""}${tabbar()}`;
}

/* ---------- FAQ: my spec ---------- */
function baSpec(){
  const full=viewSpec(), cut=full.indexOf("<main"); const top=full.slice(0,cut); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="b-page b-spec">');
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>`<details class="b-faq" data-k="spec-${a}"><summary><i class="sq"></i><b>${a}</b><span>${b.replace(/^\/\/\s*/,"")}</span><i class="tri"></i></summary><div class="b-a">`);
  h=h.replace(/<section class="grp">/g,'<details class="b-faq" data-k="spec-sync"><summary><i class="sq"></i><b>SYNC</b><span>동기화</span><i class="tri"></i></summary><div class="b-a">');
  h=h.replace(/<\/section>/g,'</div></details>');
  const tb=topbar(); return top.replace(tb,tb+baBg("ba/system.webp","ba/news-m.webp",true))+h+tabbar();
}

/* ---------- FANKIT: CBT ---------- */
function baTests(){
  const all=[...S.tests].sort((a,b)=>(a.end||"9999").localeCompare(b.end||"9999"));
  const on=S.ttab||"open", isOpen=x=>{ const d=daysLeft(x.end); return d===null||d>=0; };
  const list=all.filter(x=>on==="open"?isOpen(x):!isOpen(x));
  return `${topbar()}${baBg("ba/fankit.webp",null,true)}
  <main class="b-page b-fk">${stateNote()}<div class="b-title"><h1>CBT 모집</h1><p>BETA TEST</p></div>
    <div class="b-types"><button data-ttab="open" aria-pressed="${on==="open"}">모집 중</button><button data-ttab="end" aria-pressed="${on==="end"}">마감</button></div>
    ${list.length?`<div class="b-fk-g">${list.map(x=>{ const d=daysLeft(x.end); return `<a class="b-fkc" ${x.url?`href="${esc(x.url)}" target="_blank" rel="noopener"`:""}><header>${esc(x.game)}<em>${d===null?"":d<0?"END":"D-"+d}</em></header><span class="b-fkc-a txt"><span>${esc(x.company||"")}${x.platform?` · ${esc(x.platform)}`:""}</span><span>모집:${x.start?esc(x.start):"-"} ~ ${x.end?esc(x.end):"미정"}</span><span>테스트:${esc(x.test_period||"미정")}</span></span></a>`; }).join("")}</div>`
      :S.ready?`<p class="b-empty">${on==="open"?"모집 중인 테스트가 없습니다":"마감된 테스트가 없습니다"}</p>`:""}
  </main>${tabbar()}`;
}

/* ---------- routing ---------- */
function viewFor(r){ return r==="companies"?baCo():r==="spec"?baSpec():r==="tests"?baTests():r==="jobs"?baJobs():r==="install"?viewInstall()+tabbar():r==="hidden"?viewHidden()+tabbar():baHome(); }
function renderDesk(){ const side=$("#side"), pane=$("#pane"), bg=$("#paneBg"); document.body.classList.remove("dk","dock","split"); [side,pane,bg].forEach(el=>{ if(el){ el.hidden=true; el.innerHTML=""; } }); }
var _bio=null;
function render(){
  if(_rq){ cancelAnimationFrame(_rq); _rq=0; }
  const app=$("#app"), key=S.route+":"+(S.param||"")+":"+(S.btab||""), same=key===S.lastRoute, st=same?uiSnap(app):null;
  if(!same){ S.lastRoute=key; S.comodal=""; if(S.route==="jobs") S.blimit=20; }
  app.className="app b-app r-"+S.route;
  app.innerHTML=S.route==="job"?baJob():viewFor(S.route);
  if(st) uiRestore(app,st); else if(!same) window.scrollTo(0,0);
  renderDesk();
  if(S.route==="job"&&S.param&&(S.allJobs||[]).some(x=>x.id===S.param)) markRead(S.param);
  if(_bio) _bio.disconnect();
  const sen=app.querySelector("[data-more]");
  if(sen&&"IntersectionObserver" in window){ _bio=new IntersectionObserver(es=>{ if(es.some(e=>e.isIntersecting)){ _bio.disconnect(); S.blimit=(S.blimit||20)+20; render(); } },{rootMargin:"600px"}); _bio.observe(sen); }
}
function bGo(tab){ S.btab=tab; S.blimit=20; S.reach="all"; if(location.hash!=="#jobs") location.hash="#jobs"; else render(); }
document.addEventListener("click",e=>{
  const b=e.target.closest("button,a,[data-comodal]"); if(!b) return;
  const d=b.dataset;
  if(d.btabgo){ e.preventDefault(); e.stopPropagation(); S.cof=d.cof||null; try{ closeMenu(); }catch(_){} bGo(d.btabgo); return; }
  if(d.comodal!==undefined){ e.preventDefault(); e.stopPropagation(); S.comodal=d.comodal; render(); return; }
  if(b.tagName!=="BUTTON") return;
  if(d.btab){ S.btab=d.btab; S.blimit=20; render(); window.scrollTo(0,0); return; }
  if(d.bfilter!==undefined){ S.bfilter=!S.bfilter; render(); return; }
  if(d.cosel){ e.stopPropagation(); S.cosel=d.cosel; render(); return; }
  if(d.ttab){ S.ttab=d.ttab; render(); return; }
  if(d.setst&&S.param){ setStatus(S.param,d.setst); return; }
},true);
document.addEventListener("keydown",e=>{ if(e.key==="Escape"&&S.comodal){ S.comodal=""; render(); } });
/* loading: app name + tips */
(function(){ const tips=["공고의 ☆를 누르면 관심 공고로 모입니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 다시 계산됩니다.","공고 목록은 내리면 계속 나옵니다.","공고 화면에서 옆으로 밀면 다음 공고로 넘어갑니다.","공고는 하루 세 번 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)];
  const lg=document.querySelector(".x-boot .lg b"); if(lg) lg.textContent=appName(); })();
