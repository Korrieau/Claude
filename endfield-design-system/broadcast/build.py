"""build.py measures.json motion.json : notes.psv + measurements -> 12 segment files, screens.csv, README"""
import json,sys,csv,statistics as st
D=json.load(open(sys.argv[1]));M={r['i']:r for r in json.load(open(sys.argv[2]))}
K=dict(title='장 제목',person='인물',weapon='무기',outfit='의상',triptych='단계 비교',split='소식 한 가지',cobalt='받을 것 목록',board='다시 보기 판',guide='핵심 공지',festival='1주년 선물',event='색이 따로인 행사',hub='이벤트 센터',ui='게임 화면',map='지도',field='실제 조작',film='소개 영상',protocol='규칙 설명',glitch='기간 한정 보급',collab='남과 만나는 자리',live='현장 행사',goods='상품',place='풍경',skip='진행자')
N=[]
for l in open('notes.psv'):
    p=l.rstrip('\n').split('|')
    for i in map(int,p[0].split(',')):N.append(dict(i=i,kind=p[1],name=p[2],comp=p[3],why=p[4],lay=p[5],use=p[6],same=[D[int(j)]['w'] for j in p[0].split(',') if int(j)!=i]))
N.sort(key=lambda n:D[n['i']]['s'])
Z=['왼쪽 위','위 가운데','오른쪽 위','왼쪽 가운데','한가운데','오른쪽 가운데','왼쪽 아래','아래 가운데','오른쪽 아래']
def mo(i):
    m=M[i]
    if m['live']>=5:return '계속 움직이는 영상.'
    if m['build']==0 and m['live']<.5:return '단칼로 바뀌고 끝까지 멈춰 있다.'
    q=m['nine'];a,b=min(q),max(q);s=f"{m['build']:.1f}초에 걸쳐 자리를 잡는다."
    if b-a>=.6 and b<3:s+=f" 가장 먼저 멈추는 곳은 {Z[q.index(a)]}({a:.1f}초), 마지막은 {Z[q.index(b)]}({b:.1f}초)."
    return s+(' 뒤 그림은 계속 움직인다.' if m['live']>=1.2 else '')
