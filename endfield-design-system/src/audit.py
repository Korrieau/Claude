"""audit.py deck.pptx ... : consistency report. type sizes, title anchors, margins, colours, repeated skeletons"""
import sys,collections,itertools
from pptx import Presentation
from pptx.util import Emu
import re,colorsys
BAD=0
def hue(c):
    r,g,b=[int(c[i:i+2],16)/255 for i in(0,2,4)];h,l,q=colorsys.rgb_to_hls(r,g,b);return None if q<.45 or l<.18 or l>.86 or max(r,g,b)-min(r,g,b)<.35 else int(h*360/40+.5)%9
def walk(sh):
    for s in sh:
        if s.shape_type==6: yield from walk(s.shapes)
        else: yield s
for f in sys.argv[1:]:
    P=Presentation(f);k=1920/P.slide_width;sizes=collections.Counter();cols=collections.Counter();T=[];skel=[];note=[]
    for n,sl in enumerate(P.slides,1):
        full='';tx=[];g=set();hs=collections.Counter();pic=0
        for s in walk(sl.shapes):
            x,y,w,h=[(v or 0)*k for v in(s.left,s.top,s.width,s.height)]
            m=re.findall(r'srgbClr val="(\w{6})"',s._element.xml) if s.shape_type!=13 else []
            for c in m[:1]:
                cols[c.lower()]+=1;v=hue(c)
                if v is not None:hs[v]+=1
            pic+=s.shape_type==13
            if s.has_text_frame and s.text_frame.text.strip():
                full+=' '+s.text_frame.text
                z=max([r.font.size.pt for p in s.text_frame.paragraphs for r in p.runs if r.font.size] or [0]);sizes[round(z*2)/2]+=1;tx.append((z,round(x),round(y),s.text_frame.text[:14].replace('\n','/').replace('\x0b','/')))
                g|={(int(x/240),int(y/180))}
        t=max([q for q in tx if q[2]<560] or [(0,0,0,'')]);T.append((n,t));skel.append(g);words=full
        if len(hs)>3:note.append(f'slide {n}: {len(hs)} vivid hues, keep 3 or fewer')
        if not pic:note.append(f'slide {n}: no picture or texture layer, it is a bare-shape slide')
        if not re.search('자료|화면|그림|출처',words):note.append(f'slide {n}: no source line')
    print('==',f.split('/')[-1]);print(' sizes',len(sizes),sorted(sizes.items(),reverse=True))
    print(' titles',[(n,round(t[0]),t[1],t[2],t[3]) for n,t in T]);print(' colours',len(cols),cols.most_common(14))
    tw=[(a+1,b+1,round(len(skel[a]&skel[b])/max(1,len(skel[a]|skel[b])),2)) for a,b in itertools.combinations(range(len(skel)),2) if len(skel[a]&skel[b])/max(1,len(skel[a]|skel[b]))>.6]
    if len(sizes)>10:note.append(f'{len(sizes)} type sizes, keep 10 or fewer')
    note+=[f'slides {a} and {b} share {int(r*100)}% of their skeleton: compare by eye, rebuild one if the composition is the same' for a,b,r in tw]
    print(' RESULT','OK' if not note else 'CHECK');[print('  -',x) for x in note];BAD+=bool(note)
sys.exit(1 if BAD else 0)
