"""Character traits (from Safebooru solo-post tags) against rankings and lifecycles.

Input : data/csv/safebooru-traits.csv  (character, solo_posts_sampled, tag, ratio)
        report/data/explore-<site>.json, report/data/history-<site>.json
Output: report/data/traits-<site>.json

Traits are fixed per character, so one lookup serves every site.
A binary trait is present when its tag is on at least 40% of the character's sampled solo posts.
A categorical trait (gender, hair colour, eye colour, hair length) takes the value with the
highest ratio, if that ratio is at least 30%; otherwise "unknown".
"""
from scipy.stats import fisher_exact
import csv, json, os, collections, statistics as st
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking", "nico"]
GAP = {"nico": {"2024-06", "2024-07"}}

HAIR = {"black": ["black_hair"], "brown": ["brown_hair"], "blonde": ["blonde_hair"], "red": ["red_hair", "redhead"], "orange": ["orange_hair"],
        "pink": ["pink_hair"], "purple": ["purple_hair"], "blue": ["blue_hair"], "aqua": ["aqua_hair"], "green": ["green_hair"],
        "white": ["white_hair"], "grey": ["grey_hair", "silver_hair"]}
EYE = {"blue": ["blue_eyes"], "red": ["red_eyes"], "green": ["green_eyes"], "yellow": ["yellow_eyes"], "purple": ["purple_eyes", "violet_eyes"],
       "brown": ["brown_eyes"], "pink": ["pink_eyes"], "grey": ["grey_eyes"], "orange": ["orange_eyes"], "black": ["black_eyes"], "aqua": ["aqua_eyes"]}
LEN = {"short": ["short_hair"], "medium": ["medium_hair"], "long": ["long_hair", "very_long_hair"]}
BIN = ["animal_ears", "tail", "horns", "wings", "halo", "pointy_ears", "glasses", "twintails", "ponytail", "braid", "hair_over_one_eye", "ahoge",
       "heterochromia", "multicolored_hair", "dark_skin", "large_breasts", "small_breasts", "school_uniform", "japanese_clothes", "armor",
       "military_uniform", "maid", "hat", "weapon", "gloves", "mole", "fang", "symbol-shaped_pupils", "mask", "scar", "facial_hair", "chibi"]
ALIAS = {"dark_skin": ["dark_skin", "dark-skinned_female", "dark-skinned_male"], "small_breasts": ["small_breasts", "flat_chest"], "maid": ["maid", "maid_headdress"]}



def bh(ps):
    """Benjamini-Hochberg adjusted p-values (None stays None)."""
    idx = [i for i, p in enumerate(ps) if p is not None]
    m = len(idx); out = [None] * len(ps)
    if not m:
        return out
    order = sorted(idx, key=lambda i: ps[i])
    prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        prev = min(prev, ps[i] * m / rank)
        out[i] = prev
    return out

def load_traits():
    tags = collections.defaultdict(dict); n = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "safebooru-traits.csv"))):
        tags[r["character"]][r["tag"]] = float(r["ratio"]); n[r["character"]] = int(r["solo_posts_sampled"] or 0)
    out = {}
    for c, t in tags.items():
        if not n.get(c):
            continue
        def pick(d):
            best, bv = "unknown", 0.3
            for k, ts in d.items():
                v = max(t.get(x, 0) for x in ts)
                if v >= bv:
                    best, bv = k, v
            return best
        g1, b1 = t.get("1girl", 0), max(t.get("1boy", 0), t.get("male_focus", 0))
        gender = "female" if g1 >= 0.5 and g1 >= b1 else "male" if b1 >= 0.5 else "unknown"
        f = dict(gender=gender, hair=pick(HAIR), eye=pick(EYE), hairlen=pick(LEN))
        for b in BIN:
            f[b] = int(max(t.get(x, 0) for x in ALIAS.get(b, [b])) >= 0.4)
        out[c] = f
    return out


