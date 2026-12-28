"""THEORY-TRUST.md の本文(登録ブロックの外)に書かれた数値を、生記録から計算し直して照合する。

使い方: python3 verification/check_numbers.py
theory/ と nichika/ の解析コードは使わない(読むのは JSON だけ)。照合は本文に書かれた桁に丸めて行う。
乱数シミュレーションで決めた値(予測区間の端)は別の乱数で計算し直し、許す差を明記する。
"""
import glob
import json
import math
import os

import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import log_ndtr, ndtr, ndtri
from scipy.stats import binom, chi2, norm, t as tdist

import records
from model import TAU, binom_var, lmm, ols, position, probit

ROOT, R = records.ROOT, 500
RESULTS = []


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as fh:
        return json.load(fh)


def chk(where, what, doc, got, tol=None):
    """doc は本文の表記(文字列)。tol がなければ、同じ桁に丸めて一致するかを見る。"""
    d = float(doc)
    if tol is None:
        dec = len(doc.split(".")[1].split("e")[0]) if "." in doc else 0
        unit = 10.0 ** (int(doc.split("e")[1]) - dec if "e" in doc else -dec)
        ok = abs(got - d) <= 0.5 * unit * (1 + 1e-6)
    else:
        ok = abs(got - d) <= tol
    RESULTS.append(ok)
    print(f"  {'一致  ' if ok else '不一致'} {where:<7} {what:<44} 本文 {doc:>10}  計算 {got:.6g}" + (f"(許す差 {tol})" if tol else ""))


def yes(where, what, ok):
    RESULTS.append(bool(ok))
    print(f"  {'一致  ' if ok else '不一致'} {where:<7} {what}")


ARMS = records.arms()
FIT12 = [a for a in ARMS if a["batch"] in ("M2", "M2R")]
get = lambda batch, subject, arm="plain": next(a for a in ARMS if a["batch"] == batch and a["subject"] == subject and a["arm"] == arm)
z500 = lambda k: ndtri(k / R)


def walk(o):
    """容量階梯(恒等段と段の一覧を持つ辞書)を全部探す"""
    if isinstance(o, dict):
        if "stages" in o and "identity_per_theta" in o:
            yield o
        else:
            for v in o.values():
                yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


cons = lambda pt: max(v["consistency_med"] for v in pt.values())
theta_list = lambda pt, key: [pt[t][key] for t in sorted(pt, key=float)]
ratio = lambda pt: float(np.median([v["nontriv_med"] / (2 * math.sin(float(t) / 4)) for t, v in pt.items()]))


def profiles12():
    """既存6点の恒等段と (kappa) 段の、掃引角ごとの値"""
    out, m2 = {}, load("m2-results/m2-report.json")["subjects"]
    m2r = load("m2r-results/m2r2-report.json")["subjects"]
    for s in ("width2x", "both2x", "width3x", "both3x"):
        k = m2[s]["kappa"]
        src = [load(f"m1h-results/parts/{s}_product.json")] + [o for t in load("m1g-results/m1g-report.json")["tasks"] if t["task"] == "product" for o in walk(t) if o["point_key"] == s]
        hit = [(o, st) for o in src for st in o["stages"] if st["rung"] == k["rung"] and st["lam"] == k["lam"] and abs(cons(st["per_theta"]) - k["recovered_cons"]) < 1e-9]
        out[s] = {"plain": hit[0][0]["identity_per_theta"], "kappa": hit[0][1]["per_theta"]}
    for s in ("both2x_s10800", "both2x_s11400"):
        k, o = m2r[s], load(f"m2r-results/search/ladder_{s}.json")
        st = [st for st in o["stages"] if st["rung"] == k["kappa"]["rung"] and st["lam"] == k["kappa"]["lam"] and abs(cons(st["per_theta"]) - k["recovered_cons"]) < 1e-9]
        out[s] = {"plain": o["identity_per_theta"], "kappa": st[0]["per_theta"]}
    return out


def sec2_4(prof):
    print("第2.4節")
    hom = [max(theta_list(p, "hom_med")) for v in prof.values() for p in v.values()]
    rat = [ratio(p) for v in prof.values() for p in v.values()]
    chk("2.4", "準同型性の掃引角最大(12腕の最大)", "0.0064", max(hom), 0.00005)
    chk("2.4", "非自明性の較正比(最小)", "0.98", min(rat))
    chk("2.4", "非自明性の較正比(最大)", "1.00", max(rat))


