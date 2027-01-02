/* Commentary frame: any game screen, explained. The screen shrinks a little; the game's own relic rail on the left becomes the
   table of contents, its terminal dock at the bottom carries the one sentence to remember, and its tooltip points at the proof.
   job.brief = {chapters:[{t,icon}], ch, title, claim, detail, fig, figk, tips:[{x,y,w,to:[x,y],t,k,d,c,icon}], n, total}
   Tip positions are given in the screen's own 1920 x 1080 coordinates. */
(function(EF){'use strict';
const {mix}=EF,K=948/1080,X0=1920-1920*K;
/* move and scale nodes themselves, so copy, plates and charts stay native in PowerPoint */
const pd=(d,k,dx,dy)=>{const T=d.match(/[a-zA-Z]|-?(?:\d*\.\d+|\d+\.?)(?:e-?\d+)?/g)||[],N={m:2,l:2,t:2,h:1,v:1,c:6,s:4,q:4,a:7,z:0},O=[],f=v=>Math.round(v*100)/100;let i=0,c='',first=true;while(i<T.length){if(/[a-zA-Z]/.test(T[i])){c=T[i++];O.push(c);if(/z/i.test(c))continue}const L=c.toLowerCase(),n=N[L],abs=c!==L||first&&L==='m';first=false;if(!n){i++;continue}for(let j=0;j<n;j++){const v=+T[i++];let r;if(L==='a'){r=j<2?v*k:j<5?v:abs?v*k+(j===5?dx:dy):v*k}else if(L==='h')r=abs?v*k+dx:v*k;else if(L==='v')r=abs?v*k+dy:v*k;else r=abs?v*k+(j%2?dy:dx):v*k;O.push(f(r))}if(c==='M')c='L';else if(c==='m')c='l';if(i<T.length&&!/[a-zA-Z]/.test(T[i]))O.push(c)}return O.join(' ')};
const mv=(n,k,dx,dy)=>{const s=v=>v*k,X=v=>v*k+dx,Y=v=>v*k+dy;
 if(n.k==='raw'){n.svg=`<g transform="translate(${dx} ${dy}) scale(${k})">${n.svg}</g>`;if(n.ic)n.ic={...n.ic,x:X(n.ic.x),y:Y(n.ic.y),s:s(n.ic.s)};return n}
 if(n.tf&&(n.k==='g'||n.k==='text')){n.tf=`translate(${dx} ${dy}) scale(${k}) ${n.tf}`;return n}
 if(n.sh&&n.sh!==1)n.sh=[s(n.sh[0]),s(n.sh[1]),s(n.sh[2]),n.sh[3],n.sh[4]];
 if(n.sw!=null)n.sw=s(n.sw);if(typeof n.dash==='string')n.dash=n.dash.split(/[ ,]+/).map(v=>+v*k).join(' ');if(n.mbox)n.mbox=[X(n.mbox[0]),Y(n.mbox[1]),s(n.mbox[2]),s(n.mbox[3])];else if(n.mask)n.mbox=[dx,dy,s(1920),s(1080)];
 if(n.blur)n.blur=s(n.blur);if(n.rx)n.rx=s(n.rx);if(n.r!=null&&n.k!=='dot')n.r=s(n.r);
 switch(n.k){case'poly':case'line':n.p=n.p.map(([x,y])=>[X(x),Y(y)]);if(n.box)n.box=[X(n.box[0]),Y(n.box[1]),s(n.box[2]),s(n.box[3])];break;
  case'dot':n.x=X(n.x);n.y=Y(n.y);n.r=s(n.r);break;
  case'img':n.x=X(n.x);n.y=Y(n.y);n.w=s(n.w);n.h=s(n.h);break;
  case'text':n.x=X(n.x);n.y=Y(n.y);n.z=s(n.z);n.W=s(n.W);break;
  case'para':n.x=X(n.x);n.y=Y(n.y);n.z=s(n.z);n.w=s(n.w);break;
  case'path':n.d=pd(n.d,k,dx,dy);break;
  case'chart':Object.assign(n.spec,{x:X(n.spec.x),y:Y(n.spec.y),w:s(n.spec.w),h:s(n.spec.h)});break;
  case'g':if(n.clip)n.clip=Array.isArray(n.clip[0])?n.clip.map(([x,y])=>[X(x),Y(y)]):[X(n.clip[0]),Y(n.clip[1]),s(n.clip[2]),s(n.clip[3])]}
 (n.kids||[]).forEach(q=>mv(q,k,dx,dy));return n};
EF.mv=mv;
/* everything drawn since mark n0, enlarged around a point: text, plates and charts stay native */
EF.grow=(c,n0,k,ox,oy,tx=ox,ty=oy)=>{const L=c.stack[c.stack.length-1]||c.kids;for(let i=n0;i<L.length;i++)mv(L[i],k,tx-ox*k,ty-oy*k)};EF.here=c=>(c.stack[c.stack.length-1]||c.kids).length;
/* a screen born in one colour takes the colour of the deck when content.hue names one */
EF.hueT=c=>{const h=EF.hues[c.C.hue];if(!h)return c.T;const y=/^(yellow|amber)$/.test(c.C.hue);return c.T={...c.T,a:y?h[1]:mix(h[1],'#ffffff',.5),b:y?'#5a4300':h[2],w:h[1],hu:h[1],hd:h[2]}};
const hx=(x,y,r)=>[[0,-1],[.89,-.485],[.89,.485],[0,1],[-.89,.485],[-.89,-.485]].map(([a,b])=>[x+a*r,y+b*r]);
const TC={yellow:['#ffc800','#8a6a08'],red:['#ff2c1c','#7d1f1a'],blue:['#1f7aff','#1d4f86'],violet:['#8a2cff','#4b2a86'],green:['#2f9a4e','#1b5a2f'],teal:['#3dbfa5','#1c6c5e']};
/* the game's tooltip: near-black plate, small yellow ring, hexagon, name over a coloured strip */
const tip=(c,q,i,[Z,ax,ay]=[1,0,0],LT='#ffe21f',DF)=>{const w=q.w||420,x=X0+(q.x-ax)*K*Z,y=(q.y-ay)*K*Z,R0=q.r||15,[A,B]=TC[q.c]||DF||TC.yellow,z=29,hex=!!(q.icon||q.img),tx=x+(hex?74:24),lines=c.lines(q.d||'',24,w-48,{w:400,lh:1.42}),dh=typeof lines==='number'?lines:lines.length*24*1.42,h=62+(q.k?26:0)+(q.d?dh+14:0)+10,P=q.to?[X0+(q.to[0]-ax)*K*Z,(q.to[1]-ay)*K*Z]:null;
 if(P){const sx=P[0]<x?x:P[0]>x+w?x+w:P[0],sy=P[1]<y?y:P[1]>y+h?y+h:Math.max(y+30,Math.min(y+h-20,P[1])),L=Math.hypot(P[0]-sx,P[1]-sy)||1,E1=[P[0]-(P[0]-sx)/L*R0,P[1]-(P[1]-sy)/L*R0];c.line([[sx,sy],E1],'#1a1a1b',7,{m:'line',d:6+i});c.line([[sx,sy],E1],LT,3,{m:'line',d:6+i});c.g({m:'pop',d:6+i},()=>{c.dot(P[0],P[1],R0,null,{st:'#1a1a1b',sw:8});c.dot(P[0],P[1],R0,null,{st:LT,sw:4})})}
 c.g({m:'pop',d:6.5+i},()=>{c.rect(x,y,w,h,'#0d0d10',{r:8,st:'#000000',sw:1.6,sh:[22,0,9,'#000',.35]});c.g({clip:[x,y,w,h],rx:8},()=>{c.weave(x,y,w,h,'#000000',.3);c.rect(x,y+h*.45,w,h*.55,{a:90,s:[[0,'#2a2a2e',0],[1,'#2a2a2e',.8]]});c.arcs(x+w,y+h,14,Math.min(w,h)*.9,8,A,.16,{sw:1.6});c.relief(x,y,w,h,{seed:9+i,g:9,c:'#ffffff',op:.05,sw:1.6,amp:40});c.hatch(x+w-90,y+h-22,90,22,7,2,'#ffffff',.1)});c.rect(x+(hex?40:14),y+17,w-(hex?56:28),36,{a:0,s:[[0,A,.42],[1,A,0]]});c.dot(x+13,y+9,4.5,null,{st:LT,sw:2.4});c.micro(x+24,y+6,70,'#8b8b8c',.8,{s:3,rows:2})});
 if(hex)c.g({m:'pop',d:6.5+i},()=>{c.poly(hx(x+40,y+36,27),'#ffffff');c.poly(hx(x+40,y+36,24.5),{a:90,s:[[0,mix(A,'#ffffff',.2)],[1,A]]});if(q.img)c.g({clip:hx(x+40,y+36,24.5)},()=>c.img(q.img,x+14,y+10,52,52));else c.icon(q.icon,x+25,y+21,30,'#ffffff')});
 c.t(tx,y+35,q.t,z,{w:600,kr:1,c:'#ffffff',ls:-.04,mw:w-(tx-x)-18,m:'close',d:7+i});let Y=y+62;if(q.k){c.t(tx,Y+8,q.k,21,{w:500,kr:1,c:mix(A,'#ffffff',.25),ls:-.03,mw:w-(tx-x)-18});Y+=26}if(q.d)c.p(x+24,Y+6,q.d,24,w-48,{w:400,lh:1.42,c:'#dededf',bc:LT,bw:600,ls:-.035,m:'fade',d:7.4+i})};
/* the frame never competes for colour: black rail, a dock that is the page's own ground, and the hue only on where we are and on the one number */
EF.brief=(c,b)=>{const {T}=c,W=EF.world(c)||{...EF.world({T:{w:'yellow'},C:{}})},dk=b.dark??(W.dk||c.dkp),Y=EF.hues[b.hue||'yellow'][1],YL=/^(yellow|amber)$/.test(b.hue||'yellow'),YD=YL?mix(Y,'#ff9a00',.4):mix(Y,EF.hues[b.hue][2],.5),LT=YL?'#ffe21f':mix(Y,'#ffffff',.42),ON=EF.hues[b.hue||'yellow'][3],BK='#0a0a0c',full=b.full;
 /* zoom:[x,y,w] reads one region of the screen larger */const [ax,ay,aw]=b.zoom||[0,0,1920],Z=1920/aw;if(!full)c.kids.forEach(n=>{const cover=Z>1&&n.k==='img'&&n.x<=0&&n.y<=0&&n.w>=1920&&n.h>=1080;mv(n,K*Z,X0-ax*K*Z,-ay*K*Z);if(cover)Object.assign(n,{x:X0,y:0,w:1920-X0,h:948,z:(n.z||1)*Z,fx:ax/(1920-aw),fy:ay/(1080-aw*.5625)})});
 const by=948;
 /* rail */if(!full){c.rect(0,0,X0+1,by+4,{a:90,s:[[0,BK],[1,'#17171a']]});c.g({clip:[0,0,X0,by]},()=>{c.topo(0,0,X0,by,{c:'#ffffff',op:.12,seed:21,lv:9,n:5,res:40,sw:1.8});c.halftone(0,560,X0,388,11,'#000000',.6,{a:90})});c.line([[X0,0],[X0,by]],dk?'#3a3a40':BK,2);
 c.g({m:'pop',d:0},()=>{c.rect(16,20,48,48,'#ffffff');c.icon(b.icon||'layers',21,25,38,'#141416')});c.p(78,b.title&&b.title.includes('\n')?22:32,b.title||'',22,X0-86,{w:700,lh:1.2,c:'#ffffff',ls:-.045,max:2});
 const Q=b.chapters||[],n=Q.length,st=Math.min(116,(by-150)/Math.max(1,n)),y0=112;Q.forEach((q,i)=>{const y=y0+st*(i+.5),on=i===b.ch,past=i<b.ch;if(on){c.g({m:'line',d:0},()=>{c.rect(0,y-st*.4,X0+1,st*.8,{a:0,s:[[0,Y,.26],[1,Y,0]]});c.rect(0,y-st*.4,7,st*.8,Y)})}c.g({m:'pop',d:.4+i*.2},()=>{c.dot(54,y,30,on?Y:past?'#ffffff':null,on||past?{}:{st:'#77777f',sw:2.4});c.icon(q.icon||'hexagon-outline',37,y-17,34,on?ON:past?'#141416':'#8b8b92')});c.t(98,y+1,q.t,on?29:26,{w:on?800:500,kr:1,c:on||past?'#ffffff':'#9a9aa2',ls:-.045,mw:X0-118})})}
 /* dock */const H=132,fw=b.fig?316:0,L=full?72:28;c.rect(0,by,1920,H,dk?BK:'#ffffff');c.g({clip:[0,by,1920,H]},()=>{c.relief(0,by,1920,H,{seed:4,g:10,c:dk?'#ffffff':'#1a1a20',op:.07,sw:1.6,amp:50,sl:-.12});c.hatch(1100,by,500,H,8,1.6,dk?'#ffffff':'#1a1a20',.05)});c.rect(0,by-1,1920,3,dk?'#3a3a40':BK);
 const cz=39,mw=1920-L-60-fw-50,cw=Math.min(mw,EF.measure(b.claim||'',cz,700,'kr',-.045))+66,cy=by+(b.detail?20:34);c.g({m:'line',d:4},()=>{if(!dk){c.rect(L,cy,cw,60,BK);c.pix(L+cw,cy,15,[[0,0],[0,1],[1,1],[0,3],[2,0,.7],[1,2,.45],[3,2,.25]],BK)}else c.rect(L,cy,cw+160,60,{a:0,s:[[0,'#ffffff',.14],[1,'#ffffff',0]]});c.rect(L,cy,9,60,Y)});c.t(L+28,cy+31,b.claim,cz,{w:700,kr:1,c:'#ffffff',ls:-.045,mw,m:'mask',d:4.4});if(b.detail)c.t(L+4,by+107,b.detail,25,{w:dk?400:500,kr:1,c:dk?'#c9c9d0':'#33333a',ls:-.035,mw:1920-L-fw-(b.fig?130:150),m:'fade',d:5});
 if(b.fig){const x=1920-fw,y=by+2,h=H-2;c.g({m:'pop',d:5,clip:[x,y,fw,h]},()=>{c.rect(x,y,fw,h,{a:0,s:[[0,Y],[1,YD]]});c.halftone(x+fw*.4,y,fw*.6,h,11,YL?'#e07a00':EF.hues[b.hue][2],YL?.4:.55,{a:0});c.arcs(x+fw,y+h,30,230,12,'#ffffff',.4,{sw:2});c.corners(x+14,y+12,fw-28,h-24,14,2.6,ON)});const r=b.figk||'',R=r.split('\n'),kw=Math.max(0,...R.map(q=>EF.measure(q,22,700,'kr',-.045)))*1.05,nw=EF.measure(String(b.fig),72,800,/[가-힣]/.test(b.fig)?'kr':'en',-.05),g=Math.max(96,Math.min(nw,fw-66-kw)),fz=Math.min(72,72*g/nw);c.t(x+28,y+h/2+2,String(b.fig),fz,{w:800,c:ON,ls:-.05,m:'close',d:5.4});c.p(x+28+g+14,y+h/2-(R.length*13.5),r,22,fw-g-46,{w:700,lh:1.22,c:ON,ls:-.045,max:3})}
 if(b.n)c.t(1920-fw-22,by+108,`${String(b.n).padStart(2,'0')} / ${String(b.total).padStart(2,'0')}`,19,{a:'r',w:600,c:dk?'#9a9aa2':'#55555c',ls:.02});
 (b.tips||[]).forEach((q,i)=>tip(c,full?{...q,x:(q.x-X0)/K,y:q.y/K}:q,i,[Z,ax,ay],LT,YL?null:[Y,YD]));return c};
const make=EF.make;EF.make=o=>{const c=make(o);return o.brief&&(o.space||'wide')==='wide'?Object.assign(EF.brief(c,o.brief)||c,{brief:o.brief}):c};
})(EF);
