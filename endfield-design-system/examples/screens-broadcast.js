/* Every broadcast screen type with made-up content: a lunar base called "달 뒷면 기지". Photos: NASA, see examples/photos/credits.md */
const B=require('../kit/broadcast.js'),s=(title,draw)=>({title,theme:'board',draw:k=>draw(B(k))});
module.exports={slides:[
 s('여는 화면',b=>b.chapter({word:'ENDFIELD',far:'fans@.5,.4',near:'plume',title:'봄 *정기 소식*',sub:'새 지역 하나, 새 장비 셋, 바뀌는 규칙 셋'})),
 s('이야기',b=>b.story({en:'THE FAR SIDE',far:'dawn@.5,.5',title:'해가 뜨지 않는 *열나흘*',body:'달의 밤은 지구의 보름만큼 길다.\n그동안 기지는 모아 둔 빛으로만 산다.'})),
 s('새 지역',b=>b.unlock({word:'UNLOCK',far:'glacier',near:'snow',title:'먼저 열리는 *얼음 바다*',tag:'늘 열려 있음',body:'앞 이야기를 끝내지 않아도 바로 갈 수 있다.\n안내 임무가 줄거리를 짧게 알려 준다.'})),
 s('소개',b=>b.intro({word:['LUNAR','ORBIT'],far:'window',art:'scope',no:'NEW ORBITER / 07',line:'먼저 본 것이\n먼저 도착한다',sub:'달 뒷면을 처음 비춘 관측선'})),
 s('뽑기',b=>b.pickup({far:'fire',near:'plume',art:'suit',kind:'첫 비행',title:'먼지 속의 사람',when:['기간','2027/*4/1* - 2027/*4/21*'],body:'아무도 가지 않은 곳에 먼저 발자국을 남긴다.\n첫 비행 기간에는 절반만 든다.'})),
 s('장비',b=>b.gear({word:'ENGINE',land:'dune',art:'engine',en:'ENDFIELD ARMAMENTS',specs:['오래 버틴다','추위에 강하다','빨리 식는다'],kind:'주 엔진',title:'*긴 숨*',body:'한 번 켜면 스무날을 멈추지 않는다.\n식히는 데 하루면 된다.'})),
 s('물건 묶음',b=>b.cards({word:'NEW GEAR',far:'snow',kind:'새 장비',title:'기지에 *들어온 것*',items:[{art:'scope',rot:20,kind:'관측',name:'먼눈',note:'구름 너머를 본다\n한 번에 이틀치'},{art:'engine',kind:'추진',name:'긴 숨',note:'스무날을 버틴다\n연료는 절반'},{art:'suit',kind:'작업복',name:'두꺼운 낮',note:'영하 백 도에서\n여덟 시간'}],note:'셋 모두 얼음 바다에서 나오는 재료로 만든다.'})),
 s('시즌',b=>b.season({word:'ENDFIELD',far:'stand',land:'dunered',art:'suit',kind:'새 시즌',title:'긴 밤의 *메아리*',rows:[['먼지','1차','2027/*4/1*'],['고요','2차','2027/*4/22*']],note:'같은 적을 다른 빛 아래에서 다시 만난다.'})),
 s('강한 상대',b=>b.threat({word:'TYRANT',far:'fire',art:'engine',kind:'NEW 상시 도전',title:'「꺼지지 않는 불」 *폭군*',when:'2027/*4/8* 부터',body:'세 번 식혀야 멈춘다. 식힐 때마다 방식이 바뀐다.'})),
 s('기록',b=>b.record({far:'duneink',art:'scope',kind:'NEW 기간 행사',title:'「첫 관측의 기록」',when:['기간','2027/*4/2* - *4/23*'],body:'처음 찍은 사진 네 장을\n그때 장비 그대로 다시 찍는다.'})),
 s('조건',b=>b.terms({word:'CONDITION',far:'city',title:'새로운 *조건 셋*',items:[{art:'dune@.5,.5,3',icon:'weather-windy',name:'먼지바람',note:'멀리서 쏜 것이\n절반만 닿는다'},{art:'snow@.5,.8,3',icon:'snowflake',name:'긴 추위',note:'가만히 있으면\n발이 언다'},{art:'aurora@.4,.4,2',icon:'eye',name:'빛의 막',note:'상대의 남은 힘이\n보이지 않는다'}]})),
 s('재충전',b=>b.refill({far:'fans',icon:'flash',en:'RECHARGE',kind:'기간 행사',title:'긴 낮 *충전*',when:['2027/*04/20*','시작'],body:'열흘 동안 전력이 두 배로 찬다.\n놓친 날은 하루까지 돌려받는다.'})),
 s('기능 묶음',b=>b.board({far:'snow',kind:'NEW 놀이',title:'풍경 기록',when:'2027/*4/1* 부터',items:[{art:'aurora@.45,.4,1.2',name:'오늘의 풍경',note:'찍은 자리와 시간이 함께 남는다'},{art:'city@.5,.8,1.6',name:'함께 보는 지도',note:'다른 사람의\n사진을 본다'},{art:'window@.5,.5,1.4',name:'사진 보관함',note:'백 장까지\n보관한다'},{art:'glacier@.3,.4,1.3',name:'지난 기록',note:'날짜순으로\n정리한다'}]})),
 s('시즌 보상',b=>b.pass({far:'snow',head:'fire@.7,.6',title:'비행 *증서*',tag:'첫 봄',en:'FLIGHT PASS',items:[{art:'dawn@.5,.5,1.4',kind:'배경',at:'1',name:'얇은 아침',note:'첫날 바로 받는다'},{art:'suit@.5,.0,1.5',kind:'옷',at:'10',name:'두꺼운 낮',note:'사흘이면 닿는다'},{art:'aurora@.45,.35,1.3',kind:'조명',at:'20',name:'빛의 막',note:'방 벽에 비춘다'},{art:'fans@.5,.8,2.2',kind:'가구',at:'30',name:'큰 바람',note:'세 가지 속도'},{art:'engine@.7,.6,1.5',kind:'장비',at:'50',name:'긴 숨',note:'끝까지 간 사람만'}],note:'하루 임무만 해도 5주면 끝까지 간다.'})),
 s('앞으로의 길',b=>b.roadmap({word:'NEXT',land:'dune',title:'남은 *올해 일정*',stops:[['봄','얼음 바다 공개'],['여름','여덟 명이 함께'],['가을','가라앉은 도시'],['겨울','2부 시작']],on:0,body:'여름 이후 일정은 바뀔 수 있다.'}))]};
