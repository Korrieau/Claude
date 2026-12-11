/* ===== BA-UI: Job Radar screens built on the bluearchive.jp site structure (see design-notes-bluearchive.md).
   Each page = fixed full-screen background art + one central piece, like the official pages:
     HOME      -> key art, centre logo, vertical slogan, bottom-left button stack, banner tiles (top pick / newest)
     NEWS      -> scrolling headline strip + news board (3x2 cells on the official board frame), arrows to page, MORE -> list
     list      -> numbered pages, filters in a FAQ-style black row
     job       -> student-ID card + the posting's banner where the character art stands, type-box tabs
     CHARACTER -> companies: emblem column, student-ID card, company banner, posting thumbnails, arrows
     FAQ       -> my spec, FANKIT -> CBT cards
   Postings always show their own company logo (icon) and banner art; Blue Archive art is only the page background.
   Data, scoring and the older event handlers are reused unchanged. */
function baNav(){ return [["home","홈","HOME"],["jobs","공고","JOBS"],["saved","관심","SAVED"],["companies","회사","COMPANY"],["spec","내 스펙","SPEC"],["tests","CBT","BETA"]]; }
function baCur(){ if(S.route==="job") return "jobs"; if(S.route==="jobs"&&S.btab==="saved") return "saved"; return S.route; }
function tabbar(){ return ""; }
function baBg(desk,mob,blur){ return `<div class="b-bg ${blur?"blur":""}" aria-hidden="true"><picture>${mob?`<source media="(max-width:767px)" srcset="${mob}">`:""}<img src="${desk}" alt=""></picture><i></i></div>`; }
function topbar(){
  const cur=baCur();
  return `<header class="b-hd"><button class="b-burger" id="menuBtn" aria-label="메뉴 열기"><i></i><i></i><i></i></button>
  <a class="b-logo" href="#home" aria-label="Job Radar 홈">${baLogoSvg()}</a>
  <nav class="b-nav" aria-label="메뉴">${baNav().map(([id,l,en])=>{ const on=cur===id?'aria-current="page"':"";
    return id==="saved"?`<button data-btabgo="saved" ${on}>${en}<small>${l}</small></button>`:`<a href="#${id}" ${id==="jobs"?'data-btabgo="rec"':""} ${on}>${en}<small>${l}</small></a>`; }).join("")}</nav>
  <div class="b-hr">${collectBtn()}</div></header>`;
}
function baLogoSvg(big){
  return `<span class="b-lg ${big?"big":""}"><b>JOB RADAR</b><svg viewBox="0 0 200 60" aria-hidden="true"><ellipse cx="104" cy="30" rx="92" ry="17" transform="rotate(-8 104 30)" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M128 2 L86 58" stroke="currentColor" stroke-width="1.6"/></svg><em>JobRadar</em></span>`;
}
function secHead(en,num,cap,ko){ const T={Spec:"내 스펙",Install:"홈 화면에 추가",Hidden:"제외 목록"}; return `<div class="b-title"><h1>${T[en]||esc(en)}</h1><p>${esc(en.toUpperCase())}</p></div>`; }
function menuHtml(){
  const cur=baCur();
  return `<div class="b-mn-h"><button class="b-mn-x" id="menuClose" aria-label="메뉴 닫기">✕</button>${baLogoSvg()}</div>
  <ul class="b-mn">${baNav().map(([id,l,en])=>{ const on=cur===id?'aria-current="page"':""; const inner=`<b>${en}</b><span>${l}</span>`;
    return `<li>${id==="saved"?`<button data-btabgo="saved" ${on}>${inner}</button>`:`<a href="#${id}" ${id==="jobs"?'data-btabgo="rec"':""} ${on}>${inner}</a>`}</li>`; }).join("")}</ul>
  <div class="b-mn-s"><a href="#install">홈 화면에 추가</a><a href="#hidden">제외 목록</a><button id="menuCsv">CSV 내보내기</button></div>`;
}
function baFoot(){ return `<footer class="b-ft"><nav><a href="#jobs" data-btabgo="rec">공고</a><a href="#companies">회사</a><a href="#spec">내 스펙</a><a href="#tests">CBT 모집</a><a href="#install">홈 화면에 추가</a></nav><p>JOB RADAR · 공고 ${S.jobs.length} · 회사 ${S.watch.length} · ${collectDoneTxt(COLLECT.meta||{})}</p></footer>`; }

/* posting visuals: company logo (icon) and the posting's banner art */
function bIcon(j,cls){ const l=logoOf(j.company_id), a=artInfo(j).src;
  return `<span class="b-ic ${cls||""}">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:a?`<img class="cov" src="${a}" alt="" loading="lazy">`:`<b>${esc(shortName(j.company)).slice(0,4)}</b>`}</span>`; }
