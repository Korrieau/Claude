/* Choosing: what the page has to do decides the look. Read off how the 12/29 broadcast switches design with content. */
(function(EF){'use strict';
EF.purposes=[
 {k:'talk',n:'발표, 보고',d:'이야기를 장으로 나누고 근거를 차례로 보여 줄 때',look:'signal',also:['cobalt','board','split','console'],why:'방송은 장이 바뀔 때만 신호 판을 쓰고, 설명은 코발트, 정리는 하늘색으로 넘깁니다. 셋을 한 벌로 씁니다.',set:[['signal','cover'],['board','board'],['signal','section'],['cobalt','cards'],['cobalt','stats'],['cobalt','compare'],['board','table'],['signal','closing']]},
 {k:'news',n:'소식, 업데이트',d:'새로 생기거나 바뀐 것을 묶어서 알릴 때',look:'board',also:['cobalt','signal','console'],why:'진행자가 여러 소식을 다시 짚는 자리마다 이 정리판이 나옵니다.',set:[['cobalt','cover'],['board','board'],['cobalt','list'],['cobalt','schedule'],['board','closing']]},
 {k:'event',n:'이벤트 하나 안내',d:'기간과 참여 방법이 있는 행사 하나',look:'split',also:['party','glitch','stage'],why:'한 행사에 색 하나. 왼쪽 색판에 이름과 날짜, 오른쪽에 내용을 둡니다.',set:[['split','hero'],['split','steps'],['split','schedule'],['split','cards']]},
 {k:'gift',n:'혜택, 선물',d:'무엇을 얼마나 받는지 기분 좋게 보여 줄 때',look:'festival',also:['party','goods','board'],why:'노랑·주황·연두가 섞인 바탕은 방송에서 선물 구간에만 나옵니다.',set:[['festival','cover'],['festival','steps'],['festival','stats'],['festival','list']]},
 {k:'person',n:'인물, 캐릭터',d:'한 사람을 주인공으로 세울 때',look:'operator',also:['armament','outfit','theatre'],why:'인물이 화면을 가득 채우고 이름은 작게. 색은 인물의 옷에서 가져옵니다.',set:[['operator','cover'],['operator','hero'],['operator','cards'],['operator','quote'],['operator','detail']]},
 {k:'spec',n:'장비, 제품 사양',d:'하나를 크게 두고 성능을 설명할 때',look:'armament',also:['operator','console','voyage'],why:'어두운 바탕에 조명 하나. 물건의 테두리와 숫자가 살아납니다.',set:[['armament','hero'],['armament','stats'],['armament','compare'],['armament','list']]},
 {k:'lookbook',n:'의상, 화보',d:'사진이 주인공이고 글이 적을 때',look:'outfit',also:['operator','goods'],why:'잡지처럼 큰 글자를 사진 뒤로 밀어 넣습니다.',set:[['outfit','cover'],['outfit','hero'],['outfit','cards']]},
 {k:'shop',n:'상품, 판매',d:'실제로 살 수 있는 물건',look:'goods',also:['festival','outfit'],why:'흰 바탕과 노란 표시선. 물건의 색을 방해하지 않습니다.',set:[['goods','cover'],['goods','hero'],['goods','cards'],['goods','table']]},
 {k:'limited',n:'기간 한정, 긴급',d:'시간이 정해진 것을 눈에 띄게',look:'glitch',also:['split','voyage','opener'],why:'깨진 화면과 노란 띠는 "지금만"이라는 뜻으로만 씁니다.',set:[['glitch','hero'],['glitch','stats'],['glitch','list']]},
 {k:'tool',n:'작업 화면, 도구',d:'고르고 비교하고 확인하는 화면',look:'console',also:['protocol','voyage'],why:'게임 안 관리 화면의 문법. 회색 바탕, 검은 머리줄, 노랑은 고른 것과 누를 것에만.',set:[['console','detail'],['console','list'],['console','stats'],['console','result']]},
 {k:'rule',n:'규칙, 전략',d:'단계와 선택지, 확률이 있는 설명',look:'protocol',also:['console','voyage'],why:'종이 위의 말판처럼 육각 표식과 등급 색으로 구분합니다.',set:[['protocol','cover'],['protocol','cards'],['protocol','steps'],['protocol','detail'],['protocol','result']]},
 {k:'mission',n:'임무, 진행 상황',d:'목표와 위험, 남은 일을 보여 줄 때',look:'voyage',also:['console','opener'],why:'검은 바탕과 레이더. 하늘색은 정보, 주황은 할 일입니다.',set:[['voyage','cover'],['voyage','list'],['voyage','stats'],['voyage','result']]},
 {k:'invite',n:'초대, 기념',d:'평소와 다른 특별한 날',look:'theatre',also:['stage','party'],why:'다른 업종과 손잡을 때는 공업 문법을 통째로 벗습니다. 명조체와 금색 액자.',set:[['theatre','cover'],['theatre','hero'],['theatre','schedule'],['theatre','closing']]},
 {k:'show',n:'공연, 모임',d:'날짜와 장소가 있는 현장 행사',look:'stage',also:['theatre','party','split'],why:'무대 조명 같은 원과 큰 날짜. 아래는 비워 안내를 둡니다.',set:[['stage','cover'],['stage','schedule'],['stage','cards'],['stage','closing']]},
 {k:'teaser',n:'예고, 첫 공개',d:'짧고 강하게 이름만 남길 때',look:'opener',also:['voyage','glitch','signal'],why:'다음 이야기를 부르는 자리. 큰 영문이 먼저 때리고 설명은 뒤에 옵니다.',set:[['opener','cover'],['opener','hero'],['opener','quote']]}];
/* what the content does -> which form */
EF.fields={cover:['title','kicker','sub','date','icon','img'],section:['title','sub','icon'],hero:['title','kicker','sub','date','big','icon','img','items'],cards:['title','tag','items'],steps:['title','tag','items'],list:['title','tag','items'],schedule:['title','tag','axis','items'],compare:['title','tag','items'],stats:['title','tag','chart','items'],board:['title','tag','groups'],quote:['title','who','sub','img'],detail:['title','tag','date','items'],result:['title','tag','date','big','bigd','items'],table:['title','tag','table'],closing:['title','sub','items']};
EF.forLook=(look)=>EF.purposes.filter(p=>p.look===look||p.also.includes(look));
})(EF);
