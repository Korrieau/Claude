"""audit.py deck.pptx ... : consistency report. type sizes, title anchors, margins, colours, repeated skeletons"""
import sys,collections,itertools
from pptx import Presentation
from pptx.util import Emu
import re
def walk(sh):
    for s in sh:
        if s.shape_type==6: yield from walk(s.shapes)
        else: yield s
for f in sys.argv[1:]:
    P=Presentation(f);k=1920/P.slide_width;sizes=collections.Counter();cols=collections.Counter();T=[];skel=[]
    for n,sl in enumerate(P.slides,1):
        tx=[];g=set()
        for s in walk(sl.shapes):
            x,y,w,h=[(v or 0)*k for v in(s.left,s.top,s.width,s.height)]
            m=re.findall(r'srgbClr val="(\w{6})"',s._element.xml) if s.shape_type!=13 else []
            for c in m[:1]:cols[c.lower()]+=1
            if s.has_text_frame and s.text_frame.text.strip():
                z=max([r.font.size.pt for p in s.text_frame.paragraphs for r in p.runs if r.font.size] or [0]);sizes[round(z*2)/2]+=1;tx.append((z,round(x),round(y),s.text_frame.text[:14].replace('\n','/').replace('\x0b','/')))
                g|={(int(x/240),int(y/180))}
        t=max([q for q in tx if q[2]<560] or [(0,0,0,'')]);T.append((n,t));skel.append(g)
    print('==',f.split('/')[-1]);print(' sizes',len(sizes),sorted(sizes.items(),reverse=True))
    print(' titles',[(n,round(t[0]),t[1],t[2],t[3]) for n,t in T]);print(' colours',len(cols),cols.most_common(14))
    print(' twins',[(a+1,b+1,round(len(skel[a]&skel[b])/max(1,len(skel[a]|skel[b])),2)) for a,b in itertools.combinations(range(len(skel)),2) if len(skel[a]&skel[b])/max(1,len(skel[a]|skel[b]))>.6])