function bBanner(j,cls){ const a=artInfo(j).src;
  return `<span class="b-bn ${cls||""} ${a?"":"none"}">${a?`<img src="${a}" alt="" loading="lazy">`:""}${bIcon(j,"on-bn")}</span>`; }
function bDD(j){ const d=daysLeft(j.deadline_date), hot=d!==null&&d>=0&&d<=3; return `<em class="${hot?"hot":""}">${esc(j.closed?"마감":dLabel(j))}</em>`; }
function bDate(s){ return s?String(s).slice(0,10):"----"; }

/* ---------- shared job pools ---------- */
function bBase(){
  let L=S.jobs.map(j=>({j,sc:score(j)}));
  const q=(S.q||"").trim().toLowerCase();
  if(q) L=L.filter(x=>[x.j.title,x.j.title_original,x.j.company,x.j.game,x.j.location].join(" ").toLowerCase().includes(q));
  if(S.cof) L=L.filter(x=>x.j.company_id===S.cof);
  if(S.jtype) L=L.filter(x=>(TYPES[x.j.job_type]?x.j.job_type:"service")===S.jtype);
  if(S.country==="etc") L=L.filter(x=>!MAIN_C.includes(x.j.country)); else if(S.country&&S.country!=="all") L=L.filter(x=>x.j.country===S.country);
  if(S.ko) L=L.filter(x=>x.sc.koWanted);
  if(S.newOnly) L=L.filter(x=>!x.j.closed&&isSince(x.j));
  return L;
}
const B_TABS=[["rec","추천","RECOMMEND"],["soon","마감 임박","DEADLINE"],["new","새 공고","NEW"],["saved","관심","SAVED"],["all","전체","ALL"]];
function bPool(tab){
  const base=bBase(), open=base.filter(x=>!x.j.closed);
  const weekAgo=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  if(tab==="saved") return (S.allJobs||S.jobs).filter(j=>S.status[j.id]).map(j=>({j,sc:score(j)})).sort((a,b)=>(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999"));
  if(tab==="soon") return open.filter(x=>{const d=daysLeft(x.j.deadline_date);return d!==null&&d>=0&&d<=21}).sort((a,b)=>a.j.deadline_date.localeCompare(b.j.deadline_date)||b.sc.total-a.sc.total);
  if(tab==="new") return open.filter(x=>(x.j.added||"")>=weekAgo).sort((a,b)=>(b.j.added||"").localeCompare(a.j.added||"")||b.sc.total-a.sc.total);
  if(tab==="rec") return open.filter(x=>x.sc.mustNo===0&&S.status[x.j.id]?.status!=="종료").sort((a,b)=>b.sc.total-a.sc.total);
  const s=S.sort||"fit";
  return base.sort(s==="new"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.j.added||"").localeCompare(a.j.added||"")||(b.sc.total-a.sc.total)
    :s==="deadline"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999")
    :(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.sc.total-a.sc.total));
}

/* ---------- HOME ---------- */
function baHome(){
  const open=S.jobs.filter(j=>!j.closed), t=today();
  const nNew=open.filter(j=>(j.added||"")>=t).length, nWeek=bPool("new").length;
  const nSoon=open.filter(j=>{const d=daysLeft(j.deadline_date);return d!==null&&d>=0&&d<=7}).length;
  const nSaved=(S.allJobs||S.jobs).filter(j=>S.status[j.id]).length;
  const top=bPool("rec")[0], fresh=bPool("new")[0]||bPool("rec")[1];
  const qs=openQuestions().length;
  const tile=(x,label)=>x?`<a class="b-tile" href="#job-${esc(x.j.id)}">${bBanner(x.j)}<span class="b-tile-t"><em>${label}</em><b>${esc(x.j.title)}</b><small>${esc(x.j.company)}</small></span></a>`:"";
  return `${topbar()}${baBg("ba/classroom.webp","ba/hero-m.webp")}
  <main class="b-page b-home">${stateNote()}
    <div class="b-home-c">${baLogoSvg(true)}<p class="b-date">${t.replaceAll("-",".")} · 서브컬처 게임 PM 채용 레이더</p></div>
    <p class="b-slogan" aria-hidden="true"><span>오늘의 공고를</span><span>작은 기회로</span></p>
    <div class="b-tiles">${tile(top,"오늘의 추천")}${tile(fresh,"새 공고")}</div>
    <div class="b-stack">
      <button class="b-st-a" data-btabgo="new"><b>오늘 새 공고 ${nNew}</b><small>이번 주 ${nWeek}건</small></button>
      <button class="b-st-b" data-btabgo="soon"><span class="b-st-ic">⏱</span><span><b>마감 임박</b><small>7일 안 ${nSoon}건</small></span></button>
      <div class="b-st-c"><button data-btabgo="saved"><b>★ 관심</b><small>${nSaved}건</small></button><a href="#spec"><b>${qs?`답할 질문 ${qs}`:"내 스펙"}</b><small>${qs?"점수 올리기":"설정"}</small></a></div>
    </div>
  </main>`;
}

/* ---------- NEWS: board ---------- */
function bCell(x){ if(!x) return `<div class="b-cell none"></div>`; const j=x.j, st=S.status[j.id]?.status;
  return `<a class="b-cell ${READ.has(j.id)?"read":""}" href="#job-${esc(j.id)}"><div class="b-cell-h"><span class="b-tag">${esc(typeOf(j).label)}</span><time>${bDate(j.added)}</time></div>
    <div class="b-cell-m">${bIcon(j)}<div><b>${esc(j.title)}</b><small>${esc(j.company)} · ${esc(locText(j))}</small></div></div>
    <div class="b-cell-f"><span class="b-fit">${x.sc.total}</span>${bDD(j)}${st?`<span class="b-sv">★</span>`:""}<span class="b-rm">Read more</span></div></a>`; }
function bTabsHtml(tab,pool){
  return `<nav class="b-tabs" aria-label="공고 분류">${B_TABS.map(([k,l])=>`<button data-btab="${k}" aria-pressed="${tab===k}">${l}<small>${k===tab?pool.length:bPool(k).length}</small></button>`).join("")}
    <button class="b-srch-b" data-bsearch aria-label="검색과 국가" aria-expanded="${!!S.bsearch}"><svg viewBox="0 0 24 24" width="18" height="18"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M15.5 15.5L21 21" stroke="currentColor" stroke-width="2.4"/></svg></button></nav>`;
}
function bFindHtml(){
  if(!(S.bsearch||S.q||(S.country&&S.country!=="all")||filterChips().length)) return "";
  return `<div class="b-find">
      <label class="b-q"><input id="qInput" type="search" placeholder="회사·게임·제목 검색" value="${esc(S.q||"")}" autocomplete="off" role="combobox" aria-expanded="${sugList().length>0}" aria-controls="sug">${S.q?`<button id="qClear" aria-label="검색어 지우기">✕</button>`:""}</label>${sugHtml()}
      <div class="b-cty">${COUNTRIES.map(([c,l])=>`<button data-country="${c}" aria-pressed="${(S.country||"all")===c}">${l}</button>`).join("")}</div>
      ${filterChips().length?`<div class="b-fs">${filterChips().map(([k,l])=>`<button data-fsx="${k}">${esc(l)} ✕</button>`).join("")}<button class="clr" data-fsreset>초기화</button></div>`:""}</div>`;
}
function bStrip(){
  const news=[...S.news].sort((a,b)=>String(b.date||b.added||"").localeCompare(String(a.date||a.added||""))).slice(0,5);
  const s=news.length?news.map(n=>`【${n.kind==="hiring"?"채용":"소식"}】${esc(n.title||"")}`).join("　　　"):"【안내】공고는 하루 세 번 자동으로 새로 모입니다";
  return `<div class="b-strip"><div class="b-strip-in"><span>${s}</span><span aria-hidden="true">${s}</span></div></div>`;
}
function baJobs(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  if((S.bmode||"board")==="list") return baList(tab,pool);
  const per=6, pages=Math.max(1,Math.ceil(pool.length/per)), pg=Math.min(S.bpage||0,pages-1); S.bpage=pg;
  const cells=pool.slice(pg*per,pg*per+per);
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}${bStrip()}
  <main class="b-page b-news">${stateNote()}${bTabsHtml(tab,pool)}${bFindHtml()}
    <div class="b-board-w">
      <button class="b-arr prev" data-bpg="-1" ${pg<=0?"disabled":""} aria-label="이전 6건"></button>
      <section class="b-board" aria-label="${esc(B_TABS.find(x=>x[0]===tab)[1])} 공고 ${pool.length}건" data-swipe="bpg">
        ${pool.length?[0,1,2].map(c=>`<div class="b-col c${c}">${bCell(cells[c*2])}<i class="b-stp" aria-hidden="true"></i>${bCell(cells[c*2+1])}</div>`).join("")
          :`<div class="b-none"><b>${tab==="saved"?"저장한 공고가 없습니다":"공고가 없습니다"}</b><span>${tab==="saved"?"공고 화면의 ☆ 관심 저장을 누르세요":"다른 분류를 골라 보세요"}</span></div>`}
      </section>
      <button class="b-arr next" data-bpg="1" ${pg>=pages-1?"disabled":""} aria-label="다음 6건"></button>
    </div>
    <div class="b-board-f"><span class="b-pgn"><b>${pg+1}</b> / ${pages}</span><button class="b-more" data-bmode="list">MORE<i></i></button></div>
  </main>${baFoot()}`;
}
function baList(tab,pool){
  const per=20, pages=Math.max(1,Math.ceil(pool.length/per)), pg=Math.min(S.lpage||0,pages-1); S.lpage=pg;
  const rows=pool.slice(pg*per,pg*per+per);
  const s0=Math.max(0,Math.min(pg-2,pages-5)), nums=[]; for(let i=s0;i<Math.min(pages,s0+5);i++) nums.push(i);
  const nf=[S.showNonSub,S.showIntern,S.showMinor,S.jtype,S.ko].filter(Boolean).length;
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}
  <main class="b-page b-lst">${stateNote()}
    <div class="b-lst-h"><button class="b-back" data-bmode="board"><span>BACK</span></button><div class="b-title sm"><h1>${esc(B_TABS.find(x=>x[0]===tab)[1])}</h1><p>${pool.length} POSTINGS</p></div></div>
    ${bTabsHtml(tab,pool)}${bFindHtml()}
    <details class="b-faq" data-k="lfilter"><summary><i class="sq"></i><b>FILTER</b><span>세부 조건${nf?` · ${nf}개 적용`:""}</span><i class="tri"></i></summary><div class="b-faq-b">
      <div class="b-chips">${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴 포함 ${S.internCount}</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외 포함 ${S.nonSubCount}</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사 포함 ${S.minorCount}</button>`:""}<button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button></div>
      <div class="b-chips">${[["","전체 직군"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>`<button data-gotype="${k}" aria-pressed="${(S.jtype||"")===k}">${l}</button>`).join("")}</div>
      ${tab==="all"?`<div class="b-chips">${[["fit","적합도순"],["new","최신순"],["deadline","마감순"]].map(([k,l])=>`<button data-sort="${k}" aria-pressed="${(S.sort||"fit")===k}">${l}</button>`).join("")}</div>`:""}
    </div></details>
    <section class="b-rows">${rows.map(({j,sc})=>{ const st=S.status[j.id]?.status;
      return `<a class="b-row ${READ.has(j.id)?"read":""} ${j.closed?"closed":""}" href="#job-${esc(j.id)}">${bBanner(j,"sm")}
        <span class="b-row-b"><span class="b-row-h"><span class="b-tag">${esc(typeOf(j).label)}</span>${isNew(j)?`<span class="b-new">NEW</span>`:""}<time>${bDate(j.added)}</time></span>
          <b>${esc(j.title)}</b><small>${esc(j.company)} · ${esc(locText(j))} · ${bDD(j)}</small></span>
        <span class="b-fit">${sc.total}</span><button class="b-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${st?"★":"☆"}</button></a>`; }).join("")||`<div class="b-none"><b>공고가 없습니다</b></div>`}</section>
    <nav class="b-pager" aria-label="페이지">${pg>0?`<button data-lpg="${pg-1}" aria-label="이전 페이지">‹</button>`:""}${nums.map(i=>`<button data-lpg="${i}" aria-current="${i===pg}">${i+1}</button>`).join("")}${pg<pages-1?`<button data-lpg="${pg+1}" aria-label="다음 페이지">›</button>`:""}</nav>
  </main>${baFoot()}`;
}

/* ---------- job detail: student ID + banner ---------- */
function baJob(){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param);
  if(!j) return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}<main class="b-page">${stateNote()}${S.ready?`<div class="b-none"><b>공고를 찾을 수 없습니다</b><a href="#jobs">공고로 돌아가기</a></div>`:""}</main>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id), hidC=(prof().hidden_cos||[]).includes(j.company_id);
  const bd=(S.bodies||{})[j.id]||{}; const J0={...j,raw:bd.raw||j.raw,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]; const needTr=!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  const J2=tr?{...J0,duties:tr.duties||[],quals:tr.quals||[],prefs:tr.prefs||[],summary:tr.summary||j.summary}:J0;
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, c=S.companies.find(x=>x.id===j.company_id), w=S.watch.find(x=>x.id===j.company_id);
  const lst=a=>`<ul>${(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
  const chip=s=>({ok:["ok","충족"],part:["part","일부"],no:["no","부족"],ask:["ask","답변 필요"]}[s]||["ask","답변 필요"]);
  const reqRow=r=>{const [cl,lb]=chip(r.status);return `<div class="b-req"><span class="b-chip ${cl}">${lb}</span><div><b>${esc(r.text)}</b><small>${r.kind==="must"?"필수":r.kind==="plus"?"우대":"경력"} · ${r.pts}/${r.max}점</small>${r.status==="ask"?`<p>${esc(r.reason)}</p>${ansBtns(r)}`:r.answered?ansBtns(r):""}</div></div>`;};
  const tab=S.jtab||"post", nv=navInfo(), a=artInfo(j).src, lg=logoOf(j.company_id);
  const body=tab==="fit"?`${(sc.mustNo||sc.gap>0)?`<p class="b-alert">${[sc.mustNo?`필수 조건 ${sc.mustNo}개 부족`:"",sc.gap>0?`경력 약 ${Math.ceil(sc.gap/12)}년 부족`:""].filter(Boolean).join(" · ")}${sc.cap!=null?` · 점수 상한 ${sc.cap}점`:""}</p>`:sc.ask?`<p class="b-alert">답할 질문 ${sc.ask}개. 답하면 같은 질문이 있는 공고에도 반영됩니다.</p>`:""}
      ${sc.reqs.filter(r=>r.kind==="must").map(reqRow).join("")}${sc.reqs.filter(r=>r.kind==="plus").map(reqRow).join("")}${reqRow(sc.career)}`
    :tab==="co"?`${coInfo(w)||""}${c?companyCard(c):(w&&w.info)?infoCard(w):""}${!w&&!c?`<p class="b-note">회사 정보가 아직 없습니다.</p>`:""}
      <div class="b-acts">${w&&w.careers_url?`<a class="b-btn2" href="${esc(w.careers_url)}" target="_blank" rel="noopener">채용 페이지</a>`:""}<button class="b-btn3" data-hide="co" data-hid="${esc(j.company_id)}">${hidC?"이 회사 다시 보기":"이 회사 공고 전부 제외"}</button></div>`
    :tab==="raw"?(J0.raw?`<pre class="b-raw">${esc(J0.raw)}</pre>`:`<p class="b-note">저장된 원문이 없습니다.</p>`)
    :`${needTr&&!tr?`<p class="b-alert">원문(${esc(j.lang_original_label||"외국어")})만 있는 공고입니다. <button class="b-btn" id="trBtn" data-id="${esc(j.id)}" ${S.trBusy===j.id?"disabled":""}>${S.trBusy===j.id?"번역 중…":"한국어로 번역"}</button></p>`:""}
      ${(J2.duties||[]).length?`<h3>담당 업무</h3>${lst(J2.duties)}`:""}${(J2.quals||[]).length?`<h3>지원 자격</h3>${lst(J2.quals)}`:""}${(J2.prefs||[]).length?`<h3>우대 사항</h3>${lst(J2.prefs)}`:""}${(j.conditions||[]).length?`<h3>근무 조건</h3>${lst(j.conditions)}`:""}
      ${!(J2.duties||[]).length?`<p class="b-note">${esc(J2.summary||"")}</p>`:""}`;
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}
  <main class="b-page b-job">
    <div class="b-job-nav"><a class="b-back" href="#jobs"><span>BACK</span></a>${nv?`<span class="b-jn"><button class="b-arr sm prev" data-nav="-1" ${nv.i<=0?"disabled":""} aria-label="이전 공고"></button><small>${nv.i+1} / ${nv.n}</small><button class="b-arr sm next" data-nav="1" ${nv.i>=nv.n-1?"disabled":""} aria-label="다음 공고"></button></span>`:""}</div>
    <div class="b-job-g">
      <figure class="b-art ${a?"":"none"}">${a?`<img src="${a}" alt="">`:""}${bIcon(j,"big")}</figure>
      <article class="b-id">
        <div class="b-id-in">
          <h1><i></i>${esc(j.company)}</h1>
          <p class="b-id-sub">${esc(j.title)}</p>
          <dl><div><dt>직무</dt><dd>${esc(t.label)}</dd></div><div><dt>근무지</dt><dd>${esc(locText(j))}</dd></div><div><dt>경력</dt><dd>${esc(yearsText(j))}</dd></div><div><dt>언어</dt><dd>${esc(langTexts(j).join(" · ")||"조건 없음")}</dd></div><div><dt>마감</dt><dd>${bDD(j)}${j.deadline_date?` ${esc(j.deadline_date.replaceAll("-","."))}`:""}</dd></div></dl>
          <div class="b-id-fit"><small>FIT</small><b>${sc.total}</b></div>
        </div>
        <span class="b-emb">${lg?`<img src="${esc(lg)}" alt="">`:`<b>${esc(shortName(j.company)).slice(0,4)}</b>`}</span>
      </article>
    </div>
    <div class="b-acts"><a class="b-btn" href="${esc(j.url)}" target="_blank" rel="noopener">원문 보기</a><button class="b-btn2 ${st?"on":""}" id="saveBtn">${st?`★ ${esc(st)}`:"☆ 관심 저장"}</button><button class="b-btn3" data-x="${esc(j.id)}">${hidJ?"제외됨":"제외"}</button></div>
    ${st?`<div class="b-sts">${["관심","지원 예정","지원함","결과 대기","종료"].map(s=>`<button data-setst="${s}" aria-pressed="${st===s}">${s}</button>`).join("")}</div>`:""}
    <nav class="b-types">${[["post","공고 내용"],["fit","적합도"],["co","회사"],["raw","원문"]].map(([k,l])=>`<button data-jtab="${k}" aria-pressed="${tab===k}">${l}${k==="fit"&&sc.ask?` ·${sc.ask}`:""}</button>`).join("")}</nav>
    <section class="b-doc">${body}</section>
  </main>${baFoot()}`;
}

/* ---------- CHARACTER: companies ---------- */
function baCo(){
  let list=[...S.watch];
  if(S.wcat&&S.wcat!=="all") list=list.filter(w=>w.category===S.wcat);
  if(S.wcountry==="etc") list=list.filter(w=>!MAIN_C.includes(w.country)); else if(S.wcountry&&S.wcountry!=="all") list=list.filter(w=>w.country===S.wcountry);
  const wq=(S.wq||"").trim().toLowerCase(); if(wq) list=list.filter(w=>(w.name+" "+(w.id||"")).toLowerCase().includes(wq));
  const jobsOf=id=>S.jobs.filter(j=>j.company_id===id&&!j.closed);
  list.sort((a,b)=>(jobsOf(b.id).length-jobsOf(a.id).length)||a.name.localeCompare(b.name));
  let i=list.findIndex(w=>w.id===S.cosel); if(i<0) i=0; const sel=list[i];
  const js=sel?jobsOf(sel.id).map(j=>({j,sc:score(j)})).sort((a,b)=>b.sc.total-a.sc.total):[];
  const ci=sel?coI(sel):{}, m=sel?(WMETHOD[sel.method]||["",sel.method||""]):null;
  const art=js.map(x=>artInfo(x.j).src).find(Boolean);
  const emb=w=>`<span class="b-ic emb">${logoOf(w.id)?`<img src="${esc(logoOf(w.id))}" alt="">`:`<b>${esc(shortName(w.name)).slice(0,4)}</b>`}</span>`;
  return `${topbar()}${baBg("ba/char.webp","ba/char-m.webp")}
  <main class="b-page b-co">${stateNote()}
    <aside class="b-embs" aria-label="회사">
      <div class="b-embs-f"><label class="b-q sm"><input id="wqInput" type="search" placeholder="회사 검색" value="${esc(S.wq||"")}" autocomplete="off"></label>
        <div class="b-cats">${WCAT.map(([k,l])=>`<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}">${l}</button>`).join("")}</div></div>
      <div class="b-embs-l" data-sx="embs">${list.slice(0,S.wlimit||60).map(w=>`<button data-cosel="${esc(w.id)}" aria-pressed="${sel&&sel.id===w.id}" title="${esc(w.name)}">${emb(w)}<small>${esc(shortName(w.name))}</small></button>`).join("")}${list.length>(S.wlimit||60)?`<button id="wMore" class="b-emb-more">+${list.length-(S.wlimit||60)}</button>`:""}</div>
    </aside>
    ${sel?`<section class="b-co-c">
      <div class="b-co-g">
        <article class="b-id">
          <div class="b-id-in"><h1><i></i>${esc(sel.name)}</h1><p class="b-id-sub">${esc(sel.category_label||"")}${sel.ip_focus?" · IP 사업":""}</p>
            <dl><div><dt>국가</dt><dd>${esc(CNAME[sel.country]||sel.country||"")}</dd></div><div><dt>열린 공고</dt><dd>${js.length}건</dd></div>${coHQ(ci)?`<div><dt>본사</dt><dd>${esc(coHQ(ci))}</dd></div>`:""}${ci.size?`<div><dt>규모</dt><dd>${esc(ci.size)}</dd></div>`:""}<div><dt>확인</dt><dd>${esc(m[1]||"")}</dd></div></dl></div>
          <span class="b-emb">${logoOf(sel.id)?`<img src="${esc(logoOf(sel.id))}" alt="">`:`<b>${esc(shortName(sel.name)).slice(0,4)}</b>`}</span>
        </article>
        <figure class="b-art ${art?"":"none"}">${art?`<img src="${art}" alt="">`:""}</figure>
      </div>
      <div class="b-acts">${sel.careers_url?`<a class="b-btn" href="${esc(sel.careers_url)}" target="_blank" rel="noopener">채용 페이지</a>`:""}${js.length?`<button class="b-btn2" data-cof="${esc(sel.id)}" data-btabgo="all">공고 ${js.length}건 보기</button>`:""}<button class="b-btn3" data-hide="co" data-hid="${esc(sel.id)}">제외</button></div>
      <div class="b-thumbs-w"><button class="b-arr prev" data-cosel="${esc((list[i-1]||sel).id)}" ${i<=0?"disabled":""} aria-label="이전 회사"></button>
        <div class="b-thumbs" data-sx="cojobs">${js.length?js.slice(0,12).map(({j,sc})=>`<a class="b-th" href="#job-${esc(j.id)}" title="${esc(j.title)}">${bBanner(j)}<span><b>${esc(j.title)}</b><small>${bDD(j)} · FIT ${sc.total}</small></span></a>`).join(""):`<p class="b-note">지금 열린 공고가 없습니다.</p>`}</div>
        <button class="b-arr next" data-cosel="${esc((list[i+1]||sel).id)}" ${i>=list.length-1?"disabled":""} aria-label="다음 회사"></button></div>
    </section>`:`<div class="b-none"><b>조건에 맞는 회사가 없습니다</b></div>`}
  </main>${baFoot()}`;
}

/* ---------- FAQ: my spec ---------- */
function baSpec(){
  const full=viewSpec(), cut=full.indexOf("<main"); const top=full.slice(0,cut); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="b-page b-spec">');
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>`<details class="b-faq" data-k="spec-${a}"><summary><i class="sq"></i><b>${a}</b><span>${b.replace(/^\/\/\s*/,"")}</span><i class="tri"></i></summary><div class="b-faq-b">`);
  h=h.replace(/<section class="grp">/g,'<details class="b-faq" data-k="spec-sync"><summary><i class="sq"></i><b>SYNC</b><span>동기화 (선택)</span><i class="tri"></i></summary><div class="b-faq-b">');
  h=h.replace(/<\/section>/g,'</div></details>');
  const tb=topbar(); return top.replace(tb,tb+baBg("ba/system.webp","ba/news-m.webp",true))+h+baFoot();
}

/* ---------- FANKIT: CBT ---------- */
function baTests(){
  const all=[...S.tests].sort((a,b)=>(a.end||"9999").localeCompare(b.end||"9999"));
  const on=S.ttab||"open", isOpen=x=>{ const d=daysLeft(x.end); return d===null||d>=0; };
  const list=all.filter(x=>on==="open"?isOpen(x):!isOpen(x));
  return `${topbar()}${baBg("ba/fankit.webp",null,true)}
  <main class="b-page b-fk">${stateNote()}<div class="b-title"><h1>CBT 모집</h1><p>BETA TEST</p></div>
    <div class="b-fk-t"><button data-ttab="open" aria-pressed="${on==="open"}">모집 중</button><button data-ttab="end" aria-pressed="${on==="end"}">마감</button></div>
    ${list.length?`<div class="b-fk-g">${list.map(x=>{ const d=daysLeft(x.end); return `<article class="b-fkc"><header><span>${esc(x.game)}</span><em>${d===null?"OPEN":d<0?"END":"D-"+d}</em></header>
      <div class="b-fkc-b"><p>${esc(x.company||"")} · ${esc(x.kind||"CBT")}${x.platform?` · ${esc(x.platform)}`:""}</p>
      <dl><div><dt>모집</dt><dd>${x.start?esc(x.start):"-"} ~ ${x.end?esc(x.end):"미정"}</dd></div><div><dt>테스트</dt><dd>${esc(x.test_period||"미정")}</dd></div>${x.region?`<div><dt>지역</dt><dd>${esc(x.region)}</dd></div>`:""}</dl>
      ${x.url?`<a class="b-btn" href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.link_label||"신청 페이지")}</a>`:""}</div></article>`; }).join("")}</div>`
      :S.ready?`<div class="b-none"><b>${on==="open"?"모집 중인 테스트가 없습니다":"마감된 테스트가 없습니다"}</b></div>`:""}
  </main>${baFoot()}`;
}

/* ---------- routing ---------- */
function viewFor(r){ return r==="companies"?baCo():r==="spec"?baSpec():r==="tests"?baTests():r==="jobs"?baJobs():r==="install"?viewInstall()+baFoot():r==="hidden"?viewHidden()+baFoot():baHome(); }
function renderDesk(){ const side=$("#side"), pane=$("#pane"), bg=$("#paneBg"); document.body.classList.remove("dk","dock","split"); [side,pane,bg].forEach(el=>{ if(el){ el.hidden=true; el.innerHTML=""; } }); }
function render(){
  if(_rq){ cancelAnimationFrame(_rq); _rq=0; }
  const app=$("#app"), key=S.route+":"+(S.param||"")+":"+(S.bmode||""), same=key===S.lastRoute, st=same?uiSnap(app):null;
  if(!same){ S.lastRoute=key; if(S.route!=="job") S.jtab="post"; }
  app.className="app b-app r-"+S.route;
  app.innerHTML=S.route==="job"?baJob():viewFor(S.route);
  if(st) uiRestore(app,st); else if(!same) window.scrollTo(0,0);
  renderDesk();
  if(S.route==="job"&&S.param&&(S.allJobs||[]).some(x=>x.id===S.param)) markRead(S.param);
}
function bGo(tab){ S.btab=tab; S.bpage=0; S.lpage=0; S.bmode="board"; S.reach="all"; if(location.hash!=="#jobs") location.hash="#jobs"; else render(); }
document.addEventListener("click",e=>{
  const b=e.target.closest("button,a"); if(!b) return;
  const d=b.dataset;
  if(d.btabgo){ e.preventDefault(); e.stopPropagation(); if(d.cof) S.cof=d.cof; try{ closeMenu(); }catch(_){} bGo(d.btabgo); return; }
  if(b.tagName!=="BUTTON") return;
  if(d.btab){ S.btab=d.btab; S.bpage=0; S.lpage=0; render(); return; }
  if(d.bpg){ S.bpage=Math.max(0,(S.bpage||0)+(+d.bpg)); render(); return; }
  if(d.lpg!==undefined){ S.lpage=+d.lpg; render(); window.scrollTo(0,0); return; }
  if(d.bmode){ S.bmode=d.bmode; S.lpage=0; render(); window.scrollTo(0,0); return; }
  if(d.bsearch!==undefined){ S.bsearch=!S.bsearch; render(); if(S.bsearch) setTimeout(()=>document.getElementById("qInput")?.focus(),0); return; }
  if(d.jtab){ S.jtab=d.jtab; render(); return; }
  if(d.cosel){ e.stopPropagation(); S.cosel=d.cosel; render(); return; }
  if(d.ttab){ S.ttab=d.ttab; render(); return; }
  if(d.setst&&S.param){ setStatus(S.param,d.setst); return; }
},true);
/* swipe / arrow keys page the board */
let _bsw=null;
document.addEventListener("touchstart",e=>{ const el=e.target.closest&&e.target.closest("[data-swipe]"); _bsw=el&&e.touches.length===1?{x:e.touches[0].clientX,y:e.touches[0].clientY}:null; },{passive:true});
document.addEventListener("touchend",e=>{ if(!_bsw) return; const t=e.changedTouches[0], dx=t.clientX-_bsw.x, dy=t.clientY-_bsw.y; _bsw=null; if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy)*1.4){ document.querySelector(`.b-arr.${dx<0?"next":"prev"}[data-bpg]:not([disabled])`)?.click(); } },{passive:true});
document.addEventListener("keydown",e=>{ if(S.route!=="jobs"||(S.bmode||"board")!=="board"||/INPUT|TEXTAREA/.test(e.target.tagName)) return; if(e.key==="ArrowRight"||e.key==="ArrowLeft") document.querySelector(`.b-arr.${e.key==="ArrowRight"?"next":"prev"}[data-bpg]:not([disabled])`)?.click(); });
/* loading tips */
(function(){ const tips=["공고의 ☆를 누르면 관심 공고로 저장됩니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 바로 다시 계산됩니다.","공고 게시판은 화살표나 좌우로 밀어서 넘길 수 있습니다.","MORE를 누르면 공고를 20건씩 목록으로 볼 수 있습니다.","회사 화면에서 로고를 누르면 그 회사 공고를 모아 봅니다.","공고는 하루 세 번(8시·14시·20시) 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)]; })();
