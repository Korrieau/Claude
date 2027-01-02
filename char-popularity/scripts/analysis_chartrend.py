"""What kind of characters rise, and how that changed (report section 3.39).

Population: every character that reached the top 20 at least once (history-<site>.json,
the same 636 / 819 characters as section 3.26), with its trajectory type and peak month.

Attributes come from Safebooru solo-post tags (data/csv/safebooru-traits.csv): a character
has an attribute when at least 30% of its sampled solo posts carry one of the tags of that
attribute. Gender is male when male_focus or 1boy >= 0.5 and 1girl < 0.3, female when
1girl >= 0.5. Adult share (Danbooru only) is the adult-rated share of a character's posts
while in the top 100.

Groups
  era      peak year 2014~2016 / 2017~2019 / 2020~2022 / 2023~2026
  kind     trajectory type from section 3.26 (held, eased, fell, flash, comeback, rising)
  special  mid  = 24~72 months in the top K and best rank <= 10 (strong for 2-6 years)
           newflash = flash with peak in 2023~2026

Tests: attribute share, first vs last era, and each kind vs the rest (Fisher exact),
Benjamini-Hochberg within a site.
Output: report/data/chartrend.json
"""
import collections
import csv
import json
import os

import numpy as np
from scipy.stats import fisher_exact

ROOT = os.path.join(os.path.dirname(__file__), "..")
RD = os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking"]
ERAS = ["2014~2016", "2017~2019", "2020~2022", "2023~2026"]
KINDS = ["held", "eased", "comeback", "rising", "fell", "flash"]

# (key, Korean label, group, tags)
ATTR = [
    ("male", "남성", "성별", None),
    ("nonhuman", "비인간 요소(귀·꼬리·뿔·날개·헤일로)", "종족", ["animal_ears", "tail", "horns", "wings", "halo", "pointy_ears", "head_wings"]),
    ("animal_ears", "동물 귀", "종족", ["animal_ears", "horse_ears", "cat_ears", "fox_ears", "rabbit_ears"]),
    ("horns", "뿔", "종족", ["horns", "demon_horns", "dragon_horns"]),
    ("halo", "헤일로", "종족", ["halo"]),
    ("school", "학생 교복", "역할·의상", ["school_uniform", "serafuku", "sailor_collar"]),
    ("military", "군복·제복", "역할·의상", ["military_uniform", "peaked_cap", "uniform"]),
    ("maid", "메이드", "역할·의상", ["maid", "maid_headdress"]),
    ("traditional", "동양 전통 의상", "역할·의상", ["japanese_clothes", "kimono", "chinese_clothes"]),
    ("armor", "갑옷·전사", "역할·의상", ["armor", "shoulder_armor", "helmet"]),
    ("magical", "마법소녀·마녀", "역할·의상", ["magical_girl", "witch_hat", "witch"]),
    ("suit", "정장", "역할·의상", ["suit", "formal", "necktie"]),
    ("bodysuit", "밀착 슈트·레오타드", "역할·의상", ["bodysuit", "leotard"]),
    ("swimsuit", "수영복", "역할·의상", ["swimsuit", "bikini"]),
    ("weapon", "무기", "역할·의상", ["weapon", "sword", "gun", "katana", "holding_weapon"]),
    ("vtuber", "버튜버", "역할·의상", ["virtual_youtuber"]),
    ("long_hair", "긴 머리", "머리", ["long_hair"]),
    ("short_hair", "짧은 머리", "머리", ["short_hair"]),
    ("multicolor", "여러 색 머리", "머리", ["multicolored_hair", "streaked_hair", "two-tone_hair", "gradient_hair", "colored_inner_hair"]),
    ("white_hair", "흰·회색·은발", "머리", ["white_hair", "grey_hair", "silver_hair"]),
    ("twintails", "트윈테일", "머리", ["twintails", "low_twintails"]),
    ("eye_cover", "한쪽 눈 가린 머리", "머리", ["hair_over_one_eye"]),
    ("large_breasts", "큰 가슴", "체형", ["large_breasts"]),
    ("small_breasts", "작은 가슴", "체형", ["small_breasts"]),
    ("dark_skin", "어두운 피부", "체형", ["dark_skin", "dark-skinned_female", "dark-skinned_male"]),
    ("muscular", "근육질", "체형", ["muscular", "muscular_male"]),
    ("glasses", "안경", "얼굴·소품", ["glasses"]),
    ("hetero", "오드아이", "얼굴·소품", ["heterochromia"]),
    ("sym_pupils", "기호 모양 눈동자", "얼굴·소품", ["symbol-shaped_pupils"]),
    ("fang", "송곳니", "얼굴·소품", ["fang", "sharp_teeth", "fangs"]),
    ("mask", "가면·안대", "얼굴·소품", ["mask", "eyepatch"]),
    ("gloves", "장갑", "얼굴·소품", ["gloves", "black_gloves", "white_gloves", "fingerless_gloves", "elbow_gloves"]),
]
TH = 0.3


