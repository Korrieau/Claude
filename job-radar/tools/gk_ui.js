/* ===== RECRUIT GK-UI v4: visual language of the Gakuen iDOLM@STER official website (gakuen.idolmaster-official.jp).
   Reference and mapping: data-update-guide.md "디자인 기준 (학마스)". Replaces every screen of the base app.
     shell    <- white page with pale geometric tiles, orange gradient, leaf corners (0 R 0 R), thin letter-spaced headings
     home     <- key visual frame + number tiles + "Pick Up" list + orange section cards (site footer nav)
     list     <- one card per posting with every fact: company, title, 등록일, D-n/상시, country·city, language, years, type, fit
     detail   <- framed key visual, fact grid, step buttons, duties / quals / prefs / original text
     PC       <- same markup; left nav + list + detail pane (>=1024px) ===== */
function appName(){ return "RECRUIT"; }
function applyTheme(t){ document.documentElement.dataset.theme=t; const m=document.querySelector('meta[name="theme-color"]'); if(m) m.content=t==="dark"?"#0E1117":"#FFFFFF"; }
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
/* ---------- job pools ---------- */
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
/* "오늘 새 공고" = postings added by the latest collection run (max added date, not the device clock, so a day without a run still shows the last batch) */
function latestDay(){ let m=""; for(const j of (S.allJobs||[])){ const a=(j.added||"").slice(0,10); if(a>m) m=a; } return m; }
isNew=function(j){ const d=latestDay(); return !j.closed&&!!d&&(j.added||"").slice(0,10)===d; };
const NEXT_RUN="매일 08:43·17:43";
function bTabs(){ return [["rec","추천"],["match","맞춤"],["soon","마감 임박"],["new","새 공고"],["all","전체"]]; }
/* 맞춤 (user 2026-12-22): apply now with a real chance + close to what the user wants.
   now: required experience ≤ 1 year; every unmet required language is Japanese below native, or Chinese at basic/learning level;
   no other unmet required condition. wants: core role (roleTier 0) at an S or A company (tools/company_tiers.json). */
function isMatch(x){ const j=x.j, sc=x.sc;
  if(j.closed||sc.far) return false;
  if(roleTier(j)!==0||!["S","A"].includes(COMPANY_TIERS[j.company_id])) return false;
  if((needMonths(j).m||0)>12) return false;
  return sc.reqs.every(r=>{ if(!(r.kind==="must"&&r.status==="no")) return true;
    if(!(r.rule&&r.rule.type==="lang")) return false;
    const any=r.rule.any||[], mn=r.rule.min||"원어민"; if(mn==="원어민") return false;
    if(any.includes("ja")) return true;
    return any.includes("zh")&&["기초","학습 중"].includes(mn); }); }
