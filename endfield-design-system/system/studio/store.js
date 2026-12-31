/* Projects live in this browser (IndexedDB) and, on claude.ai, also in the person's own private part of the page's database,
   so another computer and Claude in a chat see the same project. Pictures go to the page's asset store, never into documents. */
(F=>{'use strict';
const S=F.store={list:[],on:()=>{},remote:()=>{},state:'local'},mem=new Map;let idb=null,col=null,assets=null,uid=null;
const open=()=>new Promise(r=>{try{const q=indexedDB.open('frontier-studio',1);q.onupgradeneeded=()=>q.result.createObjectStore('p',{keyPath:'id'});q.onsuccess=()=>r(q.result);q.onerror=()=>r(null);q.onblocked=()=>r(null)}catch(e){r(null)}});
const tx=(m,f)=>idb?new Promise((r,j)=>{const t=idb.transaction('p',m),q=f(t.objectStore('p'));t.oncomplete=()=>r(q&&q.result);t.onerror=()=>j(t.error)}):Promise.resolve(null);
const sort=()=>S.list=[...mem.values()].filter(p=>!p.gone).sort((a,b)=>b.at-a.at);
const heavy=p=>{let h=false;F.pics(p.pages,v=>{if(v.startsWith('data:'))h=true;return v});return h};
const wire=p=>{const q=JSON.parse(JSON.stringify(p));delete q.stamp;return q};
/* what this tab wrote is recognised by its content, so an edit made by Claude in a chat is never mistaken for an echo */
const canon=v=>Array.isArray(v)?'['+v.map(canon).join()+']':v&&typeof v==='object'?'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+canon(v[k])).join()+'}':JSON.stringify(v),mine=new Map,note=(id,b)=>{const m=mine.get(id)||new Set;m.add(canon(b));if(m.size>30)m.delete(m.values().next().value);mine.set(id,m)};
/* one write at a time per project */
const Q=new Map;const push=async id=>{if(!col)return;if(Q.has(id)){Q.set(id,1);return}Q.set(id,0);const p=mem.get(id);try{let q=p;if(q&&!q.gone&&heavy(q)){if(assets){const M={};const L=new Set;F.pics(q.pages,v=>{if(v.startsWith('data:'))L.add(v);return v});for(const v of L)M[v]=await S.keep(v);const sw=o=>F.pics(o,v=>M[v]||v);const now=mem.get(id);now.pages=sw(now.pages);S.swap&&S.swap(id,sw);q=now;await tx('readwrite',s=>s.put(q))}if(heavy(q)){S.state='local';S.on();return}}
 if(q&&!q.gone){const b=wire(q);note(id,b);await col.doc(id).set(b);S.state='synced'}else await col.doc(id).delete()}catch(e){S.state='local';S.why=e.code}finally{const again=Q.get(id);Q.delete(id);S.on();if(again)push(id)}};
S.keep=async uri=>{if(!assets)return uri;try{const [h,b]=uri.split(','),bin=atob(b),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const r=await assets.upload(new Blob([u],{type:h.slice(5).split(';')[0]}));return '/_blob/'+r.id}catch(e){return uri}};
const T=new Map;
S.put=(p,quiet)=>{const q={...p,at:Date.now()};p.at=q.at;mem.set(q.id,q);sort();if(!quiet)S.state=col?'saving':'local';S.on();clearTimeout(T.get(q.id));T.set(q.id,setTimeout(async()=>{T.delete(q.id);try{await tx('readwrite',s=>s.put(F.copy(mem.get(q.id))))}catch(e){S.state='memory'}S.on();push(q.id)},700))};
S.flush=()=>{for(const [id,t] of T){clearTimeout(t);T.delete(id);const p=mem.get(id);if(p&&!p.gone)tx('readwrite',s=>s.put(F.copy(p))).catch(()=>{})}};
S.del=id=>{const p=mem.get(id);if(!p)return;clearTimeout(T.get(id));T.delete(id);mem.set(id,{id,gone:1});tx('readwrite',s=>s.delete(id)).catch(()=>{});sort();S.on();push(id);return p};
S.get=id=>{const p=mem.get(id);return p&&!p.gone?p:null};
S.path=()=>uid?'data/users/'+uid:null;
S.start=async()=>{idb=await open();try{for(const p of await tx('readonly',s=>s.getAll())||[])mem.set(p.id,p)}catch(e){}
 try{const t=localStorage.getItem('ef-studio-2');if(t&&!localStorage.getItem('fs-old')){const p=F.read(t);p.name='이전 스튜디오 작업';p.id='old-studio-2';mem.set(p.id,p);await tx('readwrite',s=>s.put(p));localStorage.setItem('fs-old','1')}}catch(e){}
 sort();S.on();S.link()};
S.link=async()=>{const [db,user,as]=await Promise.all([F.use('db'),F.use('user'),F.use('assets')]);assets=as;if(!db||!user)return;try{uid=await user.id()}catch(e){}if(!uid)return;try{col=db.collection('data/users/'+uid)}catch(e){return}S.state='synced';
 let first=true;col.onSnapshot(sn=>{const seen=new Set;for(const d of sn.docs){const v=d.data();if(!v||!v.pages)continue;seen.add(d.id);const own=mem.get(d.id);if(own&&own.gone)continue;if((mine.get(d.id)||new Set).has(canon(v)))continue;if(own&&(T.has(d.id)||Q.has(d.id)))continue;if(first&&own){if(canon(wire(own))===canon(v))continue;if(own.at>(v.at||0)){push(d.id);continue}}let p;try{p=F.read({...v,id:d.id})}catch(e){S.remote(d.id,null,'읽을 수 없는 내용이 저장되었습니다');continue}p.at=v.at||Date.now();mem.set(p.id,p);tx('readwrite',s=>s.put(F.copy(p))).catch(()=>{});if(!sn.metadata.fromCache||own)S.remote(p.id,p)}
  if(!sn.metadata.fromCache){for(const p of [...mem.values()])if(!p.gone&&!seen.has(p.id)){if(first)push(p.id);else if(!Q.has(p.id)&&!T.has(p.id)&&sn.docChanges().some(c=>c.type==='removed'&&c.doc.id===p.id)){mem.delete(p.id);tx('readwrite',s=>s.delete(p.id)).catch(()=>{});S.remote(p.id,null)}}first=false}
  sort();S.on()},e=>{S.state='local';S.why=e.code;col=null;S.on()});S.on()};
addEventListener('pagehide',S.flush);document.addEventListener('visibilitychange',()=>document.hidden&&S.flush());
})(FS);
