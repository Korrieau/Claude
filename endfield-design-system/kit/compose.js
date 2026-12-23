/* Composer: rules instead of finished screens. Every plate, bar and line becomes a native PowerPoint shape in theme colours.
   const k=require('./compose.js')(theme) ; a slide is {title, theme, draw:k=>html}. Grid: margin 96, header 56, title 100, stage 260-880, plate 908, footer 1012. */
const L=require('./layouts.js'),{X,tex}=L.$;
const N={ink:'#141414',white:'#ffffff',paper:'#ecebe8',grey:'#5e5e5c',mid:'#8b8b89',light:'#c9c8c4'};
/* The subject picks the key colour; the neutral skeleton never changes. */
const THEMES={
 signal:{bg:N.paper,fg:N.ink,sub:N.grey,rule:N.light,key:'#fff01f',onkey:N.ink,deep:'#141414',tint:'#f7f3a6',ht:'#a9a9a4'},
 field:{bg:'#fff01f',fg:N.ink,sub:'#3a3a30',rule:N.ink,key:N.ink,onkey:'#fff01f',deep:N.ink,tint:'#fff',ht:'#6b6200'},
 region:{bg:'#1a2a72',fg:N.white,sub:'#c9d4f7',rule:'#33457f',key:'#3f66e8',onkey:N.white,deep:'#070d22',tint:'#a9b8e6',ht:'#8ea2dc'},
 stone:{bg:'#e6dcc8',fg:N.ink,sub:'#655a45',rule:'#b9a987',key:'#f0a400',onkey:N.ink,deep:N.ink,tint:'#fff',ht:'#a08c62'},
 protocol:{bg:'#0b0b0c',fg:N.white,sub:'#c9c2ba',rule:'#4a4038',key:'#ff8a1e',onkey:N.ink,deep:'#000',tint:'#36b9ff',ht:'#8a5a2c'},
 night:{bg:'#161616',fg:N.white,sub:'#c4c4c0',rule:'#444',key:'#fff01f',onkey:N.ink,deep:'#0b0b0b',tint:'#2f55ff',ht:'#6d6d6a'}};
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
 const art=(x,y,w,h,st,inner='')=>L.$.D(x,y,w,h,st,inner),{S,hword,micro}=L.$,dark=!['signal','field','stone'].includes(name);k.art=art;k.S=S;
 k.dots=(x,y,w,h)=>art(x,y,w,h,'background:radial-gradient(#ffffff1c .9px,transparent 1.3px) 0 0/4px 4px,linear-gradient(100deg,#ffffff10,transparent 45%)');
 /* rule lines that thicken toward the floor: "this rises from here" */
 k.floor=(x,y,w,h,col,n=9)=>S(x,y,w,h,Array.from({length:n},(_,i)=>`<rect x=0 y=${(i*h/n).toFixed(1)} width=${w} height=${(1+i*(h/n-2)/n).toFixed(1)} fill="${col}"/>`).join(''));
 /* crossed empty box: "this is missing" */
 k.missing=(x,y,w,h,col)=>S(x,y,w,h,`<path d="M0 0L${w} ${h}M${w} 0L0 ${h}" stroke="${col}" stroke-opacity=.3 stroke-width=1.5 /><rect x=1 y=1 width=${w-2} height=${h-2} fill=none stroke="${col}" stroke-width=2 />`);
 k.chev=(x,y,col,n=3,z=26,rot=0)=>S(x,y,n*z*.8+z,z*1.5,`<g transform="rotate(${rot} ${n*z*.4+z*.1} ${z*.75})">${Array.from({length:n},(_,i)=>`<path d="M${i*z*.8} 0h${z*.36}l${z*.6} ${z*.75}l${-z*.6} ${z*.75}h${-z*.36}l${z*.6} ${-z*.75}Z" fill="${col}" fill-opacity=${.35+.65*(i+1)/n} />`).join('')}</g>`);
 const plane=(x,w,col,edge)=>`<path d="M${x+1080*TAN} 0H${x+w+1080*TAN}L${x+w} 1080H${x}Z" fill="${col}"/>${edge?`<path d="M${x+1080*TAN} 0L${x} 1080" stroke="${edge}" stroke-width=2 />`:''}`;
 /* atmosphere per theme; same structure each time: base light, two diagonal planes, contour top-left, ghost word behind the title */
 k.back=(o={})=>{const W=o.word||'ENDFIELD';let h='';
  if(name==='signal'){h+=art(0,0,1920,1080,'background:radial-gradient(700px 420px at 90% 0%,#ffdccbcc,transparent 70%),radial-gradient(480px 300px at 101% 16%,#cfe9d6dd,transparent 70%),radial-gradient(600px 300px at 70% -4%,#e4dbf7cc,transparent 70%),linear-gradient(115deg,#e3e2e1,#f4f4f3 45%,#e6e6e6)')+tex('stain',0,0,1920,1080,{color:'#77777d',gain:.26,scale:620,w:960,h:540})
   +S(0,0,1920,1080,plane(980,260,'#ffffff66')+plane(-240,170,'#00000008'))+art(0,700,1920,380,`background:linear-gradient(transparent,${c.key}00 30%,${c.key}55)`)+hword(-14,26,1000,190,W,250,'#00000024',{g:9,t:2.4,dy:188,fade:1})}
  if(name==='region'){h+=art(0,0,1920,1080,'background:radial-gradient(1000px 760px at 88% 42%,#3a55f2,transparent 74%),linear-gradient(105deg,#0e1448,#14208a 48%,#1a2fc0)')
   +tex('topo',0,0,1100,560,{scale:260,levels:16,color:'#ffffff1c',lw:1.2},'mask-image:linear-gradient(100deg,#000,transparent)')+k.orbit(o.ox||1500,o.oy||560,o.or||430,'#ffffff',{a:.34})
   +S(0,0,1920,1080,`<linearGradient id=pl x1=0 x2=1 y2=0><stop stop-color="#0a1238" stop-opacity=.6 /><stop offset=1 stop-color="#0a1238" stop-opacity=0 /></linearGradient>`+plane(930,360,'url(#pl)','#ffffff22')+plane(470,200,'#ffffff0b'))
   +hword(0,20,1040,206,W,262,'#ffffff3a',{g:9,t:2.2,dy:196,neg:1,dx:-10,fade:1})+S(60,968,300,30,Array.from({length:13},(_,i)=>`<rect x=${i*20} width=12 height=12 fill="#fff" fill-opacity=${(.2-i*.012).toFixed(3)} />`).join(''))}
  if(name==='field'){h+=art(0,0,1920,1080,'background:radial-gradient(900px 700px at 82% 24%,#fff97a,transparent 70%),linear-gradient(100deg,#ffe600,#fff01f 45%,#ffd800)')+tex('moire',900,0,1020,1080,{cx:760,cy:300,pitch:9,color:'#b89a00',r0:40,r1:900,w:1020,h:1080},'opacity:.5;mask-image:linear-gradient(90deg,transparent,#000 40%)')
   +S(0,0,1920,1080,plane(1180,300,'#ffffff30')+plane(1560,90,'#ffffff30'))+hword(0,18,1500,220,W,284,'#14141430',{g:9,t:2.4,dy:210,neg:1,dx:-10,fade:1})}
  if(name==='stone'){h+=art(0,0,1920,1080,'background:radial-gradient(900px 620px at 84% 20%,#fffaf0,transparent 70%),radial-gradient(700px 500px at 20% 108%,#b79a62aa,transparent 70%),linear-gradient(110deg,#cbbd9f,#ece3d1 50%,#d8cbb0)')+tex('topo',0,0,1920,1080,{scale:420,levels:15,color:'#ffffffaa',lw:1.6,relief:1,shade:'#6b552c55',w:1920,h:1080},'opacity:.7')+tex('stain',0,0,1920,1080,{color:'#6f5a33',gain:.4,scale:520,w:960,h:540})
   +S(0,0,1920,1080,plane(1020,300,'#ffffff3d','#ffffff66')+plane(560,140,'#7a62331a'))+hword(-14,26,1100,190,W,250,'#5a47222e',{g:9,t:2.6,dy:188,fade:1})}
  if(name==='protocol'){h+=art(0,0,1920,1080,'background:radial-gradient(900px 620px at 74% 50%,#4a2a0c,transparent 70%),radial-gradient(620px 420px at 28% 52%,#10344a99,transparent 70%),linear-gradient(#050505,#141414 70%,#262421)')
   +tex('moire',760,60,1160,960,{cx:700,cy:480,pitch:8,color:'#ff9b3a',r0:180,r1:900,w:1160,h:960},'opacity:.2')+art(0,0,1920,1080,'background:radial-gradient(#ffffff12 1px,transparent 1.4px) 0 0/8px 8px')
   +S(0,0,1920,1080,`<g fill=none stroke="#fff" stroke-opacity=.22 stroke-width=1.6><circle cx=470 cy=480 r=330 /><circle cx=470 cy=480 r=372 stroke-dasharray="10 9"/><path d="M640 0L250 1080M96 860L1824 860" stroke-dasharray="3 7"/></g>`)+hword(0,20,1200,206,W,262,'#ff9b3a2e',{g:9,t:2.2,dy:196,neg:1,dx:-10,fade:1})}
  if(name==='night'){h+=art(0,0,1920,1080,'background:radial-gradient(760px 360px at 88% -4%,#b5aa00,transparent 72%),radial-gradient(620px 460px at 102% 100%,#1c2c8e,transparent 70%),linear-gradient(100deg,#232323,#141414 60%,#1c1c1c)')+tex('topo',0,520,1100,560,{scale:320,levels:14,color:'#ffffff14',lw:1.2})
   +S(0,0,1920,1080,Array.from({length:22},(_,i)=>{const x=1280+(i%8)*80,y=(i/8|0)*80;return(i*7+(i/8|0))%3?'':`<path d="M${x} ${y}h80v80h-80a80 80 0 0 1 80 -80Z" fill="#fff" fill-opacity=.07 />`}).join('')+plane(1080,320,'#ffffff0a','#ffffff18'))+hword(0,20,1200,206,W,262,'#ffffff20',{g:9,t:2.2,dy:196,neg:1,dx:-10,fade:1})}
  /* registration colours, one fixed spot */
  h+=S(1710,1034,114,4,'<rect width=30 height=4 fill="#ff00b8"/><rect x=30 width=28 height=4 fill="#00d5ff"/><rect x=58 width=28 height=4 fill="#fff01f" stroke="#0002"/><rect x=86 width=28 height=4 fill="#2f55ff"/>');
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
 k.src=t=>k.cap(96,1016,t,{s:20,c:c.sub});
 /* folder card */
 k.card=(x,y,w,h,o={})=>{const r=12,t=22;return k.poly([[x,y+r],[x+r,y],[x+24,y],[x+24+t,y-t],[x+330,y-t],[x+330+t,y],[x+w-r,y],[x+w,y+r],[x+w,y+h-r],[x+w-r,y+h],[x+r,y+h],[x,y+h-r]],null,{g:[[0,'#ffffff'],[100,'#efefee']],sh:[44,16,90,26],n:'CARD'})
  +k.poly([[x+220,y-t],[x+330,y-t],[x+330+t,y],[x+220+t,y]],c.key,{n:'TAB'})+tex('topo',x+w-760,y+4,750,h-8,{scale:280,levels:14,color:'#0000000f',lw:1},'mask-image:linear-gradient(90deg,transparent,#000)')+L.$.S(x+24,y+18,130,9,`<rect width=106 height=9 fill="#8a8a8a"/><text x=4 y=7.6 font-family=Outfit font-weight=600 font-size=9 fill="#eee">00.101</text>${[3,7,11,15].map(i=>`<rect x=${105+i} width=1.8 height=9 fill="#8a8a8a"/>`).join('')}`)};
 /* black label: carries the one conclusion, hangs off the edge of the plate */
 k.point=(t,o={})=>{const w=o.w||1000,x=o.x??1860-w,y=o.y||916,h=78;return k.group('POINT',k.rect(x,y,w,h,null,{g:[[0,'#222222'],[100,'#0d0d0d']],sh:[30,12,90,42],n:'LABEL'})+k.rect(x,y,w,7,'#a9a9a9',{n:'STRIP'})+k.rect(x,y,w*.16,7,c.key,{n:'KEY'})+k.body(x+w-28,y+17,t,{a:'r',c:'#fff',s:29,w:600}))+k.dots(x,y+7,w,h-7)};
 /* giant word sliced by the system diagonal, left edge falling into shade */
 k.sliced=(t,right,base,z,o={})=>{const w=o.w||1200,H=z*.78,id='sl'+(++gid),sx=o.cut||0;return S(right-w,base-H,w,H+10,`<linearGradient id=${id}><stop offset="${o.g0||0}%" stop-color="${o.shade||'#9fb4ee'}"/><stop offset="${o.g1||30}%" stop-color="${o.f||'#fff'}"/></linearGradient><clipPath id=${id}c><path d="M${sx+H*TAN} -4H${w+300}V${H+20}H${sx}Z"/></clipPath><text clip-path="url(#${id}c)" x=${w} y=${H} text-anchor=end font-family=Outfit font-weight=900 font-size=${z} letter-spacing=${-z*.05} fill="url(#${id})">${t}</text>`)};
 k.bars=(x,y,w,h,V,o={})=>{const mx=o.max,bw=w/V.length,g=o.gap||.36,cols=V.map((v,i)=>o.color(v,i));return`<div data-top data-chart='${JSON.stringify({cat:V.map(v=>v[0]),val:V.map(v=>v[1]),mx,unit:'',cols,ink:c.fg,free:1,gap:Math.round(g/(1-g)*100)})}' style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${V.map((v,i)=>`<div style="left:${i*bw+bw*g/2}px;bottom:0;width:${bw*(1-g)}px;height:${h*v[1]/mx}px;background:${o.grad?`linear-gradient(${o.grad(cols[i])})`:cols[i]}"></div>`).join('')}</div>`};
 return k};
module.exports.THEMES=THEMES;module.exports.N=N;
