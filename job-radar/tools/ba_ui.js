/* ===== BA-UI v3: Job Radar on the bluearchive.jp element inventory (job-radar/design-notes-bluearchive.md).
   Only elements listed there are used. Mapping:
     header / mobile left menu / marquee / news board (3 category columns x 2) / MORE   -> HOME + JOBS
     news article (stacked paper, clip, Arona, watermark)                               -> job detail
     fankit (title, type boxes, title-strip cards, white page numbers)                   -> job list (MORE), CBT
     character page (emblem column, student card, art, face thumbnails)                  -> companies
     fankit modal (grey panel, cyan X, download buttons)                                 -> company info
     FAQ (black rows, cyan Q bars, pale A area)                                          -> my spec, list filters
   Postings show their own company logo and banner art. */
function baNav(){ return [["home","HOME","홈"],["jobs","NEWS","공고"],["saved","SAVED","관심"],["companies","COMPANY","회사"],["spec","SPEC","내 스펙"],["tests","BETA","CBT"]]; }
function baCur(){ if(S.route==="job") return "jobs"; if(S.route==="jobs"&&S.btab==="saved"&&S.bmode==="list") return "saved"; return S.route; }
function tabbar(){ return ""; }
function baBg(desk,mob,blur){ return `<div class="b-bg ${blur?"blur":""}" aria-hidden="true"><picture>${mob?`<source media="(max-width:767px)" srcset="${mob}">`:""}<img src="${desk}" alt=""></picture><i></i></div>`; }
function bLink(id,attr,inner){ return id==="saved"?`<button data-btabgo="saved" data-blist ${attr}>${inner}</button>`:`<a href="#${id}" ${id==="jobs"?'data-btabgo="rec"':""} ${attr}>${inner}</a>`; }
function topbar(){
  const cur=baCur();
  return `<header class="b-hd"><button class="b-burger" id="menuBtn" aria-label="메뉴"><i></i><i></i><i></i></button>
  <a class="b-logo" href="#home">JOB RADAR</a>
  <nav class="b-nav" aria-label="메뉴">${baNav().map(([id,en])=>bLink(id,cur===id?'aria-current="page"':"",en)).join("")}</nav>
  <div class="b-hr">${collectBtn()}</div></header>`;
}
function menuHtml(){
  const cur=baCur();
  return `<ul class="b-mn">${baNav().map(([id,en,ko])=>`<li>${bLink(id,cur===id?'aria-current="page"':"",`<small>${en}</small><span>${ko}</span>`)}</li>`).join("")}
    <li><a href="#install"><small>APP</small><span>홈 화면에 추가</span></a></li><li><a href="#hidden"><small>HIDDEN</small><span>제외 목록</span></a></li></ul>`;
}
function secHead(en,num,cap,ko){ const T={Spec:"내 스펙",Install:"홈 화면에 추가",Hidden:"제외 목록"}; return `<div class="b-title"><h1>${T[en]||esc(en)}</h1><p>${esc(en.toUpperCase())}</p></div>`; }
function baFoot(){ return `<footer class="b-ft"><nav><a href="#jobs" data-btabgo="rec">공고</a><a href="#companies">회사</a><a href="#spec">내 스펙</a><a href="#tests">CBT 모집</a><a href="#install">홈 화면에 추가</a></nav><p>JOB RADAR</p></footer>`; }

/* posting visuals */
function bIcon(j){ const l=logoOf(j.company_id), a=artInfo(j).src;
  return `<span class="b-ic">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:a?`<img class="cov" src="${a}" alt="" loading="lazy">`:`<b>${esc(shortName(j.company)).slice(0,4)}</b>`}</span>`; }
