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
out, dst = sys.argv[1:3]; INV = {v: k for k, v in W.items()}; d = Deck()
for sl in json.load(open(out+'/layers.json')):
    s = d.slide('111111', sl['title']); live = 0; top = max((g for g in sl['layers'] if g['k'] == 't'), key=lambda g: g['s'])
    for g in sl['layers']:
        if g['k'] == 'art':
            im = Image.open(g['f']).convert('RGBA'); bb = im.getchannel('A').getbbox()
            if not bb: continue
            if bb == (0, 0, 1920, 1080) and im.getchannel('A').getextrema()[0] == 255: im.convert('RGB').save(g['f'][:-3]+'jpg', quality=95, subsampling=0); f = g['f'][:-3]+'jpg'
            else: im.crop(bb).save(f := g['f'], optimize=True)
            s.pic(f, bb[0], bb[1], bb[2]-bb[0], bb[3]-bb[1], name='ART LAYER')
        elif g['k'] == 'pic': s.pic(g['f'], g['x'], g['y'], g['w'], g['h'], name='PHOTO - change picture')
        elif g['k'] == 'chart': chart(s, g)
        elif g['k'] == 'cut':
            x, y, w, h = g['r']; im = Image.open(g['f']).convert('RGBA'); m = Image.new('L', (w*4, h*4), 0); ImageDraw.Draw(m).polygon([(0, 0), (480, 0), (-24, h*4), (0, h*4)], fill=255); im.putalpha(m.resize((w, h), Image.LANCZOS)); im.save(g['f']); s.pic(g['f'], x, y, w, h, name='SHARD (covers the word)')
        else:
            c = re.findall(r'[\d.]+', g['c']); col = '%02X%02X%02X' % tuple(int(float(v)) for v in c[:3]); fam = 'en' if g['en'] else 'kr'; w = INV[g['wt']]; al = {'left': 'l', 'start': 'l', 'center': 'c', 'right': 'r'}[g['a']]
            runs = [(t, {'w': 'Bold'} if b else {}) for t, b in g['runs']]; n = ''.join(t for t, _ in runs).count('\n')+1
            pad = g['s']*.6+8; bw = g['w']+pad; x = {'l': g['x'], 'c': g['x']-pad/2, 'r': g['x']-pad-g['ls']}[al]
            s.text(x, g['y'], runs, size=g['s'], fam=fam, w=w, color=col, track=g['ls'], align=al, box=(bw, g['h']), anchor='m', nowrap=True, pitch=g['lh'] if n > 1 else None, name=('GIANT WORD' if g['en'] else 'TITLE') if g is top else g['runs'][0][0][:24]); live += 1
    if sl['notes']: s.s.notes_slide.notes_text_frame.text = sl['notes']
    animate(s.s, sl['layout'])
    print(sl['title'], 'live text', live, 'layers', len(sl['layers'])-live)
d.save(dst)
