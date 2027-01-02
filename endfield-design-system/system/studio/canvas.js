/* The page view: draw, zoom, and direct editing. Every piece of lettering is traced back to the content field it came from. */
(F=>{'use strict';
const {el,$}=F,A=F.app={pr:null,at:0,sel:null,zoom:'fit',past:[],next:[]};
A.page=()=>A.pr.pages[A.at];
const norm=s=>String(s).replace(/[*\s]/g,'').toLowerCase();
const leaves=(o,path=[],out=[],key='')=>{if(Array.isArray(o))o.forEach((v,i)=>leaves(v,[...path,i],out,key));else if(o&&typeof o==='object')for(const [k,v] of Object.entries(o)){if(F.hidden.has(k)||/img$|icon|badge|hue$/.test(k)||k==='c'||k==='r')continue;leaves(v,[...path,k],out,k)}else if(typeof o==='string'&&o.trim()||typeof o==='number')out.push({path,key,v:String(o),n:norm(o)});return out};
F.at=(o,p)=>p.reduce((a,k)=>a==null?a:a[k],o);
F.put=(o,p,v)=>{const t=F.at(o,p.slice(0,-1)),k=p[p.length-1];if(v===undefined){if(Array.isArray(t))t.splice(k,1);else delete t[k]}else t[k]=v};
/* lettering -> field: same text first, then the field that contains the line; repeats are dealt out in drawing order */
const trace=(svg,page)=>{const box=svg.getBoundingClientRect(),L=leaves(page.content).concat(page.brief?leaves(page.brief,['@brief']):[]),R=new Map,used=new Map;
 for(const t of svg.querySelectorAll('text')){const w=norm(t.textContent);if(!w)continue;const r=t.getBoundingClientRect();if(!r.width||r.right<box.left||r.left>box.right||r.bottom<box.top||r.top>box.bottom)continue;
  let C=L.filter(l=>l.n===w);if(!C.length&&w.length>1)C=L.filter(l=>l.n.includes(w)).sort((a,b)=>a.n.length-b.n.length).filter((l,i,a)=>l.n===a[0].n);if(!C.length)C=L.filter(l=>l.n.length>1&&w.startsWith(l.n)&&/^[\d.,%a-z가-힣/]{0,4}$/.test(w.slice(l.n.length))).sort((a,b)=>b.n.length-a.n.length).slice(0,1);if(!C.length)continue;
  let c=C[0];if(C.length>1){const k=c.n+'|'+(c.n===w?'':w),i=used.get(k)||0;c=C[i%C.length];used.set(k,i+1)}
  const id=c.path.join('.'),q=[r.left-box.left,r.top-box.top,r.right-box.left,r.bottom-box.top],o=R.get(id);if(o&&c.key==='word')continue;if(o){o.b=[Math.min(o.b[0],q[0]),Math.min(o.b[1],q[1]),Math.max(o.b[2],q[2]),Math.max(o.b[3],q[3])];o.t.push(t)}else R.set(id,{id,path:c.path,key:c.key,b:q,t:[t]})}
 const P={};F.pics(page.content,v=>v);(function w(o,p){if(Array.isArray(o))o.forEach((v,i)=>w(v,[...p,i]));else if(o&&typeof o==='object')for(const [k,v] of Object.entries(o))if(/^[gt]?img$/.test(k)&&typeof v==='string'&&v)(P[F.src(v)]=P[F.src(v)]||[]).push([...p,k]);else w(v,[...p,k])})(page.content,[]);const nth={};
 for(const m of svg.querySelectorAll('image')){const h=m.getAttribute('href')||m.getAttribute('xlink:href'),c=P[h];if(!c)continue;const r=m.getBoundingClientRect();let q=[r.left-box.left,r.top-box.top,r.right-box.left,r.bottom-box.top];for(let n=m.parentNode;n&&n!==svg;n=n.parentNode){const id=(n.getAttribute&&n.getAttribute('clip-path')||'').match(/#([^)"']+)/);if(id){const s=svg.querySelector('#'+CSS.escape(id[1])+' > *');if(s){try{const z=s.getBBox(),M=n.getScreenCTM(),pt=(x,y)=>new DOMPoint(x,y).matrixTransform(M),a=pt(z.x,z.y),e=pt(z.x+z.width,z.y+z.height);q=[Math.max(q[0],a.x-box.left),Math.max(q[1],a.y-box.top),Math.min(q[2],e.x-box.left),Math.min(q[3],e.y-box.top)]}catch(e){}}}}
  q=[Math.max(0,q[0]),Math.max(0,q[1]),Math.min(box.width,q[2]),Math.min(box.height,q[3])];if(q[2]-q[0]<14||q[3]-q[1]<14)continue;const i=nth[h]||0,p=c[Math.min(i,c.length-1)],id=p.join('.');nth[h]=i+1;if(!R.has(id))R.set(id,{id,path:p,key:p[p.length-1],b:q,pic:1})}
 return [...R.values()].sort((a,b)=>(b.pic?1:0)-(a.pic?1:0)||((b.b[2]-b.b[0])*(b.b[3]-b.b[1])-(a.b[2]-a.b[0])*(a.b[3]-a.b[1])))};
F.trace=trace;
F.root=(p,path)=>path[0]==='@brief'?[p.brief,path.slice(1)]:[p.content,path];
/* ---- stage ---- */
const size=()=>{const s=EF.spaces[A.pr.space],v=$('#view'),W=v.clientWidth-64,H=v.clientHeight-64,fit=Math.max(.05,Math.min(W/s.w,H/s.h)),k=A.zoom==='fit'?fit:A.zoom;const p=$('#paper');p.style.width=Math.round(s.w*k)+'px';p.style.height=Math.round(s.h*k)+'px';A.k=k;const z=$('#zv');if(z)z.textContent=Math.round(k*100)+'%';const r=$('#zr');if(r)r.value=Math.round(k*100)};
A.setZoom=z=>{A.zoom=z==='fit'?'fit':F.clamp(z,.1,2);size();marks()};
const place=(d,b,s=3)=>Object.assign(d.style,{left:(b[0]-s)/A.pw*100+'%',top:(b[1]-s)/A.ph*100+'%',width:(b[2]-b[0]+2*s)/A.pw*100+'%',height:(b[3]-b[1]+2*s)/A.ph*100+'%'});
const marks=A.marks=()=>{const svg=$('#art svg'),o=$('#marks');if(!svg||!o)return;const r=svg.getBoundingClientRect();A.pw=r.width;A.ph=r.height;A.zones=trace(svg,A.page());const keep=document.activeElement&&document.activeElement.dataset?document.activeElement.dataset.id:null;
 o.replaceChildren(...A.zones.map(z=>{const [n]=F.label(z.key,A.page().scene),b=el('button',{class:'zone'+(z.pic?' pic':''),'data-id':z.id,'aria-label':(z.pic?'그림 바꾸기: ':'글 고치기: ')+n+(z.pic?'':' '+F.plain(z.t[0].textContent).slice(0,30)),title:z.pic?'그림 바꾸기':n+' 고치기',onclick:()=>z.pic?A.pictureAt(z,b):A.typeAt(z)});if(A.sel===z.id)b.classList.add('on');place(b,z.b);return b}));if(keep){const b=o.querySelector(`[data-id="${CSS.escape(keep)}"]`);b&&b.focus({preventScroll:true})}};
let run=0;const paint=A.paint=async()=>{const n=++run,p=A.page();await F.ready(p);if(n!==run||!A.pr)return;let c;const w=$('#warn');try{c=F.draw(A.pr,p)}catch(e){console.error(e);$('#art').replaceChildren(el('p',{class:'fail'},'이 쪽을 그릴 수 없습니다. 오른쪽에서 내용을 지우거나 다른 화면으로 바꿔 보세요.'));$('#marks').replaceChildren();w.replaceChildren();return}
 const g=$('#art');g.classList.remove('play');g.innerHTML=c.svg({px:1});size();marks();A.warn=EF.check(c);w.replaceChildren(...(A.warn.length?[F.icon('alert-outline',16),el('button',{class:'link',onclick:e=>F.menu(e.currentTarget,[{head:'확인할 곳'},...A.warn.slice(0,8).map(t=>[t,()=>A.tab('text'),{icon:'alert-outline'}])])},`확인할 곳 ${A.warn.length}`)]:[F.icon('check-bold',16),el('span',{},'글자가 모두 들어갑니다')]))};
let pt=0;A.soon=()=>{clearTimeout(pt);pt=setTimeout(()=>{paint();A.thumb&&A.thumb(A.at)},120)};
/* ---- type on the page ---- */
let ed=null;const done=A.endType=()=>{if(ed){const e=ed;ed=null;e.box.remove();A.sel=null;$('#marks')&&$('#marks').classList.remove('busy')}};
A.typeAt=z=>{done();const p=A.page(),[root,path]=F.root(p,z.path),v=F.at(root,path),[n,kind]=F.label(z.key,p.scene),long=kind==='a'||String(v).length>26||/\n/.test(v),was=v;A.sel=z.id;$('#marks').classList.add('busy');
 const t=el('textarea',{id:'type',rows:long?Math.min(6,String(v).split('\n').length+1):1,'aria-label':n,spellcheck:'false'});t.value=v;let kept=false;
 const box=el('div',{class:'type'},el('label',{for:'type'},n),t,el('div',{class:'tip'},long?'Shift+Enter 줄바꿈, Enter 끝내기':'Enter 끝내기, Esc 취소',el('button',{onclick:()=>{const a=t.selectionStart,b=t.selectionEnd;if(a===b)return;t.setRangeText('*'+t.value.slice(a,b)+'*',a,b,'select');t.dispatchEvent(new Event('input'));t.focus()},title:'고른 글자를 굵게, 강조색으로'},'강조')));
 const q=z.b,px=A.pw,wd=F.clamp(q[2]-q[0]+24,230,Math.max(230,Math.min(520,px))),paper=$('#paper').getBoundingClientRect(),view=$('#view').getBoundingClientRect();box.style.width=wd+'px';$('#stage-over').append(box);const o=$('#stage-over').getBoundingClientRect();
 const h=box.offsetHeight;let x=paper.left-o.left+q[0]-10,y=paper.top-o.top+q[3]+8;if(y+h>o.height-6)y=paper.top-o.top+q[1]-h-8;box.style.left=F.clamp(x,6,Math.max(6,o.width-wd-6))+'px';box.style.top=F.clamp(y,6,Math.max(6,o.height-h-6))+'px';
 t.addEventListener('input',()=>{if(!kept){A.keep('글 고치기');kept=true}const [r2]=F.root(A.page(),z.path);F.put(r2,path,typeof was==='number'&&t.value.trim()!==''&&!isNaN(+t.value)?+t.value:t.value);A.changed({form:1})});
 t.addEventListener('keydown',e=>{if(e.isComposing)return;if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();done();marks()}else if(e.key==='Escape'){e.stopPropagation();if(kept)A.undo();done();marks()}else if(e.key==='Tab'){e.preventDefault();const T=A.zones.filter(q=>!q.pic).sort((a,b)=>a.b[1]-b.b[1]||a.b[0]-b.b[0]),i=T.findIndex(q=>q.id===z.id),nx=T[(i+(e.shiftKey?-1:1)+T.length)%T.length];if(nx)A.typeAt(nx)}});
 ed={box,z};marks();t.focus();t.select();A.show&&A.show(z.path)};
A.pictureAt=(z,b)=>{const [root,path]=F.root(A.page(),z.path);A.show&&A.show(z.path);F.menu(b,[['그림 바꾸기…',()=>A.pickPicture(root,path),{icon:'image'}],['그림 빼기',()=>{A.keep('그림 빼기');F.put(root,path,undefined);A.changed({all:1})},{icon:'close'}]])};
document.addEventListener('pointerdown',e=>{if(ed&&!ed.box.contains(e.target)&&!(e.target.closest&&e.target.closest('.zone')))setTimeout(()=>{done();marks()},0)});
/* ---- history: strings are shared between copies, so forty steps stay small ---- */
let lastWhat='',lastT=0;const snap=()=>{const p=F.copy(A.pr);return{p,at:A.at}};
A.keep=(what,join)=>{const now=Date.now();if(join&&lastWhat===what&&now-lastT<2500){lastT=now;return}lastWhat=what;lastT=now;A.past.push({...snap(),what});if(A.past.length>60)A.past.shift();A.next=[];A.hist()};
const go=(a,b)=>{const s=a.pop();if(!s)return;b.push({...snap(),what:s.what});lastWhat='';A.pr=F.copy(s.p);A.at=Math.min(s.at,A.pr.pages.length-1);done();A.changed({all:1});F.toast((b===A.next?'되돌림: ':'다시 함: ')+s.what)};
A.undo=()=>go(A.past,A.next);A.redo=()=>go(A.next,A.past);A.hist=()=>{const u=$('#undo'),r=$('#redo');if(u){u.disabled=!A.past.length;u.title=A.past.length?'되돌리기: '+A.past[A.past.length-1].what:'되돌리기'}if(r)r.disabled=!A.next.length};
addEventListener('resize',()=>{if(A.pr&&$('#view')){done();size();marks()}});
A.size=size;
})(FS);
