"""訂正前の理論の数値((s)・(sigma)・族の項・(rho))が、(M) の測定誤差だけからどれだけ出るかを調べる(段階Aの後に見た分析。登録した予測ではない)。

登録の (M) は検定標本1個(乱数種 9802)の値である。段階Aで測った検定標本200個のそれぞれを「登録に使った1個」に見立てて、
訂正前と同じ計算をやり直し、登録の標本で出た値がその散らばりの中に入るかを見る。

使い方: python3 verification/explain_params.py <measure_a の出力先> [結果を書く JSON]
"""
import json
import os
import sys

import numpy as np
from scipy.special import ndtr, ndtri

import records

TAU, R = records.TAU, 500
HERE = os.path.dirname(os.path.abspath(__file__))
REV1 = lambda m, both3x: -0.2522227 + 0.4375633 * both3x + 39.915474 * (TAU - m)  # 第10.2節
FROZEN = lambda m: (TAU - 0.00141 - m) / 0.01724  # 第4.1節
Z = lambda k, n: ndtri(np.clip(k, 0.5, n - 0.5) / n)
OUT = {}  # 出力した数値(JSON に書く)


def show(key, name, reg, sims):
    sims = np.array(sims)
    lo, hi = np.quantile(sims, [0.025, 0.975])
    OUT[key] = {"registered": float(reg), "median": float(np.median(sims)), "lo": float(lo), "hi": float(hi)}
    print(f"   {name}: 登録の標本 {reg:+.3f}、200標本の中央値 {np.median(sims):+.3f}、95%範囲 {lo:+.3f}〜{hi:+.3f}、登録値の順位 {np.mean(sims < reg):.2f}")


def fit(m, z, cols):
    x = np.column_stack([np.ones(len(z)), TAU - m] + cols)
    c = np.linalg.lstsq(x, z, rcond=None)[0]
    e = z - x @ c
    return c, float(np.sqrt(e @ e / (len(z) - x.shape[1])))


def curves(out, stage):
    use = [r for r in stage["arms"] if r["arm"] == "plain" and 0.01 <= r["k"] / r["n"] <= 0.99]
    z = np.array([ndtri(r["k"] / r["n"]) for r in use])
    f = np.array([r["family"] == "both3x" for r in use], float)
    ms = np.array([np.load(os.path.join(out, r["subject"] + ".npz"))["M0"] for r in use])
    reg, star = np.array([r["M_reg"] for r in use]), np.exp([r["logM_mean"] for r in use])
    print(f"1. (kappa) なし {len(use)} 腕の直線 z = a0 + b (tau - M) + c [both3x](z は提案10,000個の受理率から)")
    sims, r0 = [fit(ms[:, t], z, [f]) for t in range(ms.shape[1])], fit(reg, z, [f])
    show("family", "族の項 c", r0[0][2], [s[0][2] for s in sims])
    show("slope", "傾き b = 1/s", r0[0][1], [s[0][1] for s in sims])
    show("sigma", "残差の標準偏差((sigma) にあたる)", r0[1], [s[1] for s in sims])
    c, sd = fit(star, z, [f])
    OUT["averaged"] = {"family": float(c[2]), "slope": float(c[1]), "sigma": sd}
    print(f"   位置を200標本の平均にすると: 族の項 {c[2]:+.3f}、傾き {c[1]:.2f}、残差の標準偏差 {sd:.3f}")
    print("2. 凍結値の曲線(第4.1節)からの残差(第10.1節の観測にあたる)")
    u = lambda m: z - FROZEN(m)
    show("frozen_sd", "標準偏差", u(reg).std(ddof=1), [u(m).std(ddof=1) for m in ms.T])
    show("frozen_slope", "(tau - M) への傾き", np.polyfit(TAU - reg, u(reg), 1)[0], [np.polyfit(TAU - m, u(m), 1)[0] for m in ms.T])