function bPool(tab){
  const base=bBase(), open=base.filter(x=>!x.j.closed), weekAgo=new Date(Date.now()-7*864e5).toISOString().slice(0,10);
  if(tab==="saved"){ const gone=j=>!!j.closed||(daysLeft(j.deadline_date)??0)<0; return (S.allJobs||S.jobs).filter(j=>S.status[j.id]).map(j=>({j,sc:score(j)})).sort((a,b)=>(gone(a.j)-gone(b.j))||(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999")); }
  if(tab==="soon") return open.filter(x=>{const d=daysLeft(x.j.deadline_date);return d!==null&&d>=0&&d<=21}).sort((a,b)=>a.j.deadline_date.localeCompare(b.j.deadline_date)||b.sc.total-a.sc.total);
  if(tab==="new") return open.filter(x=>S.newWeek?(x.j.added||"")>=weekAgo:(x.j.added||"").slice(0,10)===latestDay()).sort((a,b)=>(b.j.added||"").localeCompare(a.j.added||"")||b.sc.total-a.sc.total);
  if(tab==="match") return open.filter(isMatch).sort((a,b)=>b.sc.total-a.sc.total);
  if(tab==="rec") return open.filter(x=>(x.sc.mustNo===0||(x.sc.total>=60&&x.sc.reqs.every(r=>!(r.kind==="must"&&r.status==="no")||(r.rule&&r.rule.type==="lang"&&(r.rule.min||"원어민")!=="원어민"))))&&!x.sc.far&&S.status[x.j.id]?.status!=="종료").sort((a,b)=>b.sc.total-a.sc.total);
  const s=S.sort||"fit";
  return base.sort(s==="new"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.j.added||"").localeCompare(a.j.added||"")
    :s==="deadline"?(a,b)=>(!!a.j.closed-!!b.j.closed)||(a.j.deadline_date||"9999").localeCompare(b.j.deadline_date||"9999")
    :(a,b)=>(!!a.j.closed-!!b.j.closed)||(b.sc.total-a.sc.total));
}

/* ---------- small parts ---------- */
const G_EN={home:"Home",jobs:"Recruit",saved:"Favorite",companies:"Company",spec:"Profile",tests:"Beta Test",install:"Install",hidden:"Hidden",job:"Recruit"};
function gNum(n,u){ return `<b class="g-n">${n}</b>${u?`<small class="g-u">${u}</small>`:""}`; }
function gMD(s){ if(!s) return ""; const m=String(s).match(/(\d{4})-(\d{2})-(\d{2})/); return m?`${m[2]}.${m[3]}`:""; }
function gDD(j){ if(j.closed) return `<span class="g-dd end">마감</span>`; const d=daysLeft(j.deadline_date);
  if(d===null) return `<span class="g-dd always">${esc(dLabel(j))}</span>`; if(d<0) return `<span class="g-dd end">마감</span>`; if(d===0) return `<span class="g-dd hot">오늘 마감</span>`;
  return `<span class="g-dd ${d<=3?"hot":d<=7?"soon":""}">D-${d}</span>`; }
// logos sit on a neutral tile; multiply drops the white matte that most logo files carry
// logo files are 240x120 white canvases with the mark small in the middle: crop to the mark once (cached) so it fills the tile
const G_LT={}; let _gltQ=0;
function gTrim(src){
  if(!src||!/^data:image\//.test(src)) return src; const c=G_LT[src]; if(typeof c==="string") return c; if(c!==undefined) return src;
  G_LT[src]=0; const im=new Image();
  im.onload=()=>{ try{ const w=im.naturalWidth,h=im.naturalHeight,cv=document.createElement("canvas"); cv.width=w; cv.height=h; const x=cv.getContext("2d",{willReadFrequently:true}); x.drawImage(im,0,0);
      const d=x.getImageData(0,0,w,h).data; let x0=w,y0=h,x1=-1,y1=-1;
      for(let y=0;y<h;y++) for(let i=0;i<w;i++){ const k=(y*w+i)*4; if(d[k+3]>24&&(d[k]<232||d[k+1]<232||d[k+2]<232)){ if(i<x0)x0=i; if(i>x1)x1=i; if(y<y0)y0=y; if(y>y1)y1=y; } }
      if(x1<0||(x1-x0>w-8&&y1-y0>h-8)){ G_LT[src]=1; return; }
      x0=Math.max(0,x0-2); y0=Math.max(0,y0-2); x1=Math.min(w-1,x1+2); y1=Math.min(h-1,y1+2);
      const o=document.createElement("canvas"); o.width=x1-x0+1; o.height=y1-y0+1; o.getContext("2d").drawImage(cv,x0,y0,o.width,o.height,0,0,o.width,o.height);
      G_LT[src]=o.toDataURL("image/png"); clearTimeout(_gltQ); _gltQ=setTimeout(scheduleRender,150);
    }catch(_){ G_LT[src]=1; } };
  im.onerror=()=>{ G_LT[src]=1; }; im.src=src; return src; }
function gLogo(id,name,cls){ const l=gTrim(logoOf(id)); return `<span class="g-logo ${cls||""}">${l?`<img src="${esc(l)}" alt="" loading="lazy">`:`<b>${esc(shortName(name||"")).slice(0,2)}</b>`}</span>`; }
function gYears(j){ const y=String(yearsText(j)||"").trim(); if(/미기재|무관/.test(y)) return "경력 무관"; if(/원문/.test(y)) return "경력 원문 확인"; if(/인턴|신입/.test(y)) return y.replace(/^경력\s*/,""); if(/^경력\s*$/.test(y)) return "경력직"; return /^경력/.test(y)?y.replace(/\s*이상$/,"↑"):`경력 ${y.replace(/\s*이상$/,"↑")}`; }
function gLangT(l){ return String(l||"").replace(/^(\S+)\s+\1/,"$1"); }
function gLang(j){ const l=langTexts(j)[0]; return l?gLangT(l):"언어 조건 없음"; }
function gLangOk(j){ const sc=score(j); const r=sc.reqs.find(r=>r.rule&&r.rule.type==="lang"&&r.kind==="must"); return r?(r.status==="no"?"no":r.status==="ok"?"ok":""):""; }
function gLoc(j){ const y=cityOf(j), n=CNAME[j.country]; if(j.country==="KR") return y||"한국"; if(!y) return n||j.country||""; return n&&n!=="기타"&&!y.includes(n)?`${n} · ${y}`:y; }
function gH(ko,en,extra){ return `<h2 class="g-h"><span class="g-h-ko">${ko}</span><span class="g-h-en" aria-hidden="true">${en}</span>${extra||""}</h2>`; }

/* ---------- shell ---------- */
function gCur(){ const r=S.route==="job"&&isDk()?routeOf(_baseHash):S.route; return (r==="jobs"||r==="job")&&S.btab==="saved"?"saved":r==="job"?"jobs":r; }
function gTop(t,en){ const dot=openQuestions().length>0;
  return `<header class="g-top"><a class="g-wm" href="#home">${appName()}</a><span class="g-tt2">${esc(t)}</span>
    <div class="g-top-r">${collectBtn()}<button class="g-mbtn" id="menuBtn" aria-label="메뉴">${gIco("menu")}${dot?'<i class="g-dot"></i>':""}</button></div></header>`; }
function gNav(){ const cur=gCur(), qs=openQuestions().length;
  const it=[["home","home","홈"],["jobs","rec","공고"],["saved","saved","관심"],["companies","co","회사"],["spec","spec","내 스펙"]];
  const main=it.map(([id,ic,l])=>{
    const at=`class="g-nav-i ${cur===id?"on":""}" ${cur===id?'aria-current="page"':""}`, inner=`${gIco(ic)}<span>${l}</span>${id==="spec"&&qs?`<em>${qs}</em>`:""}`;
    return id==="saved"?`<button data-btabgo="saved" ${at}>${inner}</button>`:id==="jobs"?`<a href="#jobs" data-btabgo="rec" ${at}>${inner}</a>`:`<a href="#${id}" ${at}>${inner}</a>`; }).join("");
  const sub=[["#tests","beta","CBT 모집","tests"],["#install","install","홈 화면에 추가","install"],["#hidden","hide","제외 목록","hidden"]]
    .map(([h,ic,l,id])=>`<a href="${h}" class="g-nav-s ${cur===id?"on":""}" ${cur===id?'aria-current="page"':""}>${gIco(ic)}<span>${l}</span></a>`).join("")+`<button class="g-nav-s" id="menuCsv">${gIco("csv")}<span>CSV 내보내기</span></button>`+(window.JRSPEC?`<button class="g-nav-s" id="navKey">${gIco("spec")}<span>내 데이터 연결</span></button>`:"");
  return `<nav class="g-nav" aria-label="화면"><a class="g-brand" href="#home"><b>${appName()}</b><small>JOB RADAR</small></a><div class="g-nav-m">${main}</div><div class="g-nav-x">${sub}<div class="g-nav-c">${collectBtn().replace('id="collectBtn"','id="collectBtnS"')}</div></div></nav>`; }
/* base views (spec, install, hidden) still call these */
function topbar(){ const T={install:"홈 화면에 추가",hidden:"제외 목록",spec:"내 스펙",tests:"CBT 모집"}[S.route]||appName(); return gTop(T,G_EN[S.route]); }
function secHead(){ return ""; }
function tabbar(){ return ""; }
function baFoot(){ return ""; }
function menuHtml(){
  const it=[["#tests","beta","CBT 모집","베타 테스트 신청"],["#install","install","홈 화면에 추가","앱처럼 쓰기"],["#hidden","hide","제외 목록","숨긴 공고 · 회사"]];
  return `<div class="g-mn"><p class="g-mn-h">메뉴</p><ul>${it.map(([h,ic,l,s])=>`<li><a href="${h}">${gIco(ic)}<span>${l}<small>${s}</small></span></a></li>`).join("")}<li><button id="menuCsv">${gIco("csv")}<span>CSV 내보내기<small>공고 목록 저장</small></span></button></li></ul>${window.JRSPEC?gKeyBox():""}</div>`;
}

/* ---------- post card: Scope post layout with Platform 111 fixed slots ----------
   avatar(logo) · company (+ verified when tracked) · place · 등록일 / title / key art with deadline + fit / 언어 · 경력 · 직군 */
function gDl(j){ const d=daysLeft(j.deadline_date), gone=j.closed||(d!==null&&d<0);
  return gone?{c:"end",b:"마감",s:""}:d===null?{c:"",b:dLabel(j),s:""}:{c:d<=3?"hot":d<=7?"soon":"",b:d===0?"오늘":"D-"+d,s:gMD(j.deadline_date)+" 마감"}; }
function gArt(a){ return a?`style="--art:url('${esc(a)}')"`:""; }
function gLangHtml(j){ const it=langItems(j).map(x=>gLangT(x.t)+(x.must?" 필수":"")), n=it.length;
  return n?esc(it.slice(0,2).join(" · "))+(n>2?` <i class="g-lm">+${n-2}</i>`:""):"언어 조건 없음"; }
function gPost(j,sc){ const posted=j.added||j.posted, lk=gLangOk(j), D=gDl(j), a=artInfo(j).src, yr=gYears(j).replace(/^경력\s*/,"")||"무관", w=S.watch.find(x=>x.id===j.company_id);
  return `<header class="g-ph">${gLogo(j.company_id,j.company,"sm")}<span class="g-pm"><b><span>${esc(shortName(j.company)||"회사 미상")}</span>${w?'<i class="g-ver" aria-label="관심 회사"></i>':""}</b><small><span class="g-lc">${esc(gLoc(j))}</span>${posted?`<span class="g-pd">${gMD(posted)}<i class="g-pdl"> 등록</i></span>`:""}</small><em class="g-dd ${D.c}">${esc(D.b)}</em></span></header>
    <span class="g-bd"><span class="g-pic ${a?"":"noart"}" ${gArt(a)}>${a?"":gLogo(j.company_id,j.company)}${isNew(j)?`<em class="g-new">NEW</em>`:""}</span>
    <span class="g-tx"><span class="g-tr"><h3 class="g-pt">${esc(j.title)}</h3><span class="g-ft ${sc.total>=80?"ga":""}" aria-label="적합도 ${sc.total}점"><small>적합</small><b>${sc.total}</b></span></span>
    <span class="g-fx"><b class="g-lg ${lk}">${gLangHtml(j)}</b><i class="g-sp">·</i><b>경력 ${esc(yr)}</b><i class="g-sp">·</i><b>${esc(typeOf(j).label)}</b></span></span></span>`; }
function gRow(x){ const j=x.j, st=S.status[j.id]?.status;
  return `<li class="g-row ${j.closed?"closed":""} ${READ.has(j.id)?"read":""}"><a class="g-post" href="#job-${esc(j.id)}">${gPost(j,x.sc)}</a>
    <button class="g-star ${st?"on":""}" data-star="${esc(j.id)}" aria-pressed="${!!st}" aria-label="${st?"관심 해제":"관심 저장"}">${gIco("saved")}</button>
    <button class="g-more" data-x="${esc(j.id)}" aria-label="이 공고·회사 제외"><i></i><i></i><i></i></button></li>`; }
function gPop(title,body,foot,close){ return `<div class="g-pop" role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="g-pop-bg" ${close}></div><div class="g-pop-in">
    <div class="g-pop-h"><h2>${esc(title)}</h2><button class="g-x" ${close} aria-label="닫기"></button></div><div class="g-pop-b">${body}</div>${foot?`<div class="g-pop-f">${foot}</div>`:""}
  </div></div>`; }
function gFilter(tab){ const opt=(attr,val,on,l)=>`<button ${attr}="${val}" aria-pressed="${on}">${l}</button>`;
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko,S.showIntern,S.showContract,S.showNonSub,S.showMinor].filter(Boolean).length;
  return gPop("조건",`
      <p class="g-pl">검색</p><div class="g-srch"><input id="qInput" type="search" placeholder="회사 · 게임 · 제목" value="${esc(S.q||"")}" autocomplete="off">${sugHtml()}</div>
      <p class="g-pl">국가</p><div class="g-opts">${COUNTRIES.map(([c,l])=>opt("data-country",c,(S.country||"all")===c,l)).join("")}</div>
      <p class="g-pl">직군</p><div class="g-opts">${[["","전체"],...Object.entries(TYPES).filter(([k])=>k!=="design").map(([k,v])=>[k,v.label])].map(([k,l])=>opt("data-gotype",k,(S.jtype||"")===k,l)).join("")}</div>
      <p class="g-pl">포함</p><div class="g-opts"><button data-ko aria-pressed="${!!S.ko}">한국어 공고만</button>${S.internCount?`<button data-intern aria-pressed="${!!S.showIntern}">인턴</button>`:""}<button data-farset aria-pressed="${prof().hide_far===false}">미국·유럽 근무</button>${S.contractCount?`<button data-contract aria-pressed="${!!S.showContract}">계약직·프리랜서</button>`:""}${S.nonSubCount?`<button data-nonsub aria-pressed="${!!S.showNonSub}">서브컬처 외</button>`:""}${S.minorCount?`<button data-minor aria-pressed="${!!S.showMinor}">소규모 회사</button>`:""}</div>
      ${tab==="all"?`<p class="g-pl">정렬</p><div class="g-opts">${[["fit","적합도"],["new","최신순"],["deadline","마감순"]].map(([k,l])=>opt("data-sort",k,(S.sort||"fit")===k,l)).join("")}</div>`:""}`,
    `${nf?`<button class="g-btn2" data-fsreset>초기화</button>`:""}<button class="g-btn1" data-bfilter><span>${S.listIds.length}건 보기</span></button>`,"data-bfilter"); }

/* ---------- HOME: "Chaos File" cover — huge word filled with the pick's key art, big title, spaced blue subtitle ---------- */
function gHome(){
  const open=S.jobs.filter(j=>!j.closed), t=today();
  const nToday=open.filter(j=>(j.added||"")>=t).length, newL=bPool("new"), soonL=bPool("soon").filter(x=>daysLeft(x.j.deadline_date)<=7);
  const savedL=bPool("saved"), qs=openQuestions().length, nTest=S.tests.filter(x=>{const d=daysLeft(x.end);return d===null||d>=0;}).length;
  const rec=bPool("rec"), lastDay=rec.reduce((m,x)=>(x.j.added||"")>m?(x.j.added||"").slice(0,10):m,""), pickDay=rec.some(x=>(x.j.added||"")>=t)?t:lastDay,
    picks=(()=>{ const seen=new Set(), wk=new Date(Date.now()-6*864e5).toISOString().slice(0,10),
      ok=x=>!x.j.closed&&isSubIP(x.j)&&artOf(x.j)&&(()=>{ const k=shortName(x.j.company)+"|"+String(x.j.title||"").replace(/\(.*?\)|\[.*?\]|\s/g,"").replace(/쳐/g,"처"); if(seen.has(k)) return false; seen.add(k); return true; })();
      const by=a=>a.sort((p,q)=>q.sc.total-p.sc.total);
      const recent=by(rec.filter(x=>(x.j.added||"").slice(0,10)>=wk&&x.sc.total>=70)).filter(ok);
      return by([...recent,...by(rec.slice()).filter(x=>x.sc.total>=70).filter(ok)]).slice(0,5); })();
  const bi=Math.min(S.hbi||0,Math.max(picks.length-1,0)), bn=picks[bi], dt=today().replace(/-/g,".");
  const stat=(attr,n,l,c)=>`<${attr.startsWith("href")?"a":"button"} ${attr} class="g-stat ${c||""}"><b class="g-n">${n}</b><span>${l}</span></${attr.startsWith("href")?"a":"button"}>`;
  const card=(attr,ko,en,n)=>`<${attr.startsWith("href")?"a":"button"} ${attr} class="g-sc"><span class="g-sc-l">${ko}</span><span class="g-sc-en" aria-hidden="true">${en}</span><small>${n}</small></${attr.startsWith("href")?"a":"button"}>`;
  return `<div class="g-root g-home">${gTop("HOME")}
    <section class="g-cover" ${gArt(bn?artInfo(bn.j).src:"")}>
      <div class="g-cv-top"><span>GAME JOB RADAR<br>${dt} · 서브컬처·게임 사업 공고</span><b>${appName()}</b></div>
      <span class="g-cv-word" aria-hidden="true">${appName()}</span>
      ${bn?`<a class="g-cv-pick" href="#job-${esc(bn.j.id)}"><span class="g-cv-ttl">추천 공고 ${bi+1}/${picks.length}</span><span class="g-cv-sub">서브컬처 공고 중 적합도 높은 순 · ${bn.sc.total}점</span>
        <span class="g-cv-job">${gLogo(bn.j.company_id,bn.j.company,"sm")}${esc(shortName(bn.j.company))} · ${esc(bn.j.title)}</span></a>
      ${picks.length>1?`<div class="g-dots">${picks.map((_,i)=>`<button data-hbi="${i}" aria-label="${i+1}번 추천" aria-pressed="${i===bi}"></button>`).join("")}</div>`:""}`
      :`<p class="g-cv-pick"><span class="g-cv-ttl">오늘의 공고</span><span class="g-cv-sub">${S.ready?"오늘 새 공고 없음":"불러오는 중"}</span></p>`}
    </section>
    <main class="g-main">${stateNote()}
    <section class="g-stats">${stat('data-btabgo="new"',newL.length,`${gMD(latestDay())} 새 공고`,"bl")}${stat('data-btabgo="soon"',soonL.length,"7일 안 마감",soonL.length?"hot":"")}${stat('data-btabgo="saved"',savedL.length,"관심 공고")}${stat('href="#spec"',qs,"답할 질문",qs?"hot":"")}</section>
    <section>${gH("오늘 새 공고","NEW",`<em class="g-h-tag">${gMD(latestDay())} 수집 ${newL.length}건</em>`)}
      ${newL.length?`<ul class="g-list">${newL.slice().sort((a,b)=>b.sc.total-a.sc.total).slice(0,5).map(gRow).join("")}</ul><button class="g-more-b" data-btabgo="new">새 공고 ${newL.length}건 모두 보기</button>`:`<p class="g-empty">${S.ready?`새 공고가 없습니다. 다음 수집: ${NEXT_RUN}`:""}</p>`}</section>
    <section>${gH("추천 공고","PICK UP")}
      ${rec.length?`<ul class="g-list">${rec.filter(x=>x!==bn).slice(0,5).map(gRow).join("")}</ul><button class="g-more-b" data-btabgo="rec">추천 공고 모두 보기</button>`:`<p class="g-empty">${S.ready?"추천할 공고가 없습니다":""}</p>`}</section>
    ${soonL.length?`<section>${gH("마감 임박","DEADLINE")}<ul class="g-list">${soonL.slice(0,3).map(gRow).join("")}</ul><button class="g-more-b" data-btabgo="soon">마감 임박 모두 보기</button></section>`:""}
    <section>${gH("바로가기","MENU")}<div class="g-scs">${card('data-btabgo="all"',"공고 전체","RECRUIT",`${open.length}건`)}${card('href="#companies"',"회사","COMPANY",`${S.watch.length}곳`)}${card('href="#tests"',"CBT 모집","BETA",`${nTest}건`)}${card('href="#spec"',"내 스펙","PROFILE","적합도 기준")}</div></section>
  </main>${gNav()}</div>`;
}

/* ---------- list ---------- */
function gJobs(){
  const tab=S.btab||"rec", pool=bPool(tab); S.listIds=pool.map(x=>x.j.id);
  const lim=S.blimit||20, saved=tab==="saved";
  const nf=[S.q,S.country&&S.country!=="all",S.jtype,S.ko].filter(Boolean).length, cof=S.cof&&S.watch.find(w=>w.id===S.cof);
  const chip=(attr,on,l)=>`<button ${attr} aria-pressed="${!!on}" class="g-qc">${l}</button>`;
  const quick=saved?"":`<div class="g-qf" data-sx="qf"><button class="g-qc g-qf-f ${nf?"on":""}" data-bfilter>${gIco("filter")}<span>조건${nf?` ${nf}`:""}</span></button>
    ${tab==="new"?chip("data-newday",!S.newWeek,`${gMD(latestDay())} 수집분`)+chip("data-newweek",S.newWeek,"최근 7일"):""}
    ${cof?`<button class="g-qc on" data-cofx>${esc(shortName(cof.name))} ✕</button>`:""}
    ${chip("data-ko",S.ko,"한국어 공고")}${COUNTRIES.filter(c=>c[0]!=="all").map(([c,l])=>chip(`data-country="${S.country===c?"all":c}"`,S.country===c,l)).join("")}
    ${tab==="all"?[["fit","적합도순"],["new","최신순"],["deadline","마감순"]].map(([k,l])=>chip(`data-sort="${k}"`,(S.sort||"fit")===k,l)).join(""):""}</div>`;
  return `<div class="g-root g-jobs">${gTop(saved?"관심":"공고")}
  ${saved?"":`<nav class="g-tabs" aria-label="분류">${bTabs().map(([k,l])=>`<button data-btab="${k}" aria-pressed="${tab===k}">${l}</button>`).join("")}</nav>`}
  ${quick}
  <main class="g-main">${stateNote()}
    <p class="g-count">${gNum(pool.length,"건")}<span class="g-sortsw">${[["fit","적합도"],["new","최신"],["deadline","마감"]].map(([k,l])=>`<button data-sortt="${saved?"saved":tab}|${k}" aria-pressed="${gSortOf(saved?"saved":tab)===k}">${l}</button>`).join("")}</span></p>
    ${pool.length?`<ul class="g-list">${pool.slice(0,lim).map(gRow).join("")}</ul>${pool.length>lim?`<div class="g-more" data-more aria-hidden="true"></div>`:""}`
      :`<p class="g-empty">${saved?"관심 공고가 없습니다.<br>공고의 ☆를 누르면 여기에 모입니다.":tab==="new"?`새 공고가 없습니다.<br>다음 수집: ${NEXT_RUN}`:"조건에 맞는 공고가 없습니다."}</p>`}
  </main>${S.bfilter?gFilter(tab):""}${gNav()}</div>`;
}

/* ---------- job detail ---------- */
function gJob(inPane){
  const j=(S.allJobs||S.jobs).find(x=>x.id===S.param), back=_baseHash&&!_baseHash.startsWith("#job")?_baseHash:"#jobs";
  const bar=`<div class="g-dbar"><a class="g-back" href="${esc(back)}" aria-label="${inPane?"닫기":"목록으로"}">${inPane?'<span class="g-xx"></span>닫기':gIco("back")+"목록"}</a>${j?gNavPN():""}</div>`;
  if(!j) return `<div class="g-root g-jobv">${inPane?"":gTop("공고")}${bar}<main class="g-main">${stateNote()}${S.ready?`<p class="g-empty">공고를 찾을 수 없습니다</p>`:""}</main>${inPane?"":gNav()}</div>`;
  const hidJ=(prof().hidden_jobs||[]).includes(j.id);
  const pb=gBody(j.id), bd=(S.bodies||{})[j.id]||pb||j.bx||{}; const J0={...j,raw:bd.raw||j.raw,duties:(j.duties||[]).length?j.duties:(bd.duties||[]),quals:(j.quals||[]).length?j.quals:(bd.quals||[]),prefs:(j.prefs||[]).length?j.prefs:(bd.prefs||[])};
  const tr=(S.tr||{})[j.id]||(pb&&pb.tr); const needTr=!pb&&!!J0.raw&&!(J0.duties||[]).length&&j.lang_original_label!=="한국어";
  // Korean only: translated lists when there are, otherwise only lists that are already Korean (no original-language text)
  const isKo=a=>{ const t=(Array.isArray(a)?a.join(" "):String(a||"")).slice(0,1500); return (t.match(/[가-힣]/g)||[]).length>Math.max(8,t.replace(/\s/g,"").length*0.25); };
  const koL=(k)=>{ const tv=tr&&tr[k]; if(tv&&tv.length) return tv; const v=J0[k]||[]; return v.length&&isKo(v)?v:[]; };
  const J2={...J0,duties:koL("duties"),quals:koL("quals"),prefs:koL("prefs"),summary:(tr&&tr.summary)||j.summary};
  const t=typeOf(j), sc=score(j), st=S.status[j.id]?.status, w=S.watch.find(x=>x.id===j.company_id);
  const lines=a=>(a||[]).map(x=>String(x).replace(/^[\s·ㆍ•∙\-\*•・■□◆◇○●▪]+/,"")).filter(Boolean).map(x=>`<li>${esc(x)}</li>`).join("");
  const sec=(h,en,a)=>(a||[]).length?`<section class="g-ds">${gH(h,en)}<ul class="g-ul">${lines(a)}</ul></section>`:"";
  const miss=sc.reqs.filter(r=>r.kind==="must"&&r.status==="no"), ask=sc.reqs.filter(r=>r.status==="ask"||r.answered);
  const d=daysLeft(j.deadline_date), art=artInfo(j).src, langs=langTexts(j), posted=j.added||j.posted;
  const steps=["관심","지원 예정","지원함","결과 대기","종료"], si=steps.indexOf(st);
  const hasBody=(J2.duties||[]).length||(J2.quals||[]).length||(J2.prefs||[]).length;
  const JUNK=/ICP|公网安备|备案|공공 ?네트워크 ?보안|ICP ?번호|^\s*(申请职位|立即投递|구직 신청|지원하기|응모하기)\s*$/;
  const clean=t=>(t||"").split("\n").filter(l=>!JUNK.test(l)).join("\n").trim();
  const rawO=clean(J0.raw), rawK=clean(pb&&pb.raw_ko), oKo=isKo(rawO), raw0=oKo?rawO:rawK, thin=!!pb&&raw0.replace(/\s/g,"").length<40&&!(pb.images||[]).length&&!(J0.duties||[]).length,
    raw=thin?"":raw0, trWait=!thin&&!!rawO&&!oKo&&!rawK;
  const cut=!pb&&rawO.length>=590&&rawO.length<=620, imgs=(pb&&pb.images)||[], imgFirst=imgs.length&&(rawO.length<500||(pb&&pb.ocr));
  const imgSec=imgs.length?`<section class="g-ds">${gH("공고 이미지","Image")}<div class="g-imgs">${imgs.map(u=>`<img src="${esc(u)}" alt="공고 이미지" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">`).join("")}</div></section>`:"";
  const fact=(l,v,cls)=>`<div class="g-f ${cls||""}"><dt>${l}</dt><dd>${v}</dd></div>`;
  return `<div class="g-root g-jobv">${inPane?"":gTop("공고")}${bar}
  <main class="g-main">
    <section class="g-dh ${art?"":"noart"}" ${gArt(art)} aria-hidden="true"></section>
    <section class="g-dt">
      <p class="g-co" ${w?`data-comodal="${esc(w.id)}" role="button" tabindex="0" aria-label="회사 정보"`:""}>${gLogo(j.company_id,j.company,"md")}<b>${esc(shortName(j.company))}</b>${w?'<i class="g-ver"></i>':""}${w?`<span class="g-co-i">회사 정보 ›</span>`:""}</p>
      <h2 class="g-jt">${(m=>m?`${esc(m[1])}<br><span>${esc(m[2])}</span>`:esc(j.title))(String(j.title).match(/^(.{6,}?)\s*([(\[（【].+[)\]）】])$/))}</h2>
    </section>
    <dl class="g-facts">
      ${(D=>fact("마감",esc(D.b)+(D.s?`<small>${esc(D.s)}</small>`:""),`big ${D.c==="hot"?"hot":""} ${/^(D-|\d)/.test(D.b)?"":"ko"}`))(gDl(j))}
      ${fact("적합도",String(sc.total),"big fit")}
      ${fact("등록",posted?gMD(posted):"-","big")}
      ${fact("근무지",esc(j.location||locText(j)))}
      ${fact("언어",esc(gLangT(langs[0])||"조건 없음")+(langs.length>1?`<small>${esc(langs.slice(1).map(gLangT).join(" · "))}</small>`:""),gLangOk(j)==="no"?"bad":"")}
      ${fact("경력",esc(yearsText(j))+(sc.gap>0?`<small class="red">${Math.ceil(sc.gap/12)}년 부족</small>`:""))}
      ${fact("직군",esc(t.label),"wide")}
    </dl>
    ${gScoreBox(j,sc)}
    ${gLangTable(sc)}
    ${(miss.length||sc.gap>0)?`<div class="g-warn"><b>부족한 조건</b><ul>${miss.map(r=>`<li><span>${esc(r.text||"필수 조건")}</span>${r.reason?`<small>${esc(String(r.reason).replace(/\. ?필요 수준: ?/," → 필요: "))}</small>`:""}</li>`).join("")}${sc.gap>0?`<li><span>경력 약 ${Math.round(needMonths(j).m/12)}년 이상</span><small>내 게임 경력 ${months()}개월 → ${sc.gap>=12?Math.floor(sc.gap/12)+"년 ":""}${sc.gap%12?sc.gap%12+"개월 ":""}부족</small></li>`:""}</ul></div>`:""}
    <article class="g-doc">
      ${raw?"":sec("담당 업무","Job",J2.duties)+sec("지원 자격","Requirements",J2.quals)+sec("우대 사항","Preferred",J2.prefs)}${sec("근무 조건","Conditions",j.conditions)}
      ${J2.summary&&!hasBody?`<section class="g-ds">${gH("요약","Summary")}<p class="g-p">${esc(J2.summary)}</p></section>`:""}
      ${imgFirst?imgSec:""}
      ${raw?`<section class="g-ds">${gH("공고 내용","Detail")}<div class="g-body">${gFmt(raw)}${cut?"…":""}</div>${!oKo?`<p class="g-p sub">자동 번역입니다.</p>`:""}${cut?`<p class="g-p sub">앞부분만 있습니다. 전체는 아래 <b>원문 보기</b>에서 확인하세요.</p>`:""}</details></section>`
        :thin?`<section class="g-ds">${gH("공고 내용","Detail")}<p class="g-p sub">원본 공고에 상세 설명이 없습니다. 아래 <b>원문 보기</b>에서 회사 페이지를 확인해 주세요.</p></section>`:trWait?`<section class="g-ds">${gH("공고 내용","Detail")}<p class="g-p sub">한국어 번역을 준비하고 있습니다. 잠시 뒤 다시 열어 주세요.</p></section>`:pb===undefined?`<section class="g-ds"><p class="g-p sub">공고 내용을 불러오는 중…</p></section>`:!hasBody&&!imgs.length?`<section class="g-ds">${gH("공고 전문","Full text")}<p class="g-p sub">이 공고는 본문을 가져오지 못했습니다. 아래 <b>원문 보기</b>로 사이트에서 확인하세요.</p></section>`:""}
      ${imgFirst?"":imgSec}
      ${miss.length?`<section class="g-ds">${gH("부족한 조건","Check")}<ul class="g-ul">${miss.map(r=>`<li class="red">${esc(r.text)}</li>`).join("")}</ul></section>`:""}
      ${ask.length?`<section class="g-ds">${gH("답할 질문","Question")}${ask.map(r=>`<p class="g-askq">${esc(r.text)}</p>${ansBtns(r)}`).join("")}</section>`:""}
      <p class="g-src">출처 ${esc(j.source||"")} · 확인 ${esc(j.checked||"")}</p>
      <p class="g-doc-x"><button data-x="${esc(j.id)}">${gIco("hide")}${hidJ?"제외됨":"이 공고 제외"}</button></p>
    </article>
  </main>
  <div class="g-act"><button class="g-btn2 ${st?"on":""}" id="saveBtn" aria-pressed="${!!st}">${gIco("saved")}<span>${st?"관심 저장됨":"관심"}</span></button><a class="g-btn1" href="${esc(j.url)}" target="_blank" rel="noopener"><span>원문 보기</span>${gIco("link")}</a></div>
  ${inPane?"":gNav()}${S.comodal?gCoModal():""}</div>`;
}
// phone app: the full posting (text, Korean translation, images) lives in data/body/<id>.json, fetched when opened.
// undefined = not loaded yet, null = none. The claude.ai app keeps using the DB bodypacks.
function gBody(id){ if(!window.__JR_PWA) return null; S.pbody=S.pbody||{}; if(id in S.pbody) return S.pbody[id];
  S.pbody[id]=undefined; fetch("data/body/"+encodeURIComponent(id)+".json",{cache:"no-cache"}).then(r=>r.ok?r.json():null).catch(()=>null).then(d=>{ S.pbody[id]=d||null; if(S.param===id) scheduleRender(); });
  return undefined; }
function gNavPN(){ const nv=navInfo(); if(!nv) return ""; return `<div class="g-pn"><button data-nav="-1" ${nv.prev?"":"disabled"} aria-label="이전 공고">‹</button><span>${gNum(nv.i+1)}<small> / ${nv.n}</small></span><button data-nav="1" ${nv.next?"":"disabled"} aria-label="다음 공고">›</button></div>`; }

/* ---------- company popup ---------- */
function gCoModal(){
  const w=S.watch.find(x=>x.id===S.comodal); if(!w) return "";
  const c=S.companies.find(x=>x.id===w.id), js=S.jobs.filter(j=>j.company_id===w.id&&!j.closed);
  return gPop(w.name,`<div class="g-cm-h">${gLogo(w.id,w.name,"lg")}<div><p class="g-cm-c">${esc(w.category_label||"게임사")} · ${esc(CNAME[w.country]||w.country||"")}</p><p class="g-p">${esc(coI(w).summary||"")}</p></div></div>
      <div class="g-ci">${coInfo(w)}${c?companyCard(c):w.info?infoCard(w):""}</div>
      <p class="g-cm-x"><button class="g-btn3" data-hide="co" data-hid="${esc(w.id)}">이 회사 제외</button></p>`,
    `${w.careers_url?`<a class="g-btn2" href="${esc(w.careers_url)}" target="_blank" rel="noopener">${gIco("link")}<span>채용 페이지</span></a>`:""}${js.length?`<button class="g-btn1" data-cof="${esc(w.id)}" data-btabgo="all"><span>공고 ${js.length}건 보기</span></button>`:`<span class="g-btn3">열린 공고 없음</span>`}`,'data-comodal=""');
}

/* ---------- companies: card grid ---------- */
function gCo(){
  let list=[...S.watch];
  if(S.wcat&&S.wcat!=="all") list=list.filter(w=>w.category===S.wcat);
  const wq=(S.wq||"").trim().toLowerCase(); if(wq) list=list.filter(w=>(w.name+" "+(w.id||"")).toLowerCase().includes(wq));
  const cnt={}; S.jobs.forEach(j=>{ if(!j.closed) cnt[j.company_id]=(cnt[j.company_id]||0)+1; });
  list.sort((a,b)=>((cnt[b.id]||0)-(cnt[a.id]||0))||a.name.localeCompare(b.name));
  const lim=S.wlimit||60;
  return `<div class="g-root g-cov">${gTop("회사","Company")}
  <div class="g-cof"><input id="wqInput" type="search" placeholder="회사 이름 검색" value="${esc(S.wq||"")}" autocomplete="off"></div>
  <nav class="g-tabs" aria-label="분류">${WCAT.map(([k,l])=>`<button data-wcat="${k}" aria-pressed="${(S.wcat||"all")===k}">${l}</button>`).join("")}</nav>
  <main class="g-main">${stateNote()}<p class="g-count">${gNum(list.length,"곳")}<span>열린 공고 많은 순</span></p>
    ${list.length?`<div class="g-cgrid">${list.slice(0,lim).map(w=>{ const n=cnt[w.id]||0, hq=coI(w).hq?.city;
      return `<button class="g-cc" data-comodal="${esc(w.id)}">${gLogo(w.id,w.name,"md")}<span class="g-cc-b"><b>${esc(shortName(w.name))}</b><small>${esc((n=>hq&&n&&hq.includes(n)?hq:[n,hq].filter(Boolean).join(" · "))(CNAME[w.country]||w.country))}</small></span><span class="g-cc-n ${n?"":"z"}">${n?gNum(n,"건"):"공고 없음"}</span></button>`; }).join("")}</div>
      ${list.length>lim?`<button id="wMore" class="g-more-b">MORE<i></i></button>`:""}`:`<p class="g-empty">조건에 맞는 회사가 없습니다</p>`}
  </main>${S.comodal?gCoModal():""}${gNav()}</div>`;
}

/* ---------- spec ---------- */
function gSpec(){
  let full=viewSpec(); full=full.replace(/(<b class="w">CAREER<\/b><span>[^<]*<\/span><\/div>)[\s\S]*?(<\/section>)/,(m,a,b)=>a+gCareerEd()+b);
  const cut=full.indexOf("<main"); let h=full.slice(cut);
  h=h.replace(/<main class="pad">/,'<main class="g-main g-spec">');
  const KO={LANGUAGE:"언어",PRIORITY:"회사 우선순위",CONDITIONS:"근무 조건",CAREER:"게임 경력",NOTES:"이력 메모",THEME:"화면 테마",PWA:"폰 앱"};
  h=h.replace(/<section class="grp">\s*<div class="gh"><b class="w">([^<]*)<\/b><span>([^<]*)<\/span><\/div>/g,(m,a,b)=>{ const sub=b.replace(/^\/\/\s*/,""); return `<details class="g-sec" data-k="spec-${a}" ${a==="LANGUAGE"?"open":""}><summary class="g-band"><span>${KO[a]||sub}</span><small>${a.charAt(0)+a.slice(1).toLowerCase()}</small><i class="g-chev"></i></summary><div class="g-panel">`; });
  h=h.replace(/<details( open)?><summary class="gh"[^>]*>[\s\S]*?<\/summary>/,'<div class="g-sync">').replace(/<\/details>\s*<\/section>/,'</div></section>');
  h=h.replace(/<section class="grp">/g,'<details class="g-sec" data-k="spec-sync"><summary class="g-band"><span>동기화</span><small>Sync</small><i class="g-chev"></i></summary><div class="g-panel">');
  h=h.replace(/<\/section>/g,'</div></details>');
  h=h.replace(/(data-k="spec-CONDITIONS"[\s\S]*?<div class="g-panel">)/,(m)=>m+`<div class="g-far"><span>미국·유럽 근무 공고 숨기기<small>북미·중남미·유럽 근무지 ${S.farCount?S.farCount+"건 숨김":""}</small></span><button data-farset aria-pressed="${prof().hide_far!==false}">${prof().hide_far!==false?"숨김":"보임"}</button></div>`);
  return `<div class="g-root">${gTop("내 스펙","Profile")}${h}${gNav()}</div>`;
}

/* ---------- CBT ---------- */
function gTests(){
  const all=[...S.tests].sort((a,b)=>(a.end||"9999").localeCompare(b.end||"9999"));
  const on=S.ttab||"open", isOpen=x=>{ const d=daysLeft(x.end); return d===null||d>=0; };
  const list=all.filter(x=>on==="open"?isOpen(x):!isOpen(x)).sort((a,b)=>(!!b.sub-!!a.sub));
  return `<div class="g-root">${gTop("CBT 모집","Beta Test")}
  <nav class="g-tabs" aria-label="분류"><button data-ttab="open" aria-pressed="${on==="open"}">모집 중</button><button data-ttab="end" aria-pressed="${on==="end"}">마감</button></nav>
  <main class="g-main">${stateNote()}<p class="g-count">${gNum(list.length,"건")}</p>
    ${list.length?`<div class="g-tc">${list.map(x=>{ const d=daysLeft(x.end), end=d!==null&&d<0;
      return `<article class="g-tcc ${end?"end":""}"><h3>【${esc(x.kind||"CBT")}】${esc(x.game)}${x.sub?'<span class="g-subt">서브컬처</span>':""}</h3>${x.note&&x.src==="news"?`<p class="sub">${esc(x.note)}</p>`:""}
        <p>${esc(x.company||"")}${x.platform?` · ${esc(x.platform)}`:""}</p><p class="sub">모집 ${x.start?esc(gMD(x.start)):"?"} ~ ${x.end?esc(gMD(x.end)):"미정"}</p>
        <span class="g-dd ${end?"end":d!==null&&d<=3?"hot":""} ${d!==null&&!end?"num":"ko"}">${end?"마감":d===null?"상시":"D-"+d}</span>
        ${x.url?`<a class="g-btn1 sm" href="${esc(x.url)}" target="_blank" rel="noopener"><span>${end?"보기":"신청하기"}</span></a>`:""}</article>`; }).join("")}</div>`
      :S.ready?`<p class="g-empty">${on==="open"?"모집 중인 테스트가 없습니다":"마감된 테스트가 없습니다"}</p>`:""}
  </main>${gNav()}</div>`;
}

/* ---------- routing / render: phone = one screen; PC (>=1024px) = left nav + list + detail pane ---------- */
function viewFor(r){ return r==="companies"?gCo():r==="spec"?gSpec():r==="tests"?gTests():r==="jobs"?gJobs()
  :r==="install"?`<div class="g-root g-sub">${viewInstall()}${gNav()}</div>`:r==="hidden"?`<div class="g-root g-sub">${viewHidden()}${gNav()}</div>`:gHome(); }
var _bio=null, _gpk="";
function renderDesk(split){
  const side=$("#side"), pane=$("#pane"), bg=$("#paneBg"), B=document.body.classList;
  B.remove("dk","dock","split"); B.toggle("gdk",isDk()); B.toggle("gsplit",!!split);
  if(side){ side.hidden=true; side.innerHTML=""; } if(bg) bg.hidden=true;
  if(!pane) return;
  if(!split){ pane.hidden=true; pane.innerHTML=""; _gpk=""; return; }
  const same=_gpk===S.param, st=same?uiSnap(pane):null, py=pane.scrollTop;
  pane.hidden=false; pane.className="pane g-pane"; pane.innerHTML=gJob(true);
  if(st){ uiRestore(pane,{...st,y:window.scrollY}); pane.scrollTop=py; } else pane.scrollTop=0;
  _gpk=S.param;
  const h="#job-"+S.param; document.querySelectorAll('#app a[href^="#job-"]').forEach(a=>{ const on=a.getAttribute("href")===h; a.parentElement.classList.toggle("on",on); });
  if(typeof _navScroll!=="undefined"&&_navScroll){ _navScroll=false; document.querySelector("#app .g-row.on")?.scrollIntoView({block:"nearest"}); }
}
function render(){
  if(_rq){ cancelAnimationFrame(_rq); _rq=0; }
  const split=isDk()&&S.route==="job", r=split?routeOf(_baseHash):S.route;
  const app=$("#app"), key=(split?r+":":S.route+":"+(S.param||""))+":"+(S.btab||""), same=key===S.lastRoute, st=same?uiSnap(app):null;
  if(!same){ S.lastRoute=key; S.bfilter=false; if(!split) S.comodal=""; if(r==="jobs"&&!split) S.blimit=S.blimit||20; }
  app.className="app g-app r-"+(split?r:S.route);
  app.innerHTML=S.route==="job"&&!split?gJob(false):viewFor(r);
  if(st) uiRestore(app,st);
  renderDesk(split);
  if(S.route==="job"&&S.param&&(S.allJobs||[]).some(x=>x.id===S.param)) markRead(S.param);
  if(_bio) _bio.disconnect();
  const sen=app.querySelector("[data-more]");
  if(sen&&"IntersectionObserver" in window){ _bio=new IntersectionObserver(es=>{ if(es.some(e=>e.isIntersecting)){ _bio.disconnect(); S.blimit=(S.blimit||20)+20; render(); } },{rootMargin:"600px"}); _bio.observe(sen); }
}
function bGo(tab){ S.btab=tab; S.blimit=20; S.reach="all"; S.bfilter=false; if(location.hash!=="#jobs") location.hash="#jobs"; else { render(); window.scrollTo(0,0); } }
document.addEventListener("click",e=>{
  const b=e.target.closest("button,a,[data-comodal],.g-pop-bg"); if(!b) return;
  const d=b.dataset;
  if(d.btabgo){ e.preventDefault(); e.stopPropagation(); S.cof=d.cof||null; try{ closeMenu(); }catch(_){} S.comodal=""; bGo(d.btabgo); return; }
  if(d.comodal!==undefined){ e.preventDefault(); e.stopPropagation(); S.comodal=d.comodal; render(); return; }
  if(b.tagName!=="BUTTON"&&!b.classList.contains("g-pop-bg")) return;
  if(d.cofx!==undefined){ S.cof=null; render(); return; }
  if(d.hbi!==undefined){ S.hbi=+d.hbi; render(); return; }
  if(d.btab){ S.btab=d.btab; S.blimit=20; render(); window.scrollTo(0,0); return; }
  if(d.bfilter!==undefined){ e.stopPropagation(); S.bfilter=!S.bfilter; render(); return; }
  if(d.ttab){ S.ttab=d.ttab; render(); return; }
  if(d.rawlang){ S.rawLang=d.rawlang; render(); return; }
  if(d.setst&&S.param){ e.stopPropagation(); setStatus(S.param,d.setst); return; }
},true);
document.addEventListener("keydown",e=>{ if(e.key!=="Escape") return; if(S.comodal){ S.comodal=""; render(); } else if(S.bfilter){ S.bfilter=false; render(); } });
/* loading: drive the wordmark fill from the boot percentage (ANANTA-style intro) */
(function(){ const pc=document.getElementById("bootPct"), bt=document.getElementById("boot"); if(!pc||!bt) return;
  const set=()=>bt.style.setProperty("--p",(parseFloat(pc.textContent)||0)+"%"); set();
  try{ new MutationObserver(set).observe(pc,{childList:true,characterData:true,subtree:true}); }catch(_){} })();
/* loading: app name + tips */
(function(){ const tips=["공고의 ☆를 누르면 관심 공고로 모입니다.","내 스펙에서 언어 수준을 바꾸면 적합도가 다시 계산됩니다.","공고 목록은 내리면 계속 나옵니다.","공고 화면 위의 ‹ › 로 다음 공고로 넘어갑니다.","공고는 매일 아침 자동으로 새로 모입니다."];
  const el=document.getElementById("bootTip"); if(el) el.textContent=tips[Math.floor(Math.random()*tips.length)];
  const lg=document.querySelector(".x-boot .lg b"); if(lg) lg.textContent=appName(); })();

/* Company names in Korean (Korean market usage). Keyed by the stripped original name. */
const KO_CO={"アークシステムワークス (arc system works)":"아크시스템웍스","アークシステムワークス":"아크시스템웍스","arc system works":"아크시스템웍스","netease games":"넷이즈 게임즈","netease":"넷이즈","hypergryph / gryphline":"하이퍼그리프","hypergryph":"하이퍼그리프","gryphline":"그리프라인","brave group":"브레이브 그룹","mihoyo":"미호요","hoyoverse":"호요버스","bilibili":"빌리빌리","papergames / infold":"페이퍼게임즈","infold":"인폴드","anycolor":"애니컬러","cover":"커버","level infinite":"레벨 인피니트","kadokawa":"카도카와","crunchyroll":"크런치롤","donuts":"도넛츠","cygames":"사이게임즈","散爆网络":"산바오 네트워크","colorful palette":"컬러풀 팔레트","colorful palette encore":"컬러풀 팔레트","coly":"코리","コリー":"코리","aiming":"에이밍","グッドスマイルカンパニー":"굿스마일 컴퍼니","アニメイト":"애니메이트","スクウェア・エニックス":"스퀘어 에닉스","セガ":"세가","2k games":"2K 게임즈","東宝":"토호","exnoa":"EXNOA (DMM 게임즈)","mixi":"믹시","悠星网络":"요스타","yostar":"요스타","klab":"KLab","アトラス":"아틀러스","nextninja":"넥스트닌자","plott":"플롯","コロプラ":"콜로프라","蛮啾网络":"만쥬 네트워크","gloe":"글로우","soop":"SOOP","happy elements":"해피 엘리먼츠","ポノス":"포노스","mydearest":"마이디어리스트","nexon america":"넥슨 아메리카","kamitsubaki studio":"카미츠바키 스튜디오","qualiarts":"퀄리아츠","xd":"XD (심동)","heartbeats":"하트비츠","reality studios":"리얼리티 스튜디오","sega of america":"세가 오브 아메리카","hike":"하이크","activ8":"액티브8","ルーデル":"루델","バンダイナムコエンターテインメント":"반다이남코 엔터테인먼트","ensapia tokyo":"엔사피아 도쿄","アクアスター":"아쿠아스타","viz media":"VIZ 미디어","ムービック":"무비크","lilith games":"릴리스 게임즈","cam":"CAM (사이버에이전트)","nc america":"엔씨 아메리카","nc":"엔씨소프트","ドリコム":"드리컴","サーティースリー":"서티스리","ソラジマ":"소라지마","灯白社":"등백사","plaion":"플레이온","dena":"디엔에이(DeNA)","shift":"시프트","abema":"아베마","iriam":"이리암","sumzap":"섬잽","gotcha gotcha games":"갓챠갓챠게임즈","ナウプロダクション":"나우 프로덕션","ポケットペア":"포켓페어","ゲームフリーク":"게임프리크","マーベラス":"마벨러스","アニプレックス":"애니플렉스","アイディス":"아이디스","bandai namco ent. america":"반다이남코 아메리카","bandainamcostudios":"반다이남코 스튜디오","gree":"그리","line digital frontier":"라인 디지털 프론티어","クリーク・アンド・リバー社":"크리크 앤 리버","バイドゥ":"바이두","lowiro":"로위로","アピリッツ":"아피리츠","ＭＵＧＥＮＵＰ":"무겐업","mutan":"무탄","the first":"더 퍼스트","ctw":"CTW","gremory":"그레모리","thecoo":"더쿠","マイナビ":"마이나비","ギークリー":"기크리","フィールズ":"필즈","テレビ東京コミュニケーションズ":"TV도쿄 커뮤니케이션즈","ロッキング・オン・ホールディングス":"록킹온","イープラス":"이플러스","aghanim":"아가님","hello82":"헬로82","cllenn":"클렌","amazia":"아마지아","alche":"알케","pixyda":"픽시다","smarprise":"스마프라이즈","ptsgi":"PTSGI","ca soa":"CA Soa","ipx":"IPX","minto":"민토","thruster":"스러스터","cinemaleap":"시네마립","anima group":"아니마 그룹","naxa":"낙사","まさめや":"마사메야","フェニシス":"페니시스","エクスクリエ":"엑스크리에","イメージ・マジック":"이미지 매직","スマートゲート":"스마트게이트","ゲーミンキャット":"게이민캣","ＤＹＭ":"DYM","indi":"인디","indent":"인덴트","taskey":"태스키","grabss":"그랩스","lib":"LiB","テクロス":"테크로스","シンフィールド":"신필드","ウェイブ":"웨이브","マトリックス":"매트릭스","nhn":"NHN","wfs":"WFS"};
function shortName(name){ let n=(name||"?").replace(/^헤드헌팅.*/,"헤드헌팅").replace(/\(.*?\)|（.*?）|㈜|\(주\)|주식회사|株式会社|合同会社|\s+Inc\.?|\s+Co\.,?\s*Ltd\.?/g,"").trim();
  const k=KO_CO[n.toLowerCase()]||KO_CO[n]; if(k) return k;
  const m=/[가-힣]/.test(name||"")?null:(name||"").match(/[（(]([^)）]*[가-힣][^)）]*)[)）]/); return m?m[1].trim():(n||name||"?"); }

