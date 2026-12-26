"""Picture finishing. Reads a JSON recipe on stdin, writes one PNG/JPG layer. All effects act on a photo, none draws an object.
grade   photo as a place: colour ramp by lightness, distance blur, 45 degree screen, light from one side
subject cut-out in focus: contrast, light of the place wrapped over its edge, colour cast in the shadows
ghost   the subject again as printed colour: tones kept, halftone only where it ends
mirror  the picture below the horizon: colours turned, melted like paint, sinking into the ground
near    a piece in front of the lens: heavy blur along one direction
bite    mosaic crumbs that eat into an edge"""
import sys, json, numpy as np, cv2
from PIL import Image
def hx(s): return np.array([int(s[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def load(p, w, h, fx=.5, fy=.5, z=1, flip=0, rot=0, fit=0):
    im = Image.open(p); a = im.mode in ('RGBA', 'LA') or 'transparency' in im.info; im = im.convert('RGBA' if a else 'RGB')
    if flip: im = im.transpose(0)
    if rot: im = im.rotate(rot, 3, expand=bool(a))
    s = (min if fit else max)(w/im.width, h/im.height)*z; im = im.resize((max(1, round(im.width*s)), max(1, round(im.height*s))), 3)
    if fit:
        o = Image.new('RGBA', (w, h)); o.paste(im, (round((w-im.width)*fx), round((h-im.height)*fy))); im = o
    else: x = round((im.width-w)*fx); y = round((im.height-h)*fy); im = im.crop((x, y, x+w, y+h))
    A = np.asarray(im, np.float32)/255
    return A[..., :3], (A[..., 3] if A.shape[2] == 4 else np.ones((h, w), np.float32))
def lum(c): return c@np.array([.3, .59, .11], np.float32)
def ramp(l, cols, pos=None):
    P = pos or np.linspace(0, 1, len(cols)); K = np.array([hx(c) for c in cols]); return np.stack([np.interp(l, P, K[:, i]) for i in range(3)], -1).astype(np.float32)
def stretch(l, m=None, lo=2, hi=98):
    v = l if m is None else l[m > .5]; a, b = np.percentile(v, (lo, hi)); return np.clip((l-a)/(b-a+1e-6), 0, 1)
def blur(a, r): return cv2.GaussianBlur(a, (0, 0), r) if r > 0 else a
def lens(a, r):
    if r < 1.5: return a
    n = int(r)*2+1; y, x = np.mgrid[:n, :n]-r; k = ((x*x+y*y) <= r*r).astype(np.float32); return cv2.filter2D(a, -1, k/k.sum())
def noise(h, w, s, sd=1):
    r = np.random.default_rng(sd); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for i in range(5):
        q = max(2, s/2**i); o += a*cv2.resize(r.random((int(h/q)+3, int(w/q)+3), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .55
    return np.clip(o/t, 0, 1)
def screen(h, w, pitch=5, duty=.36):
    y, x = np.mgrid[:h, :w]; t = ((x+y) % pitch)/pitch; return blur((t < duty).astype(np.float32), .55)
def dots(v, c=9):
    """v 0..1 coverage -> halftone, 45 degree lattice"""
    h, w = v.shape; y, x = np.mgrid[:h, :w].astype(np.float32); u = ((x+y)/c) % 1-.5; q = ((x-y)/c) % 1-.5; r = np.hypot(u, q); return np.clip((np.sqrt(v)*.72-r)*c*.55+.5, 0, 1)
def fade(h, w, spec):
    """spec [[x,y,value]...] inverse-distance field"""
    y, x = np.mgrid[:h, :w].astype(np.float32); n = d = 0
    for px, py, v in spec: k = 1/((x/w-px)**2+((y/h-py)*h/w)**2+.004)**1.6; n = n+k*v; d = d+k
    return n/d
def main(o):
    w, h, op = o['w'], o['h'], o['op']; rgb, A = load(o['src'], w, h, o.get('fx', .5), o.get('fy', .5), o.get('zoom', 1), o.get('flip', 0), o.get('rot', 0), o.get('fit', 0)) if o.get('src') else (np.zeros((h, w, 3), np.float32), np.ones((h, w), np.float32))
    if op == 'grade':
        l = stretch(lum(rgb))**o.get('gamma', 1); g = ramp(l, o['ramp'], o.get('pos')); k = o.get('keep', 0); c = g*(1-k)+rgb*k
        if o.get('focus'):                                       # blur grows with distance from the focus line
            f = o['focus']; y = np.abs(np.linspace(0, 1, h)-f[0]); m = np.clip((y-f[1])/f[2], 0, 1)[:, None, None]; c = c*(1-m)+lens(c, o.get('blur', 14))*m
        else: c = lens(c, o.get('blur', 0))
        if o.get('light'):                                       # one lamp: position, colour, reach
            x0, y0, col, amt = o['light'][:4]; f = fade(h, w, [[x0, y0, 1], [1-x0, 1-y0, 0]]+[[a, b, 0] for a in (0, 1) for b in (0, 1)])[..., None]; c = 1-(1-c)*(1-hx(col)*f*amt)
        if o.get('sink'):                                        # dissolve toward a flat ground
            for px, py, v in []: pass
            s = np.clip(fade(h, w, o['sink'][1:]), 0, 1)[..., None]; c = c*(1-s)+hx(o['sink'][0])*s
        c = c*(1-(1-screen(h, w, 5)[..., None])*o.get('screen', .05)) if o.get('dark') else c*(1-screen(h, w, 5)[..., None]*o.get('screen', .05))
        c += np.random.default_rng(4).normal(0, o.get('grain', .012), (h, w, 1)); return c, None
    if op == 'subject':
        l = lum(rgb); m = A > .5; t = stretch(l, m, 1, 99.4); t = t*t*(3-2*t)*o.get('punch', .6)+t*(1-o.get('punch', .6)); t = t*o.get('gain', 1); c = rgb*(t/(l+.02))[..., None] if not o.get('ramp') else ramp(np.clip(t, 0, 1), o['ramp'])
        if o.get('ramp') and o.get('keep'): c = c*(1-o['keep'])+np.clip(rgb*(t/(l+.02))[..., None], 0, 1)*o['keep']
        c = np.clip(c, 0, 1)
        if o.get('cast'): s = (1-np.clip(t*1.5, 0, 1))[..., None]*o['cast'][1]; c = c*(1-s)+hx(o['cast'][0])*s
        if o.get('wrap'):                                        # background light spills over the rim
            col, r, amt, dx, dy = o['wrap']; e = np.clip(blur(1-np.roll(A, (dy, dx), (0, 1)), r)-.12, 0, 1)*A; c = 1-(1-c)*(1-hx(col)*(e*amt)[..., None])
        if o.get('foot'): y = np.linspace(0, 1, h); s = np.clip((y-o['foot'][1])/(1-o['foot'][1]), 0, 1)[:, None, None]*o['foot'][2]; c = c*(1-s)+hx(o['foot'][0])*s
        sharp = c+(c-blur(c, 1.4))*.5; return np.clip(sharp, 0, 1), A
    if op == 'ghost':
        t = stretch(lum(rgb), A > .5); c = ramp(t*.75+np.linspace(0, .25, w)[None], o['ramp']); f = np.clip(fade(h, w, o.get('fade', [[0, .5, 1], [1, .9, .2]])), 0, 1); b = np.clip((f-.55)*4, 0, 1); a = A*np.maximum(b, dots(np.clip(f*1.25, 0, 1), o.get('cell', 11))); return c, a*o.get('alpha', 1)
    if op == 'mirror':
        c = rgb[::-1].copy(); a = A[::-1].copy(); n1 = (noise(h, w, 210, 3)-.5)*o.get('melt', 70); n2 = (noise(h, w, 160, 8)-.5)*o.get('melt', 70); y, x = np.mgrid[:h, :w].astype(np.float32); g = np.linspace(.05, 1, h)[:, None].astype(np.float32)
        mp = (x+n1*g, y+n2*g); c = cv2.remap(c, *mp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); a = cv2.remap(a, *mp, cv2.INTER_LINEAR); c = ramp(stretch(lum(c), a > .4), o['ramp']) if o.get('ramp') else c
        q = (np.clip(c, 0, 1)*255).astype(np.uint8); c = cv2.edgePreservingFilter(q, flags=1, sigma_s=22, sigma_r=.45).astype(np.float32)/255; m = g[..., None]; c = c*(1-m)+blur(c, 16)*m; a = a*(1-g)+blur(a, 14)*g; return c, a*np.clip(1.12-g*1.15, 0, 1)*o.get('alpha', 1)
    if op == 'near':
        n = o.get('len', 90); k = np.zeros((n, n), np.float32); cv2.line(k, (0, int(n*.5+n*.5*o.get('slope', .3))), (n-1, int(n*.5-n*.5*o.get('slope', .3))), 1, max(2, n//7)); k /= k.sum(); P = np.dstack([rgb*A[..., None], A]); P = cv2.filter2D(blur(P, o.get('blur', 7)), -1, k); a = P[..., 3]; c = P[..., :3]/(a[..., None]+1e-4); c = c if not o.get('ramp') else ramp(stretch(lum(c), a > .3), o['ramp'])*.7+c*.3; return c, a
    if op == 'plane':                                            # flat ground plane from a photo of terrain, seen low
        H, W = rgb.shape[:2]; src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); dst = np.float32([[W*.12, 0], [W*.88, 0], [W*1.9, H], [-W*.9, H]]); c = cv2.warpPerspective(rgb, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT); t = stretch(lum(c)); c = ramp(t, o['ramp']); e = noise(h, w, 60, 5); g = np.linspace(0, 1, h)[:, None]; return c, np.clip((g*o.get('edge', 9)-e*1.4)*4, 0, 1)
    if op == 'bite':
        z = o.get('cell', 14); r = np.random.default_rng(o.get('seed', 2)); gh, gw = h//z+1, w//z+1; n = cv2.resize(noise(gh, gw, 5, o.get('seed', 2))+r.random((gh, gw), np.float32)*.35, (gw, gh)); f = fade(gh, gw, o['fade']); a = np.kron((n < f*o.get('amt', 1.2)).astype(np.float32), np.ones((z, z), np.float32))[:h, :w]; return np.ones((h, w, 3), np.float32)*hx(o['color']), a
o = json.load(sys.stdin); c, a = main(o); c = (np.clip(c, 0, 1)*255).astype(np.uint8)
if a is None: Image.fromarray(c).save(o['out'], quality=90)
else: Image.fromarray(np.dstack([c, (np.clip(a, 0, 1)*255).astype(np.uint8)])).save(o['out'], compress_level=3)