def sec4(prof):
    print("第4節")
    a, b, _ = probit(FIT12)
    beta, s = -a / b, 1 / b
    use = [x for x in FIT12 if 0 < x["k"] < R]
    e = np.array([z500(x["k"]) - a - b * (TAU - x["M"]) for x in use])
    bv = np.array([binom_var(x["k"], R) for x in use])
    sigma = math.sqrt(e @ e / (len(e) - 2) - bv.mean())
    pair = {}
    for x, v in zip(use, e):
        pair.setdefault(x["subject"], {})[x["arm"]] = v
    rho = np.corrcoef(np.array([(v["plain"], v["kappa"]) for v in pair.values() if len(v) == 2]).T)[0, 1]
    for n, d, g in (("beta", "0.00141", beta), ("s", "0.01724", s), ("sigma", "0.276", sigma), ("rho", "-0.075", rho)):
        chk("4.1", n, d, g)
    table = {("width2x", "plain"): ("0.146", "1.47"), ("width2x", "kappa"): ("0.531", "-1.49"), ("both2x", "plain"): ("0.899", "0.26"), ("both2x", "kappa"): ("0.744", "0.65"),
             ("width3x", "plain"): ("0.686", "0.92"), ("width3x", "kappa"): ("0.594", "0.78"), ("both3x", "plain"): ("1.000", None), ("both3x", "kappa"): ("0.997", None),
             ("both2x_s10800", "plain"): ("0.380", "-0.21"), ("both2x_s10800", "kappa"): ("0.477", "-0.37"), ("both2x_s11400", "plain"): ("0.463", "-0.21"), ("both2x_s11400", "kappa"): ("0.485", "-1.22")}
    std = {(x["subject"], x["arm"]): v / math.sqrt(sigma ** 2 + w) for x, v, w in zip(use, e, bv)}
    for x in FIT12:
        key = (x["subject"], x["arm"])
        chk("4.1 表", f"{key[0]} {key[1]} 位置曲線の値", table[key][0], ndtr(a + b * (TAU - x["M"])))
        if table[key][1]:
            chk("4.1 表", f"{key[0]} {key[1]} 標準化残差", table[key][1], std[key])
    print(f"         注: sigma は同じ残差の二乗平均から決めているので、標準化残差の二乗平均は必ず自由度/点数 = 0.8 の近くになる(ここでは {np.mean(np.array(list(std.values())) ** 2):.3f})。「全腕で1.5未満」は適合の検定にならない")
    pl = sorted((x["M"], x["k"]) for x in FIT12 if x["arm"] == "plain")
    yes("4.1", "(kappa) なし6腕の受理率は位置の順に単調", all(p[1] > q[1] for p, q in zip(pl, pl[1:])))
    # 連結の比較
    k, n = np.array([x["k"] for x in FIT12]), R
    c = np.array([theta_list(prof[x["subject"]][x["arm"]], "consistency_med") for x in FIT12])

    def ll(t, prod):
        lp = log_ndtr((TAU - t[0] - (c if prod else c.max(1)[:, None])) / math.exp(t[1])).sum(1)
        return (k * lp + (n - k) * np.log(-np.expm1(np.minimum(lp, -1e-300)))).sum()

    fit = {p: minimize(lambda t: -ll(t, p), [0.0, math.log(0.02)], method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-9}) for p in (False, True)}
    chk("4.1", "対数尤度: 掃引角最大の位置の形", "-3027.7", -fit[False].fun)
    chk("4.1", "対数尤度: 掃引角ごとに独立な積の形", "-3028.8", -fit[True].fun, 0.1)
    for name, subj, doc in (("T1", "width2x_s21600", "0.474"), ("T2", "width2x_s19200", "0.424"), ("T3", "both2x_s10800b", "0.251")):
        ct = np.array(theta_list(load(f"m2r-results/search/ladder_{subj}.json")["identity_per_theta"], "consistency_med"))
        chk("8.3", f"独立な積の形での中心値 {name}", doc, float(np.exp(log_ndtr((TAU - fit[True].x[0] - ct) / math.exp(fit[True].x[1])).sum())), 0.002)
    # 1点抜き
    doc = {"width2x": ("0.084", 0.024, 0.204, "外"), "both2x": ("0.871", 0.646, 0.978, "内"), "width3x": ("0.656", 0.402, 0.858, "内"), "both3x": ("1.000", 0.988, 1.000, "内"),
           "both2x_s10800": ("0.393", 0.158, 0.672, "内"), "both2x_s11400": ("0.488", 0.254, 0.726, "内")}
    rng = np.random.default_rng(1)
    for s0, (cen, lo, hi, io) in doc.items():
        rest, held = [x for x in FIT12 if x["subject"] != s0], get("M2" if "_s" not in s0 else "M2R", s0)
        aa, bb, _ = probit(rest)
        chk("4.2", f"{s0} の中心", cen, ndtr(aa + bb * (TAU - held["M"])))
        l, h = simulate_interval(rest, held["M"], rng)
        yes("4.2", f"{s0} の区間 [{lo:.3f}, {hi:.3f}] と計算 [{l:.3f}, {h:.3f}](許す差 0.03)、内外「{io}」", abs(l - lo) <= 0.03 and abs(h - hi) <= 0.03 and (lo <= held["k"] / R <= hi) == (io == "内"))
    # 4.3 の表
    den = s * sigma * math.sqrt(2 - 2 * rho)
    doc = {"width2x": ("-0.019477", "0.1168", "0.104", "0.384", "2.79", "0.997"), "both2x": ("0.010712", "-0.085", "-0.112", "-0.155", "1.53", "0.937"),
           "width3x": ("0.004288", "-0.031", "-0.096", "-0.093", "0.61", "0.729"), "both3x": ("0.014598", "-0.170", "0.000", "-0.002", "2.09", None),
           "both2x_s10800": ("-0.004249", "0.0276", "0.078", "0.096", "0.61", "0.729"), "both2x_s11400": ("-0.000952", "0.0063", "-0.088", "0.022", "0.14", "0.556")}
    tot = hit = 0
    for s0, row in doc.items():
        p, q = [next(x for x in FIT12 if x["subject"] == s0 and x["arm"] == arm) for arm in ("plain", "kappa")]
        dm = q["M"] - p["M"]
        loc = ndtr(a + b * (TAU - q["M"])) - ndtr(a + b * (TAU - p["M"]))
        vals = (dm, -dm / p["M"], (q["k"] - p["k"]) / R, loc, abs(dm) / den, ndtr(round(abs(dm) / den, 2)))  # 本文の Phi(D) は小数2桁に丸めた D から計算している
        for nm, dd, g in zip(("Delta M", "吸収率", "観測の差", "位置の項", "D", "Phi(D)"), row, vals):
            if dd is not None:
                chk("4.3 表", f"{s0} {nm}", dd, g)
        if s0 not in ("width2x", "both3x"):
            tot, hit = tot + ndtr(vals[4]), hit + ((q["k"] > p["k"]) == (dm < 0))
    chk("4.3", "残り4点の Phi(D) の和", "2.95", tot)
    yes("4.3", "残り4点の符号の一致は3個", hit == 3)
    chk("6", "sigma * s", "0.0048", sigma * s)
    chk("6", "2 s sigma sqrt(2-2rho)", "0.014", 2 * den)
    chk("6", "同じく rho=0", "0.0135", 2 * s * sigma * math.sqrt(2))
    return a, b, sigma, rho, den


