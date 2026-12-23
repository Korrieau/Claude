/* Business slides speak the "board" language (paper, folder card, yellow). 2.0 design slides speak the region language (blue light, sliced planes).
   The factory is stone and gold, the roguelike is black, orange and cyan. The frame never changes, the subject picks the colour. The shape of each slide is the shape of its content. */
const V=[['1월',28.6],['2월',26.1],['3월',22.1],['4월',17.3],['5월',4.8],['6월',9.5],['7월',9.8],['8월',6.0],['9월',7.6],['10월',10.2],['11월',9.4]];
const S=[];const add=(title,theme,draw,o={})=>S.push({title,theme,draw,...o});
const ph=h=>h.replace('data-top','data-ph=title data-top');
const wide=(t,z)=>[...t].reduce((a,c)=>a+(c===' '?.24:/[0-9]/.test(c)?.56:.9)*z,0);

add('엔드필드 2.0 사업성과 재미 분석','region',k=>k.back({word:'ENDFIELD',ox:1150,oy:540,or:520}).replace(/<svg style="left:0px;top:20px[\s\S]*?<\/svg>/,'')
 +k.L.hword(0,330,1000,250,'ENDFIELD',318,'#ffffff3a',{g:9,t:2.2,dy:236,neg:1,dx:-14,fade:1})
 +k.S(0,0,1920,1080,`<path d="M${1230+1080*k.TAN} 0H1920V1080H1230Z" fill="#fff01f"/><path d="M${1230+1080*k.TAN} 0L1230 1080" stroke="#0a1238" stroke-opacity=.35 stroke-width=26 />`)
 +k.sliced('2.0',1972,742,690,{w:1160,f:'#ffffff',shade:'#8ea6ec',g0:0,g1:34,cut:-40})
 +k.S(96,388,18,16,'<path d="M0 0H18L9 16Z" fill="#fff"/>')+k.num(124,385,'// ARKNIGHTS: ENDFIELD',19,{w:600,ls:0})
 +ph(k.display(90,414,'사업성과 재미 분석',{s:88,lh:116}))
 +k.group('SECTION TAG',k.hatch(96,556,760,74,'#8ea2dc',10,2.6)+k.rect(96,556,340,7,k.c.key)+k.rect(436,556,420,62,null,{g:[[0,'#1f1f1f'],[100,'#0e0e0e']],sh:[16,6,90,40]})+k.rect(834,564,12,12,'#fff01f')+k.body(816,565,'[ 출시 전 리뷰 ]',{a:'r',c:'#fff',s:32}))+k.dots(436,556,420,62)
 +k.rect(96,662,760,112,'#0c1738',{g:[[0,'#0a1238',30],[100,'#0a1238',80]],ga:0})+k.body(130,676,'2027년 1월 출시 예정.\n1~11월 매출 추정치와 체험 기사 6편으로 분석했습니다.',{c:'#fff',s:26})
 +k.rect(1500,776,420,46,'#141414')+k.num(1890,787,'[ PRE-LAUNCH REVIEW 2026.12 ]',22,{a:'r',w:500,c:'#fff',ls:0}));

add('재미는 넓어졌다. 남은 문제는 둘째 달이다.','field',k=>k.back({word:''})
 +k.S(0,0,1920,1080,`<text x=40 y=330 font-family=Outfit font-weight=900 font-size=400 letter-spacing=-14 fill="#fffbb0" fill-opacity=.85>VERDICT</text><g fill="#ffb700" fill-opacity=.28>${[[1500,40],[1600,40],[1700,140],[1800,40],[1600,140],[1800,140]].map(q=>`<path d="M${q[0]} ${q[1]}h100v100Z"/>`).join('')}</g>`)
 +k.head2('결론','').replace(/<div class="t"[^>]*data-ph[\s\S]*?<\/div>/,'')
 +k.rect(56,246,1808,742,null,{g:[[0,'#ffffff'],[100,'#f6f6f3']],sh:[50,18,90,24],n:'PLATE'})
 +k.S(56,246,1808,742,`<path d="${Array.from({length:45},(_,i)=>`M${i*41} 0V742`).join('')}${Array.from({length:18},(_,i)=>`M0 ${i*42}H1808`).join('')}" stroke="#141414" stroke-opacity=.045 stroke-width=1.4 />`)+k.floor(56,936,1808,52,'#fff01f',7)
 +ph(k.display(112,270,'재미는 넓어졌다.',{s:120,lh:150}))
 +k.group('ANSWER',k.rect(96,434,1330,158,null,{g:[[0,'#2a2a2a'],[100,'#141414']],sh:[26,10,90,36],n:'PLATE'})+k.rect(96,426,520,10,'#22e0ff',{n:'CYAN LINE'})+k.rect(616,426,150,10,'#fff01f',{n:'KEY'})+k.display(122,438,'남은 문제는 둘째 달이다.',{s:112,lh:146,c:'#fff'}))+k.dots(96,436,1330,156)
 +[['62%','1~11월 모바일 매출 가운데\n첫 넉 달에 나온 비중'],['-38%','반주년이 있던 7월 다음 달의\n매출 변화'],['3/4','모바일 순위에 안 잡히는 매출\n(10월 추정)']].map((q,i)=>{const x=112+i*580;return(i?k.line([[x-46,664],[x-46,900]],'#c9c9c4',2):'')+k.rect(x-8,736,[262,322,226][i],46,'#fff01f',{n:'MARKER'})+k.num(x-6,644,q[0],148)+k.body(x,812,q[1],{w:600})}).join('')
 +k.src('매출은 모두 외부 업체의 추정치입니다.'));

add('매출의 62%가 첫 넉 달에 나왔다','signal',k=>{const x=140,w=1640,y=352,h=468,bw=w/11,u=h/30;return k.back({word:'REVENUE'})
 +k.head2('사업성','매출의 62%가 첫 넉 달에 나왔다')+k.page('03',140)+k.card(96,268,1728,680)
 +k.bars(x,y,w,h,V,{max:30,color:(v,i)=>i<4?k.c.key:i==4?'#b9b9b6':'#1a1a1a'})
 +V.map((v,i)=>k.floor(x+i*bw+bw*.18,y+h-46,bw*.64,46,i<4?'#14141466':i==4?'#ffffff88':'#ffffff55',7)).join('')
 +k.focus(122,306,624,566,'#141414')
 +k.num(x+bw*4+44,312,'62%',230,{ls:-.05})
 +k.body(x+bw*4+544,352,'1~4월 9,410만 달러.\n나머지 일곱 달을 모두 더해도\n5,730만 달러입니다.')
 +k.line([[x+bw*5+20,y+h-10.2*u-62],[x+w-16,y+h-10.2*u-62]],k.c.fg,3,{dash:1,n:'CEILING'})
 +k.cap(x+w-16,y+h-10.2*u-102,'6월 이후 최고는 10.2',{a:'r',c:k.c.fg,w:700})
 +k.point('2.0의 숙제: 월 1,000만 달러 언저리에 갇힌 매출 끌어올리기',{w:900})+k.src('월 모바일 매출 추정, 단위 백만 달러. PC·PS5 제외. 1월은 22일 출시. 자료: gacha.gg')});

add('업데이트로 오르고, 소식이 뜸하면 빠진다','signal',k=>{const Q=V.slice(4),X0=222,dx=246,B=822,Y=v=>B-(v-3.6)*54,P=Q.map((q,i)=>[X0+i*dx,Math.round(Y(q[1]))]);const ev=[[1,'6월','1.3 버전'],[2,'7월 16일','1.4 버전\n반주년'],[4,'9월 2일','새 버전'],[5,'10월 15일','새 버전\n스팀 출시'],[6,'11월 25일','1.7 버전']];
 return k.back({word:'UPDATE'})+k.head2('사업성','업데이트로 오르고, 소식이 뜸하면 빠진다')+k.page('04',140)+k.card(96,268,1728,680)
 +k.poly([...P,[P[6][0],B],[P[0][0],B]],k.c.key,{g:[[0,'#fff01f'],[60,'#fff01f'],[100,'#fff9b0']],n:'AREA'})
 +k.S(0,0,1920,1080,`<clipPath id=ar><path d="M${P.map(p=>p.join(' ')).join('L')}L${P[6][0]} ${B}L${P[0][0]} ${B}Z"/></clipPath><g clip-path="url(#ar)">${Array.from({length:9},(_,i)=>`<rect x=0 y=${B-60+i*6.6} width=1920 height=${.8+i*.55} fill="#141414" fill-opacity=.35 />`).join('')}</g>`)
 +ev.map(([i,d,t])=>{const x=P[i][0]-88,b=P[i][1];return k.group('UPDATE '+d,k.rect(x,232,176,b-232,null,{g:[[0,'#0d0d0d'],[70,'#242424'],[100,'#4d4800']],sh:[30,12,90,40],n:'BANNER'})+k.rect(x,b-8,130,8,'#fff01f',{n:'KEY'})+k.rect(x+130,b-8,46,8,'#2f55ff',{n:'KEY 2'})+k.cap(P[i][0],250,d,{a:'c',c:'#fff01f',w:600})+k.cap(P[i][0],284,t,{a:'c',c:'#fff',w:600}))+k.dots(x,232,176,b-240)+k.num(P[i][0],b-86,Q[i][1].toFixed(1),62,{a:'c',w:700,c:'#fff'})}).join('')
 +k.line([[140,B],[1780,B]],k.N.ink,3)+k.line(P,k.N.ink,9,{n:'REVENUE'})
 +k.missing(P[3][0]-88,300,176,240,'#8a8a88')+k.cap(P[3][0],404,'새 버전 없음',{a:'c',w:700,c:k.N.ink})
 +P.map((p,i)=>{const lo=i==0||i==3;return k.dot(p[0],p[1],13,lo?'#ffffff':'#fff01f',{line:k.N.ink,lw:6})+(lo?k.num(p[0]+(i==0?-32:0),p[1]+(i==0?-60:-70),Q[i][1].toFixed(1),44,{a:'c',w:700}):'')+k.cap(p[0],B+12,Q[i][0],{a:'c',c:k.c.fg})}).join('')
 +[[0,'+100%'],[2,'-38%'],[4,'+35%'],[5,'-8%']].map(([i,t])=>k.group('DELTA',k.rect((P[i][0]+P[i+1][0])/2-62,716,124,46,'#ffffff',{line:'#141414',lw:3})+k.num((P[i][0]+P[i+1][0])/2,722,t,34,{a:'c',w:700,ls:-.01}))).join('')
 +k.point('하락 폭은 -38%에서 -8%로 줄었다. 아직 한 번뿐인 신호다',{w:880})+k.src('월 모바일 매출 추정, 단위 백만 달러. 세로축은 3.6부터 그렸습니다. 자료: gacha.gg, PocketGamer.biz')});

add('모바일 순위는 매출의 4분의 1만 보여준다','signal',k=>{const s=290;return k.back({word:'MOBILE'})+k.head2('사업성','모바일 순위는 매출의 4분의 1만 보여준다')+k.page('05',170)
 +k.head(1520,186,'1,020만 달러',{a:'r',s:44})+k.cap(1520,152,'10월 모바일 매출',{a:'r',w:700})
 +k.rect(0,s,1920,1080-s,null,{g:[[0,'#1e1e1e'],[100,'#080808']],sh:[50,-14,90,45],n:'HIDDEN SHARE'})+k.dots(0,s,1920,1080-s)
 +k.orbit(480,656,372,'#ffffff',{a:.2,heavy:0})
 +k.hatch(0,s-6,1920,16,'#ffffff',7,2.6)
 +k.arc(480,656,196,300,0,.235,null,{g:[[0,'#ffffff'],[100,'#d9d9d6']],sh:[24,8,90,50],n:'MOBILE'})
 +k.arc(480,656,196,322,.245,.99,null,{g:[[0,'#fff01f'],[100,'#ffd800']],sh:[30,10,90,55],n:'PC PS5 WEB'})
 +k.num(480,556,'3/4',168,{a:'c',c:k.c.key})+k.cap(480,734,'순위표에\n안 잡히는 매출',{a:'c',c:'#fff',w:700})
 +k.line([[640,500],[716,424],[800,424]],'#ffffff',3,{n:'LEADER'})+k.body(808,402,'모바일',{c:'#fff',w:700,s:28})
 +k.body(1010,338,'10월 전체 추정치는 4,010만~4,770만 달러.\n그중 모바일은 약 4분의 1뿐입니다.',{c:'#fff'})
 +k.head(1010,458,'출시 첫 2주에도 같았다',{c:'#fff'})
 +[['중국','PC',.6,'60%'],['해외','PC와 PS5',.7,'70%']].map((q,i)=>{const y=526+i*152;return k.body(1010,y,q[0]+' 매출 중 '+q[1],{c:'#fff'})+k.hatch(1010,y+48,814,66,'#5a5a5a',10,2.4)+k.rect(1010,y+48,814*q[2],66,null,{g:[[0,'#ffd800'],[100,'#fff01f']],ga:0,sh:[20,8,90,50],n:'SHARE'})+k.floor(1010,y+82,814*q[2],32,'#14141440',6)+k.body(1010+814*q[2]-122,y+59,'약',{a:'r',w:700,c:k.N.ink,s:32})+k.num(1010+814*q[2]-18,y+56,q[3],50,{a:'r',c:k.N.ink})}).join('')
 +k.point('구글 순위만 보면 2.0을 실제보다 훨씬 작게 본다',{w:850,y:868})
 +k.cap(96,1016,'10월 전체 추정치는 오차가 큽니다. 자료: gacha.gg, 游戏陀螺',{s:20,c:k.N.mid})});

add('귀찮은 일을 빼고 고민할 일을 넣었다','region',k=>{const T=k.TAN,B=[['컨베이어 벨트 연결','부족한 일손 배치'],['전력 계산','지역 사이 물자 운송'],['앞 지역부터 순서대로','백악주부터 바로 시작'],['키워 둔 파티 그대로','판마다 새로 짜는 8인 조합']];
 return k.back({word:'REBUILD'})+k.head2('기획 재미','귀찮은 일을 빼고, 고민할 일을 넣었다')+k.page('06',40)
 +k.S(0,0,1920,1080,`<linearGradient id=kk x2=0 y2=1><stop stop-color="#5d86ff"/><stop offset=1 stop-color="#2d55e0"/></linearGradient><path d="M${800+1080*T} 0H${1960}V1080H800Z" fill="url(#kk)" fill-opacity=.55 /><path d="M${800+1080*T} 0L800 1080" stroke="#fff" stroke-opacity=.5 stroke-width=2 />`)+k.page('06',40)
 +k.cap(96,318,'빠지거나 줄어든 것',{w:700,c:'#c9d4f7',s:24})+k.cap(1824,318,'새로 생긴 것',{a:'r',c:'#fff',w:700,s:24})
 +B.map((b,i)=>{const y=372+i*146,x=1064-(y-372)*T,W=wide(b[0],40);return k.group('OUT',k.hatch(96,y,700-(i>1?(i-1)*20:0),92,'#5a6fb5',12,2)+k.head(120,y+18,b[0],{w:500,c:'#e3eaff',s:40})+k.line([[108,y+48],[132+W,y+48]],'#ffffff',4,{n:'STRIKE'}))
  +k.group('IN',k.poly([[x+92*T,y],[1824,y],[1824,y+92],[x,y+92]],null,{g:[[0,'#232323'],[100,'#0c0c0c']],sh:[30,12,90,45],n:'PLATE'})+k.poly([[x+92*T,y],[x+92*T+190,y],[x+92*T+190-7*T,y+7],[x+85*T,y+7]],'#fff01f',{n:'KEY'})+k.head(1790,y+10,b[1],{a:'r',s:52,w:700,lh:70,c:'#fff'}))+k.chev(x+92*T+24,y+30,'#ffffff',3,22)}).join('')
 +k.src('벨트와 전력은 백악주 지역에만 해당합니다. 자료: 인벤, 뉴스투온, 게임뷰, AUTOMATON')});

add("공장의 재미가 '연결'에서 '선택'으로 바뀐다",'stone',k=>{const A=[430,390],B=[1490,390],C=[1490,770],D=[430,770],w=24;
 const node=(p,no,t,d,hot)=>{const x=p[0]-200,y=p[1]-70;return k.group('STEP '+t,k.hatch(x+14,y+14,400,140,'#8a7440',9,3)+k.rect(x,y,400,140,null,{g:hot?[[0,'#ffffff'],[100,'#f3ead8']]:[[0,'#232323'],[100,'#0c0c0c']],sh:[34,14,90,50],n:'NODE'})+k.rect(x,y,hot?400:130,7,hot?'#f0a400':'#f0a400',{n:'KEY'})+k.head(x+30,y+20,t,{c:hot?'#141414':'#fff',s:42})+k.cap(x+30,y+84,d,{c:hot?'#5a4c2e':'#e6dcc8'}))+k.hex(x+346,y+52,34,no,hot?'#c8321e':'#f0a400',{c:hot?'#fff':'#141414'})};
 const band=(x,y,W,H,v)=>k.rect(x,y,W,H,null,{g:[[0,'#ffd05a'],[100,'#f0a400']],ga:v?90:0,sh:[24,8,90,35],n:'FLOW'});
 return k.back({word:'FACTORY'})+k.tex('moire',480,250,960,660,{cx:480,cy:330,pitch:8,color:'#6b552c',r0:150,r1:640,w:960,h:660},'opacity:.3')
 +k.head2('기획 재미',"공장의 재미가 '연결'에서 '선택'으로 바뀐다")+k.page('07',40)
 +band(A[0],A[1]-w,B[0]-A[0],2*w)+band(B[0]-w,B[1],2*w,C[1]-B[1],1)+band(D[0],D[1]-w,C[0]-D[0],2*w)
 +k.poly([[A[0]-w,A[1]],[A[0]+w,A[1]],[A[0]+5,565],[A[0]+5,595],[A[0]+w,D[1]],[A[0]-w,D[1]],[A[0]-5,595],[A[0]-5,565]],'#c8321e',{sh:[24,8,90,40],n:'BOTTLENECK'})
 +k.chev(920,A[1]-20,'#ffffff',3,27)+k.chev(B[0]-37,566,'#ffffff',3,27,90)+k.chev(920,D[1]-20,'#ffffff',3,27,180)
 +node(A,'factory','생산','시설을 지어 물건을 만든다')+node(B,'truck-delivery','납품','주민이 원하는 물건을 준다')+node(C,'emoticon-happy','만족도','주민이 만족한다')+node(D,'account-group','인구','사람과 새 기술이 늘어난다',1)
 +k.head(960,496,'일손이 늘 모자라다',{a:'c',s:68,w:800,lh:86})+k.body(960,594,'지금 필요한 물건을 만들까,\n인구를 늘릴 물건을 먼저 만들까?',{a:'c',c:'#141414',w:600})
 +k.cap(462,564,'여기가 좁다',{c:'#b02a18',w:700,s:24})
 +k.point('벨트 설계를 좋아하던 유저에게는 재미가 하나 사라진다',{w:850})+k.src('자료: 인벤, 뉴스투온, 게임뷰, AUTOMATON 체험 기사')});

add('한 캐릭터에 특성을 99개까지 몰아줄 수 있다','protocol',k=>{let g='',gl='';const z=58,p=12,x0=1066,y0=236;for(let r=0;r<9;r++)for(let c=0;c<11;c++){const on=r==8&&c<3,x=x0+c*(z+p),y=y0+r*(z+p);g+=k.rect(x,y,z,z,null,{g:on?[[0,'#7fd6ff'],[100,'#1f9fe8']]:[[0,'#2a1c10'],[100,'#0d0a08']],line:on?'#ffffff':'#ff8a1e',lw:on?3:1.5,n:'SLOT'});gl+=on?`<path d="M${x-x0+17} ${y-y0+29}h24M${x-x0+29} ${y-y0+17}v24" stroke="#141414" stroke-width=5 />`:`<path d="M${x-x0+23} ${y-y0+29}h12M${x-x0+29} ${y-y0+23}v12" stroke="#ff8a1e" stroke-opacity=.6 stroke-width=1.5 />`}
 return k.back({word:'PROTOCOL'})+k.head2('기획 재미','한 캐릭터에 특성을 99개까지\n몰아줄 수 있다')+k.page('08',40)
 +k.sliced('99',700,660,440,{w:700,cut:-20,g1:46,shade:'#ff8a1e'})
 +k.rect(96,700,800,186,null,{g:[[0,'#1c1712'],[100,'#1c1712',40]],ga:0,n:'NOTE'})+k.head(126,712,"신규 로그라이크 '파괴된 프로토콜'",{s:34})
 +k.body(126,766,'같은 캐릭터 3명, 같은 특성 3개를 모으면 강해집니다.\n특성은 다른 캐릭터로 옮길 수 있습니다.',{c:'#fff',s:26})
 +k.group('99 SLOTS',g)+k.S(x0,y0,770,630,gl)+k.focus(x0-10,y0+8*(z+p)-10,3*(z+p)+8,z+20,'#36b9ff',{k:'#ffffff'})
 +k.point('판마다 조합이 다르다. 다만 초반이 느리고 복잡하다는 평이 있다',{w:950})+k.src('체험판 기준. 자료: 인벤, 뉴스투온, 게임메카, 게임뷰')});

add('신규 유저는 이야기에서 막힐 수 있다','region',k=>{const y=560,h=136;const arc=[];for(let i=0;i<=32;i++){const t=i/32;arc.push([Math.round(230+1070*t),Math.round(y-20-4*232*t*(1-t))])}
 const gone=(x,w,t,no)=>k.group('SKIPPED '+t,k.hatch(x,y,w,h,'#6f86d0',12,2)+k.rect(x,y,w,h,'#0a1238',{g:[[0,'#0a1238',70],[100,'#0a1238',30]],line:'#7f9cf0',lw:1.5,n:'AREA'})+k.head(x+28,y+18,t,{c:'#dfe7ff'})+k.cap(x+28,y+78,'건너뛴 지역',{c:'#c9d4f7'})+k.num(x+w-24,y+18,no,46,{a:'r',w:300,c:'#c9d4f7'}));
 const pier=(x,w,t,d)=>k.missing(x,y+h+10,w,164,'#ffffff')+k.head(x+26,y+h+30,t,{s:32})+k.cap(x+26,y+h+88,d,{c:'#fff'});
 return k.back({word:'STORY'})+k.head2('기획 재미','신규 유저는 이야기에서 막힐 수 있다')+k.page('09',40)
 +k.line(arc,'#fff01f',9,{n:'SKIP ROUTE'})+k.poly([[1274,y-50],[1326,y-50],[1300,y-6]],'#fff01f',{n:'ARROW'})+k.dot(230,y-20,14,'#ffffff',{line:'#fff01f',lw:6})
 +k.head(765,y-146,'두 지역을 건너뛰고 바로 시작',{a:'c',s:42,w:700})
 +gone(96,470,'4번 협곡','01')+gone(590,470,'무릉','02')
 +k.group('BAEGAKJU',k.rect(1110,y,714,h,null,{g:[[0,'#ffffff'],[100,'#dfe6fa']],sh:[34,14,90,50],n:'AREA'})+k.rect(1110,y,714,7,'#3f66e8',{n:'KEY'})+k.head(1140,y+20,'백악주',{c:'#141414',s:44})+k.cap(1140,y+82,'2.0 시작 지점',{c:'#3a4256'})+k.num(1796,y+20,'03',46,{a:'r',w:300,c:'#141414'}))
 +pier(1110,350,'지난 줄거리','요약 기능은 아직 미완성')+pier(1474,350,'전작 이야기','모르면 이해가 어렵다는 지적')
 +k.point('시작은 쉬워졌다. 이야기를 받쳐 줄 요약이 관건이다',{w:800,y:924})+k.src('빈칸은 아직 채워지지 않은 것. 자료: 뉴스투온, 게임뷰, 게임메카 체험 기사')});

add('2.0 첫 달은 1,700만 달러를 중심으로 본다','night',k=>{const X0=130,dx=78,B=846,Y=v=>B-v*17,P=V.map((q,i)=>[X0+i*dx,Math.round(Y(q[1]))]),E=P[10],R=[[26,46,'낙관','2월 수준',410],[17,62,'중심','4월 수준',557],[10,46,'보수','10월 수준',704]],XR=1230;
 return k.back({word:'FORECAST'})+k.head2('판단','2.0 첫 달은 1,700만 달러를 중심으로 본다')+k.page('10',40)
 +k.hatch(96,300,E[0]-96,B-300,'#2e2e2c',16,1.6)
 +k.poly([E,[XR,364],[XR,750]],null,{g:[[0,'#fff01f',10],[100,'#fff01f',62]],ga:0,n:'RANGE'})
 +R.map((q,i)=>k.poly([E,[XR,q[4]-(i==1?30:8)],[XR,q[4]+(i==1?30:8)]],null,{g:[[0,'#fff01f',50],[100,i==1?'#ffffff':'#fff01f']],ga:0,n:'BEAM'})).join('')
 +k.S(0,0,1920,1080,`<g fill=none stroke="#fff" stroke-opacity=.2 stroke-width=2>${[90,150,240].map(r=>`<path d="M${E[0]+r*.8} ${E[1]-r*.6}A${r} ${r} 0 0 1 ${E[0]+r*.8} ${E[1]+r*.6}"/>`).join('')}</g>`)
 +k.line([[96,B],[E[0]+40,B]],'#ffffff',3)+k.line(P,'#ffffff',9,{n:'REVENUE'})+k.dot(E[0],E[1],15,'#fff01f',{line:'#ffffff',lw:6})
 +[[0,52,-26],[3,44,-34],[4,0,22],[9,-6,-60]].map(([i,a,b])=>k.num(P[i][0]+a,P[i][1]+b,V[i][1].toFixed(1),36,{a:'c',w:700})).join('')
 +V.map((q,i)=>i%2==0?k.cap(P[i][0],B+12,q[0],{a:'c',c:'#fff'}):'').join('')+k.cap(1824,322,'2.0 첫 달',{a:'r',c:'#fff',w:700,s:24})
 +R.map((q,i)=>{const m=i==1,y=q[4]-q[1],h=2*q[1];return k.group('CASE '+q[2],k.rect(XR,y,1824-XR,h,null,{g:m?[[0,'#ffffff'],[100,'#ecece8']]:[[0,'#2c2c2c'],[100,'#101010']],sh:[34,12,90,55],n:'ROW'})+k.rect(XR,y,10,h,'#fff01f',{n:'PORT'})+k.head(XR+44,y+(m?18:12),q[2],{s:m?46:36,lh:m?56:44,c:m?'#141414':'#fff'})+k.cap(XR+46,y+(m?78:54),q[3],{c:m?'#5e5e5c':'#c4c4c0'}))+k.num(1796,y+(m?10:16),String(q[0]),m?112:62,{a:'r',w:m?800:600,c:m?'#141414':'#fff'})}).join('')
 +k.point('전작 팬이 돌아오면 위로, 기존 유저만 반응하면 아래로',{w:860})+k.src('첫 달 모바일 매출, 단위 백만 달러. 과거 달과 비교해 세운 가정이며 통계 예측이 아닙니다.')});

add('기대할 만하다. 단, 둘째 달까지 보고 정한다.','field',k=>k.back({word:'CHECK'})+k.head2('판단','').replace(/<div class="t"[^>]*data-ph[\s\S]*?<\/div>/,'')
 +ph(k.display(90,232,'기대할 만하다.\n단, 둘째 달까지 보고 정한다.',{s:100,lh:128}))
 +[['둘째 달 모바일 매출','1,200만 달러 이상','중심값의 70%를 지키면 유지력이 생긴 것'],['스팀 최고 동시 접속','10,422명 초과','11월 25일에 세운 지금까지의 최고 기록'],['아난타 출시 이후 순위','1월 15일 이후','경쟁작이 나온 뒤에도 자리를 지키는지'],['로그라이크 새 특성','매 버전 추가','새 조합이 끊기면 반복 재미도 끊긴다']].map((q,i)=>{const x=96,y=534+i*116,w=1728,h=100;return k.group('CHECK '+(i+1),k.rect(x,y,w,h,null,{g:[[0,'#1a1a1a'],[70,'#1f1f1f'],[100,'#6b6400']],ga:0,sh:[26,10,90,38],n:'ROW'})+k.rect(x,y,w,5,'#a9a9a9')+k.num(x+34,y+20,'0'+(i+1),64,{w:300,c:'#fff'})+k.body(x+156,y+10,q[0],{c:'#fff',w:700,s:30,lh:44})+k.cap(x+156,y+56,q[2],{c:'#d0d0cc'})+k.head(x+w-140,y+14,q[1],{a:'r',s:50,w:800,lh:72,c:'#fff01f'})+k.dot(x+w-66,y+52,27,'#1f1f1f',{line:'#fff01f',lw:5,n:'CHECK BOX'}))+k.dots(x,y+5,w*.6,h-5)}).join('')
 +k.src('출시 뒤 확인되면 오른쪽 동그라미를 채웁니다.'));

add('출처와 한계','signal',k=>k.back({word:'SOURCE'})+k.head2('출처','출처와 한계')+k.page('12',140)+k.card(96,268,1728,680)
 +[['월별 매출','gacha.gg (2026년 11월까지). 모바일만 집계한 추정치'],['업데이트와 매출','PocketGamer.biz와 AppMagic (7월 28일), Noisy Pixel'],['PC·PS5 비중','游戏陀螺 (출시 첫 2주), gacha.gg (10월 전체 추정, 오차 큼)'],['스팀 기록','SteamDB (11월 25일 최고 동시 접속)'],['2.0 내용','인벤, 뉴스투온, 게임뷰, 디스이즈게임, 게임메카, AUTOMATON'],['경쟁작 일정','Gematsu (아난타 2027년 1월 15일)']].map((q,i)=>{const y=322+i*92;return k.rect(140,y,300,72,'#1a1a1a')+k.rect(440,y,1340,72,i%2?'#ffffff':'#f1f1ef',{line:'#dcdcd9',lw:1.5})+k.body(416,y+14,q[0],{a:'r',w:600,c:'#fff'})+k.body(472,y+14,q[1])}).join('')
 +k.point('체험 기사는 개발 중인 버전 기준. 판단은 직접 플레이로 확인한 것이 아니다',{w:1080})+k.src('매출은 모두 외부 업체의 추정치입니다.'));
module.exports={brand:'ENDFIELD',slides:S};
