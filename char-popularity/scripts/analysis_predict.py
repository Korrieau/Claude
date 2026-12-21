"""Two extra analyses for the report.

A. Early-signal prediction (3.22.1), rolling-origin: each test year 2018-2023 uses a rule fitted on
   the three previous entry years. Entries from 2024 on are excluded.
B. Attribute vs IP (3.41): compare settle rates only between characters of the same IP
   (Mantel-Haenszel pooled odds ratio over IP strata), next to the crude comparison.

Output: report/data/predict.json
"""
import json, os, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from statsmodels.stats.contingency_tables import StratifiedTable, Table2x2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis_chartrend import load_tags, attrs_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RD = os.path.join(ROOT, "report", "data")
SITES = ["danbooru", "pixiv_ranking"]
ATTRS = [("male", "남성"), ("nonhuman", "비인간 특징(동물 귀 등)"), ("halo", "헤일로"), ("long_hair", "긴 머리"),
         ("multicolor", "여러 색 머리"), ("school", "학교 설정"), ("glasses", "안경")]


def chars_of(site):
    X = json.load(open(os.path.join(RD, f"explore-{site}.json")))
    M, K = X["months"], X["K"]
    out = []
    for r in X["chars"]:
        rk = X["rank"].get(r[0])
        if not rk:
            continue
        out.append(dict(id=r[0], name=r[1], ip=r[2], media=r[4], country=r[5], enter=r[6], settle=r[7], rank=rk))
    return M, K, out


def features(c, K, ip_settled_before):
    e = c["enter"]; w = c["rank"][e:e + 3]
    inr = [v for v in w if v and v <= K]
    best = min([v for v in w if v] or [K * 10])
    return [np.log10(best), len(inr), 1.0 if ip_settled_before else 0.0, 1.0 if c["media"] == "game" else 0.0]


