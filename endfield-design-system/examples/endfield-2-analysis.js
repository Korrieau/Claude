/* One deck, one screen language: bright printed paper for content, charcoal for cover and chapter openers, yellow = "look here", printed posters carry the chapter hue (1 yellow, 2 blue, 3 red).
   k.frame fixes title, page, chapter spine, conclusion, source and navigation. Only the stage (y 260-890) changes shape with the content. */
require('../kit/compose.js').chapters(['사업성','기획 재미','판단']);
const V=[['1월',28.6],['2월',26.1],['3월',22.1],['4월',17.3],['5월',4.8],['6월',9.5],['7월',9.8],['8월',6.0],['9월',7.6],['10월',10.2],['11월',9.4]];
const S=[];const add=(title,draw)=>S.push({title,theme:String(draw).includes('k.opener')?'night':'board',draw});
const INK='#141414',PLATE=[[0,'#2a2a2b'],[100,'#101011']],SH=[30,12,90,55];
const wide=(t,z)=>[...t].reduce((a,c)=>a+(c===' '?.24:/[0-9]/.test(c)?.56:.9)*z,0);

add('엔드필드 2.0 사업성과 재미 분석',k=>k.opener({glyph:'2.0',size:690,base:800,gx:30,cx:560,ch:1,en:'PRE-LAUNCH',title:'사업성과 재미 분석',tx:1236,tw:200,tag:'출시 전 리뷰',sub:'명일방주: 엔드필드 2.0',note:'2027년 1월 출시 예정.\n1~11월 매출 추정치와 체험 기사 6편으로 분석',src:'2026년 12월 23일 기준. 매출은 모두 외부 업체의 추정치입니다.'}));

/* the answer first: three banners that are also the map of the deck */
add('재미는 넓어졌다. 남은 문제는 둘째 달이다',k=>k.frame({sec:'결론',title:'재미는 넓어졌다. 남은 문제는 둘째 달이다',no:'02',word:'ANSWER',src:'매출은 모두 외부 업체의 추정치입니다. 1,200만 달러는 직접 세운 기준입니다.'},
 [[1,'사업성','62%','1~11월 모바일 매출 가운데\n첫 넉 달에 나온 비중','처음엔 크게 벌고\n오래 못 갔다',3,0],[2,'기획 재미','99','한 캐릭터에 몰아줄 수 있는\n특성 수 (신규 로그라이크)','공장과 전투 모두\n고를 것이 늘었다',6,-34],[3,'판단','1,200','둘째 달 모바일 매출 기준\n(단위 만 달러)','이 선을 지키면\n2.0은 성공이다',9,-68]].map((q,i)=>{const x=116+i*580,y=250+i*36,w=560,h=540,d=70,cl=`clip-path:polygon(${d}px 0,100% 0,${w-d}px 100%,0 100%)`,at=v=>d*(1-v/h);
  return k.art(x+16,y+22,w,h,'background:#0006;filter:blur(18px);'+cl)+k.art1(x,y,w,h,q[0],q[5],{edge:0,fy:.3,st:cl})+k.poly([[x+at(236),y+236],[x+w-d+at(236),y+236],[x+w-d,y+h],[x,y+h]],null,{g:[[0,'#0c0c0d',90],[100,'#0c0c0d',98]],n:'PLATE'})+k.poly([[x+w-14,y],[x+w,y],[x+w-d,y+h],[x+w-d-14,y+h]],['#ffe81a','#3b6ff0','#ff2a1a'][i],{n:'EDGE'})
  +k.rect(x+20,y+186,wide(q[1],38)+118,66,'#ffffff',{sh:SH,n:'NAME PLATE'})+k.rect(x+20,y+186,70,66,INK,{n:'NO'})+k.num(x+55,y+200,'0'+q[0],38,{a:'c',w:700,c:k.c.key})+k.head(x+108,y+192,q[1],{s:38,c:INK})
  +k.num(x+44,y+274,q[2],128,{c:k.c.key})+k.head(x+38,y+418,q[4],{s:36,lh:50,c:'#fff'})
  +k.rect(x-6,y+h+18,6,64,INK,{n:'MARK'})+k.cap(x+14,y+h+14,q[3],{c:k.c.fg,s:24,lh:36,w:600})}).join('')));

