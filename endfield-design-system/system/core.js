/* Endfield system core: scene nodes -> SVG. The same nodes feed PowerPoint (pptx.js), PNG and web pages.
   Units are pixels of the chosen space. Geometry of every motif was read off the 4K broadcast (2026-12-29). */
(function(G){'use strict';
const EF=G.EF={looks:{},forms:{},icons:G.EFICONS||{},
 spaces:{wide:{n:'PPT, PC 화면',w:1920,h:1080,k:'wide',m:1},phone:{n:'모바일 화면',w:1080,h:1920,k:'tall',m:1.3},poster:{n:'포스터, 문서 표지',w:1240,h:1754,k:'tall',m:1.12},square:{n:'SNS 정사각',w:1080,h:1080,k:'tall',m:.98},banner:{n:'가로 배너',w:1920,h:640,k:'strip',m:.94}}};
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const f1=v=>Math.round(v*100)/100;
EF.rnd=s=>{let a=(s*2654435761)>>>0||7;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const FAM={kr:'"Noto Sans KR"',en:'Outfit, "Noto Sans KR"',se:'"Noto Serif KR", "Noto Sans KR"'};
let mc;const meas=(t,s,w,fam,ls)=>{if(!mc)mc=document.createElement('canvas').getContext('2d');mc.font=`${w} 100px ${FAM[fam]}`;return(mc.measureText(t).width/100+ls*[...t].length)*s};
EF.measure=meas;
const isLat=t=>!/[\u1100-\u11ff\u3000-\u9fff\uac00-\ud7af]/.test(t);
/* ---------- context ---------- */
class Ctx{
 constructor(o){Object.assign(this,o);this.kids=[];this.stack=[this.kids];this.R=EF.rnd(o.seed||11);this.warn=[]}
 push(n){this.stack[this.stack.length-1].push(n);return n}
 g(o,fn){const n={k:'g',...o,kids:[]};this.push(n);this.stack.push(n.kids);fn();this.stack.pop();return n}
 /* flat pieces: native shapes in PowerPoint */
 rect(x,y,w,h,f,o={}){if(w>0&&h>0)this.push({k:'poly',p:[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,rx:o.r,...o,box:[x,y,w,h]});return this}
 poly(p,f,o={}){this.push({k:'poly',p,f,...o});return this}
 line(p,st,sw=2,o={}){this.push({k:'line',p,st,sw,...o});return this}
 dot(x,y,r,f,o={}){this.push({k:'dot',x,y,r,f,...o});return this}
 path(d,f,o={}){this.push({k:'path',d,f,...o});return this}
 raw(svg,o={}){this.push({k:'raw',svg,...o});return this}
 /* text: y is the optical middle of the line. o: w weight, c colour, ls em tracking, a l|c|r, g gradient, sh shadow, mw max width, fam, art (decor, not live) */
 fm(f){return f==='kr'&&this.L&&this.L.serif?'se':f}
 t(x,y,s,z,o={}){s=String(s==null?'':s);if(!s)return 0;const fam=this.fm(o.fam||(isLat(s)&&!o.kr?'en':'kr')),w=o.w||700,ls=o.ls==null?(fam==='en'?-.03:-.05):o.ls,runs=runsOf(s,w,o);let W=runs.reduce((a,r)=>a+meas(r.t,z,r.w,fam,ls),0);if(o.mw&&W>o.mw){const k=o.mw/W;if(k<.62)this.warn.push('길이 초과: '+s.slice(0,18));z*=k;W=o.mw}this.push({k:'text',x,y,z,W,runs,fam,ls,c:'#fff',a:'l',...o,w});return W}
 /* paragraph: y is the top. wraps to width w. returns height */
 p(x,y,s,z,w,o={}){s=String(s==null?'':s);if(!s)return 0;const lh=o.lh||1.42,fam=this.fm(o.fam||(isLat(s)?'en':'kr')),wt=o.w||500,ls=o.ls==null?-.025:o.ls,out=[];
  for(const para of s.split('\n')){let cur='';for(const word of para.split(' ')){const n=cur?cur+' '+word:word;if(cur&&meas(n.replace(/\*/g,''),z,wt,fam,ls)>w){out.push(cur);cur=word}else cur=n}out.push(cur)}
  let bold=false;const fixed=out.map(l=>{let q=(bold?'*':'')+l;const n=(l.match(/\*/g)||[]).length;if(n%2)bold=!bold;return bold?q+'*':q});
  const max=o.max||99;if(fixed.length>max){fixed.length=max;this.warn.push('본문 줄 수 초과: '+s.slice(0,16))}
  this.push({k:'para',x,y,z,w,lh,fam,ls,c:'#fff',a:'l',...o,w,wt,lines:fixed.map(l=>runsOf(l,wt,o))});return fixed.length*z*lh}
 lines(s,z,w,o={}){const n=this.stack[this.stack.length-1].length,h=this.p(0,0,s,z,w,o);this.stack[this.stack.length-1].length=n;return h}
 /* picture, cropped to its box. no source -> a drawn slot, never an empty grey box */
 img(src,x,y,w,h,o={}){if(!src){this.slot(x,y,w,h,o);return this}this.push({k:'img',...o,src:typeof src==='string'?src:src.src,x,y,w,h,fx:o.fx??src.fx??.5,fy:o.fy??src.fy??.4,z:src.z||o.z||1});return this}
 /* a card without a picture is never left blank: its own icon or number returns as a large cropped print */
 print(x,y,w,h,it,i,col,op=.1){if(it.img||w>h*1.35)return;const s=Math.min(w*.86,h*.62);this.g({clip:[x,y,w,h],op,art:1},()=>{if(it.icon&&EF.icons[it.icon])this.icon(it.icon,x+w-s*.8,y+h-s*.82,s,col);else this.word(x+w-s*.92,y+h-s*.3,String(i+1).padStart(2,'0'),s*.95,col)})}
 slot(x,y,w,h,o={}){if(o.quiet)return;const c=o.ink||this.T.a,s=Math.min(w,h);this.g({clip:[x,y,w,h],n:'그림 자리'},()=>{this.rect(x,y,w,h,o.base||{a:90,s:[[0,'#8b8f96'],[1,'#d9dce0']]});this.arcs(x+w*.72,y+h*1.05,s*.1,Math.max(w,h)*1.2,s*.035,'#fff',.28);this.word(x-s*.04,y+h*.2,this.C.word||'IMAGE',s*.5,'#fff',{op:.32});this.xs(x+s*.08,y+h-s*.2,s*.1,3,1,'#fff',.8);this.rect(x,y+h-s*.03,w,s*.03,c)})}
}
const runsOf=(s,w,o)=>String(s).split('*').map((t,i)=>({t,w:i%2?(o.bw||Math.min(900,w+200)):w,b:i%2})).filter(r=>r.t);
EF.Ctx=Ctx;
/* ---------- motifs: exact outlines ---------- */
const P=Ctx.prototype;
/* arrow letter: three bars, 372 x 361 units in the source */
const KP=[[[270,10],[372,10],[372,361],[10,361],[10,262],[270,262]],[[77,0],[270,190],[199,262],[0,73]]];
P.K=function(x,y,h,c,o={}){const k=h/361;for(const q of KP)this.poly(q.map(([a,b])=>[x+a*k,y+b*k]),c,o);return h*372/361};
/* open ring with the notch and the loose corner */
P.O=function(x,y,h,c,o={}){const k=h/152,r=78*k,cx=x+80*k,cy=y+76*k,i=40*k,n=v=>f1(v);
 this.path(`M${n(cx+r)} ${n(cy)}A${n(r)} ${n(r)} 0 1 0 ${n(cx)} ${n(cy+r)}V${n(cy+i)}A${n(i)} ${n(i)} 0 0 1 ${n(cx-i*.94)} ${n(cy-i*.36)}L${n(cx-47*k)} ${n(cy-17*k)}L${n(cx-16*k)} ${n(cy-48*k)}L${n(cx-8*k)} ${n(cy-39*k)}A${n(i)} ${n(i)} 0 0 1 ${n(cx+i)} ${n(cy)}Z`,c,o);
 this.poly([[cx+r,cy+r*.5],[cx+r,cy+r],[cx+r*.5,cy+r]],c,o);return 158*k};
P.KKO=function(x,y,h,c,o={}){const p=h*420/361;this.K(x,y,h,c,o);if(o.n!==1)this.K(x+p,y,h,c,o);this.O(x+(o.n===1?p:2*p)-h*.02,y-h*.06,h*1.06,c,o);return(o.n===1?p:2*p)+h*1.1};
/* four-stroke cross in a 225 cell */
const XP=[[0,0],[26,0],[105,79],[105,104],[79,104],[0,25]];
P.X=function(x,y,s,c,o={}){const k=s/225;for(const [a,b] of [[0,0],[1,0],[0,1],[1,1]])this.poly(XP.map(([u,v])=>[x+(a?225-u:u)*k,y+(b?225-v:v)*k]),c,o)};
P.xs=function(x,y,s,nx,ny,c,op=1,o={}){const k=s/225,d=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)for(const [a,b] of [[0,0],[1,0],[0,1],[1,1]])d.push('M'+XP.map(([u,v])=>f1(x+i*s*1.11+(a?225-u:u)*k)+' '+f1(y+j*s*1.11+(b?225-v:v)*k)).join('L')+'Z');this.path(d.join(''),c,{op,...o})};
/* corner triangles; dir tr|br|tl|bl = where the right angle sits */
P.tri=function(x,y,s,c,dir='tr',o={}){const q={tr:[[0,0],[1,0],[1,1]],br:[[1,0],[1,1],[0,1]],tl:[[0,0],[1,0],[0,1]],bl:[[0,0],[1,1],[0,1]]}[dir];this.poly(q.map(([a,b])=>[x+a*s,y+b*s]),c,o)};
P.tris=function(x,y,s,nx,ny,c,dir='tr',op=1){const q={tr:[[0,0],[1,0],[1,1]],br:[[1,0],[1,1],[0,1]],tl:[[0,0],[1,0],[0,1]],bl:[[0,0],[1,1],[0,1]]}[dir],d=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)d.push('M'+q.map(([a,b])=>f1(x+(i+a)*s)+' '+f1(y+(j+b)*s)).join('L')+'Z');this.path(d.join(''),c,{op})};
/* the block that hangs off a title plate: 3 triangles, then triangle + two crosses */
P.hang=function(x,y,s,c,o={}){this.tris(x,y,s,3,1,c,'tr');this.tri(x,y+s,s,c,'tr');this.X(x+s*1.1,y+s*1.04,s*.9,c);this.X(x+s*2.1,y+s*1.04,s*.9,c)};
/* registration strip: [colour, share] pairs, optional triangles inside a blue part */
P.strip=function(x,y,w,h,seg,o={}){const T=seg.reduce((a,s)=>a+s[1],0);let q=x;for(const [c,s,t] of seg){const W=w*s/T;if(c)this.rect(q,y,W,h,c);if(t)this.tris(q+W-h*2,y,h,2,1,t,'br');q+=W}};
P.bars=function(x,y,w,h,c,op=1,seed=3){const r=EF.rnd(seed),d=[];let q=0;while(q<w){const a=h*(.05+r()*.32);if(q+a>w)break;d.push(`M${f1(x+q)} ${f1(y)}h${f1(a)}v${f1(h)}h${f1(-a)}z`);q+=a+h*(.05+r()*.16)}this.path(d.join(''),c,{op})};
P.dots=function(x,y,nx,ny,g,s,c,op=1,o={}){const d=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){if(o.skip&&o.skip(i,j))continue;const X=f1(x+i*g),Y=f1(y+j*g);d.push(o.round?`M${f1(X-s/2)} ${Y}a${f1(s/2)} ${f1(s/2)} 0 1 0 ${s} 0a${f1(s/2)} ${f1(s/2)} 0 1 0 ${-s} 0`:`M${X} ${Y}h${s}v${s}h${-s}z`)}this.path(d.join(''),c,{op})};
P.plus=function(x,y,nx,ny,g,s,c,op=1){const d=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const X=f1(x+i*g),Y=f1(y+j*g);d.push(`M${f1(X-s)} ${Y}h${2*s}M${X} ${f1(Y-s)}v${2*s}`)}this.path(d.join(''),null,{st:c,sw:Math.max(1.5,s*.28),op})};
P.hatch=function(x,y,w,h,g,t,c,op=1,o={}){this.raw(`<rect x="${f1(x)}" y="${f1(y)}" width="${f1(w)}" height="${f1(h)}" fill="url(#PAT)"/>`,{pat:{id:'h',g,t,c,a:o.a??45},op,box:[x,y,w,h]})};
/* concentric hairlines: the interference ground used on every bright sheet */
P.arcs=function(cx,cy,r0,r1,gap,c,op=.2,o={}){const d=[];for(let r=r0;r<r1;r+=gap)d.push(`M${f1(cx-r)} ${f1(cy)}a${f1(r)} ${f1(r)} 0 1 0 ${f1(2*r)} 0a${f1(r)} ${f1(r)} 0 1 0 ${f1(-2*r)} 0`);this.path(d.join(''),null,{st:c,sw:o.sw||Math.max(1.3,gap*.17),op})};
P.pix=function(x,y,s,cells,c,o={}){for(const [i,j,a] of cells)this.rect(x+i*s*(o.g||1),y+j*s*(o.g||1),s,s,c,{op:a??o.op??1})};
P.halftone=function(x,y,w,h,g,c,op=1,o={}){const d=[],a=(o.a||0)*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a);for(let j=0,Y=y;Y<y+h;Y+=g*.5,j++)for(let X=x+(j%2)*g/2;X<x+w;X+=g){const u=(X-x)/w-.5,v=(Y-y)/h-.5,t=Math.min(1,Math.max(0,.5+(u*ca+v*sa)*1.1)),r=g*.5*(o.max||.72)*(o.inv?1-t:t);if(r>g*.05)d.push(`M${f1(X-r)} ${f1(Y)}a${f1(r)} ${f1(r)} 0 1 0 ${f1(2*r)} 0a${f1(r)} ${f1(r)} 0 1 0 ${f1(-2*r)} 0`)}this.path(d.join(''),c,{op})};
P.grain=function(x,y,w,h,op=.25,o={}){this.raw(`<rect x="${f1(x)}" y="${f1(y)}" width="${f1(w)}" height="${f1(h)}" filter="url(#GRAIN)"/>`,{grain:{f:o.f||.9,c:o.c||(o.light?1:0),s:o.seed||3},op,blend:o.blend||'overlay'})};
/* contour lines from value noise, joined and rounded */
P.topo=function(x,y,w,h,o={}){const r=EF.rnd(o.seed||5),n=o.n||5,gx=Math.round(o.res||56),gy=Math.max(4,Math.round(gx*h/w)),L=o.lv||7,N=n+3,M=Math.ceil(n*h/w)+3,V=Array.from({length:N*M},()=>r()),sm=t=>t*t*(3-2*t),at=(i,j)=>{const u=i/gx*n,v=j/gx*n,a=Math.floor(u),b=Math.floor(v),p=sm(u-a),q=sm(v-b),z=(k,l)=>V[(l%M)*N+k%N];return(z(a,b)*(1-p)+z(a+1,b)*p)*(1-q)+(z(a,b+1)*(1-p)+z(a+1,b+1)*p)*q},F=[];for(let j=0;j<=gy;j++)for(let i=0;i<=gx;i++)F.push(at(i,j)+.12*at(i*2.3+9,j*2.3+4));
 const d=[];for(let l=1;l<=L;l++){const T=.12+.9*l/(L+1),E=new Map(),add=(a,b)=>{(E.get(a)||E.set(a,[]).get(a)).push(b);(E.get(b)||E.set(b,[]).get(b)).push(a)},pt={};
  const ed=(i,j,hz)=>{const a=F[j*(gx+1)+i],b=hz?F[j*(gx+1)+i+1]:F[(j+1)*(gx+1)+i],t=(T-a)/(b-a||1e-9),k=(hz?'h':'v')+i+','+j;pt[k]=[x+(i+(hz?t:0))/gx*w,y+(j+(hz?0:t))/gy*h];return k};
  for(let j=0;j<gy;j++)for(let i=0;i<gx;i++){const a=F[j*(gx+1)+i]>T,b=F[j*(gx+1)+i+1]>T,e=F[(j+1)*(gx+1)+i+1]>T,f=F[(j+1)*(gx+1)+i]>T,q=[];if(a!==b)q.push(ed(i,j,1));if(b!==e)q.push(ed(i+1,j,0));if(e!==f)q.push(ed(i,j+1,1));if(f!==a)q.push(ed(i,j,0));if(q.length>=2)add(q[0],q[1]);if(q.length===4)add(q[2],q[3])}
  const seen=new Set();for(const s of [...[...E.keys()].filter(k=>E.get(k).length===1),...E.keys()]){if(seen.has(s))continue;const ch=[s];seen.add(s);let cur=s,nx;while(nx=E.get(cur).find(k=>!seen.has(k))){ch.push(nx);seen.add(nx);cur=nx}if(ch.length<6)continue;const q=ch.map(k=>pt[k]);let z=`M${f1(q[0][0])} ${f1(q[0][1])}`;for(let i=1;i<q.length-1;i++)z+=`Q${f1(q[i][0])} ${f1(q[i][1])} ${f1((q[i][0]+q[i+1][0])/2)} ${f1((q[i][1]+q[i+1][1])/2)}`;if(E.get(cur).includes(s)&&ch.length>8)z+='Z';d.push(z)}}
 this.path(d.join(''),null,{st:o.c||'#fff',sw:o.sw||2.4,op:o.op??.3})};