def pairs(out, stage):
    index, count = {}, {}
    for a in records.unique_arms():
        j = count[a["subject"]] = count.get(a["subject"], -1) + 1
        index[(a["subject"], a["arm"], a["kap"][:2] if a["kap"] else None)] = j
    c0, b = stage["judgement"]["curve"]["intercept"], stage["judgement"]["curve"]["slope"]
    logm = lambda s, j: np.log(np.load(os.path.join(out, s + ".npz"))[f"M{j}"])
    rng, table = np.random.default_rng(5), records.table()
    print("3. 2腕((kappa) なしと付き)の残差の相関。受理数は訂正版の曲線から提案500個ぶん引き直し、余剰は置かない")
    for key, name, batches in (("rho_26", "(T2)〜(T4) の26組", ("T2", "T3", "T4")), ("rho_T5", "(T5) の20組、(P11)", ("T5",)), ("rho_T6", "(T6) の19組、(P14)", ("T6",))):
        ps = [(next(p for p in table if p["batch"] == a["batch"] and p["point"] == a["point"] and p["arm"] == "plain"), a) for a in table if a["arm"] == "kappa" and a["batch"] in batches]
        f = np.array([p["family"] == "both3x" for p, _ in ps])
        res = lambda k, m: Z(k, R) - REV1(m, f)
        reg = np.corrcoef(res(np.array([p["k"] for p, _ in ps]), np.array([p["M"] for p, _ in ps])), res(np.array([a["k"] for _, a in ps]), np.array([a["M"] for _, a in ps])))[0, 1]
        lm = [np.array([logm(p["subject"], index[(p["subject"], "plain", None)]) for p, _ in ps]), np.array([logm(a["subject"], index[(a["subject"], "kappa", a["kap"][:2])]) for _, a in ps])]
        sims = []
        for t in range(200):
            r = [res(rng.binomial(R, ndtr(c0 + b * (np.log(TAU) - x.mean(1)))), np.exp(x[:, t])) for x in lm]
            sims.append(np.corrcoef(*r)[0, 1])
        show(key, name, reg, sims)
    first = {r["subject"]: r for r in stage["arms"] if r["arm"] == "plain"}
    second = {(r["subject"], tuple(r["stage"])): r for r in stage["arms"] if r["arm"] == "kappa"}
    rows = []
    for a in table:
        if a["arm"] == "kappa" and a["batch"] in ("T2", "T3", "T4"):
            q = next(p for p in table if p["batch"] == a["batch"] and p["point"] == a["point"] and p["arm"] == "plain")
            p, k = first[a["subject"]], second[(a["subject"], a["kap"][:2])]
            dz = Z(a["k"], R) - Z(q["k"], R)
            rows.append((k["stage"][0].startswith("hidden"), dz / ((q["M"] - a["M"]) / 0.01724), dz / (b * (p["logM_mean"] - k["logM_mean"]))))
    h, old, new = np.array([r[0] for r in rows]), *(np.array([r[i] for r in rows]) for i in (1, 2))
    OUT["ratio"] = {"registered": float(old.mean()), "affine": float(new[~h].mean()), "n_affine": int((~h).sum()), "hidden": float(new[h].mean()), "n_hidden": int(h.sum())}
    print(f"4. 26組の「観測の z の差 / 位置の項」の平均(第10.1節の 0.644 にあたる)\n   登録の (M) と凍結値の幅 {old.mean():.3f}。200標本の平均の位置では、線形・アフィン型 {(~h).sum()} 組 {new[~h].mean():.3f}、隠れ層つき {h.sum()} 組 {new[h].mean():.3f}")


