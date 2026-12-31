/* Frontier Studio, base: tiny DOM helpers, field names, picture handling, project model. Everything hangs on window.FS. */
window.FS=(()=>{'use strict';
const F={};
const el=F.el=(t,a={},...k)=>{const e=document.createElement(t);for(const [n,v] of Object.entries(a||{}))if(n.startsWith('on'))e.addEventListener(n.slice(2),v);else if(n==='html')e.innerHTML=v;else if(n==='style'&&typeof v==='object')Object.assign(e.style,v);else if(v===true)e.setAttribute(n,'');else if(v!=null&&v!==false)e.setAttribute(n,v);e.append(...k.flat(3).filter(x=>x!=null&&x!==false));return e};
F.$=(s,r=document)=>r.querySelector(s);F.$$=(s,r=document)=>[...r.querySelectorAll(s)];
/* strings are shared, so copying a project with pictures stays cheap */
const cl=F.copy=o=>Array.isArray(o)?o.map(cl):o&&typeof o==='object'?Object.fromEntries(Object.entries(o).map(([k,v])=>[k,cl(v)])):o;
F.uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
F.icon=(n,s=18)=>{const i=el('i',{class:'ic','aria-hidden':'true',html:`<svg viewBox="0 0 24 24" width="${s}" height="${s}">${EF.icons[n]||EF.icons['hexagon-outline']||''}</svg>`});return i};
F.clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
F.plain=s=>String(s??'').replace(/\*/g,'').replace(/\s*\n\s*/g,' ').trim();
F.ago=t=>{const m=(Date.now()-t)/6e4;return m<1?'방금':m<60?`${m|0}분 전`:m<1440?`${m/60|0}시간 전`:m<43200?`${m/1440|0}일 전`:new Date(t).toLocaleDateString('ko-KR')};
/* ---- names of every content field: [label, kind]. kind: t line, a text, n number, i icon, p picture, c colour, b switch, l list of lines, h hidden ---- */
const L=F.labels={title:['제목','a'],kicker:['작은 제목','a'],sub:['설명','a'],body:['본문','a'],tag:['꼬리표','t'],alt:['제목 옆 작은 글','a'],status:['상태 한마디','t'],stat:['큰 숫자','t'],stat2:['둘째 숫자','t'],big:['큰 글자','t'],bigd:['큰 글자 설명','t'],
dlabel:['날짜 이름표','t'],date:['날짜','t'],dnote:['날짜 옆 작은 글','t'],year:['연도','t'],where:['장소 이름표','t'],action:['단추 글자','t'],action2:['둘째 단추','t'],cancel:['취소 단추','t'],skip:['건너뛰기 단추','t'],who:['이름','t'],whod:['이름 설명','t'],role:['맡은 일','t'],latin:['영문 이름','t'],
rlabel:['받는 것 이름표','t'],dtitle:['창 제목','t'],note:['안내','a'],head:['머리글','t'],source:['맨 아래 안내','t'],word:['뒤에 깔릴 영문','t'],brand:['구석 영문 이름','t'],wire:['얇은 영문','t'],foot:['아래 영문','t'],stars:['별 수','n'],icon:['아이콘','i'],icons:['아이콘 묶음','l'],badge:['표식 아이콘','i'],img:['그림','p'],gimg:['둘째 그림','p'],timg:['제목 그림','p'],
hl:['강조 글','t'],at:['지금 순서','n'],on:['켜짐','b'],hot:['강조','b'],side:['옆 이름표','t'],extra:['덧붙일 글','t'],tab:['탭 이름','t'],n:['숫자','t'],n2:['둘째 숫자','t'],u:['단위','t'],unit:['단위','t'],s:['상태','t'],v:['값','t'],k:['이름표','t'],k2:['둘째 이름표','t'],t:['제목','t'],t2:['둘째 값','t'],d:['설명','a'],dd:['자세한 설명','a'],
facts:['정보','l'],pts:['점','l'],list:['세부 항목','l'],step:['지금 단계','n'],total:['전체 단계','n'],coin:['남은 수','t'],cost:['드는 비용','t'],lv:['단계','t'],open:['열림','b'],lock:['잠김','b'],off:['꺼짐','b'],done:['끝남','b'],up:['향상 표시','b'],own:['남은 수량','t'],good:['좋은 점','a'],less:['나쁜 점','a'],time:['걸리는 때','t'],gets:['얻는 것 아이콘','l'],
tt:['위 묶음 제목','t'],gt:['가운데 제목','t'],gr:['오른쪽 작은 글','t'],st:['순서 제목','t'],it:['아래 묶음 제목','t'],rl:['세로축 이름','a'],cl:['가로축 이름','t'],same:['같을 때 글자','t'],outs:['결과 칸','l'],dark:['어두운 칸','b'],ul:['진행 이름','t'],max:['최댓값','n'],min:['최솟값','n'],pt:['위 안내','t'],pr:['아래 안내','t'],a:['처음 값','t'],b:['나중 값','t'],
msg:['안내 한 줄','t'],legend:['범례','t'],mark:['표식 글자','t'],labels:['가로축 이름','l'],values:['값','l'],name:['이름','t'],type:['차트 모양','h'],when:['언제','t'],secs:['초','n'],hit:['누른 순간','t'],rest:['빈 시간 설명','a'],next:['다음 순간','t'],p:['비율','n'],by:['변화','t'],ql:['문제 이름표','t'],q:['문제','a'],bad:['나쁜 쪽','b'],dir:['오름','b'],rare:['등급','c'],r:['등급','c'],c:['색','c'],hue:['강조색','c'],col:['선 색','h'],kind:['모양','h'],
seg:['칸 채움(0~1)','l'],lit:['켜 둘 칸','h'],own2:['수량','t'],zone:['시간대','t'],from:['가져온 곳 번호','l'],col2:['색','h'],w:['너비','n'],x:['가로','n'],y:['세로','n'],h:['높이','n'],box:['자리','h'],fx:['그림 가로 자리','h'],fy:['그림 세로 자리','h'],z:['그림 크기','h'],cut:['오려낸 그림','h'],baked:['','h'],other:['','h'],bg:['','h'],strip:['','h'],print:['','h'],hex:['','h'],fit:['','h'],head2:['머리글','t']};
const G=F.groupNames={items:['항목','항목'],groups:['묶음','묶음'],team:['대상','대상'],steps:['단계','단계'],rows:['줄','줄'],cols:['칸','칸'],marks:['짚을 곳','짚을 곳'],front:['앞자리','자리'],rear:['뒷자리','자리'],bench:['대기','자리'],pics:['아이콘 칸','칸'],goods:['물건 그림','그림'],cards:['카드','카드'],list:['설명','설명'],pts:['점','점'],out:['결과','결과'],pick:['고른 것','고른 것'],anti:['맞지 않는 사실','사실'],series:['선','선'],labels:['가로축','이름']};
F.label=(k,scene)=>{const o={dial:{b:['넘어설 점수','n'],a:['점수','n']}}[scene];return (o&&o[k])||L[k]||[k,'t']};
F.hidden=new Set(['box','fx','fy','z','cut','baked','other','bg','strip','print','hex','fit','lit','col','kind','type','lv0','nl','plates','lock_','src']);
/* ---- pictures: free/… lives next to the page, or inside it when the studio is one file ---- */
const INL=window.FS_FILES||{},dat={};
F.src=u=>INL[u]||u;
const read=b=>new Promise((r,j)=>{const f=new FileReader;f.onload=()=>r(f.result);f.onerror=j;f.readAsDataURL(b)});
F.data=async u=>{if(!u||u.startsWith('data:'))return u;if(INL[u])return INL[u];return dat[u]||(dat[u]=await read(await(await fetch(u)).blob()))};
const PK=/^[gt]?img$/;
F.pics=(o,f)=>Array.isArray(o)?o.map(v=>F.pics(v,f)):o&&typeof o==='object'?Object.fromEntries(Object.entries(o).map(([k,v])=>[k,PK.test(k)&&typeof v==='string'&&v?f(v):F.pics(v,f)])):o;
F.packed=async o=>{const S=new Set;F.pics(o,v=>(S.add(v),v));const M={};for(const v of S)try{M[v]=await F.data(v)}catch(e){M[v]=''}return F.pics(o,v=>M[v])};
/* ---- project ---- */
F.hueName={yellow:'노랑',amber:'호박',cobalt:'파랑',red:'빨강',orange:'주황',jade:'초록'};
F.idOf=p=>p.scene?EF.entry[p.scene].id:EF.lookEntry[p.look].id;
F.nameOf=p=>p.scene?EF.entry[p.scene].n:EF.lookEntry[p.look].n+' · '+EF.forms[p.form].n;
F.tonesOf=p=>p.scene?Object.fromEntries(Object.entries(EF.scenes[p.scene].tones).filter(([k])=>EF.entry[p.scene].tones.includes(k))):EF.looks[p.look].tones;
F.scene=(k,hue,keep)=>({id:F.uid(),scene:k,tone:hue?EF.toneFor(k,hue):EF.entry[k].tones[0],content:{...cl(EF.starter[k]?EF.starter[k].content:EF.scenes[k].sample),...(keep||{})}});
F.base=(look,form,tone)=>({id:F.uid(),look,form,tone:tone||Object.keys(EF.looks[look].tones)[0],content:cl(EF.samples[form])});
F.project=(name,pages,o={})=>({v:3,id:F.uid(),name:name||'새 프로젝트',space:'wide',hue:null,mot:'talk',at:Date.now(),made:Date.now(),pages,...o});
const TONE=(p,q)=>{const T=q?Object.keys(F.tonesOf(q)):[];return T.includes(p.tone)?p.tone:T[0]};
/* accepts this studio's files, the old studio's saved state, and the design system's deck.json */
F.read=j=>{if(typeof j==='string')j=JSON.parse(j);const P=(j.pages||[]).map(p=>{let q=null;const sc=p.scene||(p.screen&&EF.entry[p.screen]&&EF.entry[p.screen].k);if(sc&&EF.scenes[sc]&&EF.entry[sc])q={scene:sc};else if(EF.looks[p.look]&&EF.forms[p.form])q={look:p.look,form:p.form};if(!q)return null;q.id=typeof p.id==='string'&&p.id?p.id.slice(0,40):F.uid();q.tone=p.tone?TONE(p,q):sc&&j.hue?EF.toneFor(sc,j.hue):Object.keys(F.tonesOf(q))[0];q.content=p.content&&typeof p.content==='object'?cl(p.content):{};if(p.brief)q.brief=cl(p.brief);if(p.notes||p.note)q.notes=String(p.notes||p.note);return q}).filter(Boolean);
 if(!P.length)throw Error('읽을 수 있는 쪽이 없습니다');const ids=new Set;P.forEach(p=>{while(ids.has(p.id))p.id=F.uid();ids.add(p.id)});
 return{v:3,id:typeof j.id==='string'&&/^[\w-]{4,40}$/.test(j.id)?j.id:F.uid(),name:String(j.name||j.title||F.plain(P[0].content.title)||'가져온 프로젝트').slice(0,80),space:EF.spaces[j.space]?j.space:'wide',hue:EF.hues[j.hue]?j.hue:null,mot:j.mot==='film'?'film':'talk',defaults:j.defaults&&j.defaults.brief?{brief:cl(j.defaults.brief)}:undefined,at:+j.at||Date.now(),made:+j.made||Date.now(),pages:P}};
F.frame=pr=>((pr.defaults||(pr.defaults={})).brief||(pr.defaults.brief={title:'',icon:'layers',chapters:[{t:'결론',icon:'flag-checkered'},{t:'본론',icon:'routes'},{t:'의견',icon:'clipboard-check-outline'}]}));
F.briefOf=(pr,p)=>p.brief?{n:pr.pages.indexOf(p)+1,total:pr.pages.length,...F.frame(pr),...p.brief}:undefined;
F.draw=(pr,p,sp)=>EF.make({scene:p.scene,look:p.look,form:p.form,tone:p.tone,space:sp||pr.space,content:F.pics(p.content,F.src),brief:F.briefOf(pr,p)});
F.ready=p=>EF.load(EF.pics([F.pics(p.content,F.src),p.brief||{}]).filter(Boolean)).catch(()=>{});
/* ---- small surfaces ---- */
let tt=0;F.toast=(t,act)=>{let b=F.$('#toast');if(!b)document.body.append(b=el('div',{id:'toast',role:'status'}));b.replaceChildren(...[el('span',{},t),act&&el('button',{onclick:()=>{b.classList.remove('on');act[1]()}},act[0])].filter(Boolean));b.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>b.classList.remove('on'),act?7000:3600)};
let menuEl=null;const shut=F.closeMenu=()=>{if(menuEl){const m=menuEl;menuEl=null;m.remove();m.from&&m.from.setAttribute&&m.from.setAttribute('aria-expanded','false')}};
/* items: [label, fn, {key, icon, off, on, danger}] | '-' | {head} */
F.menu=(at,items,o={})=>{const same=menuEl&&menuEl.from===at;shut();if(same&&!o.x)return;const m=menuEl=el('div',{class:'menu',role:'menu'},items.map(it=>it==='-'?el('hr'):it.head?el('p',{},it.head):el('button',{role:'menuitem',disabled:it[2]&&it[2].off,class:it[2]&&it[2].danger?'danger':null,onclick:()=>{shut();it[1]()}},it[2]&&it[2].on?F.icon('check-bold',16):it[2]&&it[2].icon?F.icon(it[2].icon,16):el('i',{class:'ic'}),el('span',{},it[0]),it[2]&&it[2].key?el('kbd',{},it[2].key):null)));m.from=at;document.body.append(m);const r=o.x!=null?{left:o.x,bottom:o.y,right:o.x,top:o.y}:at.getBoundingClientRect(),w=m.offsetWidth,h=m.offsetHeight;m.style.left=F.clamp(o.right?r.right-w:r.left,6,innerWidth-w-6)+'px';m.style.top=(r.bottom+h+8>innerHeight&&r.top-h>8?r.top-h-4:Math.min(r.bottom+4,Math.max(6,innerHeight-h-6)))+'px';if(at&&at.setAttribute&&o.x==null)at.setAttribute('aria-expanded','true');const b=m.querySelector('button:not(:disabled)');b&&b.focus({preventScroll:true});m.addEventListener('keydown',e=>{const B=[...m.querySelectorAll('button:not(:disabled)')],i=B.indexOf(document.activeElement);if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();B[(i+(e.key==='ArrowDown'?1:-1)+B.length)%B.length].focus()}else if(e.key==='Escape'){e.stopPropagation();shut();at&&at.focus&&at.focus()}else if(o.side&&(e.key==='ArrowRight'||e.key==='ArrowLeft'))o.side(e.key==='ArrowRight'?1:-1)})};
F.menuOpen=()=>!!menuEl;
addEventListener('pointerdown',e=>{if(menuEl&&!menuEl.contains(e.target)&&!(menuEl.from&&menuEl.from.contains&&menuEl.from.contains(e.target)))shut()},true);addEventListener('blur',shut);
/* one dialog element per call, so a dialog can open another */
F.dialog=(title,body,o={})=>{const d=el('dialog',{class:'dlg '+(o.cls||''),'aria-label':title}),close=()=>{d.close()};d.append(el('header',{},el('h2',{},title),el('button',{class:'x','aria-label':'닫기',onclick:close},F.icon('close',20))),el('div',{class:'body'},body),o.foot?el('footer',{},typeof o.foot==='function'?o.foot(close):o.foot):'');d.addEventListener('close',()=>{d.remove();o.done&&o.done()});d.addEventListener('pointerdown',e=>{if(e.target===d&&!o.stay){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close()}});document.body.append(d);d.showModal();d.shut=close;return d};
F.ask=(title,text,yes,fn,danger)=>{const d=F.dialog(title,el('p',{},text),{cls:'small',foot:c=>[el('button',{class:'b',onclick:c},'취소'),el('button',{class:'b '+(danger?'danger':'main'),onclick:()=>{c();fn()}},yes)]});F.$('footer .b:last-child',d).focus()};
F.prompt=(title,label,val,yes,fn)=>{const i=el('input',{type:'text',id:'pr-in',maxlength:80});i.value=val||'';const d=F.dialog(title,el('div',{class:'f'},el('label',{for:'pr-in'},label),i),{cls:'small',foot:c=>[el('button',{class:'b',onclick:c},'취소'),el('button',{class:'b main',onclick:()=>{const v=i.value.trim();if(v){c();fn(v)}}},yes)]});i.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing)F.$('footer .main',d).click()});i.select()};
F.use=n=>window.claude&&window.claude.use?Promise.race([window.claude.use(n).catch(()=>null),new Promise(r=>setTimeout(()=>r(null),6e4))]):Promise.resolve(null);
F.pref={get:(k,d)=>{try{const v=localStorage.getItem('fs-'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:(k,v)=>{try{localStorage.setItem('fs-'+k,JSON.stringify(v))}catch(e){}}};
return F})();