/* Career editor: the user writes their own history; saved to the profile (phone: local + sync). */
function gCareerEd(){ const L=(prof().career||[]);
  const row=(c,i)=>`<div class="g-ce" data-ci="${i}">
    <div class="g-ce-r"><label>회사<input data-cf="org" value="${esc(c.org||"")}" placeholder="예: 넷마블"></label><label>직무<input data-cf="role" value="${esc(c.role||"")}" placeholder="예: 사업 PM"></label></div>
    <div class="g-ce-r"><label class="n">개월<input data-cf="months" type="number" min="0" inputmode="numeric" value="${+c.months||0}"></label><label>메모<input data-cf="note" value="${esc(c.note||"")}" placeholder="담당 게임, 성과 등"></label></div>
    <div class="g-ce-f"><label class="g-ck"><input type="checkbox" data-cf="game" ${c.game===false?"":"checked"}>게임 경력으로 계산</label><button class="g-btn3" data-cdel="${i}">삭제</button></div></div>`;
  return `<div class="g-ced">${L.map(row).join("")||'<p class="g-empty">아직 입력한 경력이 없습니다.</p>'}
    <div class="g-ce-a"><button class="g-btn3" data-cadd>+ 경력 추가</button><button class="g-btn1 sm" data-csave><span>경력 저장</span></button></div>
    <small class="g-ce-h">총 게임 경력 ${months()}개월 · 저장하면 모든 공고의 적합도가 다시 계산됩니다.</small>
    <label class="g-skl">경험 키워드<small>쉼표로 구분 (예: 사업PM, 라이브 운영, 일본 IP, 콜라보, 데이터 분석). 공고의 "~ 경험" 조건을 이 단어로 맞춰 봅니다.</small><textarea id="gSkills" rows="2">${esc(prof().skills||"")}</textarea></label>
    <button class="g-btn3" data-skills>키워드 저장</button></div>`; }