add('사업성: 매출을 되살릴 수 있나',k=>k.opener({glyph:'1',size:1150,base:950,gx:300,ch:1,navch:1,icon:'chart-areaspline',en:'REVENUE',title:'매출을 되살릴 수 있나?',tx:1292,tw:140,tag:'사업성',sub:'첫 달은 가능하다',note:'업데이트 때마다 매출은 올랐습니다.\n약한 것은 그다음 달입니다.'}));

add('매출의 62%가 첫 넉 달에 나왔다',k=>{const x=96,w=1728,y=352,h=452,bw=w/11,u=h/30;return k.frame({ch:1,title:'매출의 62%가 첫 넉 달에 나왔다',no:'04',word:'REVENUE',seed:3,point:'2.0의 숙제: 월 1,000만 달러 언저리에 갇힌 매출 끌어올리기',pw:920,src:'월 모바일 매출 추정, 단위 백만 달러. PC·PS5 제외. 1월은 22일 출시. 자료: gacha.gg'},
 k.art(x,y+h,bw*4,64,'background:linear-gradient(#ffe81a66,transparent)')
 +k.bars(x,y,w,h,V,{max:30,gap:.2,color:(v,i)=>i<4?'#fff01f':'#4a4a4b',fill:(v,i,W,H)=>i<4?k.art1(0,0,W,H,1,[3,6,12,15][i],{edge:9,min:W,fy:.55}):`<div style="left:0;top:0;width:${W}px;height:${H}px;background:linear-gradient(#5d5d5f,#2b2b2c)"></div>`+k.S(0,0,W,H,`<path d="${Array.from({length:40},(_,j)=>`M${j*12-H} ${H}L${j*12} 0`).join('')}" stroke="#fff" stroke-opacity=.09 stroke-width=2 /><rect width=${W} height=5 fill="#a9a9a9"/>`)+'<canvas style="display:none"></canvas>'})
 +k.rect(x+bw*4+22,402,408,56,k.c.key,{n:'MARKER'})+k.num(x+bw*4+30,276,'62%',210)+k.body(x+bw*4+500,312,'1~4월 9,410만 달러.\n나머지 일곱 달을 모두 더해도\n5,730만 달러입니다.',{s:28,lh:44})
 +k.line([[x+bw*5+16,y+h-10.2*u-58],[x+w-16,y+h-10.2*u-58]],k.c.fg,2.5,{dash:1,n:'CEILING'})+k.cap(x+w-16,y+h-10.2*u-96,'6월 이후 최고는 10.2',{a:'r',c:k.c.fg,w:700}))});