def part_a(site):
    """Rolling-origin validation: for each test year Y (2018..2023) fit on entries of Y-3..Y-1,
    test on entries of Y. Entries from 2024 on are left out (outcome not yet known)."""
    M, K, C = chars_of(site)
    yr = lambda i: int(M[i][:4])
    settled_at = {}
    for c in C:
        if c["settle"] is not None:
            settled_at.setdefault(c["ip"], []).append(c["settle"])
    prior = lambda c: any(s < c["enter"] for s in settled_at.get(c["ip"], []))
    rows = [(yr(c["enter"]), features(c, K, prior(c)), 1 if c["settle"] is not None else 0, c)
            for c in C if 2015 <= yr(c["enter"]) <= 2023]
    names = ["3개월 최고 순위(로그)", "3개월 중 상위 K위 개월 수", "같은 작품에 이미 안착 캐릭터", "게임 원작"]
    years, allp, ally, allc = [], [], [], []
    for Y in range(2018, 2024):
        tr = [r for r in rows if Y - 3 <= r[0] <= Y - 1]; te = [r for r in rows if r[0] == Y]
        Xtr = np.array([r[1] for r in tr]); ytr = np.array([r[2] for r in tr])
        Xte = np.array([r[1] for r in te]); yte = np.array([r[2] for r in te])
        m = LogisticRegression(max_iter=1000).fit(Xtr, ytr)
        p = m.predict_proba(Xte)[:, 1]
        auc = roc_auc_score(yte, p) if len(set(yte)) > 1 else None
        # threshold on best rank chosen in the training window: the cutoff R maximising Youden's J
        best_tr = 10 ** Xtr[:, 0]; best_te = 10 ** Xte[:, 0]
        cands = [5, 10, 15, 20, 30, 40, 50, 70, 100]
        J = lambda R, b, y: ((b <= R) & (y == 1)).sum() / max(1, (y == 1).sum()) - ((b <= R) & (y == 0)).sum() / max(1, (y == 0).sum())
        R = max(cands, key=lambda r: J(r, best_tr, ytr))
        hit = best_te <= R
        # settle rate of characters inside top-20 within 3 months, per entry year (no model)
        h20 = best_te <= 20
        years.append(dict(year=Y, n_train=len(tr), n_test=len(te), base=round(100 * yte.mean(), 1), auc=round(auc, 3) if auc else None,
                          R=R, prec=round(100 * (hit & (yte == 1)).sum() / max(1, hit.sum()), 1), rec=round(100 * (hit & (yte == 1)).sum() / max(1, (yte == 1).sum()), 1),
                          top20_rate=round(100 * yte[h20].mean(), 1) if h20.any() else None, n_top20=int(h20.sum()),
                          coef_months=round(float(m.coef_[0][1]), 3), coef_game=round(float(m.coef_[0][3]), 3)))
        allp += list(p); ally += list(yte); allc += [r[3] for r in te]
    allp = np.array(allp); ally = np.array(ally)
    o = np.argsort(-allp); k = max(1, len(allp) // 10)
    late = sorted([c for c, pp, yy in zip(allc, allp, ally) if yy == 1 and pp < np.median(allp)], key=lambda c: c["enter"])
    rules = []
    for R in (10, 20, 30, 50):
        b = np.array([10 ** features(c, K, False)[0] for c in allc]); hit = b <= R
        tp = int((hit & (ally == 1)).sum())
        rules.append(dict(R=R, flagged=int(hit.sum()), tp=tp, precision=round(100 * tp / max(1, hit.sum()), 1), recall=round(100 * tp / max(1, (ally == 1).sum()), 1)))
    return dict(years=years, n_test=len(ally), base_test=round(100 * ally.mean(), 1), auc=round(roc_auc_score(ally, allp), 3),
                top10_rate=round(100 * ally[o[:k]].mean(), 1), lift=round(ally[o[:k]].mean() / ally.mean(), 2), rules=rules,
                late_share=round(100 * len(late) / max(1, ally.sum()), 1),
                late=[dict(name=c["name"], ip=c["ip"], enter=M[c["enter"]], settle=M[c["settle"]]) for c in late[:10]])


def part_b(site, T):
    M, K, C = chars_of(site)
    out = []
    for key, label in ATTRS:
        strata = {}; crude = np.zeros((2, 2))
        n_with = 0
        for c in C:
            A = attrs_of(T.get(c["id"]))
            if A is None or key not in A:
                continue
            a = 1 if A[key] else 0; y = 1 if c["settle"] is not None else 0
            crude[1 - a, 1 - y] += 1; n_with += a
            strata.setdefault(c["ip"], np.zeros((2, 2)))[1 - a, 1 - y] += 1
        tabs = [t for t in strata.values() if t[0].sum() > 0 and t[1].sum() > 0 and t[:, 0].sum() > 0 and t[:, 1].sum() > 0]
        cr = Table2x2(crude + 0.5)
        rate = lambda t, row: round(100 * t[row, 0] / max(1, t[row].sum()), 1)
        r = dict(key=key, label=label, n=int(crude.sum()), n_attr=int(n_with), rate_with=rate(crude, 0), rate_without=rate(crude, 1),
                 or_crude=round(float(cr.oddsratio), 2), p_crude=round(float(cr.test_nominal_association().pvalue), 4), strata=len(tabs))
        if len(tabs) >= 3:
            st = StratifiedTable([t + 0.5 for t in tabs])
            r.update(or_within=round(float(st.oddsratio_pooled), 2), ci_within=[round(float(x), 2) for x in st.oddsratio_pooled_confint()],
                     p_within=round(float(st.test_null_odds().pvalue), 4), n_within=int(sum(t.sum() for t in tabs)))
        out.append(r)
    return out


def main():
    T = load_tags()
    res = {"A": {}, "B": {}}
    for s in SITES:
        res["A"][s] = part_a(s)
        res["B"][s] = part_b(s, T)
        print(s, json.dumps(res["A"][s], ensure_ascii=False)[:900])
        for r in res["B"][s]:
            print("  ", r)
    json.dump(res, open(os.path.join(RD, "predict.json"), "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
