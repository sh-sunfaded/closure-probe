"""仮定 (S2) の診断(既存の記録だけを使う探索的な分析。乱数種を新しくした確認は PREREG-A.md・PREREG-B.md)。

1. 提案ごとの一貫性 S の形: 幅が M に比例するか、歪みがあるか
2. 受理数の模型の比較: 差の形 tau - M と比の形 log(tau/M)
3. 余剰 (u_g) と見かけの族の差が、(M) の測定誤差で説明できるか(2つ目の検定標本 9701 の記録を使う)

使い方: python3 verification/check_s2.py(numpy・scipy、約1分)
"""
import glob
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.special import ndtri
from scipy.stats import chi2, linregress, skew

import records
from model import TAU, binom_var, by_subject, glmm, ols

FITTED = ("M2", "M2R", "T1", "T2", "T3", "T4", "T4re")


def second_measurements():
    """恒等段の一貫性を2つ目の検定標本(乱数種 9701)で測った記録: 被験体 → (M の1回目, 2回目)"""
    out = {}
    for pat in ("m1h-results/parts/*_product.json", "m2r-results/search/ladder_*.json", "t2-results/search/ladder_*.json", "t3-results/search/ladder_*.json"):
        for f in sorted(glob.glob(os.path.join(records.ROOT, pat))):
            d = json.load(open(f, encoding="utf-8"))
            r = d.get("linear16_m1e_repro") or {}
            if "identity_per_theta" in r:
                assert r["measurement"]["seed"] == 9701
                top = lambda t: max(v["consistency_med"] for v in t.values())
                out[d.get("point_key") or os.path.basename(f)] = top(d["identity_per_theta"]), top(r["identity_per_theta"])
    return out


def job(args):
    name, arms, form = args
    g = glmm(arms, form)
    return name, form, g["ll"], g["b"][1], g["sigma"], g["rho"]


def shape(arms):
    print("1. 提案ごとの一貫性 S の形(208腕、各500提案)")
    m = np.array([a["M"] for a in arms])
    sd, sl = np.array([a["S"].std(ddof=1) for a in arms]), np.array([np.log(a["S"]).std(ddof=1) for a in arms])
    r, sk = linregress(m, sd), np.array([skew(a["S"]) for a in arms])
    print(f"   sd(S) を M に回帰: 傾き {r.slope:.4f}±{r.stderr:.4f}(幅が一定なら 0)、相関 {r.rvalue:.3f}")
    print(f"   sd(log S): 中央値 {np.median(sl):.4f}、範囲 {sl.min():.4f}〜{sl.max():.4f}。S の歪度が正の腕 {int((sk > 0).sum())}/{len(sk)}")
    ok = [a for a in arms if 0 < a["k"] < a["n"]]
    z = np.array([ndtri(a["k"] / a["n"]) for a in ok])
    for nm, f in (("(tau - 平均 S)/sd S", lambda s: (TAU - s.mean()) / s.std(ddof=1)), ("(log tau - 平均 log S)/sd log S", lambda s: (np.log(TAU) - np.log(s).mean()) / np.log(s).std(ddof=1))):
        x = np.array([f(a["S"]) for a in ok])
        print(f"   受理率の z と {nm}: 相関 {np.corrcoef(x, z)[0, 1]:.4f}、差の二乗平均の平方根 {np.sqrt(np.mean((x - z) ** 2)):.4f}")


