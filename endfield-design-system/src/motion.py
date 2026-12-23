"""Slide transitions + automatic entrances, written as native PowerPoint timing. Timings come from frame-by-frame reading of the source."""
import re
from lxml import etree
NS = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
# recipe -> transition. dissolve = tile mosaic, strips = diagonal colour wipe, split = barcode closing on the centre
TRANS = dict(free='<p:wipe dir="r"/>', chapter='<p:cut/>', board='<p:dissolve/>', result='<p:dissolve/>', steps='<p:dissolve/>', grid='<p:dissolve/>', profile='<p:strips dir="rd"/>', band='<p:cut thruBlk="1"/>', dial='<p:wipe dir="r"/>', table='<p:wipe dir="d"/>', chart='<p:push dir="l"/>', signal='<p:split orient="vert" dir="out"/>', axis='<p:fade thruBlk="1"/>', statement='<p:cut thruBlk="1"/>')
# name pattern -> (effect, start ms, duration ms, stagger ms)
RULES = [(r'pillar', 'wipe(up)', 0, 450, 40), (r'spectrum', 'barn(outVertical)', 250, 400, 0), (r'^TITLE GROUP|^TITLE$|^SCREEN', 'wipe(left)', 150, 350, 60), (r'GIANT WORD|BIG NUMBER|^VERTICAL WORD', 'stretch', 250, 300, 120), (r'^EMBLEM', 'zoom', 200, 350, 0), (r'^POSTER', 'wipe(down)', 250, 400, 100), (r'^(CARD|SLOT|TILE|STAGE|STEP|KPI|ROW|STAT|block)', 'rise', 400, 280, 60), (r'^(CHART|TABLE|chart plate)', 'wipe(left)', 450, 500, 0), (r'^(NOTE|BODY|SUBWORD|LINE)', 'fade', 700, 300, 60), (r'^(BUTTON|MESSAGE)', 'fade', 900, 200, 80)]
def fx(effect, sid, dur, ids):
    n = lambda: ids.append(1) or len(ids); tg = f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl>'
    b = f'<p:set><p:cBhvr><p:cTn id="{n()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>{tg}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
    def an(attr, a, z): return f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{n()}" dur="{dur}" decel="90000" fill="hold"/>{tg}<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="{a}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="{z}"/></p:val></p:tav></p:tavLst></p:anim>'
    def ef(f): return f'<p:animEffect transition="in" filter="{f}"><p:cBhvr><p:cTn id="{n()}" dur="{dur}"/>{tg}</p:cBhvr></p:animEffect>'
    if effect == 'stretch': b += an('ppt_w', '#ppt_w*2.6', '#ppt_w')+an('ppt_h', '#ppt_h', '#ppt_h')+ef('fade')
    elif effect == 'zoom': b += an('ppt_w', '#ppt_w*.7', '#ppt_w')+an('ppt_h', '#ppt_h*.7', '#ppt_h')+ef('fade')
    elif effect == 'rise': b += an('ppt_x', '#ppt_x', '#ppt_x')+an('ppt_y', '#ppt_y+.04', '#ppt_y')+ef('fade')
    else: b += ef(effect)
    return b
PRE = {'fade': (10, 0), 'stretch': (53, 0), 'zoom': (53, 16), 'rise': (42, 0), 'barn(outVertical)': (16, 37), 'wipe(left)': (22, 8), 'wipe(up)': (22, 1), 'wipe(down)': (22, 4)}
def animate(slide, recipe, entrances=True):
    root = slide._element; T_ = etree.fromstring(f'<p:transition {NS} spd="fast">{TRANS.get(recipe, "<p:fade/>")}</p:transition>'); after = root.find('{%s}clrMapOvr' % root.nsmap['p']); after = root[-1] if after is None else after; after.addnext(T_)
    if not entrances: return
    todo = []; count = {}
    for sh in slide.shapes:
        for i, (pat, ef, t0, dur, stg) in enumerate(RULES):
            if re.search(pat, sh.name): k = count.get(i, 0); count[i] = k+1; todo.append((t0+min(k, 12)*stg, ef, dur, sh.shape_id)); break
    if not todo: return
    ids = [1, 1, 1, 1]; out = ''
    for j, (t, ef, dur, sid) in enumerate(sorted(todo)):
        ids.append(1); me = len(ids); a, b = PRE[ef]; out += f'<p:par><p:cTn id="{me}" presetID="{a}" presetClass="entr" presetSubtype="{b}" fill="hold" nodeType="{"afterEffect" if j == 0 else "withEffect"}"><p:stCondLst><p:cond delay="{t}"/></p:stCondLst><p:childTnLst>{fx(ef, sid, dur, ids)}</p:childTnLst></p:cTn></p:par>'
    T_.addnext(etree.fromstring(f'<p:timing {NS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{out}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'))
