/* Composer: rules instead of finished screens. Every plate, bar and line becomes a native PowerPoint shape in theme colours.
   const k=require('./compose.js')(theme) ; a slide is {title, theme, draw:k=>html}. Grid: margin 96, header 56, title 100, stage 260-880, plate 908, footer 1012. */
const L=require('./layouts.js'),{X,tex}=L.$;
const N={ink:'#141414',white:'#ffffff',paper:'#ecebe8',grey:'#5e5e5c',mid:'#8b8b89',light:'#c9c8c4'};
/* The subject picks the key colour; the neutral skeleton never changes. */
const THEMES={
 signal:{bg:'#dcdbd9',fg:N.ink,sub:N.grey,rule:N.light,key:'#fff01f',onkey:N.ink,deep:'#141414',tint:'#f7f3a6',ht:'#8f8f8c'},
 field:{bg:'#fcee0f',fg:N.ink,sub:'#3a3a30',rule:N.ink,key:N.ink,onkey:'#fff01f',deep:N.ink,tint:'#fff',ht:'#6b6200'},
 region:{bg:'#232f54',fg:N.white,sub:'#c3cde0',rule:'#425071',key:'#3b7bf0',onkey:N.white,deep:'#161d36',tint:'#a8b8d2',ht:'#8fa0c4'},
 stone:{bg:'#2b251d',fg:N.white,sub:'#cbbca4',rule:'#6a6053',key:'#c99a5b',onkey:N.ink,deep:'#0b0705',tint:'#e5d8c9',ht:'#a08c6c'},
 protocol:{bg:'#d7d5d6',fg:'#1b1b1c',sub:'#5c5a5a',rule:'#ada9a5',key:'#f0b429',onkey:N.ink,deep:'#1b1b1c',tint:'#3a5fd0',ht:'#8b8888'},
 board:{bg:'#f3f3f1',fg:N.ink,sub:'#5a5a58',rule:'#cfcfcc',key:'#fff01f',onkey:N.ink,deep:N.ink,tint:'#fff9a8',ht:'#9a9a96'},
 night:{bg:'#141415',fg:N.white,sub:'#b9b9b5',rule:'#444',key:'#fff01f',onkey:N.ink,deep:'#0b0b0b',tint:'#2347e0',ht:'#5c5c59'},
 gold:{bg:'#100f0e',fg:N.white,sub:'#e8dcc0',rule:'#4d494f',key:'#fff01f',onkey:N.ink,deep:'#0b0b0b',tint:'#ff7a1c',ht:'#8a7420'}};