def recovery(out, stage):
    """「(kappa) を付けると閉包に入る(回復)」という区分も同じ1標本の (M) で決めているので、標本を替えたときの割合と、200標本の平均での区分を見る"""
    arms = [r for r in stage["arms"]]
    plain, count, rec, flip, sel = {}, {}, [], [], []
    for r in arms:
        count[r["subject"]] = count.get(r["subject"], -1) + 1
        r["m"] = np.load(os.path.join(out, r["subject"] + ".npz"))[f"M{count[r['subject']]}"]
        star = float(np.exp(r["logM_mean"]))
        if r["arm"] == "plain":
            plain[r["subject"]] = r
            flip += [r["subject"]] if (r["M_reg"] < TAU) != (star < TAU) else []
            continue
        p = plain[r["subject"]]
        d, reg, back = np.log(r["m"] / p["m"]), np.log(r["M_reg"] / p["M_reg"]), p["M_reg"] >= TAU > r["M_reg"]
        sel.append((back, reg, d.mean(), (d <= reg).mean()))
        if back:
            rec.append((r["subject"], r["stage"][0], float(np.mean((p["m"] >= TAU) & (r["m"] < TAU))), float(np.exp(p["logM_mean"])), star))
            OUT.setdefault("recovery", []).append({"subject": r["subject"], "stage": r["stage"][0], "M_reg": [p["M_reg"], r["M_reg"]], "M_star": list(rec[-1][3:]), "share_recovered": rec[-1][2], "share_below_registered": float(sel[-1][3])})
    print(f"5. 登録の (M) で「非閉包から回復」の {len(rec)} 組。200標本の平均の位置でも回復しているのは {sum(a >= TAU > b for *_, a, b in rec)} 組")
    for s, st, frac, a, b in rec:
        print(f"   {s:15s} {st:10s} 平均の位置 {a:.4f} → {b:.4f}、1標本で「回復」になる割合 {frac:.2f}")
    print("   (κ) の段は、測るのと同じ標本9802で選んでいる。標本を取り直したときの (log M) の差の中で、登録の差が何番目に低いか(偏りがなければ 0〜1 に一様)")
    for key, name, flag in (("selected_recovered", "回復した組", True), ("selected_other", "それ以外の組", False)):
        v = np.array([x[1:] for x in sel if x[0] == flag])
        OUT[key] = {"n": len(v), "registered": float(v[:, 0].mean()), "averaged": float(v[:, 1].mean()), "median_rank": float(np.median(v[:, 2]))}
        print(f"   {name} {len(v)} 組: 差の平均 登録 {v[:, 0].mean():+.4f}、平均の位置 {v[:, 1].mean():+.4f}、順位の中央値 {np.median(v[:, 2]):.2f}")
    OUT["flipped"] = flip
    print(f"   (kappa) なし {len(plain)} 被験体のうち、閉包・非閉包の区分が登録と平均の位置で違うもの {len(flip)}: {', '.join(flip)}")
    down = [(np.log(r["M_reg"] / plain[r["subject"]]["M_reg"]), r["logM_mean"] - plain[r["subject"]]["logM_mean"]) for r in arms if r["arm"] == "kappa" and r["M_reg"] < plain[r["subject"]]["M_reg"]]
    print(f"   登録の (M) が下がった {len(down)} 組の log M の差の平均: 登録 {np.mean([d[0] for d in down]):+.4f}、平均の位置 {np.mean([d[1] for d in down]):+.4f}(下がらなかった組 {sum(d[1] >= 0 for d in down)})")


def recorded(stage):
    """登録の記録(提案500個)を、200標本の平均の位置と訂正版の曲線で予測する。定数は段階Aの提案10,000個で決めたもので、ここの受理数は使っていない"""
    c0, b = stage["judgement"]["curve"]["intercept"], stage["judgement"]["curve"]["slope"]
    arm = {(r["subject"], tuple(r["stage"]) if r["stage"] else None): r for r in stage["arms"]}
    rows = []
    for a in records.table():
        r = arm[(a["subject"], a["kap"][:2] if a["kap"] else None)]
        kind = "(kappa) なし" if a["arm"] == "plain" else "隠れ層つき" if a["kap"][0].startswith("hidden") else "線形・アフィン型"
        rows.append((kind, a, float(ndtr(c0 + b * (np.log(TAU) - r["logM_mean"])))))
    print("6. 登録の記録(提案500個)を訂正版の曲線で予測したときの差(予測した受理率が 0.01〜0.99 の腕)")
    for kind in ("(kappa) なし", "線形・アフィン型", "隠れ層つき"):
        d = np.array([(a["k"] - R * p, (R * p * (1 - p)) ** 0.5) for k, a, p in rows if k == kind and 0.01 <= p <= 0.99])
        OUT.setdefault("recorded", {})[kind] = {"n": len(d), "bias": float(d[:, 0].mean()), "rms": float(np.sqrt((d[:, 0] ** 2).mean())), "binomial": float(np.sqrt((d[:, 1] ** 2).mean()))}
        print(f"   {kind}: {len(d)} 記録、受理数の差の平均 {d[:, 0].mean():+.1f}、二乗平均平方根 {np.sqrt((d[:, 0] ** 2).mean()):.1f}(二項のばらつきだけなら {np.sqrt((d[:, 1] ** 2).mean()):.1f})")
    for point in ("V2", "V4", "W8"):
        s = next(a["subject"] for _, a, _ in rows if a["point"] == point)
        same = [(a["k"], p, a["M"]) for _, a, p in rows if a["subject"] == s and a["arm"] == "plain"]
        print(f"   {point} {s}: 登録の (M) {same[0][2]:.4f}、平均の位置 {np.exp(arm[(s, None)]['logM_mean']):.4f}、予測 {R * same[0][1]:.0f}、記録 {[k for k, _, _ in same]}")