def simulate_interval(arms, m_new, rng, sims=1200):
    """既存の腕の再生成(余剰+二項)→当て直し→新しい点の余剰+二項。theory/trust_flow.predict と同じ手順の独立実装"""
    a, b, _ = probit(arms)
    x = np.array([TAU - q["M"] for q in arms])
    use = np.array([0 < q["k"] < R for q in arms])
    e = np.array([z500(q["k"]) if u else 0.0 for q, u in zip(arms, use)]) - a - b * x
    sg = math.sqrt(max((e[use] @ e[use]) / (use.sum() - 2) - np.mean([binom_var(q["k"], R) for q, u in zip(arms, use) if u]), 0))
    subj = {s: i for i, s in enumerate(dict.fromkeys(q["subject"] for q in arms))}
    idx, kap = np.array([subj[q["subject"]] for q in arms]), np.array([q["arm"] == "kappa" for q in arms])
    pr = [(e[(idx == i) & ~kap][0], e[(idx == i) & kap][0]) for i in subj.values() if use[idx == i].all()]
    rho = float(np.clip(np.corrcoef(np.array(pr).T)[0, 1], -0.99, 0.99))
    out = []
    for _ in range(sims):
        g = rng.standard_normal((len(subj), 2))
        u = np.where(kap, rho * g[idx, 0] + math.sqrt(1 - rho ** 2) * g[idx, 1], g[idx, 0]) * sg
        k = rng.binomial(R, ndtr(a + b * x + u))
        t = np.array([a, b])
        for _ in range(12):
            eta = t[0] + t[1] * x
            p, d = np.clip(ndtr(eta), 1e-12, 1 - 1e-12), norm.pdf(eta)
            w = R * d * d / (p * (1 - p))
            g1 = (k / p - (R - k) / (1 - p)) * d
            t = t + np.linalg.solve(np.array([[w.sum(), (w * x).sum()], [(w * x).sum(), (w * x * x).sum()]]), np.array([g1.sum(), (g1 * x).sum()]))
        out.append(rng.binomial(R, ndtr(t[0] + t[1] * (TAU - m_new) + sg * rng.standard_normal())) / R)
    return np.percentile(out, [2.5, 97.5])