add('업데이트로 오르고, 소식이 뜸하면 빠진다',k=>{const Q=V.slice(4),X0=250,dx=246,B=834,Y=v=>B-(v-3.6)*52,P=Q.map((q,i)=>[X0+i*dx,Math.round(Y(q[1]))]);const ev=[[1,'6월','1.3 버전',256,12],[2,'7월 16일','1.4 버전, 반주년',256,3],[4,'9월 2일','새 버전',256,6],[5,'10월 15일','새 버전, 스팀 출시',256,15],[6,'11월 25일','1.7 버전',256,9]],W=190;
 return k.frame({ch:1,title:'업데이트로 오르고, 소식이 뜸하면 빠진다',no:'05',word:'UPDATE',seed:6,point:'하락 폭은 -38%에서 -8%로 줄었다. 아직 한 번뿐인 신호다',pw:900,src:'월 모바일 매출 추정, 단위 백만 달러. 세로축은 3.6부터 그렸습니다. 자료: gacha.gg, PocketGamer.biz'},
 k.poly([...P,[P[6][0],B],[P[0][0],B]],null,{g:[[0,'#fff01f',100],[100,'#fff01f',55]],n:'AREA'})
 +k.S(0,0,1920,1080,`<clipPath id=ar><path d="M${P.map(p=>p.join(' ')).join('L')}L${P[6][0]} ${B}L${P[0][0]} ${B}Z"/></clipPath><g clip-path="url(#ar)">${Array.from({length:26},(_,i)=>`<rect x=0 y=${B-250+i*10} width=1920 height=${1+i*.14} fill="#b09a00" fill-opacity=.35 />`).join('')}</g>`)
 +ev.map(([i,d,t,y,sd])=>{const x=P[i][0]-W/2,b=P[i][1];return k.art(x+14,y+16,W,b-y,'background:#0005;filter:blur(16px)')+k.art1(x,y,W,b-y,1,sd,{edge:10,min:W,fy:.12})+k.art(x,b-150,W-10,150,'background:linear-gradient(transparent,#0c0c0de8 45%)')+k.group('UPDATE '+d,k.rect(x-12,y+22,W-10,44,INK,{n:'DATE'})+k.body(x+2,y+22,d,{c:k.c.key,w:700,s:26,lh:42})+k.rect(x-12,y+66,wide(t,22)+26,36,INK,{n:'VERSION'})+k.cap(x+2,y+67,t,{c:'#fff',w:600,s:21}))+k.num(P[i][0]-4,b-84,Q[i][1].toFixed(1),64,{a:'c',w:700,c:'#fff'})}).join('')
 +k.line([[96,B],[1824,B]],k.c.fg,3)+k.line(P,k.c.fg,8,{n:'REVENUE'})
 +k.missing(P[3][0]-W/2,256,W,250,'#6a6a68')+k.cap(P[3][0],364,'새 버전 없음',{a:'c',w:700,c:k.c.fg,s:24})
 +P.map((p,i)=>{const lo=i==0||i==3;return k.dot(p[0],p[1],12,lo?'#ffffff':k.c.key,{line:k.c.fg,lw:5})+(lo?k.num(p[0]+(i==0?-40:0),p[1]+(i==0?-66:-76),Q[i][1].toFixed(1),48,{a:'c',w:700}):'')+k.cap(p[0],B+12,Q[i][0],{a:'c',c:k.c.fg})}).join('')
 +[[0,'+100%'],[2,'-38%'],[4,'+35%'],[5,'-8%']].map(([i,t])=>k.group('DELTA',k.rect((P[i][0]+P[i+1][0])/2-62,754,124,48,INK,{n:'DELTA'})+k.num((P[i][0]+P[i+1][0])/2,761,t,34,{a:'c',w:800,c:t[0]=='-'?'#ffffff':k.c.key,ls:-.01}))).join(''))});