def lognormal(stage):
    """曲線の定数は、提案ごとの (S) の平均と幅からそのまま出る(受理率への当てはめをしなくてよい)"""
    c0, b = stage["judgement"]["curve"]["intercept"], stage["judgement"]["curve"]["slope"]
    use = [r for r in stage["arms"] if 0.01 <= r["k"] / r["n"] <= 0.99]
    kind = np.array(["plain" if r["arm"] == "plain" else "hidden" if r["stage"][0].startswith("hidden") else "affine" for r in use])
    z = np.array([ndtri(r["k"] / r["n"]) for r in use])
    lm, mu, sd, skew = (np.array([r[k] for r in use]) for k in ("logM_mean", "logS_mean", "logS_sd", "logS_skew"))
    width, shift = np.median(sd[kind == "plain"]), (mu - lm)[kind == "plain"].mean()
    OUT["lognormal"] = {"width": float(width), "shift": float(shift), "b": float(1 / width), "c0": float(-shift / width)}
    print("7. 提案ごとの (S) の分布と曲線の定数")
    print(f"   (kappa) なし: (log S) の標準偏差の中央値 {width:.4f}、(log S) の平均 - (log M*) の平均 {shift:+.4f}")
    print(f"   当てはめなしの定数: b = 1/幅 = {1 / width:.3f}(当てはめ {b:.3f})、c0 = -ずれ/幅 = {-shift / width:+.4f}(当てはめ {c0:+.4f})")
    for k, name in (("plain", "(kappa) なし"), ("affine", "線形・アフィン型"), ("hidden", "隠れ層つき")):
        m, rms = kind == k, lambda v: np.sqrt((v ** 2).mean())
        e = (z - c0 - b * (np.log(TAU) - lm))[m]
        OUT["lognormal"][k] = {"n": int(m.sum()), "mean": float(e.mean()), "se": float(e.std(ddof=1) / len(e) ** 0.5), "rms": float(rms(e)), "rms_own_width": float(rms((z - (np.log(TAU) - mu) / sd)[m])), "width": float(np.median(sd[m])), "width_max": float(sd[m].max())}
        print(f"   {name}({m.sum()} 腕): 曲線からの残差 平均 {(z - c0 - b * (np.log(TAU) - lm))[m].mean():+.3f}、二乗平均平方根 {rms((z - c0 - b * (np.log(TAU) - lm))[m]):.3f}"
              f"/腕ごとの (S) の平均と幅を使うと {rms((z - (np.log(TAU) - mu) / sd)[m]):.3f}/(log S) の標準偏差の中央値 {np.median(sd[m]):.4f}(最大 {sd[m].max():.4f})、ずれの平均 {(mu - lm)[m].mean():+.4f}、歪度の中央値 {np.median(skew[m]):+.2f}")


if __name__ == "__main__":
    with open(os.path.join(HERE, "results", "stage-a.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    curves(sys.argv[1], data)
    pairs(sys.argv[1], data)
    recovery(sys.argv[1], data)
    recorded(data)
    lognormal(data)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            json.dump(OUT, fh, ensure_ascii=False, indent=1)
