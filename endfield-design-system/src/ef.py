"""Endfield design system: native PowerPoint drawing primitives.
All coordinates are pixels on a 1920x1080 stage. 1 px = 6350 EMU = 0.5 pt."""
import math, glob, os, random
from lxml import etree
from pptx import Presentation
from pptx.util import Emu
from pptx.oxml.ns import qn
from PIL import ImageFont

PX = 6350
FONT_DIR = os.path.expanduser('~/.fonts')
NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
W = {'Thin':100,'ExtraLight':200,'Light':300,'Regular':400,'Medium':500,'SemiBold':600,'Bold':700,'ExtraBold':800,'Black':900}

def e(v): return int(round(v * PX))

def font_file(fam, w):
    stem = 'NotoSansKR' if fam == 'kr' else 'Outfit'
    return f'{FONT_DIR}/{stem}_{W[w]}{w}.ttf'

def face(fam, w):
    base = 'Noto Sans KR' if fam == 'kr' else 'Outfit'
    return (base, w == 'Bold') if w in ('Regular', 'Bold') else (f'{base} {w}', False)

def fill_xml(f):
    """f: None | 'RRGGBB' | ('RRGGBB', alpha%) | {'g':[(pos,hex,alpha)], 'a':deg} | {'g':..., 'r':1} radial | {'pat':name,'fg':..,'bg':..}"""
    if f is None: return '<a:noFill/>'
    def c(h, a=100):
        return f'<a:srgbClr val="{h}">' + (f'<a:alpha val="{int(a*1000)}"/>' if a < 100 else '') + '</a:srgbClr>'
    if isinstance(f, str): return f'<a:solidFill>{c(f)}</a:solidFill>'
    if isinstance(f, tuple): return f'<a:solidFill>{c(*f)}</a:solidFill>'
    gs = ''.join(f'<a:gs pos="{int(p*1000)}">{c(h, a)}</a:gs>' for p, h, a in f['g'])
    tail = '<a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>' if f.get('r') else f'<a:lin ang="{int(f.get("a",0)*60000)}" scaled="0"/>'
    return f'<a:gradFill rotWithShape="1"><a:gsLst>{gs}</a:gsLst>{tail}</a:gradFill>'

def ln_xml(line):
    """line: None | (fill, width_px[, dash])"""
    if not line: return '<a:ln><a:noFill/></a:ln>'
    d = f'<a:prstDash val="{line[2]}"/>' if len(line) > 2 else ''
    return f'<a:ln w="{e(line[1])}">{fill_xml(line[0])}{d}<a:miter lim="800000"/></a:ln>'

def fx_xml(shadow=None, soft=None, glow=None):
    s = ''
    if glow: s += f'<a:glow rad="{e(glow[1])}"><a:srgbClr val="{glow[0]}"><a:alpha val="{glow[2]*1000}"/></a:srgbClr></a:glow>'
    if shadow:
        b, d, ang, a = shadow
        s += f'<a:outerShdw blurRad="{e(b)}" dist="{e(d)}" dir="{int(ang*60000)}" algn="ctr" rotWithShape="0"><a:srgbClr val="000000"><a:alpha val="{int(a*1000)}"/></a:srgbClr></a:outerShdw>'
    if soft: s += f'<a:softEdge rad="{e(soft)}"/>'
    return f'<a:effectLst>{s}</a:effectLst>' if s else ''

def esc(t): return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

_TT = {}

class Deck:
    def __init__(self):
        self.prs = Presentation(); self.prs.slide_width = Emu(e(1920)); self.prs.slide_height = Emu(e(1080))
    def slide(self, bg='FFFFFF', name=''):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        x = etree.fromstring(f'<p:bg {NS}><p:bgPr>{fill_xml(bg)}<a:effectLst/></p:bgPr></p:bg>')
        s._element.cSld.insert(0, x)
        return Stage(s)
    def save(self, p): self.prs.save(p)

