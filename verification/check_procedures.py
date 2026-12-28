"""統計手続きの保証の検証: Wilson 区間(第2.3節)、第10.3節の区間、第10.5節の外れ数の検定。

使い方: python3 verification/check_procedures.py(numpy・scipy)
"""
import math

import numpy as np
from scipy.special import ndtr, ndtri
from scipy.stats import beta, betabinom, binom

import records
from model import TAU, lmm

Z, R = 1.959964, 500


def wilson(k, n):
    p, d = k / n, 1 + Z * Z / n
    c, h = (p + Z * Z / (2 * n)) / d, Z * np.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return np.maximum(0, c - h), np.minimum(1, c + h)


def clopper(k, n):
    return np.where(k == 0, 0, beta.ppf(0.025, k, n - k + 1)), np.where(k == n, 1, beta.ppf(0.975, k + 1, n - k))


def coverage(f, n, ps):
    k = np.arange(n + 1.0)
    lo, hi = f(k, n)
    return np.array([binom.pmf(k, n, p)[(lo <= p) & (p <= hi)].sum() for p in ps])


def sec_wilson():
    print("1. Wilson 区間の厳密な被覆確率(二項分布の和、n = 500、名目 0.95)")
    lo, hi = wilson(np.arange(R + 1.0), R)
    ends = np.r_[np.nextafter(lo[1:], 0), np.nextafter(hi[:-1], 1)]  # 被覆は区間の端で不連続に落ちる
    grid = np.linspace(0.0005, 0.5, 4000)
    for name, a, b in (("0 < p <= 0.5", 0, 0.5), ("0.05 <= p <= 0.5", 0.05, 0.5)):
        ps = np.unique(np.r_[grid, ends])
        ps = ps[(ps > a) & (ps >= a) & (ps <= b)]
        cw, cc = coverage(wilson, R, ps), coverage(clopper, R, ps)
        print(f"   {name}: Wilson の最小 {cw.min():.4f}(p = {ps[cw.argmin()]:.6f})、Clopper-Pearson の最小 {cc.min():.4f}")
    cg = coverage(wilson, R, grid)
    print(f"   p の格子での平均 {cg.mean():.4f}、0.95 を下回る割合 {100 * (cg < 0.95).mean():.1f}%")
    print(f"   反例: p = 0.00035 での被覆 {coverage(wilson, R, [0.00035])[0]:.4f} = (1-p)^500(受理数 0 の区間だけが p を含む)")


def fit85():
    arms = [a for a in records.arms()]
    a85 = [a for a in arms if a["batch"] in ("M2", "M2R", "T1", "T2", "T3", "T4", "T4re")]
    f = lambda b, a: b[0] + b[1] * (a["family"] == "both3x") + b[2] * (TAU - a["M"])
    cal = {}
    for a in a85:
        if a["arm"] == "plain" and a["batch"] in ("T1", "T2", "T3", "T4"):
            cal[a["subject"]] = a
    loo = {s: lmm([a for a in a85 if a["subject"] != s], sigma=0.32, rho=0.6)["b"] for s in cal}
    res = np.array([ndtri(cal[s]["k"] / R) - f(loo[s], cal[s]) for s in cal])
    return arms, lmm(a85, sigma=0.32, rho=0.6)["b"], f, cal, loo, res


def sec_interval():
    print("2. 第10.3節の区間(全点の当てはめ ± 1点抜き残差の40番目)と jackknife+")
    arms, full, f, cal, loo, res = fit85()
    q, n = np.sort(np.abs(res))[39], len(cal)
    print(f"   較正点 {n}、1点抜き残差の絶対値の40番目 {q:.7f}(第10.3節の q = 0.8050119)、最大 {np.abs(res).max():.4f}")
    k = math.ceil((n + 1) * 0.95)
    tot = [0, 0, 0]
    for batch, name in (("REV1", "(P9) 32点"), ("T5", "(T5) 40腕"), ("T6", "(T6) 38腕"), ("T5far", "(P13) 遠方8点")):
        rows = [a for a in arms if a["batch"] == batch]
        c, d = [0, 0], 0
        for a in rows:
            z = f(full, a)
            j = math.ceil(R * ndtr(z - q)), math.floor(R * ndtr(z + q))
            mu = np.array([f(loo[s], a) for s in cal])
            # jackknife+: 下端は {mu_-i(x) - R_i} の floor(alpha (n+1)) 番目、上端は {mu_-i(x) + R_i} の ceil((1-alpha)(n+1)) 番目
            jp = math.ceil(R * ndtr(np.sort(mu - np.abs(res))[n - k])), math.floor(R * ndtr(np.sort(mu + np.abs(res))[k - 1]))
            c[0], c[1] = c[0] + (j[0] <= a["k"] <= j[1]), c[1] + (jp[0] <= a["k"] <= jp[1])
            d = max(d, abs(j[0] - jp[0]), abs(j[1] - jp[1]))
        tot = [tot[0] + c[0], tot[1] + c[1], tot[2] + len(rows)]
        print(f"   {name}: 登録の式で区間内 {c[0]}/{len(rows)}、jackknife+ で区間内 {c[1]}/{len(rows)}、端の差の最大 {d}(受理数)")
    print(f"   合計: 登録の式 {tot[0]}/{tot[2]}、jackknife+ {tot[1]}/{tot[2]}")


def sec_misses():
    print("3. 較正点を共有する区間の外れの数(交換可能で同順位なしなら beta-binomial(N, 2, 40))")
    count = lambda n, x: (x + 1) * math.comb(39 + n - x, 39) / math.comb(41 + n, 41)
    assert all(abs(count(n, x) - betabinom(n, 2, 40).pmf(x)) < 1e-12 for n in (8, 32) for x in range(n + 1))
    for name, n, c in (("(P9) N=32、外れ5点以上で不支持", 32, 5), ("(P13) N=8、外れ3点以上で不支持", 8, 3)):
        print(f"   {name}: 独立とみなす Bin(N, 0.05) では {binom(n, 0.05).sf(c - 1):.4f}、較正点の共有を入れると {betabinom(n, 2, 40).sf(c - 1):.4f}")
    print(f"   32点が全部区間に入る確率: {0.95 ** 32:.3f} ではなく {betabinom(32, 2, 40).pmf(0):.3f}")
    s = np.abs(np.random.default_rng(0).standard_normal((200000, 73)))
    x = (s[:, 41:] > np.sort(s[:, :41], 1)[:, 39:40]).sum(1)
    print(f"   乱数での照合(20万回): P(X >= 5) = {(x >= 5).mean():.4f}、P(X = 0) = {(x == 0).mean():.4f}")


if __name__ == "__main__":
    sec_wilson()
    sec_interval()
    sec_misses()