def bh(ps):
    ps = np.asarray(ps, float); n = len(ps)
    if not n:
        return []
    o = np.argsort(ps); q = np.empty(n); prev = 1.0
    for i in range(n - 1, -1, -1):
        prev = min(prev, ps[o[i]] * n / (i + 1)); q[o[i]] = prev
    return q.tolist()


def load_tags():
    T = collections.defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "csv", "safebooru-traits.csv"), encoding="utf-8")):
        T[r["character"]][r["tag"]] = float(r["ratio"])
    return T


def attrs_of(t):
    if not t:
        return None
    out = {}
    male = (max(t.get("male_focus", 0), t.get("1boy", 0)) >= 0.5) and t.get("1girl", 0) < 0.3
    out["male"] = bool(male)
    for k, _, _, tags in ATTR[1:]:
        out[k] = any(t.get(x, 0) >= TH for x in tags)
    return out


def adult_share():
    import pandas as pd
    d = pd.read_csv(os.path.join(ROOT, "data", "standard", "danbooru.csv"), low_memory=False,
                    usecols=["character", "rank", "items", "adult_items"])
    d = d[d["rank"] <= 100]
    g = d.groupby("character")[["items", "adult_items"]].sum()
    return (g.adult_items / g["items"]).to_dict()


def era_of(month):
    y = int(month[:4])
    return ERAS[0] if y <= 2016 else ERAS[1] if y <= 2019 else ERAS[2] if y <= 2022 else ERAS[3]


def profile(L, adult):
    have = [c for c in L if c["A"] is not None]
    n = len(have)
    p = {k: (round(100 * sum(c["A"][k] for c in have) / n, 1) if n else None) for k, *_ in ATTR}
    cn = collections.Counter(c["country"] or "?" for c in L)
    md = collections.Counter(c["media"] or "other" for c in L)
    ad = [adult[c["id"]] for c in L if c["id"] in adult]
    return dict(n=len(L), n_attr=n, attr=p,
                country={k: round(100 * v / len(L), 1) for k, v in cn.most_common()},
                media={k: round(100 * v / len(L), 1) for k, v in md.most_common()},
                adult=(round(100 * float(np.median(ad)), 1) if ad else None))


def top(L, M, k=12):
    L = sorted(L, key=lambda c: -c["peak_v"])[:k]
    return [dict(name=c["name"], ip=c["ip_name"], peak=M[c["peak"]], months=c["months"], best=c["best"],
                 kind=c["kind"], country=c["country"], media=c["media"],
                 tags=[lab for kk, lab, *_ in ATTR if c["A"] and c["A"].get(kk)][:6]) for c in L]