/* giant latin word; always decoration */
P.word=function(x,y,s,z,c,o={}){const W=meas(String(s),z,o.w||800,'en',o.ls??-.045);this.push({k:'text',x,y,z,W,runs:[{t:String(s),w:o.w||800}],fam:'en',ls:o.ls??-.045,c,a:'l',w:800,art:1,...o});return W};
P.spaced=function(x,y,s,z,c,o={}){return this.t(x,y,String(s).toUpperCase(),z,{fam:'en',w:600,ls:o.ls??.62,c,...o})};
/* nonsense small print, built from the same slashes, bars and boxes as the source */
P.micro=function(x,y,w,c,op=.7,o={}){const r=EF.rnd(o.seed||9),d=[],s=o.s||7,rows=o.rows||3;for(let j=0;j<rows;j++){let q=x;const e=x+w*(.55+.45*r());while(q<e){if(r()<.12){q+=s*2.4;continue}d.push(`M${f1(q)} ${f1(y+j*s*2+s)}l${f1(s*.62)} ${-s}`);q+=s*.95}}this.path(d.join(''),null,{st:c,sw:s*.26,op})};
P.shots=function(x,y,c,op=.8,s=9){this.path(`M${x} ${y}h${s}v${s}h${-s}zM${x+s*1.5+1} ${y+1}h${s-2}v${s-2}h${-(s-2)}zM${x+s*3} ${y}h${s}v${s}h${-s}z`,c,{op,rule:1});this.path(`M${x-s*4} ${y+s*1.9}h${s*2.4}M${x-s} ${y+s*1.9}h${s*5}M${x-s*4} ${y+s*2.7}h${s*4.6}M${x+s*1.4} ${y+s*2.7}h${s*2.6}`,null,{st:c,sw:s*.28,op})};
/* six-star blade, three quads around a centre */
P.star=function(x,y,s,c='#fff',o={}){const B=[[[.52,.02],[.80,-.14],[.80,.36],[.52,.52]],[[.46,.62],[.02,.62],[.36,.40],[.52,.40]],[[.56,.60],[.98,.84],[.98,1.0],[.38,.74]]];
 this.poly([[.40,.20],[.80,-.02],[.80,.42],[.62,.52],[.58,.30]].map(([a,b])=>[x+a*s,y+b*s]),c,{op:.72});this.poly([[.40,.24],[.56,.32],[.56,.54],[.34,.66],[.20,.60],[.40,.48]].map(([a,b])=>[x+a*s,y+b*s]),c);this.poly([[0,.58],[.36,.38],[.36,.48],[.18,.58],[.32,.68]].map(([a,b])=>[x+a*s,y+b*s]),c,{op:.72});this.poly([[.60,.58],[.96,.76],[.96,1.0],[.30,.78],[.50,.66]].map(([a,b])=>[x+a*s,y+b*s]),c,{op:.86});this.poly([[.62,.40],[.80,.50],[.96,.44],[.96,.70],[.62,.54]].map(([a,b])=>[x+a*s,y+b*s]),c)};
