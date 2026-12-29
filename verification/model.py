"""位置曲線の独立実装(numpy・scipy)。theory/ の実装は使わない。

- probit: 固定効果だけの二項プロビットの最尤(第4.1節)
- lmm: z 尺度の線形混合模型(第10.2節)。(sigma)・(rho) は値を固定するか、連続最適化で決める(本文は格子)
- glmm: 二項尤度そのものの混合模型。2腕の余剰を2次元の格子で積分する(受理数 0・500 の腕も使える)
腕は records.arms() の辞書(M, k, n, family, subject, arm)。
"""
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.special import gammaln, log_ndtr, ndtri
from scipy.stats import norm

TAU = 0.15


def position(m, form="lin"):
    """位置の尺度: lin = tau - M(第2.5節)、log = log(tau/M)、数値 = Box-Cox の係数"""
    if form == "lin":
        return TAU - m
    if form == "log" or abs(form) < 1e-9:
        return np.log(TAU / m)
    return (TAU ** form - m ** form) / form


def design(a, form="lin", family=True):
    return np.array([1.0] + ([float(a["family"] == "both3x")] if family else []) + [position(a["M"], form)])


def binom_var(k, n):
    p = k / n
    return p * (1 - p) / (n * norm.pdf(ndtri(p)) ** 2)


def probit(arms, form="lin"):
    """(a, b, 対数尤度)。alpha = Phi(a + b x)"""
    x, k, n = (np.array(v, float) for v in zip(*[(position(a["M"], form), a["k"], a["n"]) for a in arms]))
    nll = lambda t: -(k * log_ndtr(t[0] + t[1] * x) + (n - k) * log_ndtr(-t[0] - t[1] * x)).sum()
    r = minimize(nll, [0.0, 7.0 if form != "lin" else 50.0], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 20000})
    return r.x[0], r.x[1], -r.fun


def by_subject(arms):
    g = {}
    for a in arms:
        g.setdefault(a["subject"], []).append(a)
    return g


def lmm(arms, form="lin", family=True, sigma=None, rho=None):
    data = []
    for v in by_subject([a for a in arms if 0 < a["k"] < a["n"]]).values():
        z = np.array([ndtri(a["k"] / a["n"]) for a in v])
        plain = np.array([a["arm"] == "plain" for a in v])
        data.append((z, np.array([binom_var(a["k"], a["n"]) for a in v]), np.array([design(a, form, family) for a in v]), plain[:, None] == plain[None, :]))

    def fit(s, r):
        xx, xy, ld, keep = 0, 0, 0.0, []
        for z, bv, x, same in data:
            v = s ** 2 * np.where(same, 1.0, r) + np.diag(bv)
            vi = np.linalg.inv(v)
            ld += np.linalg.slogdet(v)[1]
            xx, xy = xx + x.T @ vi @ x, xy + x.T @ vi @ z
            keep.append((z, x, vi))
        c = np.linalg.inv(xx)
        b = c @ xy
        q = sum((z - x @ b) @ vi @ (z - x @ b) for z, x, vi in keep)
        return -0.5 * (ld + q + sum(len(z) for z, *_ in keep) * np.log(2 * np.pi)), b, c

    if sigma is None and rho is None:
        best = min((minimize(lambda t: -fit(np.exp(t[0]), np.tanh(t[1]))[0], [np.log(s0), np.arctanh(r0)], method="Nelder-Mead",
                             options={"xatol": 1e-7, "fatol": 1e-9, "maxiter": 4000}) for s0, r0 in ((0.3, 0.5), (0.4, 0.7), (0.3, 0.0))), key=lambda r: r.fun)
        sigma, rho = np.exp(best.x[0]), np.tanh(best.x[1])
    elif sigma is None:
        sigma = np.exp(minimize_scalar(lambda t: -fit(np.exp(t), rho)[0], bounds=(np.log(0.05), np.log(1.0)), method="bounded", options={"xatol": 1e-7}).x)
    ll, b, c = fit(sigma, rho)
    return {"ll": ll, "b": b, "se": np.sqrt(np.diag(c)), "sigma": float(sigma), "rho": float(rho), "n_arms": sum(len(d[0]) for d in data), "n_subjects": len(data)}


GRID = np.linspace(-3, 3, 301)


def glmm(arms, form="lin", family=True, rho=None):
    """周辺尤度の最大化。返り値の ll は二項係数を含む対数尤度"""
    du, groups = GRID[1] - GRID[0], []
    for v in by_subject(arms).values():
        groups.append([[(a, design(a, form, family)) for a in v if (a["arm"] == "plain") == p] for p in (True, False)])
    p = len(design(arms[0], form, family))
    const = lambda a: gammaln(a["n"] + 1) - gammaln(a["k"] + 1) - gammaln(a["n"] - a["k"] + 1)
    arm_ll = lambda a, eta: a["k"] * log_ndtr(eta + GRID) + (a["n"] - a["k"]) * log_ndtr(-eta - GRID) + const(a)

    def nll(t):
        s, r = np.exp(t[p]), np.tanh(t[p + 1]) if rho is None else rho
        if not 0.02 < s < 1.2 or abs(r) > 0.9995:
            return 1e6
        prior = np.exp(-0.5 * (GRID / s) ** 2) / (s * np.sqrt(2 * np.pi)) * du
        c = s * np.sqrt(1 - r * r)
        trans = np.exp(-0.5 * ((GRID[None, :] - r * GRID[:, None]) / c) ** 2) / (c * np.sqrt(2 * np.pi)) * du
        tot = 0.0
        for plain, kappa in groups:
            lp = sum((arm_ll(a, x @ t[:p]) for a, x in plain), np.zeros_like(GRID))
            m, w = lp.max(), prior * np.exp(lp - lp.max())
            if kappa:
                lk = sum(arm_ll(a, x @ t[:p]) for a, x in kappa)
                w, m = w * (trans @ np.exp(lk - lk.max())), m + lk.max()
            tot += m + np.log(max(w.sum(), 1e-300))
        return -tot

    f = lmm(arms, form, family)
    x = np.r_[f["b"], np.log(f["sigma"]), np.arctanh(np.clip(f["rho"], -0.97, 0.97))][: p + (2 if rho is None else 1)]
    for tol in (1e-5, 1e-6):
        x = minimize(nll, x, method="Nelder-Mead", options={"xatol": tol, "fatol": tol / 10, "maxiter": 6000, "maxfev": 6000, "adaptive": True}).x
    return {"ll": -nll(x), "b": x[:p], "sigma": float(np.exp(x[p])), "rho": float(np.tanh(x[p + 1])) if rho is None else rho}


def ols(cols, y):
    """切片つきの最小二乗: (係数, 標準誤差, 残差の標準偏差, 残差)"""
    x = np.column_stack([np.ones(len(y))] + cols)
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    e = y - x @ b
    s2 = e @ e / (len(y) - x.shape[1])
    return b, np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * s2), float(np.sqrt(s2)), e
