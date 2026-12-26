"""topptx.py outdir deck.pptx: art layers -> pictures, photos -> replaceable pictures, all copy -> live text."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
from ef import Deck, W
from motion import animate
from lxml import etree
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
def chart(s, g):
    d = g['d']; cd = CategoryChartData(number_format=('0.0' if any(v % 1 for v in d['val']) else '0')+'"%s"' % d['unit']); cd.categories = d['cat']; cd.add_series('값', d['val']); px = 6350; hx = lambda c: RGBColor.from_string(c[1:].upper())
    f = s.s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Emu(int(g['x']*px)), Emu(int(g['y']*px)), Emu(int(g['w']*px)), Emu(int(g['h']*px)), cd); f.name = 'CHART - edit data'; el = f._element; s.tree.remove(el); s.parents[-1].append(el); s.n = max(s.n, 1000)+1; el.nvGraphicFramePr.cNvPr.set('id', str(s.n))
    c = f.chart; c.has_legend = False; c.has_title = False; v = c.value_axis; v.maximum_scale = d['mx']; v.minimum_scale = 0; v.visible = False; v.major_gridlines.format.line.color.rgb = RGBColor(0xC8, 0xC8, 0xC8); a = c.category_axis; a.tick_labels.font.size = Pt(12); a.tick_labels.font.name = 'Noto Sans KR'; a.format.line.color.rgb = hx(d['c'][2]); a.has_major_gridlines = False
    p = c.plots[0]; p.gap_width = 66; p.has_data_labels = True; L = p.data_labels; L.position = XL_LABEL_POSITION.OUTSIDE_END; L.font.size = Pt(18); L.font.bold = True; L.font.name = 'Outfit'; L.font.color.rgb = hx(d['c'][2])
    from pptx.enum.dml import MSO_PATTERN
    for i in range(len(d['val'])):
        q = p.series[0].points[i].format
        if i == d['sel']: q.fill.solid(); q.fill.fore_color.rgb = hx(d['c'][1]); q.line.color.rgb = hx(d['c'][2]); q.line.width = Pt(1.5)
        else: q.fill.patterned(); q.fill.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL; q.fill.fore_color.rgb = RGBColor(0x62, 0x62, 0x62); q.fill.back_color.rgb = hx(d['c'][0])
def free_chart(s, g):
    """Chart whose plot area lands exactly on the drawn box, so annotations stay aligned."""
    d = g['d']; px = 6350; T, B = 70, 60; H = g['h']+T+B; hx = lambda c: RGBColor.from_string(c[1:].upper())
    cd = CategoryChartData(number_format='0.0' if any(v % 1 for v in d['val']) else '0'); cd.categories = d['cat']; cd.add_series('값', d['val'])
    f = s.s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Emu(int(g['x']*px)), Emu(int((g['y']-T)*px)), Emu(int(g['w']*px)), Emu(int(H*px)), cd); f.name = 'CHART - edit data'; el = f._element; s.tree.remove(el); s.parents[-1].append(el); s.n = max(s.n, 1000)+1; el.nvGraphicFramePr.cNvPr.set('id', str(s.n))
    c = f.chart; c.has_legend = False; c.has_title = False; v = c.value_axis; v.maximum_scale = d['mx']; v.minimum_scale = 0; v.visible = False; v.has_major_gridlines = False; a = c.category_axis; a.has_major_gridlines = False
    from pptx.enum.chart import XL_TICK_MARK
    a.major_tick_mark = XL_TICK_MARK.NONE; t = a.tick_labels.font; t.size = Pt(12); t.name = 'Noto Sans KR'; t.color.rgb = hx(d['ink']); a.format.line.color.rgb = hx(d['ink']); a.format.line.width = Pt(1.5)
    p = c.plots[0]; p.gap_width = d['gap']; p.has_data_labels = True; L = p.data_labels; L.position = XL_LABEL_POSITION.OUTSIDE_END; L.font.size = Pt(17); L.font.bold = True; L.font.name = 'Outfit'; L.font.color.rgb = hx(d['ink'])
    if d.get('inside'):
        for i in range(len(d['cols'])):
            z = i < d['inside']; l = p.series[0].points[i].data_label; l.position = XL_LABEL_POSITION.INSIDE_END if z else XL_LABEL_POSITION.OUTSIDE_END
            l.font.size = Pt(18 if z else 17); l.font.bold = True; l.font.name = 'Outfit'; l.font.color.rgb = RGBColor(255, 255, 255) if z else RGBColor(0x5B, 0x5B, 0x60)
    for i, q in enumerate(d['cols']): z = p.series[0].points[i].format; z.fill.solid(); z.fill.fore_color.rgb = hx(q)
    for i, q in enumerate(g.get('bf') or []):
        if not q: continue
        im = c.part.package.get_or_add_image_part(q); rid = c.part.relate_to(im, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
        sp = p.series[0].points[i]._ser.find('.//{*}dPt[{*}idx][%d]/{*}spPr' % (i+1)); fl = sp.find('{*}solidFill')
        sp.replace(fl, __import__('pptx.oxml',fromlist=['x']).parse_xml('<a:blipFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></a:blipFill>' % rid))
    C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'; pa = c._chartSpace.find('.//'+C+'plotArea'); old = pa.find(C+'layout')
    if old is not None: pa.remove(old)
    pa.insert(0, etree.fromstring('<c:layout xmlns:c="%s"><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/><c:x val="0"/><c:y val="%.5f"/><c:w val="1"/><c:h val="%.5f"/></c:manualLayout></c:layout>' % (C[1:-1], T/H, g['h']/H)))
def native(s, d):
    def h(c):
        v = c[1:].upper() if len(c) > 5 else ''.join(q*2 for q in c[1:]).upper()
        return v if len(v) == 6 else (v[:6], int(v[6:], 16)/2.55)
    st = lambda q: (lambda v: (q[0], v, q[2] if len(q) > 2 else 100) if isinstance(v, str) else (q[0], v[0], v[1]*(q[2] if len(q) > 2 else 100)/100))(h(q[1]))
    ln = lambda: (h(d['line']), d['lw'], 'dash') if d.get('line') and d.get('dash') else (h(d['line']), d['lw']) if d.get('line') else None
    if d['k'] == 'poly':
        P = d['pts']; f = {'g': [st(q) for q in d['g']], 'a': d['ga']} if d.get('g') else h(d['f']) if d.get('f') else None; sh = tuple(d['sh']) if d.get('sh') else None
        if len(P) == 4 and P[0][1] == P[1][1] and P[1][0] == P[2][0] and P[0][0] == P[3][0]: s.rect(P[0][0], P[0][1], P[1][0]-P[0][0], P[2][1]-P[1][1], f, ln(), d['n'], shadow=sh)
        else: s.poly(P, f, line=ln(), name=d['n'], shadow=sh)
    elif d['k'] == 'line': s.paths([d['pts']], None, (h(d['col']), d['w'], 'dash') if d.get('dash') else (h(d['col']), d['w']), d['n'], closed=False)
    elif d['k'] == 'dot': s.rect(d['x']-d['r'], d['y']-d['r'], 2*d['r'], 2*d['r'], h(d['f']) if d.get('f') else None, ln() if d.get('line') and d.get('lw') else None, d['n'], geom='ellipse')
    elif d['k'] == 'hatch': s.hatch(d['x'], d['y'], d['w'], d['h'], h(d['col']), d['g'], d['t'], d['n'])
THEME = [('dk1', '141414', 'tx1'), ('lt1', 'FFFFFF', 'bg1'), ('dk2', '232F54', 'tx2'), ('lt2', 'ECEBE8', 'bg2'), ('accent1', 'FFF01F', None), ('accent2', '3B6FF0', None), ('accent3', 'FF2A1A', None), ('accent4', '5E5E5C', None), ('accent5', 'C9C8C4', None), ('accent6', '19D3D6', None)]
def themed(prs):
    """Bind the palette to the deck theme: changing a theme colour in PowerPoint recolours every slide."""
    A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'; M = {v: r or k for k, v, r in THEME}
    for sl in prs.slides:
        for q in list(sl._element.iter(A+'srgbClr')):
            if q.get('val') in M: q.tag = A+'schemeClr'; q.set('val', M[q.get('val')])
    for rel in prs.slide_master.part.rels.values():
        if rel.reltype.endswith('/theme'):
            t = etree.fromstring(rel.target_part.blob); cs = t.find('.//'+A+'clrScheme'); cs.set('name', 'Endfield')
            for k, v, _ in THEME:
                n = cs.find(A+k); [n.remove(z) for z in list(n)]; etree.SubElement(n, A+'srgbClr').set('val', v)
            for m in ('majorFont', 'minorFont'):
                fn = t.find('.//'+A+m); fn.find(A+'latin').set('typeface', 'Noto Sans KR'); fn.find(A+'ea').set('typeface', 'Noto Sans KR')
            rel.target_part._blob = etree.tostring(t, xml_declaration=True, encoding='UTF-8', standalone=True)
out, dst = sys.argv[1:3]; INV = {v: k for k, v in W.items()}; d = Deck()
for sl in json.load(open(out+'/layers.json')):
    s = d.slide('111111', sl['title']); live = 0; top = max((g for g in sl['layers'] if g['k'] == 't'), key=lambda g: g['s'])
    grp = None; free = any(g['k'] == 'sh' for g in sl['layers'])
    for g in sl['layers']:
        if grp and g.get('g') != grp[0]: grp[1].__exit__(); grp = None
        if g.get('g') and not grp: grp = (g['g'], s.group(g['g'])); grp[1].__enter__()
        if g['k'] == 'sh': native(s, g['d']); continue
        if g['k'] == 'art':
            im = Image.open(g['f']).convert('RGBA'); bb = im.getchannel('A').getbbox()
            if not bb: continue
            if bb == (0, 0, 1920, 1080) and im.getchannel('A').getextrema()[0] == 255: im.convert('RGB').save(g['f'][:-3]+'jpg', quality=95, subsampling=0); f = g['f'][:-3]+'jpg'
            else: im.crop(bb).save(f := g['f'], optimize=True)
            s.pic(f, bb[0], bb[1], bb[2]-bb[0], bb[3]-bb[1], name='ART LAYER')
        elif g['k'] == 'pic': s.pic(g['f'], g['x'], g['y'], g['w'], g['h'], name='PHOTO - change picture')
        elif g['k'] == 'chart': (free_chart if g['d'].get('free') else chart)(s, g)
        elif g['k'] == 'cut':
            x, y, w, h = g['r']; im = Image.open(g['f']).convert('RGBA'); m = Image.new('L', (w*4, h*4), 0); ImageDraw.Draw(m).polygon([(0, 0), (480, 0), (-24, h*4), (0, h*4)], fill=255); im.putalpha(m.resize((w, h), Image.LANCZOS)); im.save(g['f']); s.pic(g['f'], x, y, w, h, name='SHARD (covers the word)')
        else:
            c = re.findall(r'[\d.]+', g['c']); col = '%02X%02X%02X' % tuple(int(float(v)) for v in c[:3]); fam = 'en' if g['en'] else 'kr'; w = INV[g['wt']]; al = {'left': 'l', 'start': 'l', 'center': 'c', 'right': 'r'}[g['a']]
            hv = g.get('hv'); hv = hv and [q[1:].upper() for q in hv.split(',')]; runs = [(t, ({'w': 'Black', 'color': {'g': [(0, hv[0], 100), (45, hv[0], 100), (100, hv[1], 100)], 'a': 90}} if hv else {'w': 'Bold'}) if b else {}) for t, b in g['runs']]; n = ''.join(t for t, _ in runs).count('\n')+1
            pad = g['s']*.6+8; bw = g['w']+pad; x = {'l': g['x'], 'c': g['x']-pad/2, 'r': g['x']-pad-g['ls']}[al]
            tx = s.text(x, g['y'], runs, size=g['s'], fam=fam, w=w, color=col, track=g['ls'], align=al, box=(bw, g['h']), anchor='m', nowrap=True, shadow=(14, 3, 90, 45) if g.get('sh') else None, pitch=g['lh'] if n > 1 else None, name='TITLE' if g.get('ph') else g['runs'][0][0][:24] if free else ('GIANT WORD' if g['en'] else 'TITLE') if g is top else g['runs'][0][0][:24]); live += 1
            if g.get('ph'): tx.find('.//{*}nvPr').append(etree.fromstring('<p:ph xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="title"/>'))
    if grp: grp[1].__exit__()
    if sl['notes']: s.s.notes_slide.notes_text_frame.text = sl['notes']
    animate(s.s, sl['layout'])
    print(sl['title'], 'live text', live, 'layers', len(sl['layers'])-live)
themed(d.prs); d.save(dst)