function gCareerRead(){ return [...document.querySelectorAll(".g-ce")].map(el=>{ const v=k=>el.querySelector(`[data-cf="${k}"]`);
  const c={org:v("org").value.trim(), role:v("role").value.trim(), months:Math.max(0,parseInt(v("months").value,10)||0)}; const nt=v("note").value.trim(); if(nt) c.note=nt; if(!v("game").checked) c.game=false; return c; }); }
document.addEventListener("click",e=>{ const b=e.target.closest("[data-cadd],[data-cdel],[data-csave]"); if(!b) return; e.preventDefault();
  const cur=document.querySelector(".g-ced")?gCareerRead():(prof().career||[]);
  if(b.hasAttribute("data-cadd")){ S.profile={...prof(),career:[...cur,{org:"",role:"",months:0}]}; render(); setTimeout(()=>{ const x=[...document.querySelectorAll('.g-ce [data-cf="org"]')].pop(); x&&x.focus(); },50); return; }
  if(b.dataset.cdel!==undefined){ cur.splice(+b.dataset.cdel,1); saveProfile({career:cur}); toast("경력을 삭제했습니다"); return; }
  saveProfile({career:cur.filter(c=>c.org||c.role||c.months)}); toast("경력을 저장했습니다"); },true);
window.addEventListener("hashchange",()=>{ try{ closeX(); }catch(_){} });
/* postings with no company id get one from the Korean company name, so "이 회사 제외" works for them too */
const FAR_CC=new Set(["US","CA","MX","BR","AR","CL","CO","PE","UK","GB","IE","FR","DE","ES","PT","IT","NL","BE","LU","CH","AT","SE","NO","DK","FI","PL","CZ","HU","RO","GR","UA","IS","EE","LV","LT"]);
/* far work place: Americas / Europe by country code, or by place name when the country is unknown ("etc");
   Korea-based or Korea-office postings are never far */