S=[('01','open','열기','19:25',1165,1504,'새해 인사와 1주년 이야기로 시작해 버전 대표 그림, 이야기 예고편으로 넘어간다. 설명이 없고 이름만 남기는 구간이라 글자 판을 거의 쓰지 않고 그림 위에 바로 이름을 얹는다.'),
('02','version-summary','버전 정보 요약 영상','25:08',1504,1731,'3분 40초 안에 스무 가지 소식을 훑는다. 진행자가 없으므로 화면이 스스로 말한다. 그래서 모든 판이 차례로 켜지고, 뒤에서 다시 나올 디자인이 여기에 미리 다 등장한다. 위아래를 검게 닫은 영화 비율도 이 구간의 표시다.'),
('03','story-operators','이야기와 신규 오퍼레이터','28:52',1731,2880,'장 제목 → 기록 영상 → 인물 소개 → 기술 설명을 와파린, 남치 순서로 두 번 되풀이한다. 틀이 같아서 두 번째 인물은 색만으로 구별된다. 기술 설명은 실제 전투 위에 이름표만 얹는다.'),
('04','outfits','꾸미기','48:00',2880,3112,'옷은 잡지, 고르는 화면은 게임. 같은 옷을 화보와 실제 화면으로 번갈아 보여 준다. "무료로 드리면 어떨까요?"를 말하는 동안 화보를 멈춰 세운다.'),
('05','new-map','로도스 아일랜드와 새 지도','51:53',3112,3805,'함선 소개 영상은 방송에서 가장 어둡고 움직임이 크다. 구역마다 색 하나(기관 주황, 물류 파랑, 의료 흰색과 빨강)를 준다. 이어 실제 지도와 시설 화면으로 "정말 쓸 수 있다"를 보이고, 사진 정리판으로 접는다.'),
('06','management','경영','63:26',3805,4350,'소개 영상은 장난감 같은 축소 모형과 회색 종이, 실제 설명은 게임 화면 스무 장. 화면이 많은 대신 모두 같은 문법(목록, 주인공, 근거)이라 길을 잃지 않는다.'),
('07','voyage-defense','소생의 항로와 갑판 방어','72:35',4350,4524,'지도에서 고르고, 결과를 보고, 싸우고, 보상을 받는 한 바퀴를 실제 순서대로 보여 준다. 검은 바탕에 금색과 하늘색. 중요한 말에서만 띠가 화면을 가른다.'),
('08','broken-protocol','파괴된 프로토콜','75:28',4524,5558,'방송에서 가장 긴 17분. 낯선 영상 → 규칙 설명 → 실제 한 판 → 결산 → 보상. 종이 같은 회색 바탕, 뒤집힌 삼각형, 육각 문양을 처음부터 끝까지 유지해 하나의 게임 속 게임으로 느끼게 한다.'),
('09','version-events','늘 있는 콘텐츠와 버전 이벤트','92:44',5558,6036,'한 화면에 소식 하나씩, 진행자의 말에 맞춰 넘긴다. 화면은 모두 단칼로 바뀌고 멈춰 있다. 이벤트마다 색이 다르지만 이름, 날짜, 보상의 자리는 같다.'),
('10','anniversary','기념의 축제','100:41',6036,6540,'받을 것을 말하는 구간. 노랑, 주황, 연두가 한꺼번에 나오는 곳은 여기뿐이다. 선물이 아닌 소식(돌아보기, 이름 바꾸기 권)은 같은 구간에서도 축제색을 쓰지 않는다.'),
('11','improvements','버전 최적화','109:05',6540,6930,'불편을 고친 이야기라 화려한 판 대신 실제 화면을 보여 주고, 왼쪽 아래에 파란 꼬리표로 무엇이 바뀌었는지만 적는다.'),
('12','brand-goods-next','협업, 상품, 다음 버전','115:34',6930,7700,'게임 밖 이야기. 영화는 영화 비율, 카페와 방송은 극장과 갈색 벽, 상품은 흰 바탕과 노란 표시선. 게임의 공업 문법에서 멀어질수록 진짜 세상 이야기라는 뜻이 된다. 끝은 첫 장 제목과 같은 날개로 닫는다.')]
hx=lambda p:' '.join(f'`{a}` {b}%' for a,b in p[:4])
for no,slug,ti,t0,a,b,intro in S:
    L=[n for n in N if a<=D[n['i']]['s']<b and n['kind']!='skip'];o=[f'# {no}. {ti} ({t0}~)','',intro,'',f'화면 {len(L)}개. 색 비율, 밝기, 머문 시간, 멈추기까지 걸린 시간은 1080p 원본에서 잰 값이고, "이유"는 진행자의 말과 화면을 맞춰 읽은 해석입니다.','']
    for n in L:
        r=D[n['i']];o+=[f"## {r['w']} {n['name']}",f"- **구성:** {n['comp']}",f"- **이유:** {n['why']}",f"- **층과 질감:** {n['lay']}",f"- **움직임:** {mo(n['i'])}",f"- **수치:** {r['e']-r['s']:.0f}초 동안 화면에 있음, 밝기 {r['L']}/100, {hx(r['pal'])}",f"- **시스템에서:** {K[n['kind']]} → `{n['use']}`"+(f" (같은 디자인: {', '.join(n['same'])})" if n['same'] else ''),'']
    open(f'{no}-{slug}.md','w').write('\n'.join(o))
with open('screens.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['시각','구간','종류','이름','머문 시간(초)','밝기','선명도','멈추기까지(초)','계속 움직임','색1','색2','색3','색4','시스템'])
    for n in N:
        r=D[n['i']];m=M[n['i']];sg=next((s[2] for s in S if s[4]<=r['s']<s[5]),'')
        if n['kind']!='skip':w.writerow([r['w'],sg,K[n['kind']],n['name'],round(r['e']-r['s'],1),r['L'],r['viv'],m['build'],'예' if m['live']>=1.2 else '아니오',*[x[0] for x in r['pal'][:4]],n['use']])
T={}
for n in N:
    if n['kind']!='skip':T.setdefault(n['kind'],[]).append(n)
print('kind|n|L|viv|hold|still%')
for k,v in sorted(T.items(),key=lambda x:-len(x[1])):
    g=lambda f:st.median(f(D[n['i']]) for n in v);still=sum(M[n['i']]['build']==0 and M[n['i']]['live']<.5 for n in v)
    print(K[k],len(v),g(lambda r:r['L']),g(lambda r:r['viv']),round(g(lambda r:r['e']-r['s']),1),f'{still}/{len(v)}',sep='|')
talk=[n for n in N if n['kind']!='skip' and D[n['i']]['s']>=5558 and n['kind'] in('split','cobalt','board','guide','festival','event','goods','person','weapon','live','glitch')]
film=[n for n in N if 1504<=D[n['i']]['s']<1731]
for nm,g in(('talk',talk),('film',film)):print(nm,len(g),sum(M[n['i']]['build']==0 and M[n['i']]['live']<.5 for n in g),[D[n['i']]['w'] for n in g if M[n['i']]['build']>0][:12] if nm=='talk' else '')
for p in((19,170),(21,168),(32,179),(34,156),(35,155),(7,161),(29,205),(33,177),(31,165)):print(D[p[0]]['w'],M[p[0]]['build'],'->',D[p[1]]['w'],M[p[1]]['build'],round(D[p[1]]['e']-D[p[1]]['s']))