def compare(arms):
    print("2. 受理数の模型の比較(二項プロビット、被験体の余剰つき、族の項つき)")
    sets = {"rev1 までの87腕": [a for a in arms if a["batch"] in FITTED], "全208腕": arms}
    with ProcessPoolExecutor(4) as ex:
        res = {(n, f): r for n, f, *r in ex.map(job, [(n, s, f) for n, s in sets.items() for f in ("lin", "log")])}
    for n in sets:
        d = res[n, "log"][0] - res[n, "lin"][0]
        print(f"   {n}: 対数尤度 差の形 {res[n, 'lin'][0]:.2f}、比の形 {res[n, 'log'][0]:.2f}(比の形が {d:+.2f})")
        for f, w in (("lin", "差の形"), ("log", "比の形")):
            print(f"      {w}: 族の項 {res[n, f][1]:+.3f}、sigma {res[n, f][2]:.3f}、rho {res[n, f][3]:.3f}")
    with ProcessPoolExecutor(4) as ex:
        ll = {f: r for _, f, r, *_ in ex.map(job, [("", arms, f) for f in (-0.5, 0.5, 1.0)])}
    top = max([res["全208腕", "log"][0], *ll.values()])
    lr = {0.0: 2 * (top - res["全208腕", "log"][0]), **{f: 2 * (top - v) for f, v in ll.items()}}
    print("   Box-Cox の係数ごとの尤度比(0 = 比の形、1 = 差の形):", {f: round(float(v), 2) for f, v in sorted(lr.items())}, f"→ 1 の p = {chi2(1).sf(lr[1.0]):.1e}")


def error(arms):
    print("3. (u_g) は (M) の測定誤差か(2つ目の検定標本 9701 の記録がある被験体)")
    sec, g = second_measurements(), by_subject([a for a in arms if a["arm"] == "plain"])
    sub = [s for s in g if s in sec and 0 < sum(a["k"] for a in g[s]) < sum(a["n"] for a in g[s])]
    k, n = (np.array([sum(a[c] for a in g[s]) for s in sub]) for c in ("k", "n"))
    assert all(abs(g[s][0]["M"] - sec[s][0]) < 1e-9 for s in sub)
    z, bv = ndtri(k / n), binom_var(k, n)
    x1, x2 = np.log(np.array([sec[s] for s in sub])).T
    mu = np.array([np.log(np.concatenate([a["S"] for a in g[s]])).mean() for s in sub])
    b3 = np.array([float(g[s][0]["family"] == "both3x") for s in sub])
    print(f"   被験体 {len(sub)}(both3x {int(b3.sum())})。log M の2回の測定の差の sd {np.std(x1 - x2, ddof=1):.4f} → 1回の測定誤差 {np.std(x1 - x2, ddof=1) / 2 ** 0.5:.4f}")
    for nm, x in (("登録の M(9802)", x1), ("2つ目の M(9701)", x2), ("2つの平均", (x1 + x2) / 2), ("提案の log S の平均(*)", mu)):
        s0 = ols([x], z)[2]
        b, se, *_ = ols([x, b3], z)
        print(f"   位置に {nm} を使うと: 余剰の幅 sigma {np.sqrt(max(s0 ** 2 - bv.mean(), 0)):.3f}、族の項 {b[2]:+.3f}(t = {b[2] / se[2]:.2f})")
    print("     (*) z と同じ提案から計算した値なので、独立な確認ではない(独立な確認は PREREG-A.md)")
    e = ols([x1], z)[3]
    r = linregress(x1 - x2, e)
    print(f"   登録の M からの余剰を、2回の測定の差に回帰: 傾き {r.slope:.2f}±{r.stderr:.2f}、相関 {r.rvalue:.3f}、p = {r.pvalue:.1e}(余剰が被験体の性質なら傾き 0)")

    def omega2(i):
        c = np.cov(np.vstack([x1[i], x2[i], z[i]]))
        return c[2, 2] - c[0, 2] * c[1, 2] / c[0, 1] - bv[i].mean()

    rng = np.random.default_rng(1)
    boot = np.percentile([omega2(rng.integers(0, len(z), len(z))) for _ in range(4000)], [2.5, 97.5])
    print(f"   位置の誤差を除いた後に残る余剰の分散 {omega2(np.arange(len(z))):+.4f}(95%区間 {boot[0]:+.3f}〜{boot[1]:+.3f}、登録値 sigma^2 = 0.1024)")


if __name__ == "__main__":
    A = records.arms()
    shape(A)
    error(A)
    compare(A)