const FAR_LOC_RE=/미국|캐나다|멕시코|브라질|유럽|영국|런던|아일랜드|프랑스|파리|독일|베를린|뮌헨|네덜란드|암스테르담|벨기에|스위스|오스트리아|스페인|포르투갈|이탈리아|스웨덴|노르웨이|덴마크|핀란드|폴란드|체코|튀르키예|터키|USA|United States|Canada|Europe|London|Berlin|Munich|Amsterdam|Paris|Madrid|Stockholm|Istanbul/i;
const KO_BASE_RE=/한국|서울|판교|Korea|Seoul|韩国|韓国/i;
const isFar=j=>{ const t=(j.location||"")+" "+(j.title||"")+" "+(j.title_original||""); if(KO_BASE_RE.test(t)) return false;
  return FAR_CC.has(j.country)||(!["KR","JP","CN","SG","TW","HK"].includes(j.country)&&FAR_LOC_RE.test(t)); };
const WEBTOON_RE=/웹툰|Webtoon|WEBTOON|웹소설|세로 ?만화|タテヨミ|縦読み|ウェブトゥーン|네이버 ?웹툰|NAVER ?WEBTOON|카카오페이지|카카오 ?엔터|레진|Lezhin|태피툰|Tappytoon|코미코|comico|키다리|LINE ?マンガ|라인 ?망가|ピッコマ|piccoma|(?<![가-힣])리디(?![가-힣])|RIDI|투믹스|봄툰|만화경|미스터블루|탑툰/i;
const LINLIKE_RE=/\bMMO|오딘|ODIN|발할라|리니지|Lineage|아키에이지|ArcheAge|アーキエイジ|나이트 ?크로우|Night ?Crows|로한|ROHAN|(?<![가-힣A-Za-z])롬(?![가-힣])|뮤 ?(오리진|온라인|모나크)|MU ?(Origin|Online|Monarch)|R2M|에오스|히트 ?2|HIT ?2|아레스|미르 ?(4|M)|MIR ?(4|M)|레이븐 ?2|프라시아|아이온|AION|쓰론 ?앤 ?리버티|THRONE AND LIBERTY|TL ?(사업|운영|라이브)|로스트 ?아크|Lost ?Ark|검은 ?사막|Black ?Desert|이미르|Ymir|라그나로크|Ragnarok|ラグナロク|메이플 ?스토리|MapleStory|바람의 ?나라|데카론|엘리온|블레스 ?언리쉬드|아스달|RF 온라인|던전앤파이터 ?모바일 ?MMO/i;
{ const _ah=applyHide; applyHide=function(){ const TK=window.__JR_TK; if(TK) (S.allJobs||[]).forEach(j=>{ const k=TK[j.id]; if(k&&j.title!==k){ if(!j.title_original) j.title_original=j.title; j.title=k; } }); (S.allJobs||[]).forEach(j=>{ if(!j.company_id&&j.company){ const n=shortName(j.company); if(n&&n!=="?") j.company_id="n-"+n.replace(/\s+/g,""); } }); const r=_ah.apply(this,arguments);
  /* Lineage-style MMORPGs are not subculture: hidden like other non-subculture postings unless "비서브컬처 보기" is on */
  /* far regions (Americas, Europe): hidden unless 내 스펙 › 근무 조건 says otherwise */
  if(S.jobs&&prof().hide_far!==false){ const n0=S.jobs.length; S.jobs=S.jobs.filter(j=>!isFar(j)); S.farCount=n0-S.jobs.length; } else S.farCount=0;
  if(S.jobs){ S.jobs=S.jobs.filter(j=>!WEBTOON_RE.test((j.title||"")+" "+(j.title_original||"")+" "+(j.company||"")+" "+(j.game||""))); }
  if(S.jobs){ const n0=S.jobs.length; S.jobs=S.jobs.filter(j=>!LINLIKE_RE.test((j.title||"")+" "+(j.title_original||"")+" "+(j.game||""))); S.nonSubCount=(S.nonSubCount||0)+(n0-S.jobs.length); }
  /* never miss a good fit: postings from non-subculture companies come back when they score 60+ for me */
  if(S.jobs&&!S.showNonSub&&typeof isSub==="function"){ const p=prof(), hj=new Set(p.hidden_jobs||[]), hc=new Set(p.hidden_cos||[]), have=new Set(S.jobs.map(j=>j.id));
    const back=(S.allJobs||[]).filter(j=>!j.closed&&!have.has(j.id)&&!hj.has(j.id)&&!hc.has(j.company_id)&&!HIDE_CO.has(j.company_id)&&!isTrans(j)&&!isNonGame(j)&&!isOut(j)&&!isKpop(j)&&(S.showContract||!isContract(j))&&(S.showIntern||!isIntern(j))&&!isSub(j)&&!WEBTOON_RE.test((j.title||"")+" "+(j.title_original||"")+" "+(j.company||""))&&!LINLIKE_RE.test((j.title||"")+" "+(j.title_original||"")+" "+(j.game||""))&&!(p.hide_far!==false&&isFar(j))&&score(j).total>=60);
    if(back.length){ S.jobs=S.jobs.concat(back); S.fitBack=back.length; } }
  return r; }; }

