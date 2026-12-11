/* ===== Blue Archive layout (BA-UI). Replaces the screen structure; data, scoring and event handlers stay as they were.
   See job-radar/design-notes-bluearchive.md. Structure per screen:
   shell = JP-site navy bar (menu words, cyan TOP marker), hamburger full-screen menu on phones, no bottom tab bar
   home  = key-art hero + vertical text + stacked "download" buttons, scrolling notice strip, news board (3 columns x 2), MORE ▷
   jobs  = blurred art head band, fankit-style type boxes, dotted country tabs, FAQ-style filter row, news-board list
   job   = student-ID card + action buttons + tab panels
   companies = character page: emblem list + student-ID card + job strip
   spec  = FAQ accordion, tests = fankit cards */
function baNav(){ return [["home","홈","HOME"],["jobs","공고","JOBS"],["saved","관심","SAVED"],["companies","회사","COMPANY"],["spec","내 스펙","SPEC"],["tests","CBT","BETA"]]; }
function baCur(){ if(S.route==="job") return "jobs"; if(S.route==="jobs"&&S.reach==="saved") return "saved"; return S.route; }
function isDkBA(){ return false; }
function tabbar(){ return ""; }
function topbar(){
  const cur=baCur();
  return `<header class="x-hd"><button class="x-burger" id="menuBtn" aria-label="메뉴 열기"><i></i><i></i><i></i></button>
  <a class="x-logo" href="#home" aria-label="Job Radar 홈"><b>JOB RADAR</b><small>SUBCULTURE · GAME PM</small></a>
  <nav class="x-nav" aria-label="메뉴">${baNav().map(([id,l,en])=>id==="saved"
    ?`<button id="menuSaved" ${cur==="saved"?'aria-current="page"':""}><span>${l}</span><em>${en}</em></button>`
    :`<a href="#${id}" ${id==="jobs"?"data-alljobs":""} ${cur===id?'aria-current="page"':""}><span>${l}</span><em>${en}</em></a>`).join("")}</nav>
  <div class="x-hr">${collectBtn()}</div></header>`;
}
function secHead(en,num,cap,ko){ const T={Spec:"내 스펙",Install:"홈 화면에 추가",Hidden:"제외 목록"}; return baHead(T[en]||en,en.toUpperCase(),en==="Spec"?"ba/spec.webp":null,esc(ko)); }
function baHead(title,en,bg,sub){
  return `<section class="x-head" style="--hb:url('${bg||"ba/head.webp"}')"><div class="x-head-in"><h1>${esc(title)}</h1><p>${esc(en)}</p>${sub?`<span>${sub}</span>`:""}</div></section>`;
}
function menuHtml(){
  const cur=baCur(), nSaved=(S.allJobs||S.jobs).filter(j=>S.status[j.id]).length;
  return `<div class="x-mn-h"><a class="x-logo" href="#home"><b>JOB RADAR</b><small>SUBCULTURE · GAME PM</small></a><button class="x-mn-x" id="menuClose" aria-label="메뉴 닫기">✕</button></div>
  <ul class="x-mn">${baNav().map(([id,l,en])=>{ const on=cur===id?'aria-current="page"':""; const inner=`<b>${en}</b><span>${l}${id==="saved"?` ${nSaved}`:id==="jobs"?` ${S.jobs.length}`:""}</span>`;
    return `<li>${id==="saved"?`<button id="menuSaved" ${on}>${inner}</button>`:`<a href="#${id}" ${id==="jobs"?"data-alljobs":""} ${on}>${inner}</a>`}</li>`; }).join("")}</ul>
  <div class="x-mn-s"><a href="#install">홈 화면에 추가</a><a href="#hidden">제외 목록 ${(prof().hidden_cos||[]).length+(prof().hidden_jobs||[]).length}</a><button id="menuCsv">CSV 내보내기</button></div>
  <p class="x-mn-f">${collectDoneTxt(COLLECT.meta||{})}</p>`;
}
function baTag(j){ return `<span class="x-tag">${esc(typeOf(j).label)}</span>`; }
function baDD(j){ const d=daysLeft(j.deadline_date), hot=d!==null&&d>=0&&d<=3; return `<em class="${hot?"hot":""}">${esc(j.closed?"마감":dLabel(j))}</em>`; }
function baLogo(id,name,cls){ const l=logoOf(id); return `<span class="${cls||"x-emb"}">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:`<b>${esc(shortName(name)).slice(0,4)}</b>`}</span>`; }
function baMore(label,attr){ return `<${attr&&attr.startsWith("href")?"a":"button"} class="x-more" ${attr||""}><span>${label}</span><i></i></${attr&&attr.startsWith("href")?"a":"button"}>`; }