function bArt(j){ const a=artInfo(j).src; return a?`<img src="${a}" alt="" loading="lazy">`:`<span class="b-noart">${bIcon(j)}</span>`; }
function bDate(s){ return s?String(s).slice(0,10):""; }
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
const B_TABS=[["rec","추천"],["soon","마감 임박"],["new","새 공고"],["saved","관심"],["all","전체"]];
function bPool(tab){
  const base=bBase(), open=base.filter(x=>!x.j.closed), weekAgo=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  if(tab==="saved") return (S.allJobs||S.jobs).filter(j=>S.status[j.id]).map(j=>({j,sc:score(j)})).sort((a,b)=>(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999"));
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

/* ---------- HOME ---------- */
function baHome(){
  const open=S.jobs.filter(j=>!j.closed), t=today();
  const nNew=open.filter(j=>(j.added||"")>=t).length, nWeek=bPool("new").length;
  const nSoon=bPool("soon").filter(x=>daysLeft(x.j.deadline_date)<=7).length;
  const nSaved=(S.allJobs||S.jobs).filter(j=>S.status[j.id]).length;
  const top=bPool("rec")[0], fresh=bPool("new")[0];
  const entry=(x,label)=>x?`<a class="b-entry" href="#job-${esc(x.j.id)}" title="${esc(x.j.title)}"><span class="b-entry-a">${bArt(x.j)}</span><em>${label}</em></a>`:"";
  return `${topbar()}${baBg("ba/classroom.webp","ba/hero-m.webp")}
  <main class="b-page b-home">${stateNote()}
    <div class="b-home-c"><b>JOB RADAR</b></div>
    <p class="b-slogan" aria-hidden="true"><span>오늘의 공고를</span><span>작은 기회로</span></p>
    <div class="b-entries">${entry(top,"추천 공고")}${entry(fresh,"새 공고")}</div>
    <div class="b-stack">
      <button class="b-st-a" data-btabgo="new" data-blist><b>새 공고 ${nWeek}</b><small>오늘 ${nNew}</small></button>
      <button class="b-st-b" data-btabgo="soon" data-blist><b>마감 임박</b><small>7일 안 ${nSoon}</small></button>
      <div class="b-st-c"><button data-btabgo="saved" data-blist><b>관심</b><small>${nSaved}</small></button><a href="#spec"><b>내 스펙</b><small>SPEC</small></a></div>
    </div>
  </main>`;
}

/* ---------- NEWS: board (columns = categories, like イベント / メンテナンス / お知らせ) ---------- */
function bCell(x,label){ if(!x) return `<div class="b-cell none"></div>`; const j=x.j;
  return `<a class="b-cell" href="#job-${esc(j.id)}"><div class="b-cell-h"><span class="b-tag">${label}</span><time>${bDate(j.added)}</time></div>
    <div class="b-cell-m">${bIcon(j)}<p>${esc(j.title)}</p></div><span class="b-rm">Read more</span></a>`; }
function baJobs(){
  if((S.bmode||"board")==="list") return baList();
  const cols=[["rec","추천"],["soon","마감 임박"],["new","새 공고"]].map(([k,l])=>{ const p=bPool(k); return [l,p.slice(0,2)]; });
  S.listIds=cols.flatMap(c=>c[1].map(x=>x.j.id));
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}${bStrip()}
  <main class="b-page b-news">${stateNote()}
    <section class="b-board" aria-label="공고">${cols.map(([l,xs],c)=>`<div class="b-col c${c}">${bCell(xs[0],l)}<i class="b-stp" aria-hidden="true"></i>${bCell(xs[1],l)}</div>`).join("")}</section>
    <button class="b-more" data-btabgo="rec" data-blist aria-label="공고 더 보기"></button>
  </main>${baFoot()}`;
}

/* ---------- list (fankit page) ---------- */
function bPager(pg,pages,attr){
  if(pages<=1) return "";
  const s0=Math.max(0,Math.min(pg-2,pages-5)), nums=[]; for(let i=s0;i<Math.min(pages,s0+5);i++) nums.push(i);
  return `<nav class="b-pages">${pg>0?`<button class="tri l" ${attr}="${pg-1}" aria-label="이전"></button>`:""}${nums.map(i=>`<button ${attr}="${i}" aria-current="${i===pg}">${i+1}</button>`).join("")}${pg<pages-1?`<button class="tri" ${attr}="${pg+1}" aria-label="다음"></button>`:""}</nav>`;
}
function baList(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  const per=12, pages=Math.max(1,Math.ceil(pool.length/per)), pg=Math.min(S.lpage||0,pages-1); S.lpage=pg;
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko,S.showIntern,S.showNonSub,S.showMinor].filter(Boolean).length;
  const opt=(attr,val,on,l)=>`<button ${attr}="${val}" aria-pressed="${on}">${l}</button>`;
  return `${topbar()}${baBg("ba/fankit.webp",null,true)}
  <main class="b-page b-fk">${stateNote()}<div class="b-title"><h1>${esc(B_TABS.find(x=>x[0]===tab)[1])} 공고</h1><p>JOBS</p></div>
    <div class="b-types">${B_TABS.map(([k,l])=>`<button data-btab="${k}" aria-pressed="${tab===k}">${l}</button>`).join("")}</div>
    <details class="b-faq" data-k="lfilter"><summary><i class="sq"></i><b>FILTER</b><span>${nf?`${nf}개 적용`:"검색 · 국가 · 직군"}</span><i class="tri"></i></summary>
      <p class="b-q">Q：검색</p><div class="b-a"><input id="qInput" type="search" placeholder="회사·게임·제목" value="${esc(S.q||"")}" autocomplete="off">${sugHtml()}</div>
      <p class="b-q">Q：국가</p><div class="b-a b-opts">${COUNTRIES.map(([c,l])=>opt("data-country",c,(S.country||"all")===c,l)).join("")}</div>
      <p class="b-q">Q：직군</p><div class="b-a b-opts">${[["","전체"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>opt("data-gotype",k,(S.jtype||"")===k,l)).join("")}</div>
      <p class="b-q">Q：포함</p><div class="b-a b-opts"><button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button>${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사</button>`:""}</div>
      ${tab==="all"?`<p class="b-q">Q：정렬</p><div class="b-a b-opts">${[["fit","적합도"],["new","최신"],["deadline","마감"]].map(([k,l])=>opt("data-sort",k,(S.sort||"fit")===k,l)).join("")}</div>`:""}
      ${nf?`<div class="b-a"><button class="b-reset" data-fsreset>조건 초기화</button></div>`:""}
    </details>
    ${pool.length?`<div class="b-fk-g">${pool.slice(pg*per,pg*per+per).map(({j})=>`<a class="b-fkc" href="#job-${esc(j.id)}"><header>${esc(j.title)}</header><span class="b-fkc-a">${bArt(j)}</span></a>`).join("")}</div>`
      :`<p class="b-empty">${tab==="saved"?"저장한 공고가 없습니다":"공고가 없습니다"}</p>`}
    ${bPager(pg,pages,"data-lpg")}
  </main>${baFoot()}`;
}

/* ---------- job detail: news article on stacked paper ---------- */
function baJob(){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param);
  if(!j) return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}<main class="b-page">${stateNote()}${S.ready?`<p class="b-empty">공고를 찾을 수 없습니다</p>`:""}</main>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id), hidC=(prof().hidden_cos||[]).includes(j.company_id);
  const bd=(S.bodies||{})[j.id]||{}; const J0={...j,raw:bd.raw||j.raw,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]; const needTr=!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  const J2=tr?{...J0,duties:tr.duties||[],quals:tr.quals||[],prefs:tr.prefs||[],summary:tr.summary||j.summary}:J0;
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, w=S.watch.find(x=>x.id===j.company_id);
  const lines=a=>(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<span>${esc(x)}</span>`).join("");
  const sec=(h,a)=>(a||[]).length?`<strong>【${h}】</strong>${lines(a)}`:"";
  const dd=daysLeft(j.deadline_date), hot=dd!==null&&dd>=0&&dd<=3;
  const miss=sc.reqs.filter(r=>r.kind==="must"&&r.status==="no");
  const ask=sc.reqs.filter(r=>r.status==="ask"||r.answered);
  return `${topbar()}${baBg("ba/news.webp","ba/news-m.webp",true)}
  <main class="b-page b-art">
    <img class="b-arona" src="ba/arona.webp" alt="" aria-hidden="true">
    <article class="b-paper"><div class="b-paper-in">
      <h1><strong>【${esc(t.label)}】${esc(j.title)}</strong></h1>
      <p class="b-paper-d">${esc(j.company)}　${bDateW(j.added||j.posted)}</p>
      <hr>
      <div class="b-paper-img">${bArt(j)}</div>
      <div class="b-paper-t">
        <strong>【공고 개요】</strong>
        <strong>▼회사</strong><span>${esc(j.company)}${j.game?`（${esc(j.game)}）`:""}</span>
        <strong>▼근무지</strong><span>${esc(j.location||locText(j))}</span>
        <strong>▼경력</strong><span>${esc(yearsText(j))}</span>
        <strong>▼언어</strong><span>${esc(langTexts(j).join("、")||"조건 없음")}</span>
        <strong>▼마감</strong><span ${hot?'class="red"':""}>${esc(j.closed?"마감":dLabel(j))}${j.deadline_date?`（${esc(j.deadline_date)}）`:""}</span>
        <strong>▼적합도</strong><span>${sc.total}점${miss.length?`　<b class="red">부족: ${esc(miss.map(r=>r.text).join("、"))}</b>`:""}${sc.gap>0?`　<b class="red">경력 약 ${Math.ceil(sc.gap/12)}년 부족</b>`:""}</span>
        ${needTr&&!tr?`<span><button class="b-dl sm" id="trBtn" data-id="${esc(j.id)}" ${S.trBusy===j.id?"disabled":""}>${S.trBusy===j.id?"번역 중":"한국어로 번역"}</button></span>`:""}
        ${sec("담당 업무",J2.duties)}${sec("지원 자격",J2.quals)}${sec("우대 사항",J2.prefs)}${sec("근무 조건",j.conditions)}
        ${!(J2.duties||[]).length&&J2.summary?`<strong>【요약】</strong><span>${esc(J2.summary)}</span>`:""}
        ${ask.length?`<strong>【답할 질문】</strong>${ask.map(r=>`<span>${esc(r.text)}</span>${ansBtns(r)}`).join("")}`:""}
        <strong>【출처】</strong><span>${esc(j.source||"")}　확인 ${esc(j.checked||"")}</span>
      </div>
    </div></article>
    <div class="b-dls">
      <a class="b-dl" href="${esc(j.url)}" target="_blank" rel="noopener">원문 보기</a>
      <button class="b-dl" id="saveBtn">${st?`관심 · ${esc(st)}`:"관심 저장"}</button>
      ${st?`<span class="b-dl-row">${["관심","지원 예정","지원함","결과 대기","종료"].map(s=>`<button data-setst="${s}" aria-pressed="${st===s}">${s}</button>`).join("")}</span>`:""}
      ${w?`<button class="b-dl" data-comodal="${esc(w.id)}">회사 정보</button>`:""}
      <button class="b-dl dim" data-x="${esc(j.id)}">${hidJ?"제외됨":"제외"}</button>
    </div>
  </main>${S.comodal?bCoModal():""}${baFoot()}`;
}

/* ---------- fankit modal: company info ---------- */
function bCoModal(){
  const w=S.watch.find(x=>x.id===S.comodal); if(!w) return "";
  const c=S.companies.find(x=>x.id===w.id), js=S.jobs.filter(j=>j.company_id===w.id&&!j.closed);
  const art=js.map(j=>artInfo(j).src).find(Boolean);
  return `<div class="b-modal" role="dialog" aria-modal="true" aria-label="${esc(w.name)}"><div class="b-modal-in">
    <div class="b-modal-h">${esc(w.name)}<button class="b-x" data-comodal="" aria-label="닫기"></button></div>
    <div class="b-modal-b"><div class="b-modal-img">${art?`<img src="${art}" alt="">`:`<span class="b-noart">${logoOf(w.id)?`<span class="b-ic"><img src="${esc(logoOf(w.id))}" alt=""></span>`:""}</span>`}</div>
      <div class="b-modal-r"><p>${esc(coI(w).summary||w.category_label||"")}</p>${coInfo(w)}${c?companyCard(c):w.info?infoCard(w):""}
        ${w.careers_url?`<a class="b-dl" href="${esc(w.careers_url)}" target="_blank" rel="noopener">채용 페이지</a>`:""}
        ${js.length?`<button class="b-dl" data-cof="${esc(w.id)}" data-btabgo="all" data-blist>공고 ${js.length}</button>`:""}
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
  const js=sel?jobsOf(sel.id):[]; const ci=sel?coI(sel):{};
  const art=js.map(j=>artInfo(j).src).find(Boolean);
  const lg=id=>logoOf(id)?`<img src="${esc(logoOf(id))}" alt="">`:"";
  return `${topbar()}${baBg("ba/char.webp","ba/char-m.webp")}
  <main class="b-page b-co">${stateNote()}
    <aside class="b-embs" aria-label="회사">
      <div class="b-embs-f"><input id="wqInput" type="search" placeholder="회사 검색" value="${esc(S.wq||"")}" autocomplete="off">
        <div class="b-types sm">${WCAT.map(([k,l])=>`<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}">${l}</button>`).join("")}</div></div>
      <div class="b-embs-l" data-sx="embs">${list.slice(0,S.wlimit||60).map(w=>`<button data-cosel="${esc(w.id)}" aria-pressed="${sel&&sel.id===w.id}" title="${esc(w.name)}">${lg(w.id)||`<b>${esc(shortName(w.name)).slice(0,6)}</b>`}</button>`).join("")}${list.length>(S.wlimit||60)?`<button id="wMore" class="more">+${list.length-(S.wlimit||60)}</button>`:""}</div>
    </aside>
    ${sel?`<section class="b-co-c">
      ${art?`<img class="b-co-art" src="${art}" alt="">`:""}
      <article class="b-card" data-comodal="${esc(sel.id)}" role="button" tabindex="0" aria-label="${esc(sel.name)} 회사 정보">
        <p class="b-card-n"><i></i>${esc(sel.name)}</p>
        <p class="b-card-n2">${esc(sel.category_label||"")}</p>
        <p class="b-card-l">국가:${esc(CNAME[sel.country]||sel.country||"")}</p>
        <p class="b-card-l">공고:${js.length}건</p>
        ${coHQ(ci)?`<p class="b-card-l">본사:${esc(coHQ(ci))}</p>`:""}
        ${ci.size?`<p class="b-card-l">규모:${esc(ci.size)}</p>`:""}
        <span class="b-card-e">${lg(sel.id)}</span>
      </article>
      <div class="b-faces">${js.slice(0,8).map(j=>`<a href="#job-${esc(j.id)}" title="${esc(j.title)}">${bArt(j)}</a>`).join("")}</div>
    </section>`:`<p class="b-empty">조건에 맞는 회사가 없습니다</p>`}
  </main>${S.comodal?bCoModal():""}${baFoot()}`;
}

/* ---------- FAQ: my spec ---------- */
function baSpec(){
  const full=viewSpec(), cut=full.indexOf("<main"); const top=full.slice(0,cut); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="b-page b-spec">');
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>`<details class="b-faq" data-k="spec-${a}"><summary><i class="sq"></i><b>${a}</b><span>${b.replace(/^\/\/\s*/,"")}</span><i class="tri"></i></summary><div class="b-a">`);
  h=h.replace(/<section class="grp">/g,'<details class="b-faq" data-k="spec-sync"><summary><i class="sq"></i><b>SYNC</b><span>동기화</span><i class="tri"></i></summary><div class="b-a">');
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
    <div class="b-types"><button data-ttab="open" aria-pressed="${on==="open"}">모집 중</button><button data-ttab="end" aria-pressed="${on==="end"}">마감</button></div>
    ${list.length?`<div class="b-fk-g">${list.map(x=>`<a class="b-fkc" ${x.url?`href="${esc(x.url)}" target="_blank" rel="noopener"`:""}><header>${esc(x.game)}</header><span class="b-fkc-a txt"><span>${esc(x.company||"")}</span><span>모집:${x.start?esc(x.start):"-"}~${x.end?esc(x.end):"미정"}</span><span>테스트:${esc(x.test_period||"미정")}</span>${x.platform?`<span>기기:${esc(x.platform)}</span>`:""}</span></a>`).join("")}</div>`
      :S.ready?`<p class="b-empty">${on==="open"?"모집 중인 테스트가 없습니다":"마감된 테스트가 없습니다"}</p>`:""}
  </main>${baFoot()}`;
}

/* ---------- routing ---------- */
function viewFor(r){ return r==="companies"?baCo():r==="spec"?baSpec():r==="tests"?baTests():r==="jobs"?baJobs():r==="install"?viewInstall()+baFoot():r==="hidden"?viewHidden()+baFoot():baHome(); }
function renderDesk(){ const side=$("#side"), pane=$("#pane"), bg=$("#paneBg"); document.body.classList.remove("dk","dock","split"); [side,pane,bg].forEach(el=>{ if(el){ el.hidden=true; el.innerHTML=""; } }); }
function render(){
  if(_rq){ cancelAnimationFrame(_rq); _rq=0; }
  const app=$("#app"), key=S.route+":"+(S.param||"")+":"+(S.bmode||""), same=key===S.lastRoute, st=same?uiSnap(app):null;
  if(!same){ S.lastRoute=key; S.comodal=""; }
  app.className="app b-app r-"+S.route;
  app.innerHTML=S.route==="job"?baJob():viewFor(S.route);
  if(st) uiRestore(app,st); else if(!same) window.scrollTo(0,0);
  renderDesk();
  if(S.route==="job"&&S.param&&(S.allJobs||[]).some(x=>x.id===S.param)) markRead(S.param);
}
function bGo(tab,list){ S.btab=tab; S.lpage=0; S.bmode=list?"list":"board"; S.reach="all"; if(location.hash!=="#jobs") location.hash="#jobs"; else render(); }
document.addEventListener("click",e=>{
  const b=e.target.closest("button,a,[data-comodal]"); if(!b) return;
  const d=b.dataset;
  if(d.btabgo){ e.preventDefault(); e.stopPropagation(); S.cof=d.cof||null; try{ closeMenu(); }catch(_){} bGo(d.btabgo,d.blist!==undefined); return; }
  if(d.comodal!==undefined){ e.preventDefault(); e.stopPropagation(); S.comodal=d.comodal; render(); return; }
  if(b.tagName!=="BUTTON") return;
  if(d.btab){ S.btab=d.btab; S.lpage=0; render(); return; }
  if(d.lpg!==undefined){ S.lpage=+d.lpg; render(); window.scrollTo(0,0); return; }
  if(d.cosel){ e.stopPropagation(); S.cosel=d.cosel; render(); return; }
  if(d.ttab){ S.ttab=d.ttab; render(); return; }
  if(d.setst&&S.param){ setStatus(S.param,d.setst); return; }
},true);
document.addEventListener("keydown",e=>{ if(e.key==="Escape"&&S.comodal){ S.comodal=""; render(); } });
/* loading tips */
(function(){ const tips=["공고 화면의 관심 저장을 누르면 관심 공고로 모입니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 다시 계산됩니다.","MORE를 누르면 공고를 모두 볼 수 있습니다.","회사 화면에서 로고를 누르면 그 회사를 봅니다.","공고는 하루 세 번 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)]; })();