add('모바일 순위는 매출의 4분의 1만 보여준다',k=>{const cx=478,cy=580,sv=(a,b,r0,r1)=>{const p=(r,f)=>{const t=f*2*Math.PI-Math.PI/2;return`${310+r*Math.cos(t)} ${310+r*Math.sin(t)}`};return`M${p(r1,a)}A${r1} ${r1} 0 ${b-a>.5?1:0} 1 ${p(r1,b)}L${p(r0,b)}A${r0} ${r0} 0 ${b-a>.5?1:0} 0 ${p(r0,a)}Z`};
 const mask=encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="620" height="620"><path d="${sv(.245,.99,180,300)}"/></svg>`);
 return k.frame({ch:1,title:'모바일 순위는 매출의 4분의 1만 보여준다',no:'06',word:'MOBILE',seed:9,point:'구글 순위만 보면 2.0을 실제보다 훨씬 작게 본다',pw:900,src:'10월 전체 추정치는 오차가 큽니다. 자료: gacha.gg, 游戏陀螺'},
 k.orbit(cx,cy,342,'#141414',{a:.4,heavy:0})
 +k.arc(cx,cy,180,300,.245,.99,'#ffe81a',{sh:[30,10,90,60],n:'PC PS5 WEB'})+k.art(cx-310,cy-310,620,620,`-webkit-mask-image:url("data:image/svg+xml,${mask}")`.replace(/"/g,"'"),k.tex('poster',0,0,620,930,{seed:12,pal:'#121212,#f3f1e6,#ffe81a,#16b3b0,#e0a400',w:868,h:1302}))
 +k.arc(cx,cy,180,276,0,.235,null,{g:[[0,'#6a6a6c'],[100,'#3c3c3e']],n:'MOBILE'})
 +k.num(cx,cy-112,'3/4',156,{a:'c'})+k.cap(cx,cy+44,'순위표에\n안 잡히는 매출',{a:'c',c:k.c.fg,w:700,s:24,lh:34})
 +k.line([[640,452],[720,380],[790,380]],INK,3,{n:'LEADER'})+k.rect(790,352,112,54,INK,{n:'TAG'})+k.body(846,358,'모바일',{a:'c',c:'#fff',w:700})
 +k.body(1010,300,'10월 전체 추정치는 4,010만~4,770만 달러.\n그중 모바일은 1,020만 달러로 약 4분의 1입니다.',{s:28,lh:46})
 +k.head(1010,434,'출시 첫 2주에도 같았다',{s:42})+k.A.slashes(1712,454,'#141414',.7)
 +[['중국 매출 중 PC',.6,'60%',3],['해외 매출 중 PC와 PS5',.7,'70%',15]].map((q,i)=>{const y=506+i*176;return k.body(1010,y,q[0],{w:700})+k.hatch(1010,y+50,814,84,'#b0b0ac',10,2.2)+k.rect(1010,y+50,814*q[1],84,'#ffe81a',{sh:SH,n:'SHARE'})+k.art1(1010,y+50,814*q[1],84,1,q[3],{edge:12,fy:.34,min:640})+k.rect(1010+814*q[1]-212,y+50,200,84,INK,{n:'VALUE'})+k.body(1010+814*q[1]-156,y+72,'약',{a:'r',w:700,c:'#fff'})+k.num(1010+814*q[1]-28,y+64,q[2],58,{a:'r',c:k.c.key})}).join(''))});

add('기획 재미: 무엇이 더 재미있어지나',k=>k.opener({glyph:'2',size:1150,base:950,gx:170,ch:2,navch:2,seed:11,icon:'peak',en:'NEW REGION',title:'무엇이 더 재미있어지나?',tx:1252,tw:160,tag:'기획 재미',sub:'고를 것이 늘어난다',note:'공장은 연결 대신 선택,\n전투는 판마다 다른 조합으로 바뀝니다.'}));

add('귀찮은 일을 빼고, 고민할 일을 넣었다',k=>{const T=k.TAN,x0=850,B=[['컨베이어 벨트 연결','부족한 일손 배치'],['전력 계산','지역 사이 물자 운송'],['앞 지역부터 순서대로','백악주부터 바로 시작'],['키워 둔 파티 그대로','판마다 새로 짜는 8인 조합']];
 return k.frame({ch:2,title:'귀찮은 일을 빼고, 고민할 일을 넣었다',no:'08',word:'REBUILD',seed:6,point:'손이 가는 일은 줄고, 머리를 쓰는 일은 늘었다',pw:860,src:'벨트와 전력은 백악주 지역에만 해당합니다. 자료: 인벤, 뉴스투온, 게임뷰, AUTOMATON'},
 k.art(0,250,1920,650,`clip-path:polygon(${x0+650*T}px 0,1920px 0,1920px 650px,${x0}px 650px)`,k.tex('poster',840,-420,1080,1500,{seed:12,pal:'#10162e,#e8edf7,#3b6ff0,#8fb0e8,#19d3d6',w:1512,h:2100})+k.art(840,0,1080,650,'background:linear-gradient(90deg,#10162e44,#10162e00)'))
 +k.line([[x0+650*T,250],[x0,900]],INK,6,{n:'CUT'})
 +k.cap(96,268,'빠지거나 줄어든 것',{w:700,c:k.c.fg,s:25})+k.rect(1668,262,156,42,INK)+k.cap(1810,266,'새로 생긴 것',{a:'r',c:k.c.key,w:700,s:25})
 +B.map((b,i)=>{const y=322+i*142,h=112,x=x0+(900-y-h)*T-60,W=wide(b[0],40);return k.group('OUT',k.hatch(96,y,690-i*24,h,'#bdbdb9',12,2)+k.head(124,y+28,b[0],{w:500,c:'#4a4a48',s:40})+k.line([[112,y+58],[136+W,y+58]],INK,4,{n:'STRIKE'}))
  +k.group('IN',k.poly([[x+h*T,y],[1824,y],[1824,y+h],[x,y+h]],null,{g:PLATE,sh:SH,n:'PLATE'})+k.poly([[x+h*T,y],[x+h*T+200,y],[x+h*T+200-8*T,y+8],[x+(h-8)*T,y+8]],k.c.key,{n:'KEY'})+k.head(1788,y+18,b[1],{a:'r',s:54,w:800,lh:74,c:'#fff'}))+k.dots(x+h*T,y+8,1824-x-h*T,h-8)+k.num(x+h*T+26,y+30,'0'+(i+1),52,{w:300,c:'#9fb8ee'})}).join(''))});

add("공장의 재미가 '연결'에서 '선택'으로 바뀐다",k=>{const w=430,h=218,A=[96,276],B=[1394,276],C=[1394,652],D=[96,652],t=22;
 const node=(p,ic,n,d,sd,hot)=>{const[x,y]=p;return k.art(x+16,y+18,w,h,'background:#0005;filter:blur(18px)')+k.art1(x,y,w,h,hot?3:2,sd,{edge:12,min:460,fy:.3})+k.group('STEP '+n,k.rect(x,y+112,w-12,h-112,null,{g:hot?[[0,'#ffffff'],[100,'#e9e9e6']]:PLATE,n:'NODE'})+k.rect(x,y+112,hot?w-12:140,7,hot?'#ff2a1a':k.c.key,{n:'KEY'})+k.head(x+24,y+124,n,{c:hot?INK:'#fff',s:42})+k.cap(x+24,y+176,d,{c:hot?'#3a3a3a':'#d8d8d4',s:23}))+k.hex(x+w-68,y+112,44,ic,hot?'#ff2a1a':'#2450c8')};
 const band=(x,y,W,H,v)=>k.rect(x,y,W,H,null,{g:[[0,'#fff01f'],[100,'#d8c800']],ga:v?90:0,sh:[24,8,90,45],n:'FLOW'});const ay=A[1]+60,dy=D[1]+60,bx=B[0]+215,ax=A[0]+215;
 return k.frame({ch:2,title:"공장의 재미가 '연결'에서 '선택'으로 바뀐다",no:'09',word:'FACTORY',seed:12,point:'벨트 설계를 좋아하던 유저에게는 재미가 하나 사라진다',pw:900,src:'자료: 인벤, 뉴스투온, 게임뷰, AUTOMATON 체험 기사'},
 k.orbit(960,580,300,'#141414',{a:.3,heavy:0})
 +band(A[0]+w,ay-t,B[0]-A[0]-w,2*t)+band(bx-t,B[1]+h,2*t,C[1]-B[1]-h,1)+band(D[0]+w,dy-t,C[0]-D[0]-w,2*t)
 +k.poly([[ax-t,D[1]],[ax+t,D[1]],[ax+5,580],[ax+5,566],[ax+t,A[1]+h],[ax-t,A[1]+h],[ax-5,566],[ax-5,580]],'#ff2a1a',{n:'BOTTLENECK'})
 +k.chev(920,ay-17,INK,3,23)+k.chev(bx-29,556,INK,3,23,90)+k.chev(920,dy-17,INK,3,23,180)
 +node(A,'factory','생산','시설을 지어 물건을 만든다',3)+node(B,'truck-delivery','납품','주민이 원하는 물건을 준다',6)+node(C,'emoticon-happy','만족도','주민이 만족한다',15)+node(D,'account-group','인구','사람과 새 기술이 늘어난다',9,1)
 +k.head(960,462,'일손이 늘 모자라다',{a:'c',s:72,w:800,lh:90})+k.body(960,566,'지금 필요한 물건을 만들까,\n인구를 늘릴 물건을 먼저 만들까?',{a:'c',w:500,s:29,lh:46})
 +k.body(ax+40,550,'여기가 좁다',{c:'#d3170c',w:700,s:27}))});

add('한 캐릭터에 특성을 99개까지 몰아줄 수 있다',k=>{let g='',gl='';const z=58,p=10,x0=1000,y0=262,GW=11*(z+p)-p+80,sx=(GW-0)/11;for(let r=0;r<9;r++)for(let c=0;c<11;c++){const on=r==8&&c<3,x=Math.round(x0+c*75),y=y0+r*(z+p),W=66;g+=k.rect(x,y,W,z,on?k.c.key:null,{line:on?INK:'#141414',lw:on?4:1.5,n:'SLOT'});gl+=on?`<path d="M${x-x0+20} ${y-y0+29}h26M${x-x0+33} ${y-y0+16}v26" stroke="#141414" stroke-width=6 />`:`<path d="M${x-x0+27} ${y-y0+29}h12M${x-x0+33} ${y-y0+23}v12" stroke="#fff" stroke-opacity=.75 stroke-width=2 />`}
 const cells=[];for(let r=0;r<9;r++)for(let c=0;c<11;c++)cells.push(`M${c*75} ${r*68}h66v58h-66Z`);
 return k.frame({ch:2,title:'한 캐릭터에 특성을 99개까지 몰아줄 수 있다',no:'10',word:'PROTOCOL',seed:15,point:'판마다 조합이 다르다. 다만 초반이 느리고 복잡하다는 평이 있다',pw:960,src:'체험판 기준. 자료: 인벤, 뉴스투온, 게임메카, 게임뷰'},
 k.art(x0,y0,816,602,`clip-path:path('${cells.join('')}')`,k.tex('poster',0,-250,816,1224,{seed:27,pal:'#10162e,#e8edf7,#3b6ff0,#8fb0e8,#19d3d6',w:1142,h:1714})+k.art(0,0,816,602,'background:#10162e18'))
 +k.group('99 SLOTS',g)+k.S(x0,y0,820,610,gl)+k.focus(x0-10,y0+8*68-10,3*75+11,78,INK)
 +k.tex('glyph',70,240,860,420,{text:'99',size:560,base:402,x:6,pal:'#19c3e6,#3b6ff0,#2447c4,#141c40',seed:4,w:860,h:420})
 +k.A.sideword(896,262,72,602,'PROTOCOL',{z:98,dy:8})
 +k.head(96,682,"신규 로그라이크 '파괴된 프로토콜'",{s:40,w:800})+k.body(96,744,'같은 캐릭터 3명, 같은 특성 3개를 모으면 강해집니다.\n특성은 다른 캐릭터로 옮길 수 있습니다.',{s:28,lh:46}))});

add('신규 유저는 이야기에서 막힐 수 있다',k=>{const y=480,h=220;const arc=[];for(let i=0;i<=32;i++){const t=i/32;arc.push([Math.round(330+1130*t),Math.round(y-22-4*170*t*(1-t))])}
 const area=(x,w,t,d,no,on)=>k.art(x+16,y+18,w,h,'background:#0005;filter:blur(18px)')+k.art1(x,y,w,h,2,[6,3,12][no-1],{edge:on?12:1,min:w,fy:.3,st:on?'':'filter:grayscale(1) brightness(1.15) contrast(.7)'})+(on?'':k.hatch(x,y,w,h,'#8f8f8b',14,2)+k.rect(x,y,w,h,null,{line:'#8f8f8b',lw:2,n:'AREA'}))+k.group('AREA '+t,k.rect(x,y+122,w-(on?12:0),98,on?INK:'#e2e2df',{n:'PLATE'})+k.head(x+24,y+126,t,{c:on?'#fff':'#4a4a48',s:40})+k.cap(x+24,y+178,d,{c:on?'#d8d8d4':'#6a6a68',s:22})+k.num(x+w-34,y+138,'0'+no,60,{a:'r',w:300,c:on?k.c.key:'#6a6a68'}));
 const pier=(x,w,t,d)=>k.missing(x,y+h+14,w,150,'#141414')+k.head(x+24,y+h+34,t,{s:34})+k.cap(x+24,y+h+88,d,{c:k.c.fg,s:23});
 return k.frame({ch:2,title:'신규 유저는 이야기에서 막힐 수 있다',no:'11',word:'STORY',seed:3,point:'시작은 쉬워졌다. 이야기를 받쳐 줄 요약이 관건이다',pw:880,src:'빈칸은 아직 채워지지 않은 것. 자료: 뉴스투온, 게임뷰, 게임메카 체험 기사'},
 area(96,470,'4번 협곡','건너뛴 지역',1)+area(596,470,'무릉','건너뛴 지역',2)+area(1096,728,'백악주','2.0 시작 지점',3,1)
 +k.line(arc,INK,17,{n:'ROUTE EDGE'})+k.line(arc,k.c.key,9,{n:'SKIP ROUTE'})+k.poly([[1432,y-46],[1488,y-46],[1460,y-2]],INK,{n:'ARROW'})+k.dot(330,y-22,14,k.c.key,{line:INK,lw:5})
 +k.head(895,y-118,'두 지역을 건너뛰고 바로 시작',{a:'c',s:44,w:800})
 +pier(1096,357,'지난 줄거리','요약 기능은 아직 미완성')+pier(1467,357,'전작 이야기','모르면 이해가 어렵다는 지적')
 +k.head(96,y+h+34,'들어오는 문은 넓어졌다',{s:34})+k.cap(96,y+h+88,'앞 이야기를 모른 채 시작하는 유저가 늘어납니다.',{c:k.c.fg,s:23}))});

add('판단: 얼마를 기대하고 무엇을 볼까',k=>k.opener({glyph:'3',size:1150,base:950,gx:170,ch:3,navch:3,seed:21,icon:'clipboard-check-outline',en:'FORECAST',title:'얼마를 기대할까?',tx:1210,tw:110,tag:'판단',sub:'첫 달보다 둘째 달이 중요하다',note:'첫 달 1,700만 달러, 둘째 달 1,200만 달러를\n기준으로 봅니다.'}));

add('2.0 첫 달은 1,700만 달러를 중심으로 본다',k=>{const X0=130,dx=80,B=842,Y=v=>B-v*18,P=V.map((q,i)=>[X0+i*dx,Math.round(Y(q[1]))]),E=P[10],XR=1240,R=[[26,'낙관','2월 수준',290,130,3],[17,'중심','4월 수준',440,240,9],[10,'보수','10월 수준',700,130,6]];
 return k.frame({ch:3,title:'2.0 첫 달은 1,700만 달러를 중심으로 본다',no:'13',word:'FORECAST',seed:9,point:'전작 팬이 돌아오면 위로, 기존 유저만 반응하면 아래로',pw:880,src:'첫 달 모바일 매출, 단위 백만 달러. 과거 달과 비교해 세운 가정이며 통계 예측이 아닙니다.'},
 k.hatch(96,300,E[0]-96,B-300,'#d0d0cc',16,1.6)
 +k.poly([E,[XR,290],[XR,830]],null,{g:[[0,'#ff2a1a',25],[100,'#ff2a1a',90]],ga:0,n:'RANGE'})
 +R.map((q,i)=>k.poly([E,[XR,q[3]+q[4]/2-(i==1?64:9)],[XR,q[3]+q[4]/2+(i==1?64:9)]],i==1?k.c.key:'#0c0c0d',{n:'BEAM'})).join('')
 +k.S(0,0,1920,1080,`<g fill=none stroke="#141414" stroke-opacity=.4 stroke-width=2>${[90,150,220].map(r=>`<path d="M${E[0]+r*.8} ${E[1]-r*.6}A${r} ${r} 0 0 1 ${E[0]+r*.8} ${E[1]+r*.6}"/>`).join('')}</g>`)
 +k.poly([...P,[E[0],B],[P[0][0],B]],null,{g:[[0,'#141414',30],[100,'#141414',4]],n:'AREA'})+k.line([[96,B],[E[0]+40,B]],INK,3)+k.line(P,INK,8,{n:'REVENUE'})+k.dot(E[0],E[1],15,k.c.key,{line:INK,lw:6})
 +[[0,62,-46],[3,48,-34],[4,0,22],[9,-6,-60]].map(([i,a,b])=>k.num(P[i][0]+a,P[i][1]+b,V[i][1].toFixed(1),38,{a:'c',w:700})).join('')
 +V.map((q,i)=>i%2==0?k.cap(P[i][0],B+12,q[0],{a:'c',c:k.c.fg}):'').join('')
 +R.map((q,i)=>{const m=i==1,y=q[3],h=q[4],w=1824-XR;return k.art(XR+14,y+16,w,h,'background:#0005;filter:blur(18px)')+k.art1(XR,y,m?190:120,h,3,q[5],{edge:0,min:300,fy:.3})+k.group('CASE '+q[1],k.rect(XR+(m?190:120),y,w-(m?190:120),h,null,{g:m?[[0,'#fff01f'],[100,'#ffdf00']]:PLATE,n:'ROW'})+k.rect(XR,y,w,7,m?INK:'#a9a9a9',{n:'STRIP'})+k.head(XR+(m?218:146),y+(m?56:24),q[1],{s:m?54:38,w:800,lh:m?66:48,c:m?INK:'#fff'})+k.cap(XR+(m?220:148),y+(m?130:76),q[2],{c:m?'#4a4a48':'#c4c4c0',s:24}))+k.num(1800,y+(m?48:34),String(q[0]),m?158:72,{a:'r',w:m?900:600,c:m?INK:'#fff'})}).join(''))});

add('기대할 만하다. 단, 둘째 달까지 보고 정한다',k=>k.frame({ch:3,title:'기대할 만하다. 단, 둘째 달까지 보고 정한다',no:'14',word:'CHECK',seed:6,src:'출시 뒤 확인되면 오른쪽 동그라미를 채웁니다. 자료: gacha.gg, SteamDB, Gematsu'},
 k.art(0,560,1920,520,'background:linear-gradient(transparent,#ff2a1a22)')+k.A.chevrons(1000,240,920,760,'#ff2a1a1c')
 +[['둘째 달 모바일 매출','1,200만 달러 이상','중심값의 70%를 지키면 유지력이 생긴 것',9],['스팀 최고 동시 접속','10,422명 초과','11월 25일에 세운 지금까지의 최고 기록',3],['아난타 출시 이후 순위','1월 15일 이후','경쟁작이 나온 뒤에도 자리를 지키는지',12],['로그라이크 새 특성','매 버전 추가','새 조합이 끊기면 반복 재미도 끊긴다',15]].map((q,i)=>{const x=96,m=i==0,y=m?276:480+(i-1)*160,w=1728,h=m?180:136;return k.art(x+14,y+16,w,h,'background:#0005;filter:blur(18px)')+k.art1(x,y,210,h,3,q[3],{edge:0,min:300,fy:.3})+k.group('CHECK '+(i+1),k.rect(x+210,y,w-210,h,null,{g:m?[[0,'#fff01f'],[100,'#ffdf00']]:PLATE,n:'ROW'})+k.rect(x,y,w,7,m?INK:'#a9a9a9',{n:'STRIP'})+k.rect(x+18,y+h/2-34,84,72,INK,{n:'NUMBER'})+k.num(x+60,y+h/2-24,'0'+(i+1),52,{a:'c',w:700,c:k.c.key})+k.head(x+244,y+h/2-(m?50:46),q[0],{c:m?INK:'#fff',w:800,s:m?46:38,lh:m?60:50})+k.cap(x+246,y+h/2+(m?16:10),q[2],{c:m?'#4a4a48':'#d0d0cc',s:24})+k.head(x+w-130,y+h/2-(m?48:40),q[1],{a:'r',s:m?70:56,w:900,lh:m?96:80,c:m?INK:k.c.key})+k.dot(x+w-66,y+h/2+4,28,m?'#ffffff':'#1f1f1f',{line:m?INK:k.c.key,lw:5,n:'CHECK BOX'}))}).join('')));

add('출처와 한계',k=>k.frame({sec:'출처',title:'출처와 한계',no:'15',word:'SOURCE',point:'체험 기사는 개발 중인 버전 기준. 판단은 직접 플레이로 확인한 것이 아니다',pw:1080,src:'매출은 모두 외부 업체의 추정치입니다.'},
 [['월별 매출','gacha.gg (2026년 11월까지). 모바일만 집계한 추정치'],['업데이트와 매출','PocketGamer.biz와 AppMagic (7월 28일), Noisy Pixel'],['PC·PS5 비중','游戏陀螺 (출시 첫 2주), gacha.gg (10월 전체 추정, 오차 큼)'],['스팀 기록','SteamDB (11월 25일 최고 동시 접속)'],['2.0 내용','인벤, 뉴스투온, 게임뷰, 디스이즈게임, 게임메카, AUTOMATON'],['경쟁작 일정','Gematsu (아난타 2027년 1월 15일)']].map((q,i)=>{const y=276+i*100;return k.group('SOURCE '+(i+1),k.rect(96,y,1728,82,'#ffffff',{sh:[16,6,90,18],n:'ROW'})+k.rect(96,y,1728,4,'#6a6a68')+k.rect(96,y,330,82,INK,{n:'LABEL'})+k.body(400,y+20,q[0],{a:'r',w:700,c:k.c.key,s:28})+k.body(460,y+20,q[1],{s:28}))}).join('')));
module.exports={brand:'ENDFIELD',slides:S};