def fisher_rows(A, B, keys):
    out = []
    for k in keys:
        a = [c for c in A if c["A"] is not None]; b = [c for c in B if c["A"] is not None]
        x1 = sum(c["A"][k] for c in a); x2 = sum(c["A"][k] for c in b)
        if not a or not b:
            continue
        p = fisher_exact([[x1, len(a) - x1], [x2, len(b) - x2]])[1]
        out.append(dict(k=k, a=round(100 * x1 / len(a), 1), b=round(100 * x2 / len(b), 1), p=p))
    return out


def run(site, T, adult):
    H = json.load(open(os.path.join(RD, f"history-{site}.json"), encoding="utf-8"))
    M = H["months"]
    C = H["chars"]
    for c in C:
        c["A"] = attrs_of(T.get(c["id"]))
        c["era"] = era_of(M[c["peak"]])
    keys = [k for k, *_ in ATTR]
    out = dict(n=len(C), coverage=round(sum(c["A"] is not None for c in C) / len(C), 3), eras={}, kinds={}, special={})
    for e in ERAS:
        L = [c for c in C if c["era"] == e]
        out["eras"][e] = dict(profile(L, adult), top=top(L, M),
                              kinds=dict(collections.Counter(c["kind"] for c in L)))
    for k in KINDS:
        L = [c for c in C if c["kind"] == k]
        if L:
            out["kinds"][k] = dict(profile(L, adult), top=top(L, M))
    mid = [c for c in C if 24 <= c["months"] <= 72 and c["best"] <= 10]
    newflash = [c for c in C if c["kind"] == "flash" and c["era"] == ERAS[3]]
    out["special"]["mid"] = dict(profile(mid, adult), top=top(mid, M, 15),
                                  ips=collections.Counter(c["ip_name"] for c in mid).most_common(10))
    out["special"]["newflash"] = dict(profile(newflash, adult), top=top(newflash, M, 15))
    # tests
    tests = []
    first = [c for c in C if c["era"] == ERAS[0]]; last = [c for c in C if c["era"] == ERAS[3]]
    for r in fisher_rows(last, first, keys):
        tests.append(dict(r, test="era"))
    for k in ["held", "rising", "flash", "comeback", "eased"]:
        A = [c for c in C if c["kind"] == k]; B = [c for c in C if c["kind"] != k]
        if len(A) >= 5:
            for r in fisher_rows(A, B, keys):
                tests.append(dict(r, test="kind:" + k))
    rising = [c for c in C if c["kind"] == "rising"]
    old = [c for c in C if c["era"] in ERAS[:2]]
    for r in fisher_rows(rising, old, keys):
        tests.append(dict(r, test="rising_vs_old"))
    q = bh([t["p"] for t in tests])
    for t, qq in zip(tests, q):
        t["q"] = qq
    out["tests"] = tests
    # adult share tests (Danbooru)
    if adult:
        from scipy.stats import mannwhitneyu
        ad = {}
        for e in ERAS:
            ad[e] = [adult[c["id"]] for c in C if c["era"] == e and c["id"] in adult]
        a1, a2 = ad[ERAS[0]], ad[ERAS[3]]
        out["adult_test"] = dict(first=round(100 * float(np.median(a1)), 1), last=round(100 * float(np.median(a2)), 1),
                                 p=float(mannwhitneyu(a1, a2).pvalue))
    return out


def main():
    T = load_tags()
    AD = adult_share()
    res = dict(attrs=[dict(k=k, label=lab, group=g) for k, lab, g, _ in ATTR], eras=ERAS, sites={})
    for s in SITES:
        res["sites"][s] = run(s, T, AD if s == "danbooru" else {})
        r = res["sites"][s]
        sig = [t for t in r["tests"] if t["q"] < 0.05]
        print(s, "n", r["n"], "coverage", r["coverage"], "significant", len(sig))
        for t in sig:
            print("  ", t["test"], t["k"], t["a"], "vs", t["b"], "q=%.4f" % t["q"])
    json.dump(res, open(os.path.join(RD, "chartrend.json"), "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