/* PWA: Korean titles for postings written in other languages (data/titles_ko.json, free MT) */
if(window.__JR_PWA) fetch("data/titles_ko.json",{cache:"no-cache"}).then(r=>r.ok?r.json():null).then(d=>{ if(!d) return; window.__JR_TK=d; try{ applyHide(); render(); }catch(_){} }).catch(()=>{});

document.addEventListener("click",e=>{ if(e.target.closest("#navKey")){ e.preventDefault(); openMenu(); } });
document.addEventListener("click",e=>{ const b=e.target.closest("[data-newday],[data-newweek]"); if(!b) return; e.preventDefault(); e.stopPropagation(); S.newWeek=b.hasAttribute("data-newweek"); S.blimit=20; render(); },true);
/* PWA: paste the #k= link (or the bare key) to connect this install; the home-screen app always starts without the key */
document.addEventListener("click",e=>{ const b=e.target.closest("#gKeyGo"); if(!b) return; e.preventDefault();
  const v=(document.getElementById("gKeyIn")||{}).value||"", m=v.match(/(?:k=)?([A-Za-z0-9_-]{40,})/);
  if(!m){ toast("링크를 다시 확인해 주세요"); return; }
  try{ localStorage.setItem("jr_spec_key",m[1]); }catch(_){}
  toast("연결 중…"); (window.JRSPEC?window.JRSPEC.load(true):Promise.resolve(false)).then(ok=>{ if(ok===false){ toast("키가 맞지 않습니다. 받은 링크를 그대로 붙여넣어 주세요"); try{ localStorage.removeItem("jr_spec_key"); }catch(_){} return; } setTimeout(()=>location.reload(),400); }); },true);