def sec5(b):
    print("第5節")
    scr = {}
    for f in glob.glob(os.path.join(ROOT, "m2r-results/search/screen_*.json")):
        d = load(f)
        scr[d["candidate"]["key"]] = cons(d["identity_per_theta"])
    lad = {k: load(f"m2r-results/search/ladder_{k}.json") for k, m in scr.items() if m >= TAU}
    rec = {k: any(st["verdict"] == "A" for st in o["stages"]) for k, o in lad.items()}
    rmax = {k: scr[k] - min(cons(st["per_theta"]) for st in o["stages"]) for k, o in lad.items()}
    yes("5.3", f"探索{len(scr)}構成のうち非閉包 {len(lad)}、回復点あり {sum(rec.values())}、なし {len(lad) - sum(rec.values())}", (len(scr), len(lad), sum(rec.values())) == (20, 16, 4))
    pos = lambda r: sorted(scr[k] - TAU for k in lad if rec[k] == r)
    for nm, d, g in (("回復点ありの M-tau 最小", "0.000175", pos(True)[0]), ("同 最大", "0.003846", pos(True)[-1]), ("回復点なしの M-tau 最小", "0.007827", pos(False)[0]),
                     ("同 最大", "0.081249", pos(False)[-1]), ("R_max の最大", "0.0225", max(rmax.values())), ("R_max の中央値", "0.0023", float(np.median(list(rmax.values()))))):
        chk("5.3", nm, d, g)
    yes("5.3", "回復点なしの12構成は全て M-tau >= R_max", all(scr[k] - TAU >= rmax[k] for k in lad if not rec[k]))
    chk("5.4", "乱数種違いの M の差", "0.003981", scr["both2x_s10800b"] - scr["both2x_s10800"])
    chk("5.4", "z の差", "0.23", (scr["both2x_s10800b"] - scr["both2x_s10800"]) * b)
    chk("6", "帯の幅", "0.0037", pos(True)[-1] - pos(True)[0])
    # 5.2 の同値と 5.3 の分離を、repo の全ての階梯(掛け算の作用)で確かめる
    n, bad, over = 0, 0, []
    for f in sorted(glob.glob(os.path.join(ROOT, "**/*.json"), recursive=True)):
        for o in walk(load(f)):
            if o.get("task", "product") != "product" or not o["stages"]:
                continue
            m, st = cons(o["identity_per_theta"]), [cons(s["per_theta"]) for s in o["stages"]]
            isb = m >= TAU and any(s["verdict"] == "A" for s in o["stages"])
            n, bad = n + 1, bad + (isb != (0 <= m - TAU < m - min(st)))
            if m >= TAU:
                over.append((m - TAU, isb))
    yes("5.2", f"B(f) と 0 <= M-tau < R_max の同値: 階梯 {n} 本で食い違い {bad}", bad == 0)
    lo, hi = min(p for p, r in over if not r), max(p for p, r in over if r)
    print(f"         注: 全階梯の非閉包 {len(over)} 本では、回復点ありの最大 M-tau = {hi:.6f}、なしの最小 = {lo:.6f}。" + ("位置だけでは分かれない(第5.3節の「完全に分かれる」は探索20構成に限る)" if hi > lo else "位置で分かれる"))


