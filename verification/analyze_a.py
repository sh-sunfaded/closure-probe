"""段階Aの判定(PREREG-A.md)。測定の前に書いて固定した。

使い方: python3 verification/analyze_a.py <measure_a の出力先> [要約 JSON の書き出し先]
"""
import json
import os
import re
import sys

import numpy as np
from scipy.special import ndtri
from scipy.stats import binomtest

import records

TAU = records.TAU


def summary(out):
    """腕ごとの要約(被験体の名前順、(kappa) なしが先)"""
    rows, count = [], {}
    for a in records.unique_arms():
        j = count[a["subject"]] = count.get(a["subject"], -1) + 1
        z = np.load(os.path.join(out, a["subject"] + ".npz"))
        m, s = z[f"M{j}"], z[f"S{j}"]
        assert len(m) == 200 and len(s) == 10000
        ls = np.log(s)
        rows.append({"subject": a["subject"], "family": a["family"], "arm": a["arm"], "stage": list(a["kap"][:2]) if a["kap"] else None,
                     "M_reg": a["M"], "k_reg": a["k"], "logM_mean": float(np.log(m).mean()), "logM_sd": float(np.log(m).std(ddof=1)),
                     "k": int((s < TAU).sum()), "n": len(s), "logS_mean": float(ls.mean()), "logS_sd": float(ls.std(ddof=1)),
                     "logS_skew": float((((ls - ls.mean()) / ls.std()) ** 3).mean()), "S_mean": float(s.mean()), "S_sd": float(s.std(ddof=1)),
                     "S_skew": float((((s - s.mean()) / s.std()) ** 3).mean())})
        if a["arm"] == "plain":
            plain = s < TAU
        else:
            rows[-1]["gain"], rows[-1]["loss"] = int(((s < TAU) & ~plain).sum()), int((~(s < TAU) & plain).sum())
    return rows


def ols(cols, y):
    x = np.column_stack([np.ones(len(y))] + cols)
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    e = y - x @ b
    s2 = e @ e / (len(y) - x.shape[1])
    return b, np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * s2), float(np.sqrt(s2)), e


def registered_signs():
    """登録ブロック(P3・P5・P7)の26組の (被験体, 予言した符号)"""
    text = open(os.path.join(records.ROOT, "THEORY-TRUST.md"), encoding="utf-8").read()
    pat = r"^\s+[UVW]\d+\s+(\S+)\s+\S+ lambda=[\d.]+\s+(?:NON_CLOSURE\s+)?[\d.]+\s+[\d.]+\s+[+-][\d.]+\s+[\d.]+\s+[\d.]+\s+([+-])$"
    out = re.findall(pat, text, re.M)
    assert len(out) == 26
    return out


def judge(rows):
    plain = [r for r in rows if r["arm"] == "plain"]
    use = [r for r in plain if 0.01 <= r["k"] / r["n"] <= 0.99]
    z = np.array([ndtri(r["k"] / r["n"]) for r in use])
    xr = np.array([np.log(TAU / r["M_reg"]) for r in use])
    xb = np.array([np.log(TAU) - r["logM_mean"] for r in use])
    b3 = np.array([r["family"] == "both3x" for r in use], float)
    _, _, r_reg, _ = ols([xr], z)
    bb, sb, r_bar, _ = ols([xb], z)
    bf, sf, _, _ = ols([b3, xb], z)
    _, _, r_add, _ = ols([TAU - np.exp(-xb) * TAU], z)
    nu = float(np.median([r["logM_sd"] for r in plain]))
    width = float(np.median([r["logS_sd"] for r in plain]))
    first = {r["subject"]: r for r in plain}
    pairs = [(first[r["subject"]], r) for r in rows if r["arm"] == "kappa"]
    reg, ok = dict(registered_signs()), []
    stage = {(p["subject"], tuple(k["stage"])): k for p, k in pairs}
    for a in records.table():
        if a["arm"] == "kappa" and a["batch"] in ("T2", "T3", "T4"):
            k = stage[(a["subject"], a["kap"][:2])]
            p = binomtest(k["gain"], k["gain"] + k["loss"], 0.5).pvalue
            ok.append((a["subject"], k["gain"], k["loss"], bool(p < 0.05 and (k["gain"] > k["loss"]) == (reg[a["subject"]] == "+"))))
    assert len(ok) == 26
    up = lambda p, k: k["k"] > p["k"]
    miss_reg = [k["subject"] for p, k in pairs if up(p, k) != (k["M_reg"] < p["M_reg"])]
    miss_bar = [k["subject"] for p, k in pairs if up(p, k) != (k["logM_mean"] < p["logM_mean"])]
    word = lambda c: "支持" if c else "不支持"
    return {
        "A1": {"median_sd_logM": nu, "verdict": word(0.040 <= nu <= 0.058)},
        "A2": {"n": len(use), "resid_sd_M_registered": r_reg, "resid_sd_M_averaged": r_bar, "verdict": word(r_bar <= r_reg / 2)},
        "A3": {"c_both3x": bf[1], "se": sf[1], "verdict": word(abs(bf[1]) <= 0.15)},
        "A4": {"agree": sum(o[3] for o in ok), "of": 26, "not_agree": [o[:3] for o in ok if not o[3]], "verdict": word(all(o[3] for o in ok))},
        "A5": {"pairs": len(pairs), "miss_M_registered": miss_reg, "miss_M_averaged": miss_bar, "verdict": word(len(miss_bar) <= 2)},
        "A6": {"resid_sd_log": r_bar, "resid_sd_additive": r_add, "verdict": word(r_bar < r_add)},
        "A7": {"slope": bb[1], "se": sb[1], "median_sd_logS": width, "slope_times_width": bb[1] * width, "verdict": word(0.9 <= bb[1] * width <= 1.1)},
        "curve": {"intercept": bb[0], "slope": bb[1]},
    }


if __name__ == "__main__":
    data = summary(sys.argv[1])
    result = judge(data)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            json.dump({"judgement": result, "arms": data}, fh, ensure_ascii=False, indent=0)
