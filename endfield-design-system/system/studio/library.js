/* The library: eight shelves by job, plus the base designs. One place to find, judge and insert a screen. */
(F=>{'use strict';
const {el,$}=F,A=F.app;
const INL=window.FS_FILES||{},url=u=>INL[u]||u;
F.thumbOf=k=>el('img',{class:'tm',src:url(`thumbs/${k}.webp`),alt:'',loading:'lazy',draggable:'false'});
F.baseThumb=(look,form)=>{const i=Object.keys(EF.forms).indexOf(form),t=el('i',{class:'tm'});t.style.cssText=`background-image:url("${url('base/'+look+'.jpg')}");background-size:500% 300%;background-position:${i%5*25}% ${Math.floor(i/5)*50}%`;return t};
F.screens=()=>EF.catalog.flatMap(g=>g.items);
const SHELF={CV:'표지 제목 시작 첫 장',SB:'인물 캐릭터 사람 팀 제품 물건 상품 소개',NW:'소식 안내 공지 이벤트 행사 업데이트 모집 보상 혜택',EX:'설명 구조 시스템 규칙 원리 방법 기획',CM:'비교 차이 경쟁 선택 장단점 선택지',DT:'숫자 매출 통계 수치 지표 실적 그래프 차트 데이터 성과 kpi',FL:'순서 일정 단계 절차 과정 목록 할 일 로드맵 계획',ED:'결론 요약 마무리 정리 제안 판단 출처'};const SYN={title:'표지 첫 화면 시작 타이틀',thesis:'요약 결론 핵심',rivals:'비교 경쟁 표',months:'추이 월별 매출 그래프 선',gauge:'막대 그래프 차트 변화',moves:'제안 할 일 다음 단계',origins:'출처 참고 자료',roadmap:'일정 순서 계획 로드맵',nodes:'진행 단계 일정',debut:'캐릭터 인물 소개',bright:'캐릭터 인물 소개',pickup:'캐릭터 배너',verdict:'평가 판정 강점 약점',panes:'장단점 장점 단점',lineup:'목록 진열',concert:'행사 이벤트 공연',settle:'결산 성과 보고 요약',position:'시장 지도 사분면',team:'조직 편성 역할',codex:'목록 도감 모음',roster:'명단 목록',trait:'용어 정의',merge:'조합 합치기',hud:'화면 분석 스크린샷',board:'사진 정리'};
F.findScreens=w=>{w=w.trim().toLowerCase();const T=w.split(/\s+/).filter(Boolean);return F.screens().filter(e=>{const s=[e.id,e.n,e.use,e.g,e.air,EF.families[e.fam].n,SYN[e.k]||'',SHELF[e.gc]||''].join(' ').toLowerCase();return T.every(t=>s.includes(t)||s.replace(/[- ]/g,'').includes(t))})};
const holds=k=>{const c=(EF.starter[k]||{content:{}}).content,r=[];if(c.img)r.push('큰 그림 1');for(const [f,v] of Object.entries(c))if(Array.isArray(v)&&v.some(x=>x&&typeof x==='object')&&F.groupNames[f])r.push(`${F.groupNames[f][1]} ${v.length}`);if(c.chart)r.push('차트 1');return r.join(', ')||'제목과 짧은 글'};
/* o.swap: replace the page. o.at: where to insert */
F.library=(o={})=>{
 let shelf=o.shelf||(o.swap&&A.page().scene?EF.entry[A.page().scene].gc:'ALL'),fam='',word='',pick=null,look=EF.lookOrder[0];const fav=new Set(F.pref.get('fav',[]));
 const nav=el('nav',{class:'shelves','aria-label':'분류'}),grid=el('div',{class:'cards'}),info=el('aside',{class:'info'}),head=el('div',{class:'shead'}),q=el('input',{type:'search',id:'lq',placeholder:'하는 일로 찾기: 비교, 일정, 인물, 매출','aria-label':'화면 찾기'}),fams=el('div',{class:'chips',role:'group','aria-label':'계열'});
 let d;
 const add=again=>{
  if(!pick)return;const P=pick;
  if(o.swap){d.shut();if(P.scene)A.swap(P.scene);else A.swap(P.look,P.form);return}
  A.keep('화면 추가');const n=P.scene?F.scene(P.scene,A.pr.hue):F.base(P.look,P.form),i=(o.at??A.at)+1;
  A.pr.pages.splice(i,0,n);A.at=i;if(o.at!=null)o.at=i;A.changed({all:1});
  if(again)F.toast(F.nameOf(n)+' 화면을 넣었습니다');else d.shut()};
 const show=()=>{
  info.replaceChildren();
  if(!pick){info.append(el('p',{class:'hint'},'화면을 고르면 하는 일과 쓰임이 여기 나옵니다. 두 번 누르면 바로 들어갑니다.'));return}
  const p=pick;
  if(p.scene){
   const e=EF.entry[p.scene],Ts=F.tonesOf(p);
   info.append(F.thumbOf(p.scene),el('b',{class:'code'},e.id),el('h3',{},e.n),el('p',{},e.use),el('dl',{},
    el('dt',{},'선반'),el('dd',{},e.g),el('dt',{},'계열'),el('dd',{},EF.families[e.fam].n,el('small',{},EF.families[e.fam].d)),
    el('dt',{},'색'),el('dd',{class:'dots'},Object.values(Ts).map(t=>{const i=el('i',{title:t.n});i.style.background=t.a||t.w||'#888';return i})),
    el('dt',{},'들어가는 것'),el('dd',{},holds(p.scene))));
  }else{
   const e=EF.lookEntry[p.look];
   info.append(F.baseThumb(p.look,p.form),el('b',{class:'code'},e.id),el('h3',{},e.n+' · '+EF.forms[p.form].n),el('p',{},e.use),el('dl',{},el('dt',{},'구성'),el('dd',{},EF.forms[p.form].use),el('dt',{},'계열'),el('dd',{},EF.families[e.fam].n)));
  }
  info.append(el('div',{class:'go'},el('button',{class:'b main',onclick:()=>add()},o.swap?'이 화면으로 바꾸기':'넣기'),o.swap?null:el('button',{class:'b',onclick:()=>add(1)},'넣고 계속 고르기')))};
 const mark=k=>F.$$('.lc',grid).forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===k?'true':'false'));
 const star=(e,b)=>{if(fav.has(e.k))fav.delete(e.k);else fav.add(e.k);F.pref.set('fav',[...fav]);b.setAttribute('aria-pressed',fav.has(e.k)?'true':'false');navs()};
 const card=e=>el('div',{class:'cw'},
  el('button',{class:'lc','data-k':e.k,'aria-pressed':pick&&pick.scene===e.k?'true':'false',
   onclick:()=>{pick={scene:e.k};mark(e.k);show()},ondblclick:()=>{pick={scene:e.k};add()},
   onkeydown:x=>{if(x.key==='Enter'&&pick&&pick.scene===e.k){x.preventDefault();add()}}},
   F.thumbOf(e.k),el('span',{class:'cap'},el('b',{class:'code'},e.id),el('strong',{},e.n)),el('small',{},e.use)),
  el('button',{class:'fav','aria-pressed':fav.has(e.k)?'true':'false','aria-label':e.n+' 즐겨찾기',onclick:x=>star(e,x.currentTarget)},F.icon('star',17)));
 const base=()=>{
  head.replaceChildren(el('h3',{},'바탕 디자인 21종 × 구성 15종'),el('p',{},'표, 차트, 일정처럼 정해진 화면에 없는 구성이 필요할 때 씁니다. 바탕을 고른 뒤 구성을 고르세요.'),
   el('div',{class:'looks'},EF.lookOrder.map(k=>el('button',{'aria-pressed':k===look?'true':'false',onclick:()=>{look=k;pick=null;fill();show()}},F.baseThumb(k,'cover'),el('span',{},EF.lookEntry[k].n)))));
  grid.replaceChildren(...Object.keys(EF.forms).map(f=>el('div',{class:'cw'},el('button',{class:'lc','data-k':f,'aria-pressed':'false',onclick:()=>{pick={look,form:f};mark(f);show()},ondblclick:()=>{pick={look,form:f};add()}},F.baseThumb(look,f),el('span',{class:'cap'},el('strong',{},EF.forms[f].n)),el('small',{},EF.forms[f].use)))))};
 const fill=()=>{
  if(shelf==='BG'&&!word)return base();
  let L=word?F.findScreens(word):F.screens();
  if(!word){if(shelf==='FAV')L=L.filter(e=>fav.has(e.k));else if(shelf!=='ALL')L=L.filter(e=>e.gc===shelf)}
  if(fam)L=L.filter(e=>e.fam===fam);
  const g=EF.catalog.find(x=>x.code===shelf);
  head.replaceChildren(el('h3',{},word?`‘${word}’ 찾은 화면 ${L.length}`:shelf==='ALL'?`모든 화면 ${L.length}`:shelf==='FAV'?'즐겨찾기':`${g.code} ${g.n}`),el('p',{},word?'':shelf==='ALL'?'하는 일이 같은 것끼리 여덟 선반에 모았습니다.':shelf==='FAV'?'':g.d));
  if(!L.length){grid.replaceChildren(el('p',{class:'hint'},shelf==='FAV'&&!word?'화면의 별을 누르면 여기에 모입니다.':'맞는 화면이 없습니다. 다른 말로 찾거나 계열을 ‘모두’로 바꿔 보세요.'));return}
  if(shelf==='ALL'&&!word&&!fam)grid.replaceChildren(...EF.catalog.flatMap(x=>[el('h4',{},el('b',{class:'code'},x.code),x.n,el('small',{},x.d)),...x.items.map(card)]));
  else grid.replaceChildren(...L.map(card))};
 const navs=()=>nav.replaceChildren(...[['ALL','모든 화면',F.screens().length],['FAV','즐겨찾기',fav.size],null,...EF.catalog.map(g=>[g.code,g.n,g.items.length]),null,['BG','바탕 디자인',EF.lookOrder.length]].map(r=>r?el('button',{'aria-current':shelf===r[0]&&!word?'true':'false',onclick:()=>{shelf=r[0];word=q.value='';navs();fill();$('.lmain',d).scrollTop=0}},r[0].length===2?el('b',{class:'code'},r[0]):F.icon(r[0]==='FAV'?'star':'view-grid-outline',16),el('span',{},r[1]),el('small',{},String(r[2]))):el('hr')));
 const chips=()=>fams.replaceChildren(...[['','모두'],...Object.entries(EF.families).map(([k,f])=>[k,f.n])].map(([k,n])=>el('button',{'aria-pressed':fam===k?'true':'false',title:k?EF.families[k].d:'',onclick:()=>{fam=k;chips();fill()}},k?el('span',{class:'dot '+k}):null,n)));
 q.addEventListener('input',()=>{word=q.value.trim();if(word&&shelf==='BG')shelf='ALL';navs();fill()});
 d=F.dialog(o.swap?'어떤 화면으로 바꿀까요?':'화면 추가',el('div',{class:'lib'},nav,el('div',{class:'lmain'},el('div',{class:'ltop'},q,fams),head,grid),info),{cls:'full'});
 navs();chips();fill();show();q.focus()};