def sec8_10(den0):
    print("第8節の注記と第10節")
    for t, n, q, s in (("t2", "569", "9", "5"),):
        c = load(f"{t}-results/candidates.json")
        yes("8.5", f"候補 {len(c['rows'])} 組、該当 {len(c['qualifying'])} 組、被験体 {len({r['subject'] for r in c['qualifying']})}", (len(c["rows"]), len(c["qualifying"]), len({r["subject"] for r in c["qualifying"]})) == (int(n), int(q), int(s)))
        dd = [abs(r["M_kappa"] - r["M_plain"]) / den0 for r in c["qualifying"]]
        yes("8.5", "該当の組は全部 D>=2、残りは D<2 か飽和(D を計算し直して確認)", min(dd) >= 2 and all(abs(r["M_kappa"] - r["M_plain"]) / den0 < 2 or not (0.05 <= r["loc_plain"] <= 0.95 and 0.05 <= r["loc_kappa"] <= 0.95) for r in c["rows"] if r not in c["qualifying"]))
    pick = {b: [(get(b, a["subject"]), a) for a in ARMS if a["batch"] == b and a["arm"] == "kappa"] for b in ("T2", "T3", "T4", "T5", "T6")}
    D = {b: np.array([abs(k["M"] - p["M"]) / den0 for p, k in v]) for b, v in pick.items()}
    for b, wh, doc in (("T2", "8.5", "4.9650"), ("T3", "8.7", "12.9073"), ("T4", "8.9", "7.9505")):
        chk(wh, f"期待個数(Phi(D) の和)", doc, ndtr(D[b]).sum())
    chk("8.7", "各点の Phi(D) の積", "0.911", ndtr(D["T3"]).prod())
    chk("8.9", "各点の Phi(D) の積", "0.951", ndtr(D["T4"]).prod())
    chk("8.7", "D の最小", "2.04", D["T3"].min())
    chk("8.7", "D の最大", "5.16", D["T3"].max())
    chk("8.7", "0.95 の13乗", "0.51", 0.95 ** 13)
    chk("8.9", "3帯のうち2帯以上が入る確率", "0.993", binom(3, 0.95).sf(1))
    chk("8.9", "両点とも", "0.986", binom(3, 0.95).sf(1) ** 2)
    chk("8.11", "0.95 の32乗", "0.194", 0.95 ** 32)
    chk("8.11", "Bin(32,0.05) の片側5%で棄却されない最大の外れ数", "4", binom(32, 0.05).ppf(0.95))
    # rev1 の当てはめ(85腕)
    A85 = [a for a in ARMS if a["batch"] in ("M2", "M2R", "T1", "T2", "T3", "T4", "T4re")]
    f = lmm(A85, sigma=0.32, rho=0.6)
    a0, c, b1 = f["b"]
    yes("10.2", f"腕の数 {f['n_arms']}、被験体 {f['n_subjects']}", (f["n_arms"], f["n_subjects"]) == (85, 45))
    for nm, d, g in (("a0", "-0.2522227", a0), ("c_both3x", "0.4375633", c), ("b", "39.915474", b1), ("s", "0.0250529", 1 / b1), ("beta", "0.0063189", -a0 / b1), ("c の標準誤差", "0.094", f["se"][1]),
                     ("s の95%区間 下", "0.0223", 1 / (b1 + 1.96 * f["se"][2])), ("s の95%区間 上", "0.0285", 1 / (b1 - 1.96 * f["se"][2]))):
        chk("10.2", nm, d, g)
    chk("10.4", "rev1 の分母", "0.00717", 0.32 * math.sqrt(0.8) / b1)
    chk("10.9", "rev2 の分母", "0.0043998", 0.32 * math.sqrt(2 - 2 * 0.8494) / b1)
    ll = {(i, j): lmm(A85, sigma=i / 100, rho=j / 10)["ll"] for i in range(26, 41) for j in range(2, 10)}
    yes("10.2", f"格子(sigma 0.01刻み、rho 0.1刻み)の最尤は {max(ll, key=ll.get)} = (0.32, +0.6)", max(ll, key=ll.get) == (32, 6))
    opt = lmm(A85)
    print(f"         注: 連続最適化の最尤は sigma={opt['sigma']:.4f}, rho={opt['rho']:.4f}")
    past = np.concatenate([D[b] for b in ("T2", "T3", "T4")]) * den0
    yes("10.4", "過去26組のうち rev1 の分母で D>=2 は25組", (past / (0.32 * math.sqrt(0.8) / b1) >= 2).sum() == 25)
    for nm, arms, na, m0, l0, h0 in (("85腕", A85, 85, "0.64", "0.37", "0.80"), ("167腕", A85 + [a for a in ARMS if a["batch"] in ("REV1", "T5", "T5re", "T5far")], 167, "0.70", "0.53", "0.81")):
        g = lambda r: lmm(arms, rho=r)["ll"]
        m = lmm(arms)
        cut = m["ll"] - chi2(1).ppf(0.95) / 2
        yes("8.15", f"{nm} の腕の数 {m['n_arms']}", m["n_arms"] == na)
        chk("8.15", f"{nm} の rho の最尤", m0, m["rho"], 0.0051)
        chk("8.15", f"{nm} の尤度比95%区間 下", l0, brentq(lambda r: g(r) - cut, -0.2, m["rho"], xtol=1e-4), 0.011)
        chk("8.15", f"{nm} の尤度比95%区間 上", h0, brentq(lambda r: g(r) - cut, m["rho"], 0.97, xtol=1e-4), 0.011)
    chk("8.15", "rho=0.8494 と組にした sigma の最尤", "0.39", lmm(A85, rho=0.8494)["sigma"], 0.0051)
    res = lambda a: z500(min(max(a["k"], 0.5), 499.5)) - a0 - c * (a["family"] == "both3x") - b1 * (TAU - a["M"])
    corr = lambda pairs: np.corrcoef(np.array([(res(p), res(k)) for p, k in pairs]).T)[0, 1]
    p26 = pick["T2"] + pick["T3"] + pick["T4"]
    chk("8.15", "残差の相関 過去26組", "0.52", corr(p26))
    chk("8.15", "残差の相関 (T5) 20組", "0.85", corr(pick["T5"]))
    p46 = sorted(p26 + pick["T5"], key=lambda q: abs(q[1]["M"] - q[0]["M"]))
    chk("8.15", "刻みの小さい半分23組", "0.79", corr(p46[:23]))
    chk("8.15", "刻みの大きい半分23組", "0.49", corr(p46[23:]))
    for fam, n, d in (("both3x", 11, "0.623"), ("width2x", 9, "0.911")):
        q = [x for x in pick["T5"] if x[0]["family"] == fam]
        yes("8.15", f"(T5) の {fam} は {n} 組", len(q) == n)
        chk("8.15", f"(T5) の族別の相関 {fam}", d, corr(q))
    sz = {b: sorted(abs(k["M"] - p["M"]) for p, k in pick[b]) for b in ("T5", "T6")}
    for nm, d, g in (("(T6) の |Delta M| 最小", "0.0029", sz["T6"][0]), ("同 最大", "0.0357", sz["T6"][-1]), ("(T5) の |Delta M| 最小", "0.0090", sz["T5"][0]), ("同 最大", "0.0194", sz["T5"][-1])):
        chk("8.15", nm, d, g)
    yes("8.15", "(T6) 19組のうち (T5) の範囲より小さい15組、大きい1組", (sum(x < sz["T5"][0] for x in sz["T6"]), sum(x > sz["T5"][-1] for x in sz["T6"])) == (15, 1))
    den2 = 0.32 * math.sqrt(2 - 2 * 0.8494) / b1
    chk("8.15", "D の倍率", "1.63", 0.32 * math.sqrt(0.8) / b1 / den2)
    # 10.1
    T4rows = [a for a in ARMS if a["batch"] in ("T1", "T2", "T3", "T4") and a["arm"] == "plain"]
    u = np.array([z500(a["k"]) - (TAU - 0.0014061540946419923 - a["M"]) / 0.01723761732799208 for a in T4rows])
    b3 = np.array([a["family"] == "both3x" for a in T4rows])
    yes("10.1", f"残差表の点の数 {len(u)}(both3x {b3.sum()}、他族 {(~b3).sum()})", (len(u), b3.sum()) == (41, 24))
    chk("10.1", "u_g の sd", "0.441", u.std(ddof=1))
    chk("10.1", "sigma=0.276 の棄却の p", "2.5e-07", chi2(40).sf(40 * u.var(ddof=1) / 0.27626201378584914 ** 2))
    bb, se, _, _ = ols([np.array([TAU - a["M"] for a in T4rows])], u)
    chk("10.1", "u_g の x への傾き", "-9.35", bb[1])
    chk("10.1", "同じく t", "-2.06", bb[1] / se[1])
    chk("10.1", "both3x 24点の平均", "0.158", u[b3].mean())
    chk("10.1", "他族17点の平均", "-0.109", u[~b3].mean())
    t4 = np.array([a["batch"] == "T4" for a in T4rows])
    chk("10.1", "(T4) 増点の both3x の平均", "0.231", u[t4 & b3].mean())
    chk("10.1", "(T4) 増点の他族の平均", "-0.139", u[t4 & ~b3].mean())
    chk("10.1", "(kappa) 26組の z の差 / 位置の項 の平均", "0.644", np.mean([(z500(k["k"]) - z500(p["k"])) / ((p["M"] - k["M"]) / 0.01723761732799208) for p, k in p26]))
    bv = np.array([binom_var(a["k"], R) for a in T4rows])
    nrm = -minimize(lambda t: -norm.logpdf(u, t[0], np.sqrt(np.exp(2 * t[1]) + bv)).sum(), [0, -1], method="Nelder-Mead").fun
    v = np.linspace(-6, 6, 2401)
    def tll(t):
        d = tdist.pdf(v / np.exp(t[1]), np.exp(t[2]) + 1) / np.exp(t[1])
        return -np.log((d * norm.pdf(u[:, None] - t[0] - v, 0, np.sqrt(bv)[:, None])).sum(1) * (v[1] - v[0])).sum()
    chk("10.6", "t の裾と正規の対数尤度の差", "0.67", -minimize(tll, [0.05, -1.1, 1.4], method="Nelder-Mead", options={"maxiter": 2000}).fun - nrm, 0.05)
    # 1点抜きの残差と被覆(第10.3節)
    keep, r41 = {}, {}
    for a in T4rows:
        keep[a["subject"]] = a
    for s in keep:
        g = lmm([x for x in A85 if x["subject"] != s], sigma=0.32, rho=0.6)["b"]
        a = keep[s]
        zc = g[0] + g[1] * (a["family"] == "both3x") + g[2] * (TAU - a["M"])
        r41[s] = (a, z500(a["k"]) - zc, zc)
    q = sorted(abs(v[1]) for v in r41.values())[39]
    chk("10.3", "1点抜き残差の絶対値の40番目 q", "0.8050119", q, 0.02)
    out = []
    for s, (a, e, zc) in r41.items():
        qq = sorted(abs(v[1]) for t, v in r41.items() if t != s)[math.ceil(41 * 0.95) - 1]
        if not math.ceil(R * ndtr(zc - qq)) <= a["k"] <= math.floor(R * ndtr(zc + qq)):
            out.append(a["point"])
    yes("10.3", f"後ろ向きの1点抜きの被覆 {41 - len(out)}/41、外れ {sorted(out)}", sorted(out) == ["V4", "W8"])
    # 8.13
    for p, m, d in (("F1", None, "0.895"), ("F2", None, "0.585"), ("F3", None, "0.106"), ("F4", None, "0.074")):
        a = next(x for x in ARMS if x["batch"] == "T5far" and x["point"] == p)
        zc = a0 + c * (a["family"] == "both3x") + b1 * (TAU - a["M"])
        lo, hi = math.ceil(R * ndtr(zc - 0.8050119)), math.floor(R * ndtr(zc + 0.8050119))
        chk("8.13", f"{p} の中心の値で区間の外に出る確率", d, 1 - (binom(R, ndtr(zc)).cdf(hi) - binom(R, ndtr(zc)).cdf(lo - 1)))
    chk("8.13", "Fisher の区間の幅(20組、rho=0.6)", "0.61", float(np.diff(np.tanh(np.arctanh(0.6) + np.array([-1, 1]) * 1.959964 / math.sqrt(17)))[0]))
    d5 = np.array([abs(k["M"] - p["M"]) for p, k in pick["T5"]]) / (0.32 * math.sqrt(0.8) / b1)
    chk("8.13", "(T5) の D の最小", "1.25", d5.min())
    chk("8.13", "(T5) の D の最大", "2.71", d5.max())
    yes("8.13", "(T5) の D>=2 は5組", (d5 >= 2).sum() == 5)


if __name__ == "__main__":
    prof = profiles12()
    sec2_4(prof)
    a, b, sigma, rho, den = sec4(prof)
    sec5(b)
    sec8_10(den)
    print(f"照合 {len(RESULTS)} 項目、不一致 {RESULTS.count(False)}")