function gKeyBox(){ return `<div class="g-keyw"><b>내 데이터 연결</b> — 받은 링크(<b>#k=</b>로 끝나는 주소)를 복사해 붙여넣고 연결을 누르세요. 관심 공고·경력·메모·답변이 앱 DB 기준으로 다시 들어옵니다.<span class="g-keyin"><input id="gKeyIn" placeholder="링크 붙여넣기" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="g-btn1 sm" id="gKeyGo"><span>연결</span></button></span></div>`; }

/* Scoring fixes:
   1) a language level written loosely ("일본어 비즈니스", "Business") must not count as met: map it onto LANG_LV
   2) experience: "경력 (프로듀서급)"-style requirements without a number, and producer/manager titles, imply years */
function gLv(s){ s=String(s||""); if(LANG_LV.includes(s)) return s; if(/원어민|native|ネイティブ|母語|母语/i.test(s)) return "원어민";
  if(/일상|회화|conversation|会話|会话/i.test(s)) return "일상 회화"; if(/기초|basic|基礎|基础/i.test(s)) return "기초"; return "비즈니스"; }
{ const _er=evalReq; evalReq=function(r){ if(r&&r.rule&&r.rule.type==="lang"&&!LANG_LV.includes(r.rule.min||"원어민")) r={...r,rule:{...r.rule,min:gLv(r.rule.min)}}; return _er(r); }; }
{ const _nm=needMonths; needMonths=function(j){ let v=_nm(j);
    /* a founding year ("2015年に設立") once read as "15 years": drop it when the text has 20yy年 but no "yy年以上" */
    if(v.m>=84&&v.src==="data"){ const yy=String(Math.round(v.m/12)).padStart(2,"0"), t=rawOf(j)+" "+(S.bodies?.[j.id]?.raw||"");
      if(t&&new RegExp("20"+yy+"\\s*[年년]").test(t)&&!new RegExp("(?<!\\d)"+(+yy)+"\\s*(年以上|년\\s*이상|\\+?\\s*years)").test(t)) v={m:0,src:""}; }
    if(v.m) return v;
    const cr=j.career_req||"", tt=(j.title_original||"")+" "+(j.title||"");
    if(/신입|未経験|entry|no experience|무관|不問|不限|新卒|인턴|intern|インターン|实习/i.test(cr+" "+tt)) return v;
    if(/assistant|어시스턴트|アシスタント|\bAP\b|주니어|junior|ジュニア|助理/i.test(tt)) return v;
    if(/(?<!어시스턴트 ?)프로듀서|(?<!assistant )producer|(?<!アシスタント)プロデューサー|制作人|PD(?![a-z])|프로듀서급/i.test(tt+" "+cr)) return {m:36,src:"title"};
    if(/^경력|경력\s*\(|경력직|中途|経験者|experienced/i.test(cr)) return {m:24,src:"career"};
    return v; }; }

document.addEventListener("click",e=>{ const b=e.target.closest("[data-farset]"); if(!b) return; e.preventDefault();
  saveProfile({hide_far:prof().hide_far===false}); applyHide(); render(); toast(prof().hide_far!==false?"미국·유럽 근무 공고를 숨깁니다":"미국·유럽 근무 공고도 보여줍니다"); },true);
/* Requirements without a machine rule and without a stored verdict (e.g. "서브컬처 이해와 애정", "커뮤니케이션"):
   soft skills / understanding / interest count as met; experience items count as half unless my career or notes mention the field */
{ const _er2=evalReq; evalReq=function(r){ if(r&&!r.rule&&!r.status){ const t=String(r.text||"");
      if(/커뮤니케이션|소통|능동|주도적|끈기|책임감|적극|열정|애정|이해|관심|협업|유연|꼼꼼|성실|센스|감각|好き|理解|熱意|コミュニケーション|沟通|热爱|了解|communication|passion|understanding|interest/i.test(t)&&!/경험|경력|실무|経験|经验|experience/i.test(t))
        return {status:"ok", reason:"자동 판단: 태도·이해 항목"};
      const p=prof(), mine=[(p.career||[]).map(c=>[c.org,c.role,c.note].join(" ")).join(" "), p.notes||"", p.skills||""].join(" ");
      const keys=(t.match(/[가-힣A-Za-z]{2,}/g)||[]).filter(w=>!/경험|경력|실무|이상|우대|보유|있는|분|가능|관련|업무/.test(w));
      const hit=keys.some(w=>mine.includes(w));
      return {status:hit?"ok":"part", reason:hit?"자동 판단: 내 경력·메모와 맞음":"자동 판단: 확인 필요"}; }
    return _er2(r); }; }

/* Language conditions, one row per language: 필수/우대, level asked, my level, met or not */
function gLangTable(sc){ const p=prof(), LV=["못 함","학습 중","기초","일상 회화","비즈니스","원어민"];
  const rows=[]; (sc.reqs||[]).filter(r=>r.rule&&r.rule.type==="lang").forEach(r=>{
    const codes=(r.rule.any||[]).filter(c=>c!=="xx"), name=r.rule.label||codes.map(c=>LANG_NAMES[c]||c).join(" 또는 "), lv=gLv(r.rule.min||"원어민");
    const key=r.kind+"|"+name, prev=rows.find(x=>x.key===key);
    if(prev){ if(LV.indexOf(lv)>LV.indexOf(prev.lv)) Object.assign(prev,{lv,r}); return; }
    rows.push({key,kind:r.kind,name,lv,codes,r}); });
  if(!rows.length) return "";
  rows.sort((a,b)=>(a.kind==="must"?0:1)-(b.kind==="must"?0:1));
  const my=c=>c.length?c.map(x=>p.lang?.[x]||"못 함").sort((a,b)=>LV.indexOf(b)-LV.indexOf(a))[0]:"못 함";
  return `<section class="g-lt">${gH("언어 조건","Language")}<table><thead><tr><th>언어</th><th>구분</th><th>요구 수준</th><th>내 수준</th></tr></thead><tbody>${rows.map(x=>{ const ok=evalReq(x.r).status==="ok", m=my(x.codes);
    return `<tr class="${ok?"ok":x.kind==="must"?"no":"soft"}"><td><b>${esc(x.name)}</b>${x.r.implied?`<small>공고가 이 언어로 작성됨</small>`:x.r.text?`<small>${esc(String(x.r.text).slice(0,60))}</small>`:""}</td><td><span class="g-lk ${x.kind}">${x.kind==="must"?"필수":"우대"}</span></td><td>${esc(x.lv)}</td><td>${esc(m)} <i>${ok?"충족":x.kind==="must"?"부족":"미충족"}</i></td></tr>`; }).join("")}</tbody></table></section>`; }

/* Score breakdown: condition fit + company preference mixed by the weight, then the ceiling that applied and why */
function gScoreBox(j,sc){ const w=sc.pref.w||0, fitPart=Math.round((1-w)*sc.fit), prefPart=Math.round(w*sc.pref.pts), raw=fitPart+prefPart;
  const musts=sc.reqs.filter(r=>r.kind==="must"), ok=musts.filter(r=>r.status==="ok").length;
  const why=[]; sc.reqs.filter(r=>r.kind==="must"&&r.status==="no"&&r.rule&&r.rule.type==="lang").forEach(r=>why.push(`필수 ${(r.rule.any||[]).map(c=>LANG_NAMES[c]||c).join("·")} ${gLv(r.rule.min)} 부족`));
  if(sc.gap>0) why.push(`경력 ${sc.gap>=12?Math.floor(sc.gap/12)+"년 ":""}${sc.gap%12?sc.gap%12+"개월 ":""}부족`);
  const rows=[
    ["조건 맞춤",`${sc.fit}점`,`필수 ${musts.length}개 중 ${ok}개 충족${sc.career.status==="ok"?" · 경력 충족":""}${sc.koWanted?" · 한국어 원어민 우대":""}`],
    ["회사 선호",`${sc.pref.pts}점`,`${sc.pref.label} (내 스펙 › 회사 우선순위)`],
    ["합산",`${raw}점`,`조건 ${Math.round((1-w)*100)}% + 회사 ${Math.round(w*100)}%`]];
  if(sc.cap!=null&&sc.total<raw) rows.push(["상한",`최대 ${sc.cap}점`,why.join(" · ")||"필수 조건 부족"]);
  return `<section class="g-sb">${gH("점수 내역","Score")}<dl>${rows.map(r=>`<div class="${r[0]==="상한"?"cap":""}"><dt>${r[0]}</dt><dd><b>${r[1]}</b><small>${esc(r[2])}</small></dd></div>`).join("")}<div class="fin"><dt>최종</dt><dd><b>${sc.total}점</b></dd></div></dl></section>`; }

/* Posting text -> headings, lists and paragraphs (translated text keeps its line breaks but no structure) */
function gFmt(t){
  const HEAD=/^(?:\[|【|■|●|◆|▶|<)?\s*(담당\s*업무|주요\s*업무|업무\s*(내용|소개)?|하는\s*일|이런\s*일|직무(\s*(설명|내용|요구사항|소개))?|역할|자격\s*(요건|사항|조건)?|지원\s*자격|필수\s*(조건|사항|요건)|요구\s*사항|이런\s*분|우대\s*(사항|조건)?|이런\s*분이면\s*더\s*좋아요|혜택|복지|복리\s*후생|근무\s*(조건|환경|지|시간|형태)|전형\s*(절차|과정)|채용\s*(절차|과정)|기타(\s*사항)?|회사\s*소개|팀\s*소개|포지션\s*소개|우리는\s*누구인가|About|What\s+you|Responsibilities|Qualifications|Requirements|Preferred|Benefits|Job\s+description)\b[^\n]{0,14}$/i;
  const BUL=/^\s*(?:[-–•·ㆍ・▪◦*※✓✔]|\d{1,2}[.)、]|[①-⑳]|[a-z][.)])\s*/i;
  let L=String(t||"").replace(/\r/g,"").split("\n").map(x=>x.replace(/\s+/g," ").trim()).filter(Boolean);
  const M=[]; L.forEach(x=>{ const prev=M[M.length-1];
    if(prev&&(/^[,.;:)\]」』、。]/.test(x)||(/^(및|그리고|또는|등|포함)(\s|$)/.test(x)&&!BUL.test(x))||(prev.length<=3&&!BUL.test(prev)))) M[M.length-1]=(prev+" "+x).replace(/\s+([,.;:)\]])/g,"$1");
    else M.push(x); });
  let h="", list=null;
  const close=()=>{ if(list){ h+=`<${list.t}>${list.i.join("")}</${list.t}>`; list=null; } };
  M.forEach((x,i)=>{ const nx=M[i+1]||"";
    const isHead=HEAD.test(x)||(/^(\[|【|■|●|◆|▶).{1,24}(\]|】)?$/.test(x)&&x.length<=26)||(x.length<=22&&/:$/.test(x))||(x.length<=18&&!/[.。!?]$/.test(x)&&BUL.test(nx)&&!BUL.test(x))||(x.length<=22&&!BUL.test(x)&&!/[.。!?,、]$/.test(x)&&!/^\d/.test(x)&&nx.length>x.length+15);
    if(isHead){ close(); h+=`<h4>${esc(x.replace(/^[\[【■●◆▶<\s]+|[\]】>:：\s]+$/g,""))}</h4>`; return; }
    const m=x.match(BUL);
    if(m){ const t=/^\s*\d/.test(m[0])||/[①-⑳]/.test(m[0])?"ol":"ul"; if(!list||list.t!==t){ close(); list={t,i:[]}; } list.i.push(`<li>${esc(x.slice(m[0].length))}</li>`); return; }
    close(); h+=`<p>${esc(x)}</p>`; });
  close(); return h; }

