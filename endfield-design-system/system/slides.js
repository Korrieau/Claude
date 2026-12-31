/* Page -> Claude Slides / plain web layers.
   drawn grounds and plates = one picture (or two, when a photo has to sit between them); photos, icons, data marks and copy stay separate and editable.
   The upper plate is matted: the page is drawn once with every photo black and once white; what differs is the window. So clips, fades, shadows and overlaps survive exactly. */
(function(EF){'use strict';
const f1=v=>Math.round(v*10)/10,esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'),letters=/[가-힣A-Za-z0-9]/;
const words=n=>n.runs?n.runs.map(r=>r.t).join(''):n.lines.map(l=>l.map(r=>r.t).join('')).join('\n');
const names=C=>{const S=new Set;(function w(o){if(Array.isArray(o))o.forEach(w);else if(o&&typeof o==='object')for(const [k,v] of Object.entries(o))if(typeof v==='string'){if(/icon|badge/.test(k)&&EF.icons[v])S.add(v)}else if(k==='icons'&&Array.isArray(v))v.forEach(x=>typeof x==='string'?S.add(x):w(x));else w(v)})(C);return S};
/* drawn extent of a picture node */
const place=n=>{const d=EF.dim[n.src]||[16,9],k=(n.fit==='contain'?Math.min:Math.max)(n.w/d[0],n.h/d[1])*n.z,w=d[0]*k,h=d[1]*k;return{x:n.x+(n.w-w)*n.fx,y:n.y+(n.h-h)*n.fy,w,h}};
const seen=new Map,alpha=async src=>{if(seen.has(src))return seen.get(src);const i=new Image;i.src=src;let r=false;try{await i.decode();const v=document.createElement('canvas');v.width=64;v.height=64;const g=v.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0,64,64);const a=g.getImageData(0,0,64,64).data;let c=0;for(let q=3;q<a.length;q+=4)if(a[q]<200)c++;r=c>60}catch(e){}seen.set(src,r);return r};
EF.layers=async(c,o={})=>{const texts=[],pics=[],icons=[],data=[],I=names(c.C),srcs=new Set(EF.pics(c.C)),al={};for(const s of srcs)al[s]=await alpha(s);let seq=0,lastCut=-1;
 /* mode: b/w = photo stand-ins, u = everything under the last cut-out, x = photos gone */
 const walk=(ns,op,free,up=[])=>ns.map(n=>{const q=op*(n.op??1),here=free&&(!n.tf||n.ic)&&!n.mask&&!n.blend&&!n.blur;
  if(o.data&&(n.k==='chart'||n.dt)&&here){data.push({n,op:q});return null}
  if(n.kids&&!n.ic)return{...n,kids:walk(n.kids,q,here,[...up,n]).filter(Boolean)};
  if((n.k==='text'||n.k==='para')&&here&&!n.art&&q>=.35&&!n.st&&letters.test(words(n))&&n.z>=(n.fam==='en'?17:15)){texts.push({n,op:q,seq:seq++});return null}
  if(n.ic&&I.has(n.ic.n)){if(here&&q>=.5&&!n.art&&typeof n.ic.c==='string'){icons.push({...n.ic,op:q});return null}if(o.recipe)return null}
  if(n.k==='img'&&srcs.has(n.src)&&!(c.C.gimg===n.src)){if(q<.6||n.w*n.h<1200)return o.recipe?null:n;const p=place(n),i=pics.length,big={x:n.over?p.x:Math.max(p.x,n.x),y:n.over?p.y:Math.max(p.y,n.y)};big.r=n.over?p.x+p.w:Math.min(p.x+p.w,n.x+n.w);big.b=n.over?p.y+p.h:Math.min(p.y+p.h,n.y+n.h);pics.push({src:n.src,cut:al[n.src],img:p,box:[big.x,big.y,big.r-big.x,big.b-big.y],n,up,op:q});if(al[n.src])lastCut=i;return{...n,__p:i,__b:pics[i].box}}
  return n});
 const base=walk(c.kids,1,true).filter(Boolean);
 /* a photo that is tinted, glowing, or cut on a slant beside another photo is developed once, with that treatment in it */
 if(!o.recipe)for(const p of pics){const n=p.n,hit=pics.some(q=>q!==p&&p.up.some(u=>u.clip&&Array.isArray(u.clip[0]))&&q.box[0]<p.box[0]+p.box[2]-2&&p.box[0]<q.box[0]+q.box[2]-2&&q.box[1]<p.box[1]+p.box[3]-2&&p.box[1]<q.box[1]+q.box[3]-2),glow=p.cut&&n.sh;if(!n.gray&&!n.duo&&!hit&&!glow)continue;
  const e=glow?70:0,x=Math.max(0,Math.floor(p.box[0]-e)),y=Math.max(0,Math.floor(p.box[1]-e)),w=Math.min(c.W,Math.ceil(p.box[0]+p.box[2]+e))-x,h=Math.min(c.H,Math.ceil(p.box[1]+p.box[3]+e))-y;let t={...n,m:null};if(hit)for(const u of p.up.slice().reverse())if(u.clip)t={k:'g',clip:u.clip,rx:u.rx,kids:[t]};const b=await EF.rasterRaw(EF.svg(c,[t],{vb:[x,y,w,h],w,h}),w,h,1.25);p.bytes=await(async v=>new Uint8Array(await(await new Promise(r=>v.toBlob(r,'image/webp',.9))).arrayBuffer()))(b.v);p.box=[x,y,w,h];p.img={x,y,w,h}}
 const paint=col=>{const f=ns=>ns.map(n=>n.kids?{...n,kids:f(n.kids)}:n.__p!=null?{k:'poly',p:(([x,y,w,h])=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h]])(n.__b),f:col,box:n.__b,rx:n.rx,op:n.op,sh:pics[n.__p].cut?null:n.sh}:n);return f(base)};
 const under=()=>{let stop=false;const f=ns=>{const r=[];for(const n of ns){if(stop)break;if(n.kids)r.push({...n,kids:f(n.kids)});else if(n.__p!=null){if(n.__p===lastCut)stop=true}else r.push(n)}return r};return f(base)};
 const k=o.scale||1,W=Math.round(c.W*k),H=Math.round(c.H*k),px=async kids=>{const b=await EF.rasterRaw(EF.svg(c,kids),c.W,c.H,k);return b},plates=[];
 const out=async(v,t,q)=>new Uint8Array(await(await new Promise(r=>v.toBlob(r,t,q))).arrayBuffer());
 if(!pics.length)plates.push({role:'plate',at:'under',bytes:await out((await px(base)).v,'image/webp',o.q||.9)});
 else{const B=await px(paint('#000000')),Wh=await px(paint('#ffffff')),a=B.g.getImageData(0,0,W,H),b=Wh.g.getImageData(0,0,W,H),A=a.data,D=b.data;let any=0;for(let i=0;i<A.length;i+=4){let m=Math.max(D[i]-A[i],D[i+1]-A[i+1],D[i+2]-A[i+2]);if(m<=2)continue;any=1;if(m>=253){A[i]=A[i+1]=A[i+2]=A[i+3]=0;continue}const s=255/(255-m);A[i]=Math.min(255,A[i]*s);A[i+1]=Math.min(255,A[i+1]*s);A[i+2]=Math.min(255,A[i+2]*s);A[i+3]=255-m}B.g.putImageData(a,0,0);
  if(lastCut>=0)plates.push({role:'ground',at:'under',bytes:await out((await px(under())).v,'image/webp',o.q||.88)});plates.push({role:'plate',at:'over',bytes:await out(B.v,'image/webp',o.q||.9)})}
 return{W:c.W,H:c.H,plates,pics,icons,data,texts}};
