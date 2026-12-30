/* Commentary frame: any game screen, explained. The screen shrinks a little; the game's own relic rail on the left becomes the
   table of contents, its terminal dock at the bottom carries the one sentence to remember, and its tooltip points at the proof.
   job.brief = {chapters:[{t,icon}], ch, title, claim, detail, fig, figk, tips:[{x,y,w,to:[x,y],t,k,d,c,icon}], n, total}
   Tip positions are given in the screen's own 1920 x 1080 coordinates. */
(function(EF){'use strict';
const {mix}=EF,K=948/1080,X0=1920-1920*K;
/* move and scale nodes themselves, so copy, plates and charts stay native in PowerPoint */
const pd=(d,k,dx,dy)=>{const T=d.match(/[a-zA-Z]|-?(?:\d*\.\d+|\d+\.?)(?:e-?\d+)?/g)||[],N={m:2,l:2,t:2,h:1,v:1,c:6,s:4,q:4,a:7,z:0},O=[],f=v=>Math.round(v*100)/100;let i=0,c='',first=true;while(i<T.length){if(/[a-zA-Z]/.test(T[i])){c=T[i++];O.push(c);if(/z/i.test(c))continue}const L=c.toLowerCase(),n=N[L],abs=c!==L||first&&L==='m';first=false;if(!n){i++;continue}for(let j=0;j<n;j++){const v=+T[i++];let r;if(L==='a'){r=j<2?v*k:j<5?v:abs?v*k+(j===5?dx:dy):v*k}else if(L==='h')r=abs?v*k+dx:v*k;else if(L==='v')r=abs?v*k+dy:v*k;else r=abs?v*k+(j%2?dy:dx):v*k;O.push(f(r))}if(c==='M')c='L';else if(c==='m')c='l';if(i<T.length&&!/[a-zA-Z]/.test(T[i]))O.push(c)}return O.join(' ')};
const mv=(n,k,dx,dy)=>{const s=v=>v*k,X=v=>v*k+dx,Y=v=>v*k+dy;
 if(n.k==='raw'){n.svg=`<g transform="translate(${dx} ${dy}) scale(${k})">${n.svg}</g>`;return n}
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
const hx=(x,y,r)=>[[0,-1],[.89,-.485],[.89,.485],[0,1],[-.89,.485],[-.89,-.485]].map(([a,b])=>[x+a*r,y+b*r]);
const TC={yellow:['#ffd23c','#8a6a08'],red:['#ef5240','#7d1f1a'],blue:['#4f9df0','#1d4f86'],violet:['#8f5be0','#4b2a86'],green:['#2f9a4e','#1b5a2f'],teal:['#3dbfa5','#1c6c5e']};
/* the game's tooltip: near-black plate, small yellow ring, hexagon, name over a coloured strip */
const tip=(c,q,i,[Z,ax,ay]=[1,0,0])=>{const w=q.w||420,x=X0+(q.x-ax)*K*Z,y=(q.y-ay)*K*Z,R0=q.r||15,[A,B]=TC[q.c]||TC.yellow,z=29,hex=!!(q.icon||q.img),tx=x+(hex?74:24),lines=c.lines(q.d||'',24,w-48,{w:400,lh:1.42}),dh=typeof lines==='number'?lines:lines.length*24*1.42,h=62+(q.k?26:0)+(q.d?dh+14:0)+10,P=q.to?[X0+(q.to[0]-ax)*K*Z,(q.to[1]-ay)*K*Z]:null;
 if(P){const sx=P[0]<x?x:P[0]>x+w?x+w:P[0],sy=P[1]<y?y:P[1]>y+h?y+h:Math.max(y+30,Math.min(y+h-20,P[1])),L=Math.hypot(P[0]-sx,P[1]-sy)||1,E1=[P[0]-(P[0]-sx)/L*R0,P[1]-(P[1]-sy)/L*R0];c.line([[sx,sy],E1],'#1a1a1b',7,{m:'line',d:6+i});c.line([[sx,sy],E1],'#ffe21f',3,{m:'line',d:6+i});c.g({m:'pop',d:6+i},()=>{c.dot(P[0],P[1],R0,null,{st:'#1a1a1b',sw:8});c.dot(P[0],P[1],R0,null,{st:'#ffe21f',sw:4})})}
 c.g({m:'pop',d:6.5+i},()=>{c.rect(x,y,w,h,'#161617',{r:8,op:.97,st:'#4b4b4d',sw:1.6,sh:[30,0,10,'#000',.45]});c.g({clip:[x,y,w,h],rx:8},()=>{c.weave(x,y,w,h,'#000000',.3);c.rect(x,y+h*.45,w,h*.55,{a:90,s:[[0,B,0],[1,B,.42]]});c.arcs(x+w,y+h,14,Math.min(w,h)*.9,8,A,.16,{sw:1.6});c.relief(x,y,w,h,{seed:9+i,g:9,c:'#ffffff',op:.05,sw:1.6,amp:40});c.hatch(x+w-90,y+h-22,90,22,7,2,'#ffffff',.1)});c.rect(x+(hex?40:14),y+17,w-(hex?56:28),36,{a:0,s:[[0,B],[.55,B,.55],[1,B,0]]});c.dot(x+13,y+9,4.5,null,{st:'#ffe21f',sw:2.4});c.micro(x+24,y+6,70,'#8b8b8c',.8,{s:3,rows:2})});
 if(hex)c.g({m:'pop',d:6.5+i},()=>{c.poly(hx(x+40,y+36,27),'#ffffff');c.poly(hx(x+40,y+36,24.5),{a:90,s:[[0,mix(A,'#ffffff',.2)],[1,A]]});if(q.img)c.g({clip:hx(x+40,y+36,24.5)},()=>c.img(q.img,x+14,y+10,52,52));else c.icon(q.icon,x+25,y+21,30,'#ffffff')});
 c.t(tx,y+35,q.t,z,{w:600,kr:1,c:'#ffffff',ls:-.04,mw:w-(tx-x)-18,m:'close',d:7+i});let Y=y+62;if(q.k){c.t(tx,Y+8,q.k,21,{w:500,kr:1,c:mix(A,'#ffffff',.25),ls:-.03,mw:w-(tx-x)-18});Y+=26}if(q.d)c.p(x+24,Y+6,q.d,24,w-48,{w:400,lh:1.42,c:'#dededf',bc:'#ffe21f',bw:600,ls:-.035,m:'fade',d:7.4+i})};
EF.brief=(c,b)=>{const {T}=c,Y=b.accent||'#ffd40a',full=b.full;
 /* zoom:[x,y,w] reads one region of the screen larger */const [ax,ay,aw]=b.zoom||[0,0,1920],Z=1920/aw;if(!full)c.kids.forEach(n=>{const cover=Z>1&&n.k==='img'&&n.x<=0&&n.y<=0&&n.w>=1920&&n.h>=1080;mv(n,K*Z,X0-ax*K*Z,-ay*K*Z);if(cover)Object.assign(n,{x:X0,y:0,w:1920-X0,h:948,z:(n.z||1)*Z,fx:ax/(1920-aw),fy:ay/(1080-aw*.5625)})});
 const live=c.kids;const by=948;
 /* rail */if(!full){c.rect(0,0,X0+1,1080,'#141415');c.g({clip:[0,0,X0,by]},()=>{c.topo(0,0,X0,by,{c:'#ffffff',op:.09,seed:21,lv:9,n:5,res:40});c.rect(X0-34,96,34,by-96,{a:90,s:[[0,'#2a2a2b'],[1,'#19191a']]});c.hatch(X0-34,96,34,by-96,6,1.6,'#ffffff',.08)});c.line([[X0,0],[X0,by]],'#5b5b5d',2);
 c.g({m:'pop',d:0},()=>{c.dot(50,49,35,'#1f1f20',{st:'#6e6e70',sw:1.6});c.g({clip:hx(50,49,38)},()=>c.arcs(50,49,10,34,5,'#8a8a8a',.4,{sw:1.2}));c.icon(b.icon||'layers',30,28,40,'#efefef')});c.p(98,b.title&&b.title.includes('\n')?24:36,b.title||'',22,X0-104,{w:600,lh:1.2,c:'#f2f2f2',ls:-.04,max:2});
 const Q=b.chapters||[],n=Q.length,st=Math.min(116,(by-150)/Math.max(1,n)),y0=112;Q.forEach((q,i)=>{const y=y0+st*(i+.5),on=i===b.ch,past=i<b.ch;if(on){c.rect(0,y-st*.45,X0,st*.9,{a:0,s:[[0,Y,.34],[1,Y,.04]]},{m:'line',d:0});c.poly([[X0-1,y-13],[X0-1,y+13],[X0-15,y]],Y)}c.g({m:'pop',d:.4+i*.2},()=>{c.dot(52,y,35,on?'#2f2e22':'#2b2b2c',{st:on?Y:past?'#8d8d8f':'#4a4a4c',sw:on?4.5:2.4});c.dot(52,y,28,null,{st:'#ffffff',sw:1.2,op:.2});c.icon(q.icon||'hexagon-outline',34,y-18,36,on?Y:past?'#d5d5d6':'#77777a');if(past){c.dot(78,y+25,11,'#f2f2f2');c.icon('check-bold',70,y+17,16,'#1a1a1a')}});c.t(100,y,q.t,on?28:25,{w:on?700:500,kr:1,c:on?'#ffffff':past?'#c4c4c6':'#8c8c8f',ls:-.04,mw:X0-122})})}
 /* dock */const H=132;c.g({sh:[24,0,-6,'#000',.35]},()=>c.path(`M0 ${by+6}Q520 ${by-12} 1100 ${by}T1920 ${by+4}V1080H0Z`,{a:90,s:[[0,'#48484a'],[1,'#2f2f30']]}));c.g({clip:[0,by,1920,H],op:.8},()=>{c.weave(0,by,1920,H,'#000000',.16);c.relief(900,by,1020,H,{seed:4,g:9,c:'#ffffff',op:.09,sw:2,amp:60,sl:-.18});c.tones(0,by,1920,H,{seed:3,n:9,op:.05,u:44});c.hatch(1180,by,420,H,7,2,'#000000',.12)});c.line([[0,1078],[1920,1078]],'#1d1d1e',4);
 const fw=b.fig?300:0,L=full?72:40;c.rect(L,by+30,9,72,Y,{m:'line',d:4});c.rect(L+13,by+30,3,72,Y,{op:.55});c.t(L+34,by+(b.detail?48:66),b.claim,b.detail?39:44,{w:700,kr:1,c:'#ffffff',ls:-.045,mw:1920-L-34-fw-(b.fig?60:150),m:'mask',d:4.4});if(b.detail)c.t(L+34,by+95,b.detail,25,{w:400,kr:1,c:'#d3d3d5',ls:-.035,mw:1920-L-34-fw-(b.fig?60:150),m:'fade',d:5});
 if(b.fig){const x=1920-fw-24,y=by+16;c.g({m:'pop',d:5,sh:[14,0,5,'#000',.4]},()=>c.rect(x,y,fw,100,{a:0,s:[[0,Y],[1,mix(Y,'#ff9a00',.32)]]},{r:4}));c.g({clip:[x,y,fw,100],m:'pop',d:5},()=>{c.arcs(x+fw,y+100,30,190,12,'#000000',.13,{sw:2});c.hatch(x+fw-70,y,70,22,8,2.4,'#000000',.22);c.corners(x+7,y+7,fw-14,86,14,2.4,'#1a1a1b')});const r=b.figk||'';const nw=EF.measure(String(b.fig),66,800,'en',-.05),g=Math.min(fw*.56,nw);c.t(x+20,y+51,String(b.fig),66,{w:800,c:'#17171a',ls:-.05,mw:fw*.56,m:'close',d:5.4});c.p(x+20+g+14,y+50-(r.split('\n').length*12.5),r,21,fw-g-50,{w:700,lh:1.2,c:'#17171a',ls:-.04,max:3})}
 if(b.n)c.t(1920-(b.fig?fw+52:60),by+96,`${String(b.n).padStart(2,'0')} / ${String(b.total).padStart(2,'0')}`,19,{a:'r',w:500,c:'#a9a9ab',ls:.02});
 (b.tips||[]).forEach((q,i)=>tip(c,full?{...q,x:(q.x-X0)/K,y:q.y/K}:q,i,[Z,ax,ay]));return c};
const make=EF.make;EF.make=o=>{const c=make(o);return o.brief&&(o.space||'wide')==='wide'?EF.brief(c,o.brief):c};
})(EF);