/* ---- quick launcher ---- */
F.palette=()=>{
 const C=A.commands(),q=el('input',{type:'text',id:'cq',role:'combobox','aria-expanded':'true','aria-controls':'cl',placeholder:'할 일, 쪽, 화면 이름을 적으세요',autocomplete:'off'}),l=el('div',{id:'cl',role:'listbox'});let i=0,L=[],d;
 const aim=n=>{i=n;F.$$('button',l).forEach((b,m)=>b.setAttribute('aria-selected',m===n?'true':'false'))};
 const draw=()=>{l.replaceChildren(...L.map((c,n)=>el('button',{role:'option','aria-selected':n===i?'true':'false',tabindex:'-1',onclick:()=>{d.shut();c.fn()},onpointermove:()=>{if(i!==n)aim(n)}},F.icon(c.icon||'chevron-right',18),el('span',{},c.n),el('small',{},c.g),c.key?el('kbd',{},c.key):null)));if(!L.length)l.append(el('p',{class:'hint'},'찾는 것이 없습니다.'));const s=l.children[i];if(s)s.scrollIntoView({block:'nearest'})};
 const find=()=>{const w=q.value.trim().toLowerCase();L=C.filter(c=>!w||(c.n+' '+c.g+' '+(c.w||'')).toLowerCase().includes(w));if(w&&A.pr)L.push(...F.findScreens(w).slice(0,14).map(e=>({n:`${e.id} ${e.n}`,g:'화면 추가',icon:'plus',fn:()=>A.insert(e.k)})));L=L.slice(0,40);i=0;draw()};
 q.addEventListener('input',find);
 q.addEventListener('keydown',e=>{if(e.isComposing)return;if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();i=(i+(e.key==='ArrowDown'?1:-1)+L.length)%Math.max(1,L.length);draw()}else if(e.key==='Enter'&&L[i]){e.preventDefault();const c=L[i];d.shut();c.fn()}});
 d=F.dialog('빠른 실행',[q,l],{cls:'pal'});find();q.focus()};
})(FS);