document.addEventListener("click",e=>{ const b=e.target.closest("[data-skills]"); if(!b) return; e.preventDefault();
  saveProfile({skills:(document.getElementById("gSkills")||{}).value||""}); toast("경험 키워드를 저장했습니다"); },true);

/* Per-tab sort (적합도 / 최신 / 마감), remembered on this device */
const G_SORT_DEF={rec:"fit",new:"new",soon:"deadline",saved:"deadline"};
function gSortOf(tab){ try{ const m=JSON.parse(localStorage.getItem("jr_sortt")||"{}"); if(m[tab]) return m[tab]; }catch(_){} return tab==="all"?(S.sort||"fit"):(G_SORT_DEF[tab]||"fit"); }
{ const _bp=bPool; bPool=function(tab){ const r=_bp(tab), k=gSortOf(tab), def=tab==="all"?(S.sort||"fit"):G_SORT_DEF[tab];
    if(!r||k===def) return r;
    const gone=x=>!!x.j.closed, dt=x=>(x.j.added||x.j.posted||""), dl=x=>x.j.deadline_date||"9999";
    const f=k==="new"?(a,b)=>(gone(a)-gone(b))||dt(b).localeCompare(dt(a))||b.sc.total-a.sc.total
          :k==="deadline"?(a,b)=>(gone(a)-gone(b))||dl(a).localeCompare(dl(b))||b.sc.total-a.sc.total
          :(a,b)=>(gone(a)-gone(b))||b.sc.total-a.sc.total;
    return [...r].sort(f); }; }
document.addEventListener("click",e=>{ const b=e.target.closest("[data-sortt]"); if(!b) return; e.preventDefault();
  const [tab,k]=b.dataset.sortt.split("|"); let m={}; try{ m=JSON.parse(localStorage.getItem("jr_sortt")||"{}"); }catch(_){}
  m[tab]=k; try{ localStorage.setItem("jr_sortt",JSON.stringify(m)); }catch(_){} if(tab==="all") S.sort=k; render(); },true);

/* claude.ai artifact only: company banners (art/c) and office photos (art/office) come from packed JSON files
   (tools/art_pack.py -> artpack/), because the artifact can hold at most 511 files. The phone app serves the plain files. */
if(!window.__JR_PWA){ (()=>{
  const RE=/art\/(?:c|office)\/[A-Za-z0-9_.-]+\.webp/g, url={}, tried=new Set(), packs={}; let ixP=null;
  const index=()=>ixP||(ixP=fetch("artpack/index.json").then(r=>r.ok?r.json():{}).catch(()=>({})));
  const pack=n=>packs[n]||(packs[n]=fetch("artpack/"+n).then(r=>r.ok?r.json():{}).catch(()=>({})).then(d=>{ for(const k in d) url[k]="data:image/webp;base64,"+d[k]; }));
  const scan=()=>{ const need=new Set();
    document.querySelectorAll('[style*="art/c/"],[style*="art/office/"],img[src^="art/c/"],img[src^="art/office/"]').forEach(el=>{
      const st=el.getAttribute("style")||"", src=el.tagName==="IMG"?el.getAttribute("src")||"":"";
      (st+" "+src).replace(RE,m=>{ if(!url[m]&&!tried.has(m)) need.add(m); return m; });
      if(st){ const n=st.replace(RE,m=>url[m]||m); if(n!==st) el.setAttribute("style",n); }
      if(src&&url[src]) el.setAttribute("src",url[src]); });
    if(!need.size) return;
    need.forEach(m=>tried.add(m));
    index().then(ix=>Promise.all([...new Set([...need].map(k=>ix[k]).filter(Boolean))].map(pack))).then(()=>queue()); };
  let q=0; const queue=()=>{ if(q) return; q=requestAnimationFrame(()=>{ q=0; scan(); }); };
  new MutationObserver(queue).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["style","src"]});
  queue();
})(); }