/* chapter prints: ink,paper,a,b,c for posters; ribbon for numerals; hue for edges */
const CH={1:{pal:'#121212,#f3f1e6,#ffe81a,#16b3b0,#e0a400',rib:'#cdd21c,#5f9a45,#1f6173,#1f3f86',hue:'#ffe81a'},2:{pal:'#10162e,#e8edf7,#3b6ff0,#8fb0e8,#19d3d6',rib:'#b9cdf2,#4a78ee,#1f3f9e,#141c40',hue:'#3b6ff0'},3:{pal:'#141212,#f2eeee,#ff2a1a,#19d3d6,#ff8a6a',rib:'#ff7a3a,#dd2f1c,#7a1616,#201010',hue:'#ff2a1a'}};
let CHN=['사업성','기획 재미','판단'];
const TAN=Math.tan(23.3*Math.PI/180);
module.exports=(name,over={})=>{const c={...THEMES[name],...over},k={c,N,X,tex,TAN,L:L.$};
 const box=(pts,w=0)=>{const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);return[Math.min(...xs)-w,Math.min(...ys)-w,Math.max(...xs)-Math.min(...xs)+2*w||1,Math.max(...ys)-Math.min(...ys)+2*w||1]};
 const el=(d,b,inner)=>`<svg data-top data-sh='${JSON.stringify(d)}' style="left:${b[0]}px;top:${b[1]}px;overflow:visible" width=${b[2]} height=${b[3]} viewBox="${b.join(' ')}">${inner}</svg>`;
 let gid=0;
 k.poly=(pts,f,o={})=>{const id='g'+(++gid)+Math.random().toString(36).slice(2,6),B=box(pts);return el({k:'poly',pts,f,g:o.g,ga:o.ga==null?90:o.ga,sh:o.sh,line:o.line,lw:o.lw||2,dash:o.dash,n:o.n||'PLATE'},B,`${o.g?`<linearGradient id=${id} ${o.ga===0?'x2=1 y2=0':'x2=0 y2=1'}>${o.g.map(q=>`<stop offset="${q[0]}%" stop-color="${q[1]}" stop-opacity="${(q[2]??100)/100}"/>`).join('')}</linearGradient>`:''}<path d="M${pts.map(p=>p.join(' ')).join('L')}Z" fill="${o.g?`url(#${id})`:f||'none'}" ${o.line?`stroke="${o.line}" stroke-width=${o.lw||2} ${o.dash?`stroke-dasharray="${(o.lw||2)*4} ${(o.lw||2)*3}"`:''}`:''} />`).replace('overflow:visible',`overflow:visible;${o.sh?`filter:drop-shadow(0 ${o.sh[1]}px ${o.sh[0]/2}px rgba(0,0,0,${o.sh[3]/100}))`:''}`)};
 k.rect=(x,y,w,h,f,o={})=>k.poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,o);
 k.slab=(x,y,w,h,f,o={})=>k.poly([[x+h*TAN,y],[x+w+h*TAN,y],[x+w,y+h],[x,y+h]],f,o); /* one diagonal angle for the whole system */
 k.line=(pts,col,w=3,o={})=>el({k:'line',pts,col,w,dash:o.dash,n:o.n||'LINE'},box(pts,w),`<path d="M${pts.map(p=>p.join(' ')).join('L')}" fill=none stroke="${col}" stroke-width=${w} stroke-linejoin=miter ${o.dash?`stroke-dasharray="${w*4} ${w*3}"`:''} />`);
 k.dot=(x,y,r,f,o={})=>el({k:'dot',x,y,r,f,line:o.line,lw:o.lw,n:o.n||'POINT'},[x-r,y-r,2*r,2*r],`<circle cx=${x} cy=${y} r=${r} fill="${f}" ${o.line?`stroke="${o.line}" stroke-width=${o.lw||3}`:''} />`);
 k.hatch=(x,y,w,h,col,g=12,t=2.4)=>{let s='';for(let q=g/2;q<w+h;q+=g)s+=`M${x+Math.min(q,w)} ${y+Math.max(0,q-w)}L${x+Math.max(0,q-h)} ${y+Math.min(q,h)}`;return el({k:'hatch',x,y,w,h,col,g,t,n:'HATCH'},[x,y,w,h],`<path d="${s}" stroke="${col}" stroke-width=${t} fill=none />`)};
 k.group=(n,h)=>h.replace(/data-top/g,`data-g="${n}"`);
 /* five text roles, nothing in between */
 k.title=(t,o={})=>X(96,o.y||100,t,{s:60,w:800,c:o.c||c.fg,ls:-.03,lh:76,...o,st:'--ph:1'}).replace('class="t"','class="t" data-ph=title data-top');
 k.display=(x,y,t,o={})=>X(x,y,t,{s:124,w:900,c:c.fg,ls:-.045,lh:150,...o}).replace('class="t"','class="t" data-top');
 k.head=(x,y,t,o={})=>X(x,y,t,{s:38,w:700,c:c.fg,ls:-.02,lh:52,...o}).replace('class="t"','class="t" data-top');
 k.body=(x,y,t,o={})=>X(x,y,t,{s:27,w:500,c:c.fg,ls:-.012,lh:42,...o}).replace('class="t"','class="t" data-top');
 k.cap=(x,y,t,o={})=>X(x,y,t,{s:22,w:500,c:c.sub,ls:0,lh:32,...o}).replace('class="t"','class="t" data-top');
 k.num=(x,y,t,z,o={})=>X(x,y,t,{en:1,s:z,w:800,c:c.fg,ls:-.035,lh:z,...o}).replace('class="t en"','class="t en" data-top');
 const art=(x,y,w,h,st,inner='')=>L.$.D(x,y,w,h,st,inner),{S,hword,micro}=L.$,dark=!['signal','field','protocol','board'].includes(name);k.art=art;k.S=S;k.A=require('./art.js')(k);
 k.dots=(x,y,w,h)=>art(x,y,w,h,'background:radial-gradient(#ffffff1c .9px,transparent 1.3px) 0 0/4px 4px,linear-gradient(100deg,#ffffff10,transparent 45%)');
 /* rule lines that thicken toward the floor: "this rises from here" */
 k.floor=(x,y,w,h,col,n=9)=>S(x,y,w,h,Array.from({length:n},(_,i)=>`<rect x=0 y=${(i*h/n).toFixed(1)} width=${w} height=${(1+i*(h/n-2)/n).toFixed(1)} fill="${col}"/>`).join(''));
 /* crossed empty box: "this is missing" */
 k.missing=(x,y,w,h,col)=>S(x,y,w,h,`<path d="M0 0L${w} ${h}M${w} 0L0 ${h}" stroke="${col}" stroke-opacity=.3 stroke-width=1.5 /><rect x=1 y=1 width=${w-2} height=${h-2} fill=none stroke="${col}" stroke-width=2 />`);
 k.chev=(x,y,col,n=3,z=26,rot=0)=>S(x,y,n*z*.8+z,z*1.5,`<g transform="rotate(${rot} ${n*z*.4+z*.1} ${z*.75})">${Array.from({length:n},(_,i)=>`<path d="M${i*z*.8} 0h${z*.36}l${z*.6} ${z*.75}l${-z*.6} ${z*.75}h${-z*.36}l${z*.6} ${-z*.75}Z" fill="${col}" fill-opacity=${.35+.65*(i+1)/n} />`).join('')}</g>`);
 const plane=(x,w,col,edge)=>`<path d="M${x+1080*TAN} 0H${x+w+1080*TAN}L${x+w} 1080H${x}Z" fill="${col}"/>${edge?`<path d="M${x+1080*TAN} 0L${x} 1080" stroke="${edge}" stroke-width=2 />`:''}`;
 /* grounds. Two families: printed paper and charcoal; region and stone are carved relief in one hue */
 k.back=(o={})=>{const W=o.word||'',A=k.A,g=(c,a)=>tex('grain',0,0,1920,1080,{color:c,gain:a,w:1920,h:1080});let h='';
  if(name==='signal'||name==='protocol'){const cx=o.cx||960,cy=o.cy||540;h+=art(0,0,1920,1080,`background:radial-gradient(1300px 800px at ${cx}px ${cy}px,#efeeee,transparent 78%),linear-gradient(#a9a9aa,#d6d5d4 26%,#d9d8d7 72%,#c4c3c2)`)
   +tex('moire',0,0,1920,1080,{cx,cy,pitch:7,color:'#6c6c70',r0:120,r1:1300,ecc:.8,w:1920,h:1080},'opacity:.62')+A.blocks(o.seed||31,'#9c9b9b',{y:0,h:o.bh||620})
   +(W?A.wideword(420,(o.wy||236),1090,W,58,'#ffffff80'):'')+A.corners('#6f6f70')+A.plus(cx,cy,9,'#6f6f70')
   +S(0,0,1920,1080,`<path d="M0 ${cy}H1920" stroke="#5a5a5c" stroke-opacity=.5 stroke-width=1.4 />`)+g('#000000',20)}
  if(name==='board'){h+=art(0,0,1920,1080,'background:linear-gradient(transparent 80%,#00000014),linear-gradient(115deg,#ffffff,#f4f4f2 50%,#e6e6e4)')
   +tex('moire',0,0,1920,1080,{cx:1500,cy:300,pitch:8,color:'#8c8c90',r0:160,r1:1500,ecc:.8,w:1920,h:1080},'opacity:.3')+tex('branch',900,120,900,900,{seed:(o.seed||3)+4,color:'#8f8f90',dots:6,t:40,w:900,h:900},'opacity:.3')+tex('tiles',52,760,570,320,{seed:(o.seed||7)+2,step:64,color:'#ffe100'},'opacity:.5;mask-image:linear-gradient(40deg,#000,transparent 70%)')
   +tex('topo',52,420,1300,660,{scale:300,levels:18,color:'#00000017',lw:1.3},'mask-image:linear-gradient(60deg,#000 20%,transparent 80%)')+A.blocks((o.seed||3)+20,'#c9c9c7',{n:9,x:760,w:1160,h:900})
   +S(0,0,1920,1080,`<pattern id=hd width=12 height=12 patternUnits=userSpaceOnUse><circle cx=3 cy=3 r=2.4 fill="#fff01f"/><circle cx=9 cy=9 r=2.4 fill="#fff01f"/></pattern><path d="M${1380+300*TAN*1.6} 0H1920V860L1880 960L1500 300Z" fill="none"/><path d="M1480 0H1560L1920 836V1010Z" fill="url(#hd)"/><path d="M1545 0H1920V870Z" fill="#fff01f"/><path d="M1700 0H1760L1920 372V512Z" fill="#fff" fill-opacity=.35 />`)+tex('tiles',1545,0,375,480,{seed:o.seed||7,step:75,color:'#ffd400',bias:.1},'opacity:.75;clip-path:polygon(0 0,100% 0,100% 100%,55% 100%)')
   +(W?hword(52,20,1300,216,W,276,'#1414142b',{g:9,t:2.4,dy:206,neg:1,dx:-10,fade:1}):'')+S(1700,214,124,9,Array.from({length:16},(_,i)=>`<rect x=${124-Math.pow(16-i,1.74)} y=0 width=3.4 height=9 fill="#141414"/>`).join(''))+A.marquee(1062,o.word||'ENDFIELD','#8a8a88')+g('#000000',14)}
  if(name==='region'){h+=tex('relief',0,0,1920,1080,{seed:o.seed||11,scale:210,levels:6,lo:'#141c38',hi:'#a9bad6',w:960,h:540})+art(0,0,1920,1080,'background:linear-gradient(100deg,#1c264af5 12%,#2a3a70d0 46%,#4c60906e 78%,#5a6fa055),linear-gradient(#1a234640,transparent 30%,transparent 70%,#141b36b0)')
   +tex('topo',0,0,1250,640,{scale:240,levels:18,color:'#ffffff24',lw:1.2},'mask-image:linear-gradient(110deg,#000 30%,transparent 85%)')
   +S(0,0,1920,1080,`<linearGradient id=pl><stop stop-color="#0f1734" stop-opacity=.55 /><stop offset=1 stop-color="#0f1734" stop-opacity=0 /></linearGradient>`+plane(930,360,'url(#pl)','#ffffff3a')+plane(470,170,'#ffffff0c'))
   +(W?hword(0,20,1300,216,W,276,'#ffffff4a',{g:9,t:2.2,dy:206,neg:1,dx:-10,fade:1}):'')+A.dotgrid(60,950,13,2,20,'#ffffff40',4)+A.missing(60,300,'#ffffff55')+A.binary(1500,20,300,5,'#ffffff30',11)+g('#ffffff',20)}
  if(name==='field'){h+=art(0,0,1920,1080,'background:linear-gradient(100deg,#f3de12,#fcee0f 45%,#f0d400)')+tex('moire',0,0,1920,1080,{cx:1460,cy:120,pitch:9,color:'#a88c00',r0:40,r1:1500,w:1920,h:1080},'opacity:.55')+tex('tiles',0,0,1920,1080,{seed:o.seed||3,step:90,color:'#fff9a8'},'opacity:.55')
   +S(0,0,1920,1080,plane(1180,300,'#ffffff38'))+g('#5a4a00',26)}
  if(name==='stone'){h+=tex('relief',0,0,1920,1080,{seed:o.seed||23,scale:250,levels:7,lo:'#17110b',hi:'#e2d0b2',w:1200,h:675})+art(0,0,1920,1080,'background:radial-gradient(1100px 620px at 50% 54%,transparent 30%,#120d08d0 100%),linear-gradient(#0b0705ee,#1c150ec0 22%,transparent 40%,transparent 74%,#0b0705f2)')
   +S(0,0,1920,1080,`<pattern id=xx width=26 height=26 patternUnits=userSpaceOnUse><path d="M9 9l7 7M16 9l-7 7" stroke="#e5d8c9" stroke-opacity=.32 stroke-width=1.5 /></pattern><linearGradient id=xf><stop stop-color="#fff"/><stop offset=.2 stop-color="#fff" stop-opacity=0 /><stop offset=.8 stop-color="#fff" stop-opacity=0 /><stop offset=1 stop-color="#fff"/></linearGradient><mask id=xm><rect width=1920 height=1080 fill="url(#xf)"/></mask><rect width=1920 height=1080 fill="url(#xx)" mask="url(#xm)"/>`)
   +S(40,250,20,600,'<path d="M4 0V600M10 40V560" stroke="#c99a5b" stroke-opacity=.6 stroke-width=2 />')+S(1862,250,20,600,'<path d="M10 0V600M16 40V560" stroke="#c99a5b" stroke-opacity=.6 stroke-width=2 />')+A.tris(1790,962,3,'#c99a5b99',14,4)+A.glyphs(70,880,13,7,'#c99a5b99',4)+(W?hword(0,20,1300,216,W,276,'#e5d8c92e',{g:9,t:2.2,dy:206,neg:1,dx:-10,fade:1}):'')+g('#ffffff',16)}
  if(name==='board')h=h;if(name==='night'||name==='gold'){const y=name==='gold';h+=art(0,0,1920,1080,y?'background:radial-gradient(1200px 420px at 60% 108%,#f2b705,transparent 72%),linear-gradient(#0c0b0a,#161412 55%,#3a2f0c 84%,#a37a08)':'background:radial-gradient(900px 330px at 78% -4%,#b9b10e,transparent 74%),radial-gradient(420px 340px at -2% 38%,#8f890c,transparent 72%),radial-gradient(520px 300px at 104% 104%,#1b2668,transparent 70%),linear-gradient(100deg,#1d1d1e,#101011 60%,#19191a)')
   +A.ghostword(-20,-60,'ENDFIELD',430,'#ffffff0b')+tex('topo',0,480,1500,600,{scale:300,levels:18,color:'#ffffff1c',lw:1.2},'mask-image:linear-gradient(70deg,#000 20%,transparent 80%)')
   +tex('tiles',o.tx||900,o.ty||0,640,480,{seed:o.seed||7,step:122,color:'#ffffff'},'opacity:.075')+k.S(0,0,1920,1080,`<pattern id=dh width=7 height=7 patternUnits=userSpaceOnUse patternTransform="rotate(45)"><rect width=1.6 height=7 fill="#fff" fill-opacity=.08 /></pattern><rect x=1180 width=740 height=1080 fill="url(#dh)"/><path d="M0 59H1920M1890 0V1080" stroke="#fff" stroke-opacity=.22 stroke-width=1.3 />`)
   +A.blocks(o.seed||12,'#ffffff18',{n:7,x:700,w:1200})+S(58,30,32,7,`<rect width=32 height=7 fill="${c.key}"/>`)+S(1740,26,116,9,Array.from({length:16},(_,i)=>`<rect x=${116-Math.pow(16-i,1.72)} y=0 width=3.4 height=8 fill="#5a7bff"/>`).join(''))+A.down(1876,46,'#a9a9ad',24)+(W?hword(0,20,1300,216,W,276,'#ffffff20',{g:7,t:2,dy:206,neg:1,dx:-10,fade:1}):'')+g('#ffffff',18)}
  if(!['night','board'].includes(name))h+=S(1710,1034,114,4,'<rect width=30 height=4 fill="#19e6a0"/><rect x=30 width=22 height=4 fill="#ff15e6"/><rect x=52 width=62 height=4 fill="#d8d020"/>');
  return h};
 /* 2.0 celestial chart: hairline circles, tick ring, broken heavy rings, axis with nodes */
 k.orbit=(cx,cy,r,col,o={})=>{const a=o.a||.5,ring=(q,w,op,d='')=>`<circle cx=${cx} cy=${cy} r=${(r*q).toFixed(1)} fill=none stroke="${col}" stroke-opacity=${op} stroke-width=${w} ${d?`stroke-dasharray="${d}"`:''} />`,pt=(q,t)=>`${(cx+r*q*Math.cos(t)).toFixed(1)} ${(cy+r*q*Math.sin(t)).toFixed(1)}`,seg=(q,w,t0,t1,op)=>`<path d="M${pt(q,t0)}A${r*q} ${r*q} 0 ${t1-t0>Math.PI?1:0} 1 ${pt(q,t1)}" fill=none stroke="${col}" stroke-opacity=${op} stroke-width=${w} />`;let t='';for(let i=0;i<120;i++){const u=i*Math.PI/60;t+=`M${pt(.93,u)}L${pt(i%10?.95:.975,u)}`}
  return S(0,0,1920,1080,ring(1,2,a)+ring(.9,1.4,a*.8)+ring(.78,1.4,a*.7,'10 8')+ring(.5,1.4,a*.8)+ring(.3,1.4,a*.7)+ring(1.22,1.2,a*.5,'2 10')+`<path d="${t}" stroke="${col}" stroke-opacity=${a} stroke-width=1.4 />`+(o.heavy===0?'':seg(.7,r*.1,.35,2.5,a*.55)+seg(.4,r*.09,2.9,4.6,a*.45)+seg(.84,r*.035,3.5,5.6,a*.5))
   +`<path d="M${cx-r*1.5} ${cy}H${cx+r*1.5}M${pt(1.3,-1.165)}L${pt(1.3,1.977)}M${pt(1.1,.55)}L${pt(1.1,3.69)}" stroke="${col}" stroke-opacity=${a*.6} stroke-width=1.4 />`+[[1,0],[1,3.1416],[.5,-1.165],[.9,1.977]].map(q=>`<circle cx=${pt(...q).split(' ')[0]} cy=${pt(...q).split(' ')[1]} r=6 fill="${col}" fill-opacity=${Math.min(1,a*1.6)} />`).join(''),o.st||'')};
 /* share ring as a native shape: start angle at 12 o'clock, fractions of a turn */
 k.arc=(cx,cy,r0,r1,f0,f1,f,o={})=>{const n=Math.ceil((f1-f0)*96),P=[];for(let i=0;i<=n;i++){const t=(f0+(f1-f0)*i/n)*2*Math.PI-Math.PI/2;P.push([+(cx+r1*Math.cos(t)).toFixed(1),+(cy+r1*Math.sin(t)).toFixed(1)])}for(let i=n;i>=0;i--){const t=(f0+(f1-f0)*i/n)*2*Math.PI-Math.PI/2;P.push([+(cx+r0*Math.cos(t)).toFixed(1),+(cy+r0*Math.sin(t)).toFixed(1)])}return k.poly(P,f,o)};
 /* hexagon node with icon */
 k.hex=(cx,cy,r,ic,f,o={})=>k.poly([0,1,2,3,4,5].map(i=>[+(cx+r*Math.sin(i*Math.PI/3)).toFixed(1),+(cy-r*Math.cos(i*Math.PI/3)).toFixed(1)]),f,{line:o.line||'#ffffff',lw:4,sh:[16,6,90,40],n:'HEX'})+L.$.icon(ic,cx-r*.58,cy-r*.58,r*1.16,o.c||'#fff');
 /* spotlight: double frame around the part being discussed */
 k.focus=(x,y,w,h,col,o={})=>k.rect(x,y,w,h,null,{line:col,lw:4,n:'FOCUS'})+S(x-9,y-9,w+18,h+18,`<rect x=1 y=1 width=${w+16} height=${h+16} fill=none stroke="${col}" stroke-opacity=.45 stroke-width=2 />${[[0,0,1,1],[w+18,0,-1,1],[0,h+18,1,-1],[w+18,h+18,-1,-1]].map(q=>`<path d="M${q[0]} ${q[1]}h${q[2]*34}v${q[3]*9}h${-q[2]*25}v${q[3]*25}h${-q[2]*9}Z" fill="${o.k||c.key}"/>`).join('')}`);
 /* title block: mark, title, then key line over hatching with the black section tag. Same place on every slide. */
 k.head2=(sec,t,o={})=>{const n=t.split('\n').length,y=76+n*78+6,w=o.w||660,fg=c.fg;
  return S(96,44,16,14,`<path d="M0 0H16L8 14Z" fill="${fg}"/>`)+X(120,39,'// ARKNIGHTS: ENDFIELD 2.0',{en:1,s:17,w:600,c:fg,ls:0}).replace('class="t en"','class="t en" data-top')
  +k.title(t,{y:70,s:62,lh:78,c:fg})
  +k.group('SECTION TAG',k.hatch(96,y,w,58,c.ht,10,2.6)+k.rect(96,y,w*.44,6,name==='field'?N.ink:c.key,{n:'KEY LINE'})+k.rect(96+w*.44,y,w*.56,48,null,{g:[[0,'#1f1f1f'],[100,'#0e0e0e']],sh:[14,6,90,35],n:'TAG'})+k.rect(96+w-20,y+8,10,10,name==='field'?'#fff01f':c.key,{n:'KEY'})+k.body(96+w-34,y+2,`[ ${sec} ]`,{a:'r',c:'#fff',s:28}))
  +k.dots(96+w*.44,y,w*.56,48)+micro(96+w*.44+34,y+19,86,16,'#ffffff77',3.6)};
 /* page number: thin giant numeral that the content plate cuts off */
 k.page=(no,y,o={})=>X(1836,y,no,{en:1,s:150,w:300,c:o.c||(dark?'#ffffffcc':name==='field'?N.ink:'#77777a'),a:'r',ls:-.05,lh:150}).replace('class="t en"','class="t en" data-top');
 k.src=t=>!t?'':k.cap(96,1016,t,{s:20,c:c.sub});
 /* ---- deck system: one ground, one key colour, one frame. Only the printed art changes hue with the chapter ---- */
 k.art1=(x,y,w,h,ch,seed,o={})=>{const W=Math.max(w,o.min||260),H=Math.max(h,W*1.5);return art(x,y,w,h,'overflow:hidden;'+(o.st||''),tex('poster',-(W-w)*(o.fx??.5),-(H-h)*(o.fy??.35),W,H,{seed,pal:CH[ch].pal,w:Math.round(W*1.4),h:Math.round(H*1.4)})+(o.edge===0?'':art(w-(o.edge||8),0,o.edge||8,h,`background:${CH[ch].hue}`))+(o.tint?art(0,0,w,h,'background:'+o.tint):''))};
 k.nav=ch=>{let x=1824,h='';[...CHN].reverse().forEach((t,i)=>{const n=3-i,w=[...t].reduce((a,q)=>a+(q===' '?5:18.5),0),on=n===ch;h+=k.rect(x-w-34,1040,w+34,on?5:2,on?(dark?c.key:c.fg):(dark?'#5c5c59':'#b5b5b2'),{n:'NAV'})+k.cap(x,1004,t,{a:'r',s:20,w:on?700:500,c:on?c.fg:'#858582'})+k.num(x-w-34,1011,String(n),20,{w:600,ls:0,c:on?c.fg:'#858582'});x-=w+66});return h};
 k.frame=(o,body)=>{const w=[...o.title].reduce((a,q)=>a+(q===' '?.24:/[0-9.]/.test(q)?.56:.89)*62,0);
  return k.back({word:o.word,seed:o.seed})+(o.ch?k.art1(0,0,52,1080,o.ch,o.seed||3,{min:300,fx:.35}):art(0,0,52,1080,`background:${c.key}`)+k.hatch(0,0,52,1080,'#141414',18,5))
  +k.rect(0,506,52,68,'#141414',{n:'CHAPTER'})+k.num(26,520,o.ch?String(o.ch):'0',42,{a:'c',w:700,c:c.key})
  +k.head2(o.sec||CHN[o.ch-1],o.title)+k.A.plus(918,172,10,c.fg)+k.A.plus(950,172,10,c.fg)+k.A.slashes(782,164,c.fg,.75)
  +X(1824,52,o.no,{en:1,s:104,w:300,c:c.fg,a:'r',ls:-.05,lh:104}).replace('class="t en"','class="t en" data-top')+body
  +(o.point?k.point(o.point,{w:o.pw||900,y:908}):'')+(o.src?k.src(o.src):'')+k.nav(o.ch)};
 /* cover and chapter openers share one screen: printed numeral left, statement right, the colour line always at y 566 */
 k.opener=o=>{const C=CH[o.ch||1];return k.back({seed:o.seed||7,tx:1240,ty:520})+[[60,70],[150,60],[240,40],[300,16]].map(q=>art(q[0],0,q[1],1080,`background:linear-gradient(${C.rib.split(',')[0]}44,${C.rib.split(',')[1]}38 50%,${C.rib.split(',')[2]}30)`)).join('')
  +tex('glyph',0,0,1180,1080,{text:o.glyph,size:o.size,base:o.base,x:o.gx,pal:C.rib,seed:o.seed||6,w:1180,h:1080})
  +S(0,0,1920,1080,`<g fill=none stroke="#fff" stroke-opacity=.34 stroke-width=1.6><circle cx=${o.cx||760} cy=560 r=262 /><path d="M230 222H812V196M920 0V330a56 56 0 0 1 -56 56H0M1012 1080V842a56 56 0 0 1 56 -56H1920"/></g>${Array.from({length:9},(_,i)=>`<path d="M650 ${872+i*7}h120c220 0 300 -${60+i*3} 520 -${96+i*2}s330 -70 640 -60" fill=none stroke="#fff" stroke-opacity=.17 stroke-width=1.5 />`).join('')}`)
  +k.A.binary(70,360,280,8,'#ffffff38',13)+k.A.down(418,60,'#d8d8da')+k.A.down(418,236,'#fff')+k.A.down(674,136,c.key)+k.A.down(418,850,'#fff')+k.A.down(674,850,'#fff')+k.A.slashes(230,232,'#ffffff',.6)
  +k.A.arrows(784,470,54,'#ffffff40')+k.A.arrows(1690,900,54,'#ffffff30')+k.A.cycle(1850,410,86,'#ffffff30',34)
  +tex('branch',-330,420,820,820,{seed:o.seed||6,color:'#050506',t:54,x0:.3,a:-1.25,w:600,h:600},'filter:blur(9px);opacity:.8')+tex('branch',1500,560,620,620,{seed:(o.seed||6)+3,color:C.hue,t:34,x0:.9,a:-2,w:500,h:500},'filter:blur(7px);opacity:.42')
  +k.A.spectrum(560,{h:13,tag:'ENDFIELD',tx:384,ride:o.en,rx:584,rw:680,rt:o.icon?352:200})
  +(o.icon==='peak'?k.A.peak(620,410,300):o.icon?L.$.icon(o.icon,612,408,300,'#f4f4f2'):'')
  +k.A.dotgrid(1088,372,11,4,21,'#ffffff55')+k.A.plus(1132,384,12,'#fff')+k.A.plus(1228,384,12,'#fff')+k.A.slashes(1712,384,'#ffffff',.9)
  +k.display(1824,404,o.title,{a:'r',s:84,w:800,lh:112,ls:-.035}).replace('data-top','data-ph=title data-top')
  +k.group('SUBTITLE',k.rect(1604,518,220,5,c.key,{n:'KEY LINE'})+k.rect(o.tx,523,1824-o.tx,52,'#0c0c0d',{n:'SUB'})+k.rect(o.tx,523,o.tw,52,c.key,{n:'TAG'})+k.body(o.tx+o.tw/2,527,o.tag,{a:'c',s:29,w:600,c:N.ink})+k.body(1806,527,o.sub,{a:'r',s:30,c:'#fff'}))
  +k.rect(1120,632,704,140,null,{g:[[0,'#5a5a5a',95],[100,'#3a3a3a',95]],ga:0,n:'NOTE'})+k.A.bracketbox(1120,632,704,140,c.key)+k.body(1796,650,o.note,{a:'r',c:'#fff',s:27,lh:48})
  +k.src(o.src)+(o.navch?k.nav(o.navch):'')};
 /* folder card */
 k.card=(x,y,w,h,o={})=>{const r=12,t=22;return k.poly([[x,y+r],[x+r,y],[x+24,y],[x+24+t,y-t],[x+330,y-t],[x+330+t,y],[x+w-r,y],[x+w,y+r],[x+w,y+h-r],[x+w-r,y+h],[x+r,y+h],[x,y+h-r]],null,{g:[[0,'#ffffff'],[100,'#efefee']],sh:[44,16,90,26],n:'CARD'})
  +k.poly([[x+220,y-t],[x+330,y-t],[x+330+t,y],[x+220+t,y]],c.key,{n:'TAB'})+tex('topo',x+w-760,y+4,750,h-8,{scale:280,levels:14,color:'#0000000f',lw:1},'mask-image:linear-gradient(90deg,transparent,#000)')+L.$.S(x+24,y+18,130,9,`<rect width=106 height=9 fill="#8a8a8a"/><text x=4 y=7.6 font-family=Outfit font-weight=600 font-size=9 fill="#eee">00.101</text>${[3,7,11,15].map(i=>`<rect x=${105+i} width=1.8 height=9 fill="#8a8a8a"/>`).join('')}`)};
 /* black label: carries the one conclusion, hangs off the edge of the plate */
 k.point=(t,o={})=>{const w=o.w||1000,x=o.x??1860-w,y=o.y||916,h=78;return k.group('POINT',k.rect(x,y,w,h,null,{g:[[0,'#222222'],[100,'#0d0d0d']],sh:[30,12,90,42],n:'LABEL'})+k.rect(x,y,w,7,'#a9a9a9',{n:'STRIP'})+k.rect(x,y,w*.16,7,c.key,{n:'KEY'})+k.body(x+w-28,y+17,t,{a:'r',c:'#fff',s:29,w:600}))+k.dots(x,y+7,w,h-7)};
 /* giant word sliced by the system diagonal, left edge falling into shade */
 k.sliced=(t,right,base,z,o={})=>{const w=o.w||1200,H=z*.78,id='sl'+(++gid),sx=o.cut||0;return S(right-w,base-H,w,H+10,`<linearGradient id=${id}><stop offset="${o.g0||0}%" stop-color="${o.shade||'#9fb4ee'}"/><stop offset="${o.g1||30}%" stop-color="${o.f||'#fff'}"/></linearGradient><clipPath id=${id}c><path d="M${sx+H*TAN} -4H${w+300}V${H+20}H${sx}Z"/></clipPath><text clip-path="url(#${id}c)" x=${w} y=${H} text-anchor=end font-family=Outfit font-weight=900 font-size=${z} letter-spacing=${-z*.05} fill="url(#${id})">${t}</text>`)};
 k.bars=(x,y,w,h,V,o={})=>{const mx=o.max,bw=w/V.length,g=o.gap||.36,cols=V.map((v,i)=>o.color(v,i));return`<div data-top data-chart='${JSON.stringify({cat:V.map(v=>v[0]),val:V.map(v=>v[1]),mx,unit:'',cols,ink:c.fg,inside:o.inside,free:1,gap:Math.round(g/(1-g)*100)})}' style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${V.map((v,i)=>`<div style="left:${i*bw+bw*g/2}px;bottom:0;width:${bw*(1-g)}px;height:${h*v[1]/mx}px;overflow:hidden;background:${cols[i]}">${o.fill?o.fill(v,i,bw*(1-g),h*v[1]/mx):''}</div>`).join('')}</div>`};
 return k};
module.exports.THEMES=THEMES;module.exports.CH=CH;module.exports.chapters=a=>{CHN=a};module.exports.N=N;
