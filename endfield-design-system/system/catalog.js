/* The catalogue: every screen has one job, one name, one number. The broadcast name stays as a note.
   code = shelf + running number. fam = which style family it belongs to: a deck keeps one family and borrows one more at most. */
(function(EF){'use strict';
EF.families={live:{n:'방송형',d:'파란 바탕과 큰 영문. 발표, 소식의 뼈대'},game:{n:'게임 화면형',d:'종이판, 검은 머리줄, 노란 선택 표시. 고르고 따지는 설명'},data:{n:'분석판형',d:'흰 판과 한 가지 강조색. 숫자와 근거'},event:{n:'이벤트형',d:'밝고 가벼운 그림판. 행사, 선물, 초대'},hero:{n:'주인공형',d:'인물이나 물건 하나가 화면을 채움'}};
const C=[
['CV','표지와 장 제목','자료를 열고, 장을 바꾸고, 주제를 세울 때',[
 ['title','큰 제목 표지','제목 하나를 크게','live'],['protocol','주제 선언 표지','주제 이름과 다룰 것 다섯','game'],['choco','기념일 표지','날짜를 외우게 하는 표지','event'],['product','제품 공개 표지','이름과 물건 하나','hero'],['invite','초대장 표지','언제 어디로 오라는 한 장','event']]],
['SB','인물과 물건','한 사람이나 물건 하나를 주인공으로 세울 때',[
 ['debut','인물 소개, 어두운 판','분위기 있는 첫 등장','hero'],['bright','인물 소개, 밝은 판','시원하고 가벼운 첫 등장','hero'],['pickup','인물 배너','인물과 기간, 이름','hero'],['outfit','화보','한 사람의 새 모습과 소품 둘','hero'],['lineup','여러 명 진열','다섯을 같은 크기로 세우기','event'],['object','물건 하나','결과물 하나를 크게','hero'],['weapon','물건과 특징 셋','도구 하나의 등급과 특징','hero'],['gearset','묶음 셋','세트마다 대표 하나와 구성품','live'],['pass','구성품 나란히','한 묶음에 든 다섯 가지','live'],['exchange','새 물건 진열','종류별 진열대 셋','live']]],
['NW','소식과 안내','새로 생긴 일, 행사, 받을 것을 알릴 때',[
 ['guide','핵심 소식 하나','가장 중요한 소식과 받을 것 넷','live'],['edge','소식 하나 자세히','이름, 날짜, 설명 한 벌','event'],['weekly','가벼운 소식','매주 하는 일, 참여 안내','event'],['echo','긴장감 있는 소식','어려운 도전, 경쟁','hero'],['supply','기간 한정 알림','마감이 있는 일','event'],['concert','행사 안내','언제, 어디서, 순서 셋','event'],['journey','이야기로 초대','돌아보기, 추억','event'],['tilt','참여 방법','실물 한 장과 하는 법','event'],['gift','날마다 받기','하루에 하나씩 셋','event'],['benefits','받는 것 총정리','혜택 전부를 한 장에','event'],['hub','할 일 모음','메뉴와 진행 중인 일','game']]],
['EX','설명과 구조','무엇이 어떻게 돌아가는지 보여 줄 때',[
 ['board','사진으로 정리','사진 묶음 둘','live'],['hud','화면 짚어 설명','사진 한 장에서 볼 곳','data'],['trait','용어 풀이','낱말 하나의 뜻','game'],['ship','전체 그림과 상태','전체 위에 부분별 상태','game'],['stage','켜진 곳만 설명','한 판 안의 관계','game'],['team','자리 배치','누가 어느 자리에','game'],['purse','자원 나눠 쓰기','하나를 여럿이 나눠 쓰는 구조','data'],['react','조합표','둘이 만나면 무엇이 되나','data'],['breaker','단계별 필요량','채워야 열리는 것','data'],['lanes','언제 생기고 사라지나','자원 셋의 수명','data'],['merge','모아서 하나로','재료 셋이 결과 하나로','game'],['parts','결과를 만든 부품','언제 모은 무엇으로','game']]],
['CM','비교와 선택','둘 이상을 견주거나 고르게 할 때',[
 ['relic','둘이나 셋 중 하나','대안 카드 비교','game'],['route','갈래 비교','쉬운 길과 어려운 길','game'],['dialog','고르고 확인하기','선택지 둘과 확인 단추','game'],['panes','좋은 점과 걸리는 점','두 편으로 나눈 판단','data'],['versus','가져온 것과 더한 것','원본들과 새 것 견주기','data'],['rivals','같은 기준 비교표','여러 대상을 기준별로','data'],['triptych','세 장면 비교','단계나 전후 사진 셋','live'],['dial','단계와 등급','한 단계씩 올라가는 조건','game'],['moment','결정과 대가','되돌릴 수 없는 선택','game'],['causes','갈라지는 이유','같은 출발, 다른 결과','data']]],
['DT','숫자와 변화','값이 얼마이고 왜 바뀌었는지 말할 때',[
 ['gauge','값이 변한 까닭','막대마다 이유 한 줄','data'],['months','여러 대상의 흐름','선 그래프와 읽을 것','data'],['trend','값의 높낮이','오르내림과 한 번의 결과','data'],['spike','평소와 최고','두 값의 차이','data'],['ledger','낸 것과 돌려받은 것','손해와 회수의 시간 차','data'],['gapline','빈 시간과 평가','기다리는 구간과 반응','data'],['census','기준별 분류','전부를 나눈 비중','data'],['position','두 기준의 지도','어디에 서 있나','data'],['settle','결과 결산','잃은 것, 얻은 것, 누가 얼마나','game'],['record','최종 기록','성과표와 구성','game']]],
['FL','순서와 목록','차례를 보여 주거나 많은 것을 모아 보일 때',[
 ['roadmap','순서 안내','사진 카드 두 줄','live'],['nodes','진행 경로','지나온 단계와 다음','game'],['relay','이어달리기','사람별 순서와 남은 상태','data'],['voyage','지도 위 거점','길과 거점, 위험','game'],['codex','종류 모아 보기','많은 항목을 한 화면에','game'],['roster','명단','모인 것 전부와 오가는 것','data']]],
['ED','결론과 마무리','한마디로 맺고 다음 할 일을 넘길 때',[
 ['thesis','결론과 숫자 셋','결론을 받치는 숫자','data'],['verdict','판정','앞선 것, 비슷한 것, 밀린 것','data'],['answer','문제와 해답 둘','문제 둘에 해답 둘','data'],['moves','제안','지금, 바꿀 것, 확인할 숫자','data'],['origins','출처와 기준','자료와 계산 방법','data']]]];
EF.catalog=C.map(([code,n,d,l])=>({code,n,d,items:l.map(([k,name,use,fam],i)=>({k,id:code+'-'+String(i+1).padStart(2,'0'),n:name,use,fam}))}));
EF.entry={};for(const g of EF.catalog)for(const e of g.items){e.g=g.n;e.gc=g.code;EF.entry[e.k]=e;EF.entry[e.id]=e;const s=EF.scenes[e.k];if(s){e.air=s.n;for(const t in s.tones)s.tones[t].n=s.tones[t].n.replace(/ \([^)]*\)/,'');e.tones=Object.keys(s.tones).filter(t=>e.k!=='settle'||s.tones[t].w);s.name=e.n;s.code=e.id;s.shelf=g.n}}
/* the 21 base designs: a neutral name and where it belongs */
const L={signal:['신호','발표의 표지, 장 제목','live'],cobalt:['코발트 진열','구성품과 새 물건','live'],board:['하늘 정리판','사진과 순서 정리','live'],split:['반쪽 소식판','소식 하나 자세히','event'],festival:['잔치','선물과 혜택','event'],goods:['흰 진열대','물건과 제품','hero'],operator:['인물 화보','어두운 인물 소개','hero'],armament:['장비 설명','물건과 특징','hero'],outfit:['잡지','새 모습 공개','hero'],party:['야외 모임','가벼운 모임, 초대','event'],glitch:['마감 알림','기간이 정해진 일','event'],console:['상황판','전체 상태','game'],protocol:['편성판','규칙과 배치','game'],voyage:['항로','경로와 거점','game'],theatre:['초대 극장','기념일, 저녁 행사','event'],stage:['공연 무대','공연, 큰 행사','event'],opener:['이야기 표지','새 이야기 시작','hero'],hub:['할 일 화면','메뉴와 할 일','game'],field:['지도','장소와 구역','game'],flow:['공정','순서와 흐름','game'],dossier:['기록철','인물 자료, 사건 기록','hero']};
EF.lookEntry={};EF.lookOrder.forEach((k,i)=>{const [n,use,fam]=L[k];EF.lookEntry[k]={k,id:'BG-'+String(i+1).padStart(2,'0'),n,use,fam};if(EF.looks[k]){EF.looks[k].name=n;EF.looks[k].code='BG-'+String(i+1).padStart(2,'0')}});
/* one hue for a whole deck: the closest colour each screen has */
const NEAR={yellow:['yellow','gold','lemon','sun','signal','sand','silk','lime'],amber:['amber','gold','sand','orange','sun','lemon','yellow','silk'],cobalt:['cobalt','blue','navy','sky','indigo','night','cyan','teal','silver','ink','mint'],red:['red','crimson','coral','rose','plum','pink','orange'],orange:['orange','coral','sand','sun','amber','gold','crimson','yellow','red'],jade:['jade','green','mint','lime','moss','teal','olive','cyan']};
EF.toneFor=(scene,hue)=>{const T=EF.entry[scene].tones;return (NEAR[hue]||[hue]).find(t=>T.includes(t))||T[0]};
/* a set = pages in the order they are told. one family, one hue */
EF.sets=[
 {k:'analysis',n:'분석 보고서',d:'구조를 풀고 숫자로 판단하는 자료',hue:'cobalt',fam:'data',pages:['title','thesis','hud','purse','census','rivals','months','causes','verdict','moves','origins']},
 {k:'weekly',n:'업무 보고',d:'한 일, 막힌 일, 정할 일',hue:'jade',fam:'data',pages:['edge','settle','months','ledger','route','moves']},
 {k:'system',n:'규칙과 시스템 설명',d:'처음 보는 사람에게 구조를 가르칠 때',hue:'yellow',fam:'game',pages:['protocol','dial','stage','lanes','merge','codex','trait','panes']},
 {k:'news',n:'업데이트 소식',d:'바뀐 것 여럿을 묶어 알릴 때',hue:'cobalt',fam:'live',pages:['title','guide','board','roadmap','edge','exchange','benefits']},
 {k:'person',n:'인물, 팀 소개',d:'한 사람이나 팀이 주인공일 때',hue:'red',fam:'hero',pages:['debut','triptych','weapon','outfit','merge','pickup']},
 {k:'product',n:'제품 소개',d:'물건을 보여 주고 고르게 할 때',hue:'orange',fam:'hero',pages:['product','object','weapon','gearset','rivals','dialog']},
 {k:'event',n:'행사 안내',d:'초대부터 신청까지',hue:'orange',fam:'event',pages:['invite','concert','lineup','tilt','gift','voyage','dialog']},
 {k:'plan',n:'계획과 제안',d:'문제를 보이고 다음 길을 고르게 할 때',hue:'cobalt',fam:'data',pages:['title','position','answer','route','nodes','moment','moves']},
 {k:'record',n:'돌아보기',d:'지난 일을 이야기로 정리할 때',hue:'orange',fam:'game',pages:['journey','nodes','gauge','parts','ledger','record']}];
})(EF);
