"""段階Bの判定の後に見た分析(登録した予測ではない)。訂正版の式の誤差がどこに出るか、原因は何かを調べる。

法則の本体は「(S / M*) の分布は、被験体によらず同じ」で、Φ と log の式は、その分布を対数正規とみなした近似である。
段階Aの (kappa) なし93腕の (log(S / M*)) をまとめた分布をそのまま使い、段階Bを予測して式と比べる。
焼きなましの隠れ層つき (kappa) が式から外れる原因は、腕ごとの (log(S / M*)) の平均と標準偏差に分けて調べる。

使い方: python3 verification/posthoc_b.py <measure_a の出力先> <stage_b の出力先> [結果を書く JSON]
"""
import json
import os
import sys

import numpy as np
from scipy.special import ndtr, ndtri
from scipy.stats import skew

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = 0.15
OUT = {}


def load(name):
    with open(os.path.join(HERE, "results", name), encoding="utf-8") as fh:
        return json.load(fh)


def causes(key, name, rows, c0, slope):
    """rows = [(log M の平均, 観測の z, 提案ごとの S)]。式からのずれを、倍率 S / M* の対数の平均と標準偏差に分ける"""
    lm, z = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
    logs = [np.log(r[2]) for r in rows]
    shift, width = np.array([x.mean() for x in logs]) - lm, np.array([x.std(ddof=1) for x in logs])
    t = np.log(TAU) - lm
    res = {"式": z - (c0 + slope * t), "平均だけ腕ごと": z - slope * (t - shift), "幅だけ腕ごと": z - (t + c0 / slope) / width, "両方腕ごと": z - (t - shift) / width}
    OUT.setdefault("causes", {})[key] = {"n": len(rows), "shift": float(shift.mean()), "width": float(np.median(width)), "width_max": float(width.max()), **{k: {"mean": float(e.mean()), "rms": float((e ** 2).mean() ** 0.5)} for k, e in res.items()}}
    print(f"   {name} {len(rows)} 腕: 倍率の対数の平均 {shift.mean():+.4f}、標準偏差の中央値 {np.median(width):.4f}(最大 {width.max():.4f})")
    print("      残差の平均(二乗平均平方根): " + "、".join(f"{k} {e.mean():+.3f}({(e ** 2).mean() ** 0.5:.3f})" for k, e in res.items()))