def run(site, TR):
    X = json.load(open(os.path.join(DATA, f"explore-{site}.json")))
    H = json.load(open(os.path.join(DATA, f"history-{site}.json")))
    M = X["months"]; T = len(M); K = X["K"]; years = sorted({m[:4] for m in M})
    valid = [m not in GAP.get(site, set()) for m in M]
    rows = [r for r in X["chars"] if r[0] in TR]
    cover = len(rows) / max(1, len(X["chars"]))
    rank = {r[0]: X["rank"][r[0]] for r in rows}
    cats = ["gender", "hair", "eye", "hairlen"]
    # monthly composition of the band (top K) by trait, as % of band characters with a known lookup
    comp = {}
    for d in cats + ["bin"]:
        keys = BIN if d == "bin" else sorted({TR[r[0]][d] for r in rows})
        mat = {k: [None] * T for k in keys}
        for i in range(T):
            if not valid[i]:
                continue
            band = [r[0] for r in rows if 0 < rank[r[0]][i] <= K]
            if not band:
                continue
            for k in keys:
                hit = sum(TR[c][k] for c in band) if d == "bin" else sum(TR[c][d] == k for c in band)
                mat[k][i] = round(100 * hit / len(band), 2)
        comp[d] = mat
    yearly = {d: {k: [round(float(np.mean([v for v, m in zip(a, M) if m.startswith(y) and v is not None])), 2)
                      if any(v is not None for v, m in zip(a, M) if m.startswith(y)) else None for y in years] for k, a in mat.items()} for d, mat in comp.items()}
    # entrants by entry year
    ent = {}
    for y in years:
        e = [r for r in rows if M[r[6]].startswith(y)]
        ent[y] = dict(n=len(e), **{f"{d}:{k}": round(100 * sum(TR[r[0]][d] == k for r in e) / len(e), 1) if e else None
                                    for d in cats for k in sorted({TR[r[0]][d] for r in rows})},
                      **{f"bin:{b}": round(100 * sum(TR[r[0]][b] for r in e) / len(e), 1) if e else None for b in BIN})
    # outcomes: settle rate and months in band (all band characters), fall/half-life (top-20 characters)
    hist = {r["id"]: r for r in H["chars"]}
    base_settle = sum(r[7] is not None for r in rows) / len(rows)
    def outcome(sel):
        s = [r for r in rows if sel(TR[r[0]])]
        if len(s) < 10:
            return None
        hs = [hist[r[0]] for r in s if r[0] in hist]
        hl = [h["half"] for h in hs if h["half"] is not None]
        a1 = sum(r[7] is not None for r in s); b1 = len(s) - a1
        a0 = sum(r[7] is not None for r in rows) - a1; b0 = len(rows) - len(s) - a0
        p = float(fisher_exact([[a1, b1], [a0, b0]])[1]) if a0 + b0 > 0 else None
        return dict(n=len(s), p=p, settle=round(a1 / len(s), 3), months=st.median(r[11] for r in s),
                    n20=len(hs), half=st.median(hl) if hl else None, outlived=sum(h["rel"] == "outlived" for h in hs),
                    fell=sum(h["kind"] in ("fell", "flash") for h in hs))
    out_rows = []
    for d in cats:
        for k in sorted({TR[r[0]][d] for r in rows}):
            o = outcome(lambda f, d=d, k=k: f[d] == k)
            if o:
                out_rows.append(dict(dim=d, k=k, **o))
    for b in BIN:
        o = outcome(lambda f, b=b: f[b] == 1)
        if o:
            out_rows.append(dict(dim="bin", k=b, **o))
    qs = bh([o["p"] for o in out_rows])
    for o, q in zip(out_rows, qs):
        o["q"] = q
    # logistic regression: settled ~ traits + media + entry era + log(entry rank)
    reg = None
    try:
        import statsmodels.api as sm
        feats = ["male", "gender_unknown"] + [b for b in BIN if sum(TR[r[0]][b] for r in rows) >= 30]
        media = [m for m, c in collections.Counter(r[4] for r in rows).most_common() if c >= 30 and m != "game"]
        Xm, y = [], []
        for r in rows:
            f = TR[r[0]]; er = rank[r[0]][r[6]] or K
            Xm.append([1.0, f["gender"] == "male", f["gender"] == "unknown"] + [f[b] for b in feats[2:]]
                      + [r[4] == m for m in media] + [int(M[r[6]][:4]) >= 2020, np.log(er)])
            y.append(r[7] is not None)
        Xm = np.array(Xm, float); y = np.array(y, float)
        names = ["const", "male", "gender_unknown"] + feats[2:] + [f"media:{m}" for m in media] + ["enter>=2020", "log_entry_rank"]
        res = sm.Logit(y, Xm).fit(disp=0, maxiter=200)
        ci = res.conf_int()
        reg = dict(n=len(y), names=names, lo=[round(float(v), 4) for v in ci[:, 0]], hi=[round(float(v), 4) for v in ci[:, 1]], coef=[round(float(v), 4) for v in res.params], p=[float(v) for v in res.pvalues],
                   pseudo_r2=round(float(res.prsquared), 4))
        reg["q"] = [None] + bh(reg["p"][1:])
    except Exception as e:
        reg = dict(error=str(e))
    out = dict(site=site, months=M, years=years, K=K, cover=round(cover, 3), n=len(rows), base_settle=round(base_settle, 3),
               comp=comp, yearly=yearly, entrants=ent, outcomes=out_rows, reg=reg,
               chars={r[0]: TR[r[0]] for r in rows})
    json.dump(out, open(os.path.join(DATA, f"traits-{site}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(site, "chars", len(rows), "cover", round(cover, 3), "settle", round(base_settle, 3), "reg", reg.get("pseudo_r2"))


if __name__ == "__main__":
    TR = load_traits()
    print("traits", len(TR))
    for s in SITES:
        run(s, TR)