/* raw canvas of an svg */
EF.rasterRaw=async(svg,w,h,k)=>{svg=await EF.embedFonts(svg);const u=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'})),i=new Image;await new Promise((r,j)=>{i.onload=r;i.onerror=()=>j(Error('그림 만들기 실패'));i.src=u});if(i.decode)await i.decode().catch(()=>{});const v=document.createElement('canvas');v.width=Math.round(w*k);v.height=Math.round(h*k);const g=v.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0,v.width,v.height);URL.revokeObjectURL(u);return{v,g}};
const FF={kr:"'Noto Sans KR',Arial,sans-serif",en:"Outfit,'Noto Sans KR',Arial,sans-serif",se:"'Noto Serif KR',Georgia,serif"},OFF={kr:.061,en:.02,se:.058};
const flatc=n=>{const s=n.g&&n.g.s;if(!s)return n.c;const v=s.filter(q=>(q[2]??1)>.3);return(v[Math.floor(v.length/2)]||s[0])[1]};
const run=(rs,n,wt)=>rs.map(r=>{const t=esc(r.t);if(!r.b)return t;const col=n.bc&&n.bc!==n.c?` style="color:${n.bc}"`:'';return r.w>wt||r.w>=700?`<b${col}>${t}</b>`:col?`<span${col}>${t}</span>`:t}).join('');
/* html of one page. src(kind,i) gives the address of each file */
EF.sheet=(L,o)=>{const S=[],src=o.src,st=(x,y,w,h,q='')=>`position:absolute;left:${f1(x)}px;top:${f1(y)}px;width:${f1(w)}px;height:${f1(h)}px;${q}`,full=`position:absolute;left:0;top:0;width:${L.W}px;height:${L.H}px`,deco=' alt="" data-alt="decorative"';
 L.plates.forEach((p,i)=>{if(p.at==='under')S.push(`<img src="${src('plate',i)}"${deco} style="${full}">`)});
 L.pics.forEach((p,i)=>{const [x,y,w,h]=p.box,a=o.alt?o.alt(p,i):'';let X=x,Y=y,W=w,H=h,fit='cover',crop='';const g=p.img;if(Math.abs(g.w-w)<2&&Math.abs(g.h-h)<2)fit='fill';else{const d=EF.dim[p.src]||[w,h],k=Math.max(w/d[0],h/d[1]),z=g.w/(d[0]*k),r=(W0,w0,off)=>W0-w0<1?50:Math.max(0,Math.min(100,off/(W0-w0)*100));crop=` data-crop="${Math.max(1,z).toFixed(3)} ${f1(r(g.w,w,x-g.x))}% ${f1(r(g.h,h,y-g.y))}%"`}S.push(`<img src="${src('pic',i)}" alt="${esc(a)}"${crop} style="${st(X,Y,W,H,`object-fit:${fit}${p.op<.99?`;opacity:${f1(p.op)}`:''}`)}">`)});
 L.plates.forEach((p,i)=>{if(p.at==='over')S.push(`<img src="${src('plate',i)}"${deco} style="${full}">`)});
 L.data.forEach(d=>{S.push(EF.svg(o.c,[d.op<1?{k:'g',op:d.op,kids:[strip(d.n)]}:strip(d.n)]).replace('<svg ',`<svg style="${full}" aria-label="${esc(o.label||'그래프')}" `))});
 L.icons.forEach(q=>S.push(`<svg viewBox="0 0 24 24" width="${f1(q.s)}" height="${f1(q.s)}" data-alt="decorative" style="${st(q.x,q.y,q.s,q.s)}"><g fill="${q.c}">${EF.icons[q.n]||''}</g></svg>`));
 const ti=String(o.c.C.title||'').replace(/[\s*]/g,'');let titled=false;const T=L.texts.concat(L.data.flatMap(d=>copy(d.n)));const hi=T.filter(t=>t.n.k==='text'&&t.n.z>=26&&ti&&words(t.n).replace(/\s/g,'')&&ti.startsWith(words(t.n).replace(/\s/g,''))).sort((a,b)=>b.n.z-a.n.z)[0];
 T.forEach(t=>{const n=t.n,z=Math.max(n.z,n.z<20?Math.min(20,n.z*1.12):n.z),one=n.k==='text',lh=one?1.4:n.lh,al={l:'left',c:'center',r:'right'}[n.a],wt=one?n.w:n.wt,sh=n.sh?(n.sh===1?[16,0,4,'#000',.45]:n.sh):null,col=flatc(n),tag=t===hi?'h1':'p';
  const w=one?Math.max(n.W*1.06+z*.3,Math.min(n.mw||0,n.W*1.5)):n.w+z*.5,x=n.a==='c'?n.x-w/2:n.a==='r'?n.x-w:n.x,h=one?z*lh:z*lh*n.lines.length,y=one?n.y-h/2-OFF[n.fam]*z:n.y-(OFF[n.fam])*z;
  S.push(`<${tag} style="${st(x,y,w,h,`margin:0;font-family:${FF[n.fam]};font-size:${f1(z)}px;font-weight:${wt};line-height:${lh};letter-spacing:${(n.ls*z).toFixed(2)}px;text-align:${al};color:${col};${one?'white-space:nowrap;':''}${t.op<.95?`opacity:${f1(t.op)};`:''}${sh?`text-shadow:${f1(sh[1])}px ${f1(sh[2])}px ${f1(Math.min(60,sh[0]))}px rgba(${EF.rgb(sh[3]).join(',')},${sh[4]});`:''}`)}">${one?run(n.runs,n,wt):n.lines.map(l=>run(l,n,wt)).join('<br>')}</${tag}>`)});
 return S.join('\n')};
const strip=n=>n.kids?{...n,m:null,kids:n.kids.filter(q=>!((q.k==='text'||q.k==='para')&&letters.test(words(q)))).map(strip)}:{...n,m:null},copy=(n,op=1)=>n.kids?n.kids.flatMap(q=>copy(q,op*(n.op??1))):(n.k==='text'||n.k==='para')&&letters.test(words(n))?[{n,op:op*(n.op??1)}]:[];
EF.sheetHead='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300..900&family=Noto+Serif+KR:wght@400..900&family=Outfit:wght@300..900&display=swap">';
})(EF);
