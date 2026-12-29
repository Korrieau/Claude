"""contrast.py dir [min]: report copy whose contrast with the drawn background is too low"""
import sys, json, re, numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
D, M = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 2.6
def lum(a):
    a = np.asarray(a, float)/255; a = np.where(a <= .03928, a/12.92, ((a+.055)/1.055)**2.4); return a@[.2126, .7152, .0722]
def one(r):
    I = np.asarray(Image.open(f"{D}/{r['l']}-{r['t']}-{r['f']}.png").convert('RGB')); o = []
    for t in r['T']:
        x, y = max(0, int(t['x'])), max(0, int(t['y']+t['h']*.22)); b = I[y:max(y+1, int(t['y']+t['h']*.8)), x:int(t['x']+t['w'])+1]
        q = t['s'].strip()
        if not b.size or re.match(r'^<|^[A-Z][A-Z .&/-]*$|^0\d$', q): continue  # decorative Latin and ghost numerals
        L = np.sort(lum(b.reshape(-1, 3))); C = [lum([float(v) for v in re.findall(r'[\d.]+', c)[:3]]) for c in t['c'] if c.startswith('rgb')]
        if not C: continue
        k = lambda p: (max(c, p)+.05)/(min(c, p)+.05)
        c = float(np.mean(C)); v = (k(L[int(len(L)*.15)])+k(L[len(L)//2])+k(L[int(len(L)*.85)]))/3; w = min(k(L[int(len(L)*.15)]), k(L[int(len(L)*.85)]))
        if v < M or w < M*.62: o.append((r['l'], r['t'], r['f'], t['s'], round(v, 1), round(w, 1), int(t['z'])))
    return o
if __name__ == '__main__':
    with P(4) as p: A = [x for o in p.map(one, json.load(open(D+'/t.json')), chunksize=20) for x in o]
    G = {}
    for l, t, f, s, v, w, z in A: G.setdefault((l, t, s), []).append((f, v, w, z))
    print(len(A), 'weak')
    H = {}
    for (l, t, q), v in G.items(): H.setdefault((l, t), []).append((min(a for _, a, _, _ in v), q.strip(), v[0][0], v[0][3]))
    for k, v in sorted(H.items()): print(*k, len(v), '|', ' / '.join(f'{q} {f} {a} z{z}' for a, q, f, z in sorted(v)[:9]))