/* ---------- home ---------- */
function baHome(){
  const open=S.jobs.filter(j=>!j.closed), all=open.map(j=>({j,sc:score(j)})), t=today();
  const weekAgo=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  const nNew=open.filter(j=>(j.added||"")>=t).length;
  const soonL=all.filter(x=>{const d=daysLeft(x.j.deadline_date);return d!==null&&d>=0&&d<=14}).sort((a,b)=>a.j.deadline_date.localeCompare(b.j.deadline_date)||b.sc.total-a.sc.total);
  const nSoon=soonL.filter(x=>daysLeft(x.j.deadline_date)<=7).length;
  const nSaved=(S.allJobs||S.jobs).filter(j=>S.status[j.id]).length;
  const rec=all.filter(x=>x.sc.mustNo===0&&S.status[x.j.id]?.status!=="종료").sort((a,b)=>b.sc.total-a.sc.total);
  const fresh=all.filter(x=>(x.j.added||"")>=weekAgo).sort((a,b)=>(b.j.added||"").localeCompare(a.j.added||"")||b.sc.total-a.sc.total);
  const used=new Set(), pick=(arr,n)=>{ const o=[]; for(const x of arr){ if(o.length>=n) break; if(used.has(x.j.id)) continue; used.add(x.j.id); o.push(x); } return o; };
  const cols=[["추천","RECOMMEND",pick(rec,2)],["마감 임박","DEADLINE",pick(soonL,2)],["새 공고","NEW",pick(fresh.length?fresh:rec,2)]];
  const cell=(x,k)=>x?`<a class="x-cell" href="#job-${esc(x.j.id)}"><div class="x-cell-h"><span class="x-tag ${k}">${esc(typeOf(x.j).label)}</span><time>${mmdd(x.j.added)||""} · ${baDD(x.j)}</time></div>
    <b class="x-cell-t">${esc(x.j.title)}</b><span class="x-cell-co">${esc(x.j.company)} · ${esc(locText(x.j))}</span><span class="x-cell-f"><span class="x-fit">${x.sc.total}</span><span class="x-rm">Read more</span></span></a>`:`<div class="x-cell empty"><span>공고가 없습니다</span></div>`;
  const news=[...S.news].sort((a,b)=>String(b.date||b.added||"").localeCompare(String(a.date||a.added||""))).slice(0,4);
  const tick=news.length?news.map(n=>`【${esc(n.kind==="hiring"?"채용":"소식")}】${esc(n.title||"")}`).join("　　"):`【안내】오늘 새 공고 ${nNew}건 · 마감 임박 ${nSoon}건 · 관심 공고 ${nSaved}건`;
  const d=new Date(), wd=["일","월","화","수","목","금","토"][d.getDay()];
  return `${topbar()}
  <section class="x-hero"><picture><source media="(max-width:767px)" srcset="ba/hero-m.webp"><img src="ba/hero.webp" alt="" class="x-hero-img"></picture><span class="x-dots"></span>
    <div class="x-hero-in">
      <div class="x-hero-logo"><b>JOB RADAR</b><small>서브컬처 게임 PM 채용 레이더 · ${t.replaceAll("-",".")} (${wd})</small></div>
      <p class="x-vtext" aria-hidden="true">오늘의 공고를<br>작은 기회로</p>
      <div class="x-dl">
        <a class="x-dl-a" href="#jobs" onclick="S.sort='new';S.reach='all'"><span>오늘 새 공고</span><b>${nNew}</b></a>
        <a class="x-dl-b" href="#jobs" onclick="S.sort='deadline';S.reach='all'"><span>마감 임박 (7일)</span><b>${nSoon}</b></a>
        <div class="x-dl-c"><button id="menuSaved"><span>관심</span><b>${nSaved}</b></button><a href="#jobs" data-alljobs><span>전체</span><b>${open.length}</b></a></div>
      </div>
    </div></section>
  <div class="x-tick" aria-label="오늘의 변화"><div class="x-tick-in"><span>${tick}</span><span aria-hidden="true">${tick}</span></div></div>
  <main class="x-main x-home">
    ${stateNote()}${homeAlerts()}
    <section class="x-board" aria-label="공고 게시판"><span class="x-bk">news</span>
      <div class="x-board-in">${cols.map(([l,en,xs],i)=>`<div class="x-col ${i===1?"hl":""}"><div class="x-col-h"><b>${l}</b><small>${en}</small></div>${cell(xs[0],i===1?"dl":"")}<i class="x-stripe" aria-hidden="true"></i>${cell(xs[1],i===1?"dl":"")}</div>`).join("")}</div>
      ${baMore("MORE",'href="#jobs" data-alljobs')}</section>
    ${(()=>{ const qs=openQuestions(); return qs.length?`<section class="x-panel"><h2 class="x-h2">답할 질문 <small>${qs.length}</small></h2><p class="x-note">답하면 관련 공고 점수가 바로 다시 계산됩니다.</p>${baMore("내 스펙에서 답하기",'href="#spec"')}</section>`:""; })()}
    <section class="x-panel"><h2 class="x-h2">마감 일정 <small>14일 안</small></h2>
      ${soonL.length?`<ul class="x-cal">${soonL.slice(0,8).map(x=>`<li><a href="#job-${esc(x.j.id)}"><time>${esc(x.j.deadline_date.slice(5).replace("-","."))}</time><span><b>${esc(x.j.title)}</b><small>${esc(x.j.company)}</small></span>${baDD(x.j)}</a></li>`).join("")}</ul>`:`<p class="x-note">14일 안에 마감되는 공고가 없습니다.</p>`}</section>
  </main>${baFoot()}`;
}
function baFoot(){ return `<footer class="x-ft"><nav><a href="#home">홈</a><a href="#jobs" data-alljobs>공고</a><a href="#companies">회사</a><a href="#spec">내 스펙</a><a href="#install">홈 화면에 추가</a></nav><p>JOB RADAR · 공고 ${S.jobs.length} · 회사 ${S.watch.length} · ${collectDoneTxt(COLLECT.meta||{})}</p></footer>`; }