P.stars=function(x,y,n,s,c='#fff',o={}){for(let i=0;i<n;i++)this.star(x+i*s*(o.p||1.02),y,s,c);return n*s*(o.p||1.02)};
P.chev=function(x,y,s,c,o={}){const t=s*.34;for(let i=0;i<(o.n||2);i++){const X=x+i*s*.72;this.poly([[X,y],[X+s*.62,y+s/2],[X,y+s],[X,y+s-t*1.1],[X+s*.62-t*1.25+t*.4,y+s/2],[X,y+t*1.1]],c)}};
P.brk=function(x,y,w,h,c,o={}){const l=o.l||h*.18,t=o.t||3;for(const [X,d] of [[x,1],[x+w,-1]]){if(o.side&&o.side!==d)continue;this.line([[X+d*l,y],[X,y],[X,y+h],[X+d*l,y+h]],c,t)}};
P.corners=function(x,y,w,h,l,t,c,o={}){for(const [a,b] of [[0,0],[1,0],[0,1],[1,1]]){const X=x+a*w,Y=y+b*h,i=a?-1:1,j=b?-1:1;if(o.out)this.path(`M${f1(X-i*l)} ${f1(Y)}h${f1(i*l)}v${f1(-j*l)}`,null,{st:c,sw:t,op:o.op||1});else this.line([[X+i*l,Y],[X,Y],[X,Y+j*l]],c,t)}};
P.icon=function(n,x,y,s,c,o={}){const d=EF.icons[n];if(!d){this.X(x+s*.15,y+s*.15,s*.7,c);return}this.raw(`<g transform="translate(${f1(x)} ${f1(y)}) scale(${f1(s/24*1000)/1000})" fill="${c.s?'#FILL':c}">${d}</g>`,{...o,gf:c.s?c:null})};
P.diamond=function(x,y,s,c,o={}){this.path(`M${f1(x)} ${f1(y-s)}L${f1(x+s)} ${f1(y)}L${f1(x)} ${f1(y+s)}L${f1(x-s)} ${f1(y)}ZM${f1(x)} ${f1(y-s*.42)}L${f1(x-s*.42)} ${f1(y)}L${f1(x)} ${f1(y+s*.42)}L${f1(x+s*.42)} ${f1(y)}Z`,c,o)};
P.confetti=function(n,cols,o={}){const r=this.R;for(let i=0;i<n;i++){const x=r()*this.W,y=r()*this.H*(o.h||1),a=r()*Math.PI,l=(18+r()*16)*(o.s||1),t=l*.42,c=Math.cos(a),s=Math.sin(a);if(o.skip&&o.skip(x,y))continue;this.poly([[0,0],[l,0],[l,t],[0,t]].map(([u,v])=>[x+u*c-v*s,y+u*s+v*c]),cols[i%cols.length],{op:.9})}};
P.pill=function(x,y,w,h,f,o={}){this.rect(x,y,w,h,f,{r:h/2,...o})};
/* ---------- colour ---------- */
const H=c=>{c=c.replace('#','');if(c.length===3)c=[...c].map(q=>q+q).join('');return[0,2,4].map(i=>parseInt(c.slice(i,i+2),16))};EF.rgb=H;
EF.mix=(a,b,t)=>{a=H(a);b=H(b);return'#'+a.map((v,i)=>Math.round(v+(b[i]-v)*t).toString(16).padStart(2,'0')).join('')};
EF.lum=c=>{const v=H(c).map(q=>{q/=255;return q<=.03928?q/12.92:((q+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
EF.ink=c=>EF.lum(c)>.32?'#141414':'#ffffff';
EF.fade=(c,a=0,o={})=>({a,s:[[0,c,o.from??1],[o.hold??.45,c,o.from??1],[1,c,o.to??0]]});
/* ---------- SVG ---------- */
let uid=0;
function svg(c,kids,o={}){const defs=[],S=[],pre='e'+(uid++)+'_';let n=0;const id=()=>pre+(n++);
 const paint=f=>{if(!f)return'none';if(typeof f==='string')return f;const i=id(),st=f.s.map(([p,c,a=1])=>`<stop offset="${p}" stop-color="${c}"${a<1?` stop-opacity="${a}"`:''}/>`).join('');if(f.r)defs.push(`<radialGradient id="${i}" cx="${f.cx??.5}" cy="${f.cy??.5}" r="${f.r}">${st}</radialGradient>`);else{const a=(f.a||0)*Math.PI/180,x=Math.cos(a)/2,y=Math.sin(a)/2;defs.push(`<linearGradient id="${i}" x1="${f1(.5-x)}" y1="${f1(.5-y)}" x2="${f1(.5+x)}" y2="${f1(.5+y)}">${st}</linearGradient>`)}return`url(#${i})`};
 const sh=v=>{if(!v)return'';const [b,dx,dy,col,a]=v===1?[16,0,4,'#000',.45]:v,i=id();defs.push(`<filter id="${i}" x="-40%" y="-60%" width="180%" height="220%"><feDropShadow dx="${dx}" dy="${dy}" stdDeviation="${b/2}" flood-color="${col}" flood-opacity="${a}"/></filter>`);return` filter="url(#${i})"`};
 const at=n=>(n.op!=null&&n.op<1?` opacity="${n.op}"`:'')+(n.blend?` style="mix-blend-mode:${n.blend}"`:'')+(n.m?` class="m-${n.m}"`:'')+(n.d!=null?` data-d="${n.d}"`:'');
 const tx=(runs,n)=>runs.map(r=>`<tspan font-weight="${r.w}"${r.b&&n.bc?` fill="${n.bc}"`:''}>${esc(r.t)}</tspan>`).join('');
 const one=n=>{switch(n.k){
 case'poly':{const a=`fill="${paint(n.f)}"${n.st?` stroke="${n.st}" stroke-width="${n.sw||2}"`:''}${at(n)}${sh(n.sh)}`;S.push(n.rx&&n.box?`<rect x="${f1(n.box[0])}" y="${f1(n.box[1])}" width="${f1(n.box[2])}" height="${f1(n.box[3])}" rx="${f1(n.rx)}" ${a}/>`:`<polygon points="${n.p.map(q=>f1(q[0])+','+f1(q[1])).join(' ')}" ${a}/>`);break}
 case'line':S.push(`<polyline points="${n.p.map(q=>f1(q[0])+','+f1(q[1])).join(' ')}" fill="none" stroke="${paint(n.st)}" stroke-width="${f1(n.sw)}"${n.dash?` stroke-dasharray="${n.dash}"`:''}${at(n)}/>`);break;
 case'dot':S.push(`<circle cx="${f1(n.x)}" cy="${f1(n.y)}" r="${f1(n.r)}" fill="${paint(n.f)}"${n.st?` stroke="${n.st}" stroke-width="${n.sw||2}"`:''}${at(n)}${sh(n.sh)}/>`);break;
 case'path':S.push(`<path d="${n.d}" fill="${paint(n.f)}"${n.rule?' fill-rule="evenodd"':' fill-rule="evenodd"'}${n.st?` stroke="${n.st}" stroke-width="${f1(n.sw||2)}"`:''}${at(n)}${sh(n.sh)}/>`);break;
 case'raw':{let s=n.svg;if(n.gf)s=s.replace('#FILL',paint(n.gf));if(n.pat){const i=id(),q=n.pat;defs.push(`<pattern id="${i}" width="${q.g}" height="${q.g}" patternUnits="userSpaceOnUse" patternTransform="rotate(${q.a})"><rect width="${q.t}" height="${q.g}" fill="${q.c}"/></pattern>`);s=s.replace('#PAT','#'+i)}if(n.grain){const i=id(),q=n.grain;defs.push(`<filter id="${i}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="${q.f}" numOctaves="2" seed="${q.s}"/><feColorMatrix values="0 0 0 0 ${q.c} 0 0 0 0 ${q.c} 0 0 0 0 ${q.c} 2.4 0 0 0 -.85"/></filter>`);s=s.replace('#GRAIN','#'+i)}S.push(`<g${at(n)}>${s}</g>`);break}
 case'text':{const base=n.y+n.z*(n.fam==='en'?.35:.375),an={l:'start',c:'middle',r:'end'}[n.a],off=n.a==='r'?n.ls*n.z:n.a==='c'?n.ls*n.z/2:0;S.push(`<text x="${f1(n.x+off)}" y="${f1(base)}" font-family='${FAM[n.fam]}' font-size="${f1(n.z)}" letter-spacing="${f1(n.ls*n.z)}" text-anchor="${an}" fill="${n.g?tg(n):n.c}"${n.st?` stroke="${n.st}" stroke-width="${n.sw||2}" fill-opacity="${n.fo??0}"`:''}${n.tf?` transform="${n.tf}"`:''}${at(n)}${sh(n.sh)}>${tx(n.runs,n)}</text>`);break}
 case'para':{const an={l:'start',c:'middle',r:'end'}[n.a];n.lines.forEach((l,i)=>S.push(`<text x="${f1(n.x)}" y="${f1(n.y+n.z*n.lh*(i+.5)+n.z*.375)}" font-family='${FAM[n.fam]}' font-size="${f1(n.z)}" letter-spacing="${f1(n.ls*n.z)}" text-anchor="${an}" fill="${n.c}"${at(n)}${sh(n.sh)}>${tx(l,n)}</text>`));break}
 case'img':{const i=id();defs.push(`<clipPath id="${i}"><rect x="${f1(n.x)}" y="${f1(n.y)}" width="${f1(n.w)}" height="${f1(n.h)}" rx="${n.rx||0}"/></clipPath>`);const d=EF.dim[n.src]||[16,9],k=(n.fit==='contain'?Math.min:Math.max)(n.w/d[0],n.h/d[1])*n.z,w=d[0]*k,h=d[1]*k,X=n.x+(n.w-w)*n.fx,Y=n.y+(n.h-h)*n.fy;let fl='';if(n.gray||n.duo){const q=id();if(n.duo){const [a,b]=n.duo.map(H);defs.push(`<filter id="${q}"><feColorMatrix values=".33 .5 .17 0 0 .33 .5 .17 0 0 .33 .5 .17 0 0 0 0 0 1 0"/><feComponentTransfer><feFuncR type="table" tableValues="${a[0]/255} ${b[0]/255}"/><feFuncG type="table" tableValues="${a[1]/255} ${b[1]/255}"/><feFuncB type="table" tableValues="${a[2]/255} ${b[2]/255}"/></feComponentTransfer></filter>`)}else defs.push(`<filter id="${q}"><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="linear" slope="1.25" intercept="-.08"/><feFuncG type="linear" slope="1.25" intercept="-.08"/><feFuncB type="linear" slope="1.25" intercept="-.08"/></feComponentTransfer></filter>`);fl=` filter="url(#${q})"`}const im=`<image href="${n.src}" x="${f1(X)}" y="${f1(Y)}" width="${f1(w)}" height="${f1(h)}" preserveAspectRatio="none"${fl}/>`;S.push(n.over?`<g${at(n)}${sh(n.sh)}>${im}</g>`:`<g${at(n)}${sh(n.sh)}><g clip-path="url(#${i})">${im}</g></g>`);break}
 case'chart':case'g':{let a=at(n),b='';if(n.clip){const i=id();defs.push(`<clipPath id="${i}">${Array.isArray(n.clip[0])?`<polygon points="${n.clip.map(q=>q.join(',')).join(' ')}"/>`:`<rect x="${n.clip[0]}" y="${n.clip[1]}" width="${n.clip[2]}" height="${n.clip[3]}" rx="${n.rx||0}"/>`}</clipPath>`);b+=` clip-path="url(#${i})"`}if(n.mask){const i=id(),[x,y,w,h]=n.mbox||[0,0,c.W,c.H];const p=paint({...n.mask,s:n.mask.s.map(([q,v])=>[q,'#fff',v])});defs.push(`<mask id="${i}" maskUnits="userSpaceOnUse" x="${x}" y="${y}" width="${w}" height="${h}"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${p}"/></mask>`);b+=` mask="url(#${i})"`}if(n.blur){const i=id();defs.push(`<filter id="${i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${n.blur}"/></filter>`);b+=` filter="url(#${i})"`}if(n.tf)b+=` transform="${n.tf}"`;if(n.sh)b+=sh(n.sh);S.push(`<g${a}${b}>`);n.kids.forEach(one);S.push('</g>');break}}};
 const tg=n=>{const q=n.g;return paint(q)};
 kids.forEach(one);return`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${(o.vb||[0,0,c.W,c.H]).join(' ')}" width="${o.w||c.W}" height="${o.h||c.H}"${o.attr||''}>${o.css?`<style>${o.css}</style>`:''}<defs>${defs.join('')}</defs>${S.join('')}</svg>`}
EF.svg=svg;
/* layout check: live copy outside the page, squeezed, or on top of other live copy */
EF.check=c=>{const B=[],out=[...c.warn],walk=(k,art,off)=>k.forEach(n=>{if(n.art||n.op!=null&&n.op<.35)return;if(n.kids)return walk(n.kids,art,off||!!n.tf);if(off)return;if(n.k==='text'&&!n.tf){const x=n.a==='c'?n.x-n.W/2:n.a==='r'?n.x-n.W:n.x;if(!/[가-힣A-Za-z0-9]/.test(n.runs.map(r=>r.t).join('')))return;B.push([x,n.y-n.z*.42,n.W,n.z*.84,n.runs.map(r=>r.t).join(''),n.z])}else if(n.k==='para')n.lines.forEach((l,i)=>{const w=l.reduce((a,r)=>a+meas(r.t,n.z,r.w,n.fam,n.ls),0),x=n.a==='c'?n.x-w/2:n.a==='r'?n.x-w:n.x;B.push([x,n.y+n.z*n.lh*(i+.5)-n.z*.42,w,n.z*.84,l.map(r=>r.t).join(''),n.z])})});walk(c.kids);
 for(const b of B){if(b[0]<-4||b[1]<-4||b[0]+b[2]>c.W+4||b[1]+b[3]>c.H+4)out.push('화면 밖: '+b[4].slice(0,16));}
 for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const a=B[i],b=B[j],w=Math.min(a[0]+a[2],b[0]+b[2])-Math.max(a[0],b[0]),h=Math.min(a[1]+a[3],b[1]+b[3])-Math.max(a[1],b[1]);if(w>0&&h>0&&w*h>.18*Math.min(a[2]*a[3],b[2]*b[3]))out.push('겹침: '+a[4].slice(0,12)+' / '+b[4].slice(0,12))}return[...new Set(out)]};EF.dim={};
EF.load=async srcs=>{await Promise.all([...new Set(srcs.filter(Boolean).map(s=>typeof s==='string'?s:s.src))].filter(s=>!EF.dim[s]).map(s=>new Promise(r=>{const i=new Image;i.onload=()=>{EF.dim[s]=[i.naturalWidth,i.naturalHeight];r()};i.onerror=()=>r();i.src=s})))};
EF.pics=C=>[C.img,...(C.items||[]).map(i=>i.img),...(C.groups||[]).flatMap(g=>[g.img,...(g.items||[]).map(i=>i.img)])].map(v=>v&&typeof v==='object'?v.src:v).filter(Boolean);
/* ---------- readable ink ----------
   The broadcast never sets copy that sinks into its ground. After a page is composed, every live line looks at what lies
   behind it (plates, gradients, masks) and falls back to black or white when its own colour is too close. */
const at2=(f,b,x,y)=>{if(!f)return[0,0,0,0];if(typeof f==='string')return f[0]==='#'?[...H(f),1]:[0,0,0,0];const u=(x-b[0])/(b[2]||1),v=(y-b[1])/(b[3]||1);let t;if(f.r)t=Math.hypot(u-(f.cx??.5),v-(f.cy??.5))/f.r;else{const a=(f.a||0)*Math.PI/180;t=(u-.5)*Math.cos(a)+(v-.5)*Math.sin(a)+.5}const st=f.s;t=Math.max(st[0][0],Math.min(st[st.length-1][0],t));let i=1;while(i<st.length-1&&st[i][0]<t)i++;const p=st[i-1],q=st[i]||p,k=q[0]>p[0]?(t-p[0])/(q[0]-p[0]):0,A=H(p[1][0]==='#'?p[1]:'#ffffff'),B=H(q[1][0]==='#'?q[1]:'#ffffff');return[...A.map((v,j)=>v+(B[j]-v)*k),(p[2]??1)+((q[2]??1)-(p[2]??1))*k]};
const inside=(p,x,y)=>{let r=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const [a,b]=p[i],[c,d]=p[j];if(b>y!==d>y&&x<(c-a)*(y-b)/(d-b)+a)r=!r}return r};
const L3=v=>{const q=v.map(z=>{z/=255;return z<=.03928?z/12.92:((z+.055)/1.055)**2.4});return .2126*q[0]+.7152*q[1]+.0722*q[2]},ratio=(a,b)=>(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
EF.readable=c=>{const Z=[];const go=(ks,cx)=>ks.forEach(n=>{const op=cx.op*(n.op??1);if(n.blend||n.tf&&n.kids&&!/^rotate\(-?[01]?\.?\d* /.test(n.tf))return;if(n.kids){let clip=cx.clip;if(n.clip)clip=[...clip,Array.isArray(n.clip[0])?n.clip:[[n.clip[0],n.clip[1]],[n.clip[0]+n.clip[2],n.clip[1]],[n.clip[0]+n.clip[2],n.clip[1]+n.clip[3]],[n.clip[0],n.clip[1]+n.clip[3]]]];return go(n.kids,{op,clip,art:cx.art||n.art,mask:n.mask?[...cx.mask,[n.mask,n.mbox||[0,0,c.W,c.H]]]:cx.mask})}
 if(n.k==='poly'&&n.f||n.k==='dot'&&n.f){let b=n.bb;if(n.k==='dot')b=[n.x-n.r,n.y-n.r,2*n.r,2*n.r];else{const X=n.p.map(q=>q[0]),Y=n.p.map(q=>q[1]);b=[Math.min(...X),Math.min(...Y)];b.push(Math.max(...X)-b[0],Math.max(...Y)-b[1])}if(b[2]*b[3]>900)Z.push({n,b,op,cx})}
 else if(n.k==='img'&&n.w*n.h>4000)Z.push({n,b:[n.x,n.y,n.w,n.h],op,cx,un:1});
 else if((n.k==='text'||n.k==='para')&&!n.art&&!cx.art&&!n.tf&&n.fo==null&&op>.5&&n.z<190&&typeof n.c==='string'&&n.c[0]==='#'){const T=n.k==='text',W=T?n.W:Math.max(...n.lines.map(l=>l.reduce((a,r)=>a+meas(r.t,n.z,r.w,n.fam,n.ls),0))),x0=n.a==='c'?n.x-W/2:n.a==='r'?n.x-W:n.x,ys=T?[n.y]:n.lines.map((_,i)=>n.y+n.z*n.lh*(i+.5));const bg=[];let blind=false;for(const y of ys)for(const u of [.06,.28,.5,.72,.94]){const x=x0+W*u;let C=[128,128,128];for(const q of Z){if(x<q.b[0]||y<q.b[1]||x>q.b[0]+q.b[2]||y>q.b[1]+q.b[3])continue;if(q.n.k==='poly'&&!inside(q.n.p,x,y)||q.n.k==='dot'&&Math.hypot(x-q.n.x,y-q.n.y)>q.n.r)continue;if(q.cx.clip.some(p=>!inside(p,x,y)))continue;let a=q.op;for(const [m,b] of q.cx.mask)a*=at2({...m,s:m.s.map(([p,v])=>[p,'#ffffff',v])},b,x,y)[3];if(q.un){if(a>.4)blind=true;continue}const v=at2(q.n.f,q.b,x,y);a*=v[3];if(a>.85)blind=false;C=C.map((w,j)=>w+(v[j]-w)*a)}bg.push(L3(C))}if(blind)return;
  const need=n.z>=110?2:n.z>=44?(c.o.form==="quote"?3.6:2.1):2.8,score=l=>{const r=bg.map(b=>ratio(l,b)).sort((a,b)=>a-b);return[(r.reduce((a,b)=>a+b,0)/r.length),r[Math.floor(r.length*.2)]]};const own=n.g&&n.g.s?n.g.s.reduce((a,q)=>a+L3(H(q[1])),0)/n.g.s.length:L3(H(n.c)),[m,lo]=score(own),[w]=score(1),[k]=score(.006),white=c.o.look==='split'&&c.o.form==='quote'&&c.T.b!=='#19191b'&&w>=2.6;if(!white&&m>=need&&lo>=need*.62)return;const best=w>k?w:k;if(!white&&best<m*1.35)return;n.c=white||w>k?'#ffffff':'#131315';delete n.g;if(n.bc)n.bc=n.c;if(!white&&w<=k)delete n.sh;n.fixed=1}});go(c.kids,{op:1,clip:[],mask:[],art:false});return c};
/* ---------- compose: look x form x space x content ---------- */
EF.make=o=>{if(o.scene)return EF.scene(o);const S=EF.spaces[o.space||'wide'],L=EF.looks[o.look],F=EF.forms[o.form];if(!L)throw Error('디자인 없음: '+o.look);if(!L._w){L._w=1;const row=L.row;/* thin rows shed the small line before anything collides */if(row)L.row=function(c,x,y,w,h,it,i){const q={...it},k=c.m*(c.sp==='tall'?1:1);if(h<72*k)delete q.d;if(h<112*k&&(q.d||h<66*k)){delete q.tag;delete q.k}return row.call(this,c,x,y,w,h,q,i)};const card=L.card;if(card)L.card=function(c,x,y,w,h,it,i,n){const land=w>h*1.35,own=['party','festival','split','stage','theatre','opener','glitch','armament'].includes(o.look);if(land&&!(own&&h>250*c.m)&&(c.sp!=='wide'||h<230)||land&&!own&&w>h*1.7)return EF.flat(c,L,x,y,w,h,it,i);return card.call(this,c,x,y,w,h,it,i,n)}}if(!F)throw Error('구성 없음: '+o.form);const T=L.tones[o.tone]||Object.values(L.tones)[0];
 const c=new Ctx({W:S.w,H:S.h,sp:S.k,m:S.m,S,L,T,C:o.content,seed:o.seed||11,o});L.ground(c,o.form);c.groundN=c.kids.length;F.draw(c,L);if(L.top)L.top(c,o.form);EF.readable(c);c.svg=q=>svg(c,c.kids,q);return c};
/* a scene keeps its own 1920x1080 composition; other spaces fall back to the matching look */
EF.scene=o=>{const D=EF.scenes[o.scene];if(!D)throw Error('장면 없음: '+o.scene);const sp=o.space||'wide',S=EF.spaces[sp];const T=D.tones[o.tone]||Object.values(D.tones)[0],L={...EF.looks[D.look],serif:0},c=new Ctx({W:S.w,H:S.h,sp,m:1,S,L,T,C:o.content,seed:o.seed||11,o});sp==='wide'?D.draw(c):EF.tall(c,D,T,o.scene);const live=n=>n.k==='t'||(n.kids||[]).some(live);let g=0;while(g<c.kids.length-1&&!c.kids[g].m&&!live(c.kids[g]))g++;c.groundN=g;c.svg=q=>svg(c,c.kids,q);return c};
})(typeof window!=='undefined'?window:globalThis);
