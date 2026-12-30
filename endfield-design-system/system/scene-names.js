/* scene names: what each design was used to talk about on air. People ask for "the Warfarin one", not "first appearance of a person". */
(function(EF){'use strict';
const S=EF.scenes;
const G=[['방송 진행',[['title','버전 정보 타입','장 제목'],['guide','신규 버전 가이드 타입','핵심 공지'],['board','로도스 아일랜드 타입','사진으로 정리'],['roadmap','플레이 규칙 타입','순서 안내']]],
['인물',[['debut','와파린 타입','어두운 인물 첫 등장'],['bright','남치 타입','밝은 인물 첫 등장'],['triptych','잠재 능력 타입','세 장면 비교'],['pickup','헤드헌팅 타입','인물 배너'],['lineup','6성 자유 선택 타입','여러 명 중 고르기'],['outfit','신규 의상 타입','화보와 스타일']]],
['장비',[['weapon','신규 무기 타입','물건 하나의 능력치'],['gearset','장비 세트 타입','묶음 세 개']]],
['콘텐츠 규칙',[['protocol','파괴된 프로토콜 타입','이름과 보상'],['trait','프로토콜 특성 타입','규칙 하나 뜻풀이'],['team','프로토콜 편성 타입','자리와 역할 배치'],['voyage','소생의 항로 타입','경로와 거점 고르기'],['echo','전쟁의 메아리 타입','어려운 도전']]],
['이벤트',[['edge','칼리의 여행기 타입','이벤트 하나 소개'],['weekly','주간 여행기 타입','가볍게 참여하기'],['journey','여정의 발자취 타입','그림 속 이야기'],['invite','복귀 초대 타입','초대장'],['tilt','대박 행운권 타입','실물 안내'],['supply','이성 보급 타입','기간 한정']]],
['보상',[['gift','축제의 선물 타입','날마다 받기'],['benefits','혜택 안내 타입','받는 것 모두 보기'],['pass','프로토콜 통행증 타입','구성품 나란히']]],
['게임 화면',[['hub','이벤트 센터 타입','메뉴와 할 일'],['nodes','작전 파일 타입','진행 경로'],['dialog','메인 선행 해제 타입','고르고 확인하기']]],
['상품',[['object','제강호 모형 타입','물건 하나'],['product','E.F.F.E.C.T 이어폰 타입','제품 공개']]]];
EF.sceneGroups=G.map(([g,l])=>({g,k:l.map(x=>x[0])}));for(const [g,l] of G)for(const [k,n,r] of l){S[k].n=n;S[k].role=r;S[k].g=g}
})(EF);