/* ---------- jobs ---------- */
function baJobs(){
  const savedMode=S.reach==="saved", savedAll=(S.allJobs||[]).filter(j=>S.status[j.id]);
  let list=(savedMode?savedAll:S.jobs).map(j=>({j,sc:score(j)}));
  const q=(S.q||"").trim().toLowerCase();
  if(q) list=list.filter(x=>[x.j.title,x.j.title_original,x.j.company,x.j.game,x.j.location].join(" ").toLowerCase().includes(q));
  if(S.cof&&!savedMode) list=list.filter(x=>x.j.company_id===S.cof);
  if(S.jtype&&!savedMode) list=list.filter(x=>(TYPES[x.j.job_type]?x.j.job_type:"service")===S.jtype);
  if(savedMode){} else if(S.country==="etc") list=list.filter(x=>!MAIN_C.includes(x.j.country)); else if(S.country!=="all") list=list.filter(x=>x.j.country===S.country);
  const nKo=list.filter(x=>x.sc.koWanted).length, nSince=LASTV?list.filter(x=>!x.j.closed&&isSince(x.j)).length:0;
  if(!savedMode){ if(S.ko) list=list.filter(x=>x.sc.koWanted); if(S.newOnly) list=list.filter(x=>!x.j.closed&&isSince(x.j)); }
  const reachOf=x=>(!x.j.closed&&x.sc.mustNo===0&&x.sc.career.status==="ok")?"now":"goal";
  const nNow=list.filter(x=>reachOf(x)==="now").length, nGoal=list.length-nNow;
  if(S.reach==="saved") list=list.filter(x=>S.status[x.j.id]); else if(S.reach!=="all") list=list.filter(x=>reachOf(x)===S.reach);
  list.sort(S.sort==="new"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.j.added||"").localeCompare(a.j.added||"")||(b.sc.total-a.sc.total)
    :S.sort==="fit"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.sc.total-a.sc.total)
    :(a,b)=>(!!a.j.closed-!!b.j.closed)||(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999"));
  S.listIds=list.map(x=>x.j.id);
  const fch=filterChips(), pss=presets(), lim=S.limit||40;
  const nf=[S.ko,S.newOnly,S.showNonSub,S.showIntern,S.showMinor,S.jtype].filter(Boolean).length;
  const row=({j,sc})=>{ const st=S.status[j.id]?.status, rd=READ.has(j.id);
    return `<a class="x-row ${j.closed?"closed":""} ${st?"saved":""} ${rd?"read":""}" href="#job-${esc(j.id)}">
      <div class="x-row-h">${baTag(j)}${!j.closed&&isSince(j)?`<span class="x-new">신규</span>`:isNew(j)?`<span class="x-new">NEW</span>`:""}${st?`<span class="x-sv">★ ${esc(st)}</span>`:""}${rd?`<span class="x-rd">읽음</span>`:""}<time>${mmdd(j.added)||"--.--"} 등록 · ${baDD(j)}</time></div>
      <b class="x-row-t">${esc(j.title)}</b>
      <div class="x-row-m"><span class="x-row-co">${esc(j.company)}</span><span>${esc(locText(j))}</span><span class="x-rq">${reqTags(j,3)}</span></div>
      <span class="x-fit">${sc.total}</span>
      <button class="x-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${st?"★":"☆"}</button></a>`; };
  return `${topbar()}${baHead(savedMode?"관심 공고":"공고",savedMode?"SAVED":"JOBS",null,`${savedMode?`저장 ${savedAll.length}건`:`전체 ${S.jobs.length} · 안 읽음 ${S.jobs.filter(j=>!j.closed&&!READ.has(j.id)).length}`}`)}
  <main class="x-main x-jobs">${stateNote()}
    <div class="x-srch"><label><svg viewBox="0 0 24 24" width="18" height="18"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5L21 21" stroke="currentColor" stroke-width="2"/></svg><input id="qInput" type="search" placeholder="회사·게임·제목 검색" value="${esc(S.q||"")}" autocomplete="off" role="combobox" aria-expanded="${sugList().length>0}" aria-controls="sug">${S.q?`<button id="qClear" aria-label="검색어 지우기">✕</button>`:""}</label>${sugHtml()}</div>
    <div class="x-types" role="group" aria-label="보기">${[["all","전체",list.length&&S.reach==="all"?list.length:""],["now","지금 지원 가능",nNow],["goal","목표 공고",nGoal],["saved","★ 관심",savedAll.length]].map(([k,l,n])=>`<button data-reach="${k}" aria-pressed="${S.reach===k}"><span>${l}</span>${n!==""?`<b>${n}</b>`:""}</button>`).join("")}</div>
    ${savedMode?"":`<div class="x-ctabs" role="group" aria-label="국가">${COUNTRIES.map(([c,l])=>`<button data-country="${c}" aria-pressed="${S.country===c}">${l}</button>`).join("")}</div>
    <details class="x-faq" data-k="jfilter"><summary><i class="sq"></i><b>FILTER</b><span>세부 조건${nf?` · ${nf}개 적용`:""}</span><i class="tri"></i></summary><div class="x-faq-b">
      <div class="x-chips"><button data-ko aria-pressed="${!!S.ko}">한국어 ${nKo}</button>${LASTV?`<button data-newsince aria-pressed="${!!S.newOnly}">방문 후 새 공고 ${nSince}</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외 포함 ${S.nonSubCount}</button>`:""}${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴 포함 ${S.internCount}</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사 포함 ${S.minorCount}</button>`:""}</div>
      <p class="x-sub">직군</p><div class="x-chips">${[["","전체 직군"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>`<button data-gotype="${k}" aria-pressed="${(S.jtype||"")===k}">${l}</button>`).join("")}</div>
      <p class="x-sub">저장한 필터</p><div class="x-chips pset">${pss.map((p,i)=>`<span class="pc"><button data-pset="${i}" aria-pressed="${presetOn(p)}">${esc(p.name)}</button><button class="px" data-psdel="${i}" aria-label="${esc(p.name)} 삭제">✕</button></span>`).join("")}<button class="ps-add" data-psadd>＋ 현재 필터 저장</button></div>
      ${S.psAdd?`<div class="pform"><input id="psName" maxlength="20" placeholder="필터 이름 (예: 일본 서브컬처)" value="${esc(S.psName||"")}" autocomplete="off"><button class="go" data-pssave>저장</button><button data-pscancel>취소</button></div>`:""}
    </div></details>`}
    ${fch.length?`<div class="x-fsum">${fch.map(([k,l])=>`<button data-fsx="${k}" aria-label="${esc(l)} 해제">${esc(l)} ✕</button>`).join("")}<button class="clr" data-fsreset>전체 초기화</button></div>`:""}
    <div class="x-board-h"><span><b>${list.length}</b>건</span><span class="x-seg" role="group" aria-label="정렬">${[["fit","적합도"],["new","최신순"],["deadline","마감순"]].map(([k,l])=>`<button data-sort="${k}" aria-pressed="${S.sort===k}">${l}</button>`).join("")}</span></div>
    <section class="x-list"><span class="x-bk">jobs</span>
      ${(()=>{ const grp=S.sort==="new"; let last=""; return list.slice(0,lim).map(x=>{ const g=grp?dayGroup(x.j):""; const head=grp&&g!==last?(last=g,`<div class="x-dh">${g}</div>`):""; return head+row(x); }).join(""); })()}
      ${S.ready&&!list.length?`<div class="x-empty"><b>${savedMode?"저장한 공고가 없습니다":"조건에 맞는 공고가 없습니다"}</b><span>${savedMode?"공고의 ☆를 눌러 저장하세요.":"필터를 바꿔 보세요."}</span></div>`:""}
    </section>
    ${list.length>lim?baMore(`더 보기 (${list.length-lim})`,'id="moreBtn"'):""}
  </main>${baFoot()}`;
}

/* ---------- job detail ---------- */
function baJob(){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param);
  if(!j) return `${topbar()}${baHead("공고","JOB")}<main class="x-main">${stateNote()}${S.ready?`<div class="x-empty"><b>공고를 찾을 수 없습니다</b><a href="#jobs">공고 목록으로</a></div>`:""}</main>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id), hidC=(prof().hidden_cos||[]).includes(j.company_id);
  const bd=(S.bodies||{})[j.id]||{}; const J0={...j,raw:bd.raw||j.raw,raw_ocr:bd.ocr||j.raw_ocr,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]; const needTr=!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  const J2=tr?{...J0,duties:tr.duties||[],quals:tr.quals||[],prefs:tr.prefs||[],summary:tr.summary||j.summary}:J0;
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, c=S.companies.find(x=>x.id===j.company_id), w=S.watch.find(x=>x.id===j.company_id);
  const lst=a=>`<ul>${(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
  const chip=s=>({ok:["ok","충족"],part:["part","일부"],no:["no","부족"],ask:["ask","답변 필요"]}[s]||["ask","답변 필요"]);
  const reqRow=r=>{const [cl,lb]=chip(r.status);return `<div class="x-req"><span class="x-chip ${cl}">${lb}</span><div><b>${esc(r.text)}</b><small>${r.kind==="must"?"필수":r.kind==="plus"?"우대":"경력"} · ${r.pts}/${r.max}점</small>${r.status==="ask"?`<p>${esc(r.reason)}</p>${ansBtns(r)}`:r.answered?ansBtns(r):""}</div></div>`;};
  const tab=S.jtab||"post", art=artInfo(j).src;
  const tabs=[["post","공고 내용"],["fit","적합도"],["co","회사"],["raw","원문"]];
  const dd=daysLeft(j.deadline_date);
  const body = tab==="fit" ? `<div class="x-tp">${(sc.mustNo||sc.gap>0)?`<p class="x-alert">${[sc.mustNo?`필수 조건 ${sc.mustNo}개 부족`:"",sc.gap>0?`경력 약 ${Math.ceil(sc.gap/12)}년 부족`:""].filter(Boolean).join(" · ")}${sc.cap!=null?` · 점수 상한 ${sc.cap}점`:""}</p>`:sc.ask?`<p class="x-alert ask">답할 질문 ${sc.ask}개. 답하면 같은 질문이 있는 공고에도 함께 반영됩니다.</p>`:""}
      ${sc.reqs.filter(r=>r.kind==="must").map(reqRow).join("")}${sc.reqs.filter(r=>r.kind==="plus").map(reqRow).join("")}${reqRow(sc.career)}
      ${sc.thin?`<p class="x-note">지원 자격이 목록에 없어 점수를 최대 70점으로 제한했습니다.</p>`:""}
      ${(j.needs||[]).length?`<h3 class="x-h3">지원에 필요한 것</h3><ol class="x-need">${j.needs.map(n=>`<li>${esc(n.title)}${n.detail?`<small>${esc(n.detail)}</small>`:""}</li>`).join("")}</ol>`:""}</div>`
    : tab==="co" ? `<div class="x-tp">${(()=>{ const b=coInfo(w)+(c?companyCard(c):(w&&w.info)?infoCard(w):""); return b||`<p class="x-note">회사 정보가 아직 없습니다.</p>`; })()}
      ${w&&w.careers_url?baMore("채용 페이지",`href="${esc(w.careers_url)}" target="_blank" rel="noopener"`):""}
      <div class="x-hide"><button class="x-btn2" data-hide="co" data-hid="${esc(j.company_id)}">${hidC?"이 회사 다시 보기":"이 회사 공고 전부 제외"}</button></div></div>`
    : tab==="raw" ? `<div class="x-tp">${J0.raw?`<p class="x-sub">${esc(j.lang_original_label||"원문")}${j.title_original?` · ${esc(j.title_original)}`:""}</p><pre class="x-raw">${esc(J0.raw)}</pre>`:`<p class="x-note">저장된 원문이 없습니다. 아래 버튼으로 원문 페이지를 여세요.</p>`}</div>`
    : `<div class="x-tp">${needTr&&!tr?`<div class="x-alert ask">원문(${esc(j.lang_original_label||"외국어")})만 있는 공고입니다. <button class="x-btn" id="trBtn" data-id="${esc(j.id)}" ${S.trBusy===j.id?"disabled":""}>${S.trBusy===j.id?"번역 중…":"한국어로 번역"}</button></div>`:""}
      ${tr?`<p class="x-sub">Claude 번역 · ${esc(tr.at||"")}</p>`:""}
      ${(J2.duties||[]).length?`<h3 class="x-h3">담당 업무</h3>${lst(J2.duties)}`:""}${(J2.quals||[]).length?`<h3 class="x-h3">지원 자격</h3>${lst(J2.quals)}`:""}${(J2.prefs||[]).length?`<h3 class="x-h3">우대 사항</h3>${lst(J2.prefs)}`:""}${(j.conditions||[]).length?`<h3 class="x-h3">근무 조건</h3>${lst(j.conditions)}`:""}
      ${!(J2.duties||[]).length?`<p class="x-note">${esc(J2.summary||"")}</p>`:""}</div>`;
  return `${topbar()}
  <section class="x-head sm" style="--hb:url('${art||"ba/head.webp"}')"><div class="x-head-nav"><a class="x-back" href="${esc(_baseHash&&_baseHash.startsWith("#job")?"#jobs":(_baseHash||"#jobs"))}">‹ 목록</a>${pnHtml()}</div></section>
  <main class="x-main x-job">
    <article class="x-id"><i class="x-id-tab" aria-hidden="true"></i>
      ${baLogo(j.company_id,j.company,"x-id-emb")}
      <p class="x-id-co">${esc(j.company)}${j.game?` <small>${esc(j.game)}</small>`:""}</p>
      <h1 class="x-id-name">${esc(j.title)}</h1>
      <dl class="x-id-dl">
        <div><dt>직무</dt><dd>${esc(t.label)}</dd></div>
        <div><dt>근무지</dt><dd>${esc(j.location||locText(j))}</dd></div>
        <div><dt>경력</dt><dd>${esc(yearsText(j))}</dd></div>
        <div><dt>언어</dt><dd>${esc(langTexts(j).join(" · ")||"조건 없음")}</dd></div>
        <div><dt>마감</dt><dd class="${dd!==null&&dd>=0&&dd<=3?"hot":""}">${esc(j.closed?"마감":dLabel(j))}${j.deadline_date?` (${esc(j.deadline_date.replaceAll("-","."))})`:""}</dd></div>
        <div><dt>등록</dt><dd>${esc((j.posted||j.added||"").replaceAll("-","."))} · ${esc(j.source||"")}</dd></div>
      </dl>
      <div class="x-id-fit"><small>FIT</small><b>${sc.total}</b>${sc.max>sc.total?`<em>최대 ${sc.max}</em>`:""}</div>
    </article>
    <div class="x-acts"><a class="x-btn" href="${esc(j.url)}" target="_blank" rel="noopener">원문 보기</a>${j.apply_url?`<a class="x-btn2" href="${esc(j.apply_url)}" target="_blank" rel="noopener">지원 페이지</a>`:""}
      <button class="x-btn2 ${st?"on":""}" id="saveBtn">${st?`★ ${esc(st)}`:"☆ 관심 저장"}</button><button class="x-btn3" data-x="${esc(j.id)}">${hidJ?"제외됨":"제외"}</button></div>
    ${st?`<div class="x-status" role="group" aria-label="지원 상태">${["관심","지원 예정","지원함","결과 대기","종료"].map(s=>`<button data-setst="${s}" aria-pressed="${st===s}">${s}</button>`).join("")}</div>`:""}
    <nav class="x-tabs" role="tablist">${tabs.map(([k,l])=>`<button role="tab" data-jtab="${k}" aria-selected="${tab===k}">${l}${k==="fit"&&sc.ask?` <em>${sc.ask}</em>`:""}</button>`).join("")}</nav>
    <section class="x-panel x-tpanel">${body}</section>
    <p class="x-src">출처: ${esc(j.source||"")} · 확인 ${esc(j.checked||"")}</p>
  </main>${baFoot()}`;
}

/* ---------- companies: character page ---------- */
function baCo(){
  let list=[...S.watch];
  if(S.wcat&&S.wcat!=="all") list=list.filter(w=>w.category===S.wcat);
  if(S.wcountry==="etc") list=list.filter(w=>!MAIN_C.includes(w.country)); else if(S.wcountry&&S.wcountry!=="all") list=list.filter(w=>w.country===S.wcountry);
  if(S.wip) list=list.filter(w=>w.ip_focus);
  const wq=(S.wq||"").trim().toLowerCase(); if(wq) list=list.filter(w=>(w.name+" "+(w.id||"")).toLowerCase().includes(wq));
  const jobsOf=id=>S.jobs.filter(j=>j.company_id===id&&!j.closed);
  list.sort((a,b)=>(jobsOf(b.id).length-jobsOf(a.id).length)||((b.new_count||0)-(a.new_count||0))||a.name.localeCompare(b.name));
  const sel=list.find(w=>w.id===S.cosel)||list[0], lim=S.wlimit||60;
  const js=sel?jobsOf(sel.id).map(j=>({j,sc:score(j)})).sort((a,b)=>b.sc.total-a.sc.total):[];
  const m=sel?(WMETHOD[sel.method]||["?",sel.method||""]):null, ci=sel?coI(sel):{};
  return `${topbar()}${baHead("회사","COMPANY","ba/co.webp",`추적 회사 ${S.watch.length}`)}
  <main class="x-main x-co">${stateNote()}
    <div class="x-srch"><label><svg viewBox="0 0 24 24" width="18" height="18"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5L21 21" stroke="currentColor" stroke-width="2"/></svg><input id="wqInput" type="search" placeholder="회사 이름 검색" value="${esc(S.wq||"")}" autocomplete="off">${S.wq?`<button id="wqClear" aria-label="검색어 지우기">✕</button>`:""}</label></div>
    <div class="x-ctabs" role="group" aria-label="분야">${WCAT.map(([k,l])=>`<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}">${l}</button>`).join("")}</div>
    <div class="x-chips" role="group" aria-label="국가">${COUNTRIES.map(([c,l])=>`<button data-wcountry="${c}" aria-pressed="${(S.wcountry||"all")===c}">${l}</button>`).join("")}<button data-wip="1" aria-pressed="${!!S.wip}">IP 사업</button></div>
    <div class="x-co-wrap">
      <aside class="x-embs" aria-label="회사 목록" data-sx="embs">${list.slice(0,lim).map(w=>`<button data-cosel="${esc(w.id)}" aria-pressed="${sel&&sel.id===w.id}" title="${esc(w.name)}">${baLogo(w.id,w.name,"x-emb")}<small>${esc(shortName(w.name))}</small>${jobsOf(w.id).length?`<em>${jobsOf(w.id).length}</em>`:""}</button>`).join("")}${list.length>lim?`<button id="wMore" class="x-emb-more">+${list.length-lim}</button>`:""}</aside>
      ${sel?`<section class="x-co-main">
        <article class="x-id"><i class="x-id-tab" aria-hidden="true"></i>${baLogo(sel.id,sel.name,"x-id-emb")}
          <p class="x-id-co">${esc(sel.category_label||"")}${sel.ip_focus?" · IP":""}</p><h1 class="x-id-name">${esc(sel.name)}</h1>
          <dl class="x-id-dl"><div><dt>국가</dt><dd>${esc(CNAME[sel.country]||sel.country||"")}</dd></div><div><dt>열린 공고</dt><dd>${js.length}건</dd></div>
            ${coHQ(ci)?`<div><dt>본사</dt><dd>${esc(coHQ(ci))}</dd></div>`:""}${ci.size?`<div><dt>규모</dt><dd>${esc(ci.size)}</dd></div>`:""}<div><dt>확인</dt><dd>${esc(m[1])}${sel.last_checked?` · ${esc(sel.last_checked)}`:""}</dd></div></dl>
        </article>
        <div class="x-acts">${sel.careers_url?`<a class="x-btn" href="${esc(sel.careers_url)}" target="_blank" rel="noopener">채용 페이지</a>`:""}${js.length?`<button class="x-btn2" data-cof="${esc(sel.id)}">공고 목록에서 보기</button>`:""}<button class="x-btn3" data-hide="co" data-hid="${esc(sel.id)}">제외</button></div>
        <h2 class="x-h2">공고 <small>${js.length}</small></h2>
        ${js.length?`<div class="x-strip" data-sx="cojobs">${js.slice(0,12).map(({j,sc})=>`<a class="x-jc" href="#job-${esc(j.id)}"><span class="x-jc-art">${artInfo(j).src?`<img src="${artInfo(j).src}" alt="" loading="lazy">`:""}</span><span class="x-jc-b">${baTag(j)}<b>${esc(j.title)}</b><small>${esc(locText(j))} · ${baDD(j)}</small></span><span class="x-fit">${sc.total}</span></a>`).join("")}</div>`:`<p class="x-note">지금 앱에 있는 공고가 없습니다.</p>`}
        ${coInfo(sel)?`<section class="x-panel">${coInfo(sel)}</section>`:""}
      </section>`:`<div class="x-empty"><b>조건에 맞는 회사가 없습니다</b></div>`}
    </div>
  </main>${baFoot()}`;
}

/* ---------- spec: FAQ accordion around the existing settings ---------- */
function baSpec(){
  const full=viewSpec(), cut=full.indexOf("<main"); const top=full.slice(0,cut); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="x-main x-spec">');
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>`<details class="x-faq" data-k="spec-${a}"><summary><i class="sq"></i><b>${a}</b><span>${b.replace(/^\/\/\s*/,"")}</span><i class="tri"></i></summary><div class="x-faq-b">`);
  h=h.replace(/<section class="grp">\$?\{?/g,'<details class="x-faq" data-k="spec-sync"><summary><i class="sq"></i><b>SYNC</b><span>동기화 (선택)</span><i class="tri"></i></summary><div class="x-faq-b">');
  // close tags: every </section> that closed a .grp now closes the details
  h=h.replace(/<\/section>/g,'</div></details>');
  return top+h+baFoot();
}

/* ---------- tests: fankit cards ---------- */
function baTests(){
  const list=[...S.tests].sort((a,b)=>(a.end||"9999").localeCompare(b.end||"9999"));
  return `${topbar()}${baHead("CBT 모집","BETA TEST")}
  <main class="x-main x-tests">${stateNote()}
    ${list.length?`<div class="x-fk">${list.map(x=>{ const d=daysLeft(x.end);
      return `<article class="x-fkc"><header>${esc(x.game)}<em>${d===null?(x.start&&x.start<=today()?"OPEN":"SOON"):d<0?"END":"D-"+d}</em></header>
        <div class="x-fkc-b"><p class="x-id-co">${esc(x.company||"")} · ${esc(x.kind||"CBT")}${x.platform?` · ${esc(x.platform)}`:""}</p>
        <dl class="x-id-dl"><div><dt>모집</dt><dd>${x.start?esc(x.start):"시작일 미기재"} ~ ${x.end?esc(x.end):"미정"}</dd></div><div><dt>테스트</dt><dd>${esc(x.test_period||"미정")}</dd></div>${x.region?`<div><dt>지역</dt><dd>${esc(x.region)}</dd></div>`:""}${x.note?`<div><dt>메모</dt><dd>${esc(x.note)}</dd></div>`:""}</dl>
        ${x.url?`<a class="x-btn" href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.link_label||"신청 페이지")}</a>`:""}</div></article>`; }).join("")}</div>`
    :S.ready?`<div class="x-empty"><b>모집 중인 테스트가 없습니다</b><span>CBT·베타테스트 신청 모집을 찾으면 여기에 추가합니다.</span></div>`:""}
  </main>${baFoot()}`;
}

/* ---------- routing: one column, no side rail / split pane ---------- */
function viewFor(r){ return r==="companies"?baCo():r==="spec"?baSpec():r==="tests"?baTests():r==="jobs"?baJobs():r==="install"?viewInstall()+baFoot():r==="hidden"?viewHidden()+baFoot():baHome(); }
function renderDesk(){ const side=$("#side"), pane=$("#pane"), bg=$("#paneBg"); document.body.classList.remove("dk","dock","split"); [side,pane,bg].forEach(el=>{ if(el){ el.hidden=true; el.innerHTML=""; } }); }
function render(){
  if(_rq){ cancelAnimationFrame(_rq); _rq=0; }
  const app=$("#app"), key=S.route+":"+(S.param||""), same=key===S.lastRoute, st=same?uiSnap(app):null;
  if(!same){ S.lastRoute=key; if(S.route!=="job") S.jtab="post"; }
  app.className="app x-app";
  app.innerHTML=S.route==="job"?baJob():viewFor(S.route);
  if(st) uiRestore(app,st); else if(!same) window.scrollTo(0,0);
  renderDesk();
  if(S.route==="job"&&S.param&&(S.allJobs||[]).some(x=>x.id===S.param)) markRead(S.param);
}
document.addEventListener("click",e=>{
  const b=e.target.closest("button"); if(!b) return;
  if(b.dataset.jtab){ S.jtab=b.dataset.jtab; render(); return; }
  if(b.dataset.cosel){ S.cosel=b.dataset.cosel; render(); return; }
  if(b.dataset.setst&&S.param){ setStatus(S.param,b.dataset.setst); return; }
},true);
/* loading tips */
(function(){ const tips=["공고의 ☆를 누르면 관심 공고로 저장됩니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 바로 다시 계산됩니다.","공고 목록의 FILTER를 열면 한국어 공고·인턴·직군을 골라 볼 수 있습니다.","마감이 3일 안 남은 관심 공고는 홈 위쪽에 따로 표시됩니다.","회사 화면에서 로고를 누르면 그 회사 공고만 모아 볼 수 있습니다.","공고는 하루 세 번(8시·14시·20시) 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)]; })();