class Stage:
    def __init__(self, s):
        self.s = s; self.tree = s.shapes._spTree; self.n = 10; self.parents = [self.tree]
    # ---- groups: `with st.group('name'):` keeps a component movable as one object
    def group(self, name):
        st = self
        class G:
            def __enter__(g):
                st.n += 1
                x = etree.fromstring(f'<p:grpSp {NS}><p:nvGrpSpPr><p:cNvPr id="{st.n}" name="{esc(name)}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:grpSp>')
                st.parents[-1].append(x); st.parents.append(x); g.x = x
            def __exit__(g, *a):
                st.parents.pop(); b = []
                for o in g.x.iter(qn('a:off')):
                    if o.getparent().getparent().getparent().getparent() is not g.x: continue
                    ex = o.getparent().find(qn('a:ext')); b.append((int(o.get('x')), int(o.get('y')), int(o.get('x'))+int(ex.get('cx')), int(o.get('y'))+int(ex.get('cy'))))
                if not b: g.x.getparent().remove(g.x); return
                x0, y0 = min(i[0] for i in b), min(i[1] for i in b); w, h = max(i[2] for i in b)-x0, max(i[3] for i in b)-y0
                gp = g.x.find(qn('p:grpSpPr'))
                gp.append(etree.fromstring(f'<a:xfrm {NS}><a:off x="{x0}" y="{y0}"/><a:ext cx="{w}" cy="{h}"/><a:chOff x="{x0}" y="{y0}"/><a:chExt cx="{w}" cy="{h}"/></a:xfrm>'))
        return G()
    def _sp(self, x, y, w, h, geom, fill, line=None, name='shape', rot=0, body='', fx='', tb=False, flip=''):
        self.n += 1
        r = (f' rot="{int(rot*60000)}"' if rot else '') + flip
        xml = (f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{self.n}" name="{esc(name)}"/><p:cNvSpPr{" txBox=%s1%s" % (chr(34),chr(34)) if tb else ""}/><p:nvPr/></p:nvSpPr>'
               f'<p:spPr><a:xfrm{r}><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{max(e(w),0)}" cy="{max(e(h),0)}"/></a:xfrm>{geom}{fill_xml(fill)}{ln_xml(line)}{fx}</p:spPr>'
               f'{body or "<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang=%sko-KR%s/></a:p></p:txBody>" % (chr(34),chr(34))}</p:sp>')
        el = etree.fromstring(xml); self.parents[-1].append(el); return el
    def rect(self, x, y, w, h, fill, line=None, name='rect', rot=0, shadow=None, soft=None, glow=None, geom='rect', adj=None):
        av = f'<a:avLst>{"".join(f"<a:gd name=%s{k}%s fmla=%sval {v}%s/>" % ((chr(34),)*4) for k,v in (adj or {}).items())}</a:avLst>'
        return self._sp(x, y, w, h, f'<a:prstGeom prst="{geom}">{av}</a:prstGeom>', fill, line, name, rot, fx=fx_xml(shadow, soft, glow))
    def paths(self, subs, fill=None, line=None, name='path', shadow=None, soft=None, glow=None, closed=True, bbox=None):
        """subs: list of subpaths. Each is a list of points, or ('o',cx,cy,r) for a circle, or commands [('M',x,y),('L',..),('Q',..),('C',..)]."""
        P = []
        def pts(s):
            if s[0] == 'o': return [(s[1]-s[3], s[2]-s[3]), (s[1]+s[3], s[2]+s[3])]
            if isinstance(s[0][0], str): return [(c[i], c[i+1]) for c in s for i in range(1, len(c), 2)]
            return s
        for s in subs: P += pts(s)
        if not P: return
        if bbox: x0,y0,x1,y1 = bbox
        else: x0, y0, x1, y1 = min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)
        x1 = max(x1, x0+.1); y1 = max(y1, y0+.1)
        q = lambda a, b: f'<a:pt x="{e(a-x0)}" y="{e(b-y0)}"/>'
        d = ''
        for s in subs:
            if s[0] == 'o':
                r = e(s[3]); d += f'<a:moveTo>{q(s[1]-s[3], s[2])}</a:moveTo><a:arcTo wR="{r}" hR="{r}" stAng="10800000" swAng="21600000"/><a:close/>'
            elif isinstance(s[0][0], str):
                for c in s:
                    t = {'M':'moveTo','L':'lnTo','Q':'quadBezTo','C':'cubicBezTo'}[c[0]]
                    d += f'<a:{t}>' + ''.join(q(c[i], c[i+1]) for i in range(1, len(c), 2)) + f'</a:{t}>'
                if closed: d += '<a:close/>'
            else:
                d += f'<a:moveTo>{q(*s[0])}</a:moveTo>' + ''.join(f'<a:lnTo>{q(*p)}</a:lnTo>' for p in s[1:]) + ('<a:close/>' if closed else '')
        nf = '' if fill is not None else ' fill="none"'
        g = f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{e(x1-x0)}" h="{e(y1-y0)}"{nf}>{d}</a:path></a:pathLst></a:custGeom>'
        return self._sp(x0, y0, x1-x0, y1-y0, g, fill, line, name, fx=fx_xml(shadow, soft, glow))
    def poly(self, pts, fill, **k): return self.paths([pts], fill, **k)
    def line(self, x0, y0, x1, y1, color, w=2, name='line'): return self.paths([[(x0,y0),(x1,y1)]], None, (color, w), name, closed=False)
    # ---- text
    def text(self, x, y, runs, size=32, fam='kr', w='Medium', color='111111', track=0, align='l', box=None, lh=None, name='text', anchor='t', rot=0, vert=None, shadow=None, glow=None, outline=None, nowrap=False, pitch=None):
        """x,y = top-left of the text box. runs: str | [(text, {overrides})]; newline splits paragraphs."""
        if isinstance(runs, str): runs = [(runs, {})]
        paras = [[]]
        for t, o in runs:
            for i, part in enumerate(t.split('\n')):
                if i: paras.append([])
                paras[-1].append((part, o))
        def rpr(o, tag='a:rPr'):
            f, b = face(o.get('fam', fam), o.get('w', w)); s = o.get('size', size); tr = o.get('track', track)
            ol = o.get('outline', outline); fx = fx_xml(o.get('shadow', shadow), None, o.get('glow', glow))
            lnx = f'<a:ln w="{e(ol[1])}">{fill_xml(ol[0])}<a:round/></a:ln>' if ol else ''
            return (f'<{tag} lang="ko-KR" altLang="en-US" sz="{int(round(s*50))}" b="{int(b)}" spc="{int(round(tr*50))}" dirty="0">{lnx}{fill_xml(o.get("color", color))}{fx}'
                    f'<a:latin typeface="{f}"/><a:ea typeface="{f if o.get("fam",fam)=="kr" else "Noto Sans KR"}"/><a:cs typeface="{f}"/></{tag}>')
        body = ''
        al = {'l':'l','c':'ctr','r':'r'}[align]
        for p in paras:
            sp = f'<a:lnSpc><a:spcPts val="{int(pitch*50)}"/></a:lnSpc>' if pitch else f'<a:lnSpc><a:spcPct val="{int(lh*1000)}"/></a:lnSpc>' if lh else ''
            body += f'<a:p><a:pPr algn="{al}" eaLnBrk="0">{sp}</a:pPr>' + ''.join(f'<a:r>{rpr(o)}<a:t>{esc(t)}</a:t></a:r>' for t, o in p if t) + (rpr(p[-1][1], 'a:endParaRPr') if p and not any(t for t, _ in p) else '') + '</a:p>'
        bw, bh = box or (self._w(paras, size, fam, w, track), size*1.45*len(paras))
        wrap = 'square' if box and not nowrap else 'none'
        if not box:
            x = {'l':x, 'c':x-bw/2, 'r':x-bw}[align]; anchor = 'm'
        an = {'t':'t','m':'ctr','b':'b'}[anchor]
        v = f' vert="{vert}"' if vert else ''
        b = f'<p:txBody><a:bodyPr wrap="{wrap}" lIns="0" tIns="0" rIns="0" bIns="0" anchor="{an}"{v}><a:noAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody>'
        return self._sp(x, y, bw, bh, '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>', None, None, name, rot, b, tb=True)
    @staticmethod
    def _lsb(text, fam, w):
        from fontTools.ttLib import TTFont
        k = (fam, w)
        if k not in _TT: _TT[k] = TTFont(font_file(fam, w))
        f = _TT[k]; g = f.getBestCmap().get(ord(text[0])); return f['hmtx'][g][1]*1000/f['head'].unitsPerEm if g else 0
    @staticmethod
    def _w(paras, size, fam, w, track):
        m = 1
        for p in paras:
            t = 0
            for s, o in p:
                f = ImageFont.truetype(font_file(o.get('fam', fam), o.get('w', w)), 200)
                t += f.getlength(s)/200*o.get('size', size) + o.get('track', track)*len(s)
            m = max(m, t)
        return m + 4
    def ink(self, x, y, text, h=None, ink_w=None, fam='kr', w='Medium', size=None, **k):
        """Place text so its *ink* starts at (x,y), is h tall and ink_w wide. Size comes from h, tracking from ink_w."""
        f = ImageFont.truetype(font_file(fam, w), 1000)
        b = list(f.getbbox(text)); b[0] = self._lsb(text, fam, w)
        size = size or h*1000/(b[3]-b[1])
        k1 = size/1000
        tr = 0 if ink_w is None or len(text) < 2 else (ink_w-(b[2]-b[0])*k1)/(len(text)-1)
        k.setdefault('track', tr); k.setdefault('name', text[:24])
        # Anchor by the middle of the line box: identical in PowerPoint and LibreOffice, which disagree on CJK ascent.
        asc, desc = f.getmetrics(); bw = self._w([[(text, {})]], size, fam, w, k['track']); lh = (asc+desc)*k1
        cy = y - b[1]*k1 + lh/2; bh = lh*1.1
        return self.text(x-b[0]*k1, cy-bh/2, text, size=size, fam=fam, w=w, box=(bw+size*.6, bh), anchor='m', nowrap=True, **k)
    def pic(self, path, x, y, w, h, crop=None, name='IMAGE SLOT', shadow=None, soft=None, alpha=None, gray=False, line=None, geom='rect'):
        p = self.s.shapes.add_picture(path, e(x), e(y), e(w), e(h))
        el = p._element; self.tree.remove(el); self.parents[-1].append(el)
        self.n = max(self.n, 1000) + 1; el.nvPicPr.cNvPr.set('id', str(self.n)); p.name = name
        if crop: p.crop_left, p.crop_top, p.crop_right, p.crop_bottom = crop
        sp = el.spPr
        if line: sp.append(etree.fromstring(ln_xml(line).replace('<a:ln', f'<a:ln {NS}', 1)))
        fx = fx_xml(shadow, soft)
        if fx: sp.append(etree.fromstring(fx.replace('<a:effectLst', f'<a:effectLst {NS}', 1)))
        blip = el.find('.//'+qn('a:blip'))
        if alpha: blip.append(etree.fromstring(f'<a:alphaModFix {NS} amt="{alpha*1000}"/>'))
        if gray: blip.append(etree.fromstring(f'<a:grayscl {NS}/>'))
        return p
    # ---- Endfield textures (each one is a single recolorable native shape)
    def hatch(self, x, y, w, h, color, gap=10, t=2, name='hatch', back=False):
        L = []; c = gap/2
        while c < w+h:
            a = (x+min(c, w), y+max(0, c-w)); b = (x+max(0, c-h), y+min(c, h))
            if back: a, b = (2*x+w-a[0], a[1]), (2*x+w-b[0], b[1])
            L.append([a, b]); c += gap
        return self.paths(L, None, (color, t), name, closed=False)
    def dots(self, x, y, w, h, color, step=14, r=3, fn=None, stagger=True, name='halftone', sq=False):
        S = []; j = 0; yy = y+step/2
        dy = step/2 if stagger else step
        while yy < y+h:
            xx = x + (step/2 if (stagger and j % 2) else step) - step/2
            while xx < x+w:
                rr = r*(fn((xx-x)/w, (yy-y)/h) if fn else 1)
                if rr > .35: S.append([(xx-rr,yy-rr),(xx+rr,yy-rr),(xx+rr,yy+rr),(xx-rr,yy+rr)] if sq else ('o', xx, yy, rr))
                xx += step
            yy += dy; j += 1
        return self.paths(S, color, name=name)
    def grid(self, x, y, w, h, color, step=60, t=1, name='grid'):
        L = [[(x+i*step, y), (x+i*step, y+h)] for i in range(int(w//step)+1)] + [[(x, y+i*step), (x+w, y+i*step)] for i in range(int(h//step)+1)]
        return self.paths(L, None, (color, t), name, closed=False)
    def contour(self, x, y, w, h, color, seed=1, levels=9, t=1.2, scale=3.0, name='topo lines'):
        import numpy as np, contourpy
        rng = np.random.default_rng(seed); nx, ny = 90, max(12, int(90*h/w)); X, Y = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, h/w, ny)); Z = 0
        for o in (1, 2, 4):
            for _ in range(4):
                a, p, q = rng.uniform(0, 6.28, 3); Z = Z + np.sin(scale*o*(X*np.cos(a)+Y*np.sin(a))*2+p+np.sin(X*scale*o+q))/o**1.3
        g = contourpy.contour_generator(X*w+x, Y*w+y, Z); S = []
        for lv in np.linspace(Z.min(), Z.max(), levels+2)[1:-1]:
            for l in g.lines(lv):
                if len(l) > 6: S.append([tuple(p) for p in l[::2]]+[tuple(l[-1])])
        return self.paths(S, None, (color, t), name, closed=False)
    def plus(self, x, y, s, color, t=2.5, name='plus'):
        return self.paths([[(x-s/2,y),(x+s/2,y)],[(x,y-s/2),(x,y+s/2)]], None, (color, t), name, closed=False)
    def tri(self, x, y, s, color, name='marker', shadow=None):
        return self.poly([(x-s/2,y),(x+s/2,y),(x,y+s*.88)], color, name=name, shadow=shadow)
    def bracket(self, x, y, w, h, t, color, side='l', name='bracket'):
        P = [(0,0),(w,0),(w,t),(t,t),(t,h-t),(w,h-t),(w,h),(0,h)]
        return self.poly([(x+(p if side == 'l' else w-p), y+q) for p, q in P], color, name=name)
    def corner(self, x, y, s, t, color, pos='tl', name='corner'):
        P = [(0,0),(s,0),(s,t),(t,t),(t,s),(0,s)]
        fx, fy = 'r' in pos, 'b' in pos
        return self.poly([(x+(-p if fx else p), y+(-q if fy else q)) for p, q in P], color, name=name)
    def code_tick(self, x, y, h, color, name='code tick'):
        """The small '////:::..' signature mark."""
        S = []; 
        for i in range(4): S.append([(x+i*h*.62+h*.35, y),(x+i*h*.62+h*.8, y),(x+i*h*.62+h*.45, y+h),(x+i*h*.62, y+h)])
        ox = x+h*3.0; r = h*.1
        for i in range(6):
            for j in range(3):
                if i == 4 and j == 1: continue
                S.append([(ox+i*h*.42-r, y+h*(.15+.35*j)-r),(ox+i*h*.42+r, y+h*(.15+.35*j)-r),(ox+i*h*.42+r, y+h*(.15+.35*j)+r),(ox+i*h*.42-r, y+h*(.15+.35*j)+r)])
        return self.paths(S, color, name=name)
    def checker(self, x, y, s, color, mask, name='checker'):
        return self.paths([[(x+c*s,y+r*s),(x+c*s+s,y+r*s),(x+c*s+s,y+r*s+s),(x+c*s,y+r*s+s)] for r, row in enumerate(mask) for c, v in enumerate(row) if v == '1'], color, name=name)
    def glyphs(self, x, y, text, h, color, fam='en', w='Black', track=0, name=None, line=None):
        """Giant decorative lettering as an outline shape (cap height = h). Text is not editable; use ink() for live text."""
        from fontTools.ttLib import TTFont
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        from fontTools.ttLib.removeOverlaps import removeOverlaps
        f = TTFont(font_file(fam, w)); removeOverlaps(f, [f.getBestCmap()[ord(c)] for c in set(text)]); gs = f.getGlyphSet(); cm = f.getBestCmap(); cap = f['OS/2'].sCapHeight; k = h/cap; cx = x; S = []
        for ch in text:
            g = cm[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); cur = []
            T = lambda p: (cx+p[0]*k, y+h-p[1]*k)
            for op, a in pen.value:
                if op == 'moveTo': cur = [('M', *T(a[0]))]
                elif op == 'lineTo': cur.append(('L', *T(a[0])))
                elif op == 'qCurveTo':
                    pts = list(a)
                    if pts[-1] is None: pts = pts[:-1]
                    for i in range(len(pts)-1):
                        c = pts[i]; en = pts[i+1] if i == len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2, (pts[i][1]+pts[i+1][1])/2)
                        cur.append(('Q', *T(c), *T(en)))
                elif op == 'curveTo': cur.append(('C', *T(a[0]), *T(a[1]), *T(a[2])))
                elif op in ('closePath','endPath'): S.append(cur)
            cx += gs[g].width*k + track
        return self.paths(S, color, line=line, name=name or f'big type {text}')
    def caption(self, text, y, size=44, w='SemiBold', color='FFFFFF', x=960, track=-1):
        """Broadcast subtitle: white with a heavy dark outline (outline layer + clean layer)."""
        with self.group('subtitle'):
            self.text(x, y, text, size=size, w=w, color='1A1A1A', outline=('1A1A1A', 9), align='c', track=track, name='subtitle outline')
            self.text(x, y, text, size=size, w=w, color=color, align='c', track=track, name='subtitle')
