"""段階Bの、判定に使わない報告(PREREG-B.md 第4節の最後に書いた3項目と、学習長)。結果を見る前に書いた。

使い方: python3 verification/report_b.py [段階Bの結果 JSON]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = 0.15
NAMES = {0: "(kappa) なし", 1: "1 アフィン・焼きなまし(大標本)", 2: "2 アフィン・焼きなまし(小標本)", 3: "3 隠れ層・焼きなまし(大標本)",
         4: "4 隠れ層・焼きなまし(小標本)", 5: "5 アフィン・回帰", 6: "6 隠れ層・回帰"}
DEN = {"rev1": 0.0071706, "rev2": 0.0043998}  # 第10.4節・第10.9節の分母


def main(path):
    d = json.load(open(path, encoding="utf-8"))
    rows, by = d["arms"], {(r["name"], r["arm"]): r for r in d["arms"]}
    use = [r for r in rows if 0.01 <= r["alpha"] <= 0.99]
    print("1. 写像ごとの残差(観測の z - 曲線の z)と、(log S) の標準偏差。恒等写像のままの腕は除く")
    for j, name in NAMES.items():
        e = np.array([r["z_obs"] - r["z"] for r in use if r["arm"] == j and not r.get("identity")])
        w = np.array([r["logS_sd"] for r in use if r["arm"] == j and not r.get("identity")])
        print(f"   {name}: {len(e)} 腕、残差の平均 {e.mean():+.3f}(標準誤差 {e.std(ddof=1) / len(e) ** 0.5:.3f})、標準偏差 {e.std(ddof=1):.3f}、(log S) の標準偏差の中央値 {np.median(w):.4f}")
    print("2. 訂正前の符号の規則(検定標本1個の (M)、D >= 2、両腕の曲線の値が 0.05〜0.95)を同じ被験体に当てたとき")
    from scipy.special import ndtr
    from scipy.stats import binomtest

    def right(r, sign):
        return binomtest(r["gain"], r["gain"] + r["loss"]).pvalue < 0.05 and (r["gain"] > r["loss"]) == (sign == "+") if r["gain"] + r["loss"] else False

    for v, den in DEN.items():
        for kinds, label in ((("affine",), "アフィン型"), (("hidden",), "隠れ層つき")):
            hit, n, plus = 0, 0, 0
            for r in rows:
                p = by[(r["name"], 0)]
                if r["kind"] not in kinds or r.get("identity"):
                    continue
                dm = r["M_9802"] - p["M_9802"]
                if abs(dm) / den >= 2 and all(0.05 <= ndtr(q["z_old"]) <= 0.95 for q in (r, p)):
                    sign = "-" if dm > 0 else "+"
                    n, hit, plus = n + 1, hit + right(r, sign), plus + (sign == "+")
            print(f"   {v} の分母 {den}、{label}: 予言 {n} 組(上がる {plus})、同じ向き {hit}")
    print("3. 訂正版の規則の内訳(予言した組、同じ向きの組)")
    for j in range(1, 7):
        s = [r for r in rows if r["arm"] == j and r.get("sign")]
        print(f"   {NAMES[j]}: 予言 {len(s)}(上がる {sum(r['sign'] == '+' for r in s)})、同じ向き {sum(r['sign_ok'] for r in s)}")
    print("4. 目標の (M) に届くまでの学習長の比(正しい勾配 / 元の学習。族と目標値が同じ被験体どうし)")
    for fam in ("both3x", "width2x", "both2x", "width3x"):
        r = [by[(n.replace("orig", "fixed"), 0)]["steps"] / by[(n, 0)]["steps"] for n, a in by if a == 0 and n.startswith("orig_" + fam)]
        print(f"   {fam}: 中央値 {np.median(r):.2f}({', '.join(f'{x:.2f}' for x in r)})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results", "stage-b.json"))