def main(out, out_b):
    a, b = load("stage-a.json"), load("stage-b.json")
    c0, slope, tol = b["constants"]["c0"], b["constants"]["b"], b["constants"]["tol"]
    plain = [r for r in a["arms"] if r["arm"] == "plain"]
    x = np.sort(np.concatenate([np.log(np.load(os.path.join(out, r["subject"] + ".npz"))["S0"]) - r["logM_mean"] for r in plain]))
    OUT["law"] = {"n": len(x), "mean": float(x.mean()), "sd": float(x.std()), "skew": float(skew(x)), "quantiles": [round(float(q), 5) for q in np.quantile(x, np.linspace(0, 1, 201))]}
    print(f"1. 段階Aの (kappa) なし {len(plain)} 腕の log(S / M*): 平均 {x.mean():+.4f}、標準偏差 {x.std():.4f}、歪度 {skew(x):+.3f}(正規なら 0)")
    law = lambda t, lm: ndtri((np.searchsorted(x, np.log(t) - lm) + 0.5) / (len(x) + 1))
    inside = lambda p: 0.01 <= p <= 0.99

    use = [r for r in b["arms"] if r["kind"] != "hidden" and inside(r["alpha"])]
    miss = [r for r in use if not r["interval"][0] <= r["k"] <= r["interval"][1]]
    end = lambda r: not 0.05 <= r["alpha"] <= 0.95
    OUT["miss"] = {"n": len(use), "miss": len(miss), "end": sum(map(end, use)), "miss_end": sum(map(end, miss))}
    d = np.array([r["k"] / 1e4 - r["alpha"] for r in use])
    OUT["rate_error"] = {"median": float(np.median(abs(d))), "max": float(abs(d).max()), "end_mean": float(d[[end(r) for r in use]].mean())}
    old = np.array([r["k"] / 1e4 - ndtr(r["z_old"]) for r in b["arms"] if r["arm"] == 0])
    new = np.array([r["k"] / 1e4 - r["alpha"] for r in b["arms"] if r["arm"] == 0])
    OUT["rate_error_plain"] = {"new_median": float(np.median(abs(new))), "new_max": float(abs(new).max()), "rev1_median": float(np.median(abs(old))), "rev1_max": float(abs(old).max())}
    print(f"2. 区間の外に出た腕 {len(miss)}/{len(use)}。うち予測した受理率が 5%未満か95%超の腕 {OUT['miss']['miss_end']}(対象は {OUT['miss']['end']})")
    print(f"   受理率の誤差(絶対値): 中央値 {np.median(abs(d)):.4f}、最大 {abs(d).max():.4f}。端の腕の誤差の平均 {OUT['rate_error']['end_mean']:+.4f}")
    print(f"   (kappa) なし48腕の受理率の誤差: 訂正版 中央値 {np.median(abs(new)):.4f}・最大 {abs(new).max():.4f}、訂正前(第10.2節) 中央値 {np.median(abs(old)):.4f}・最大 {abs(old).max():.4f}")
    print("3. 残差と予測の関係(式 = Φ(c0 + b log(tau / M*))、分布 = 段階Aの log(S / M*) の分布をそのまま使う)")
    sets = (("line", "(kappa) なし・アフィン型", TAU, use, lambda r: r["z_obs"]), ("map6", "隠れ層つき・回帰", TAU, [r for r in b["arms"] if r["arm"] == 6], lambda r: r["z_obs"]),
            ("tau12", "tau = 0.12", 0.12, [r for r in b["arms"] if r["kind"] != "hidden" and inside(ndtr(r["other_tau"]["0.12"]))], lambda r: r["z_obs_other"]["0.12"]),
            ("tau18", "tau = 0.18", 0.18, [r for r in b["arms"] if r["kind"] != "hidden" and inside(ndtr(r["other_tau"]["0.18"]))], lambda r: r["z_obs_other"]["0.18"]))
    for key, name, t, rows, zo in sets:
        lm, z = np.array([r["logM_mean"] for r in rows]), np.array([zo(r) for r in rows])
        for tag, p in (("式", c0 + slope * (np.log(t) - lm)), ("分布", law(t, lm))):
            e, tail = z - p, abs(p) > ndtri(0.95)
            q, cov = np.polyfit(p, e, 2, cov=True)
            OUT.setdefault(key, {})[tag] = {"n": len(e), "rms": float((e ** 2).mean() ** 0.5), "quadratic": float(q[0]), "t": float(q[0] / cov[0, 0] ** 0.5), "tail_mean": float(e[tail].mean()), "middle_mean": float(e[~tail].mean()), "inside": int((abs(e) <= tol).sum())}
            print(f"   {name} {len(e)} 腕、{tag}: 残差の二乗平均平方根 {(e ** 2).mean() ** 0.5:.4f}、二次の係数 {q[0]:+.4f}(t = {q[0] / cov[0, 0] ** 0.5:.1f})、端の平均 {e[tail].mean():+.3f}、中央の平均 {e[~tail].mean():+.3f}、許容幅の中 {(abs(e) <= tol).sum()}")
    p = [r for r in a["arms"] if (r["arm"] == "plain" or not r["stage"][0].startswith("hidden")) and inside(ndtr(c0 + slope * (np.log(TAU) - r["logM_mean"])))]
    pz = np.array([c0 + slope * (np.log(TAU) - r["logM_mean"]) for r in p])
    q, cov = np.polyfit(pz, np.array([ndtri(r["k"] / r["n"]) for r in p]) - pz, 2, cov=True)
    OUT["stage_a_quadratic"] = {"n": len(p), "quadratic": float(q[0]), "t": float(q[0] / cov[0, 0] ** 0.5)}
    print(f"   段階Aの {len(p)} 腕でも、式からの残差の二次の係数は {q[0]:+.4f}(t = {q[0] / cov[0, 0] ** 0.5:.1f})")

    print("4. 式から外れる原因(倍率 S / M* の対数の平均と標準偏差を、腕ごとの値に替えたときの残差)")
    kind = lambda r: "plain" if r["arm"] == "plain" else "hidden" if r["stage"][0].startswith("hidden") else "affine"
    for k, name in (("plain", "段階A (kappa) なし"), ("affine", "段階A 線形・アフィン型"), ("hidden", "段階A 隠れ層つき・焼きなまし")):
        rows = [r for r in a["arms"] if kind(r) == k and inside(r["k"] / r["n"])]
        causes("A_" + k, name, [(r["logM_mean"], ndtri(r["k"] / r["n"]), np.load(os.path.join(out, r["subject"] + ".npz"))["S0" if k == "plain" else "S1"]) for r in rows], c0, slope)
    for k, name, arms in (("plain", "段階B (kappa) なし", (0,)), ("affine", "段階B アフィン型", (1, 2, 5)), ("hidden", "段階B 隠れ層つき・焼きなまし", (3, 4)), ("regress", "段階B 隠れ層つき・回帰", (6,))):
        rows = [r for r in b["arms"] if r["arm"] in arms and not r.get("identity") and inside(r["alpha"])]
        causes("B_" + k, name, [(r["logM_mean"], r["z_obs"], np.load(os.path.join(out_b, r["name"] + ".S.npz"))[f"S{r['arm']}"]) for r in rows], c0, slope)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8") as fh:
            json.dump(OUT, fh, ensure_ascii=False, indent=1)
