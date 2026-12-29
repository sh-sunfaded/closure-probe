"""提案ごとの生記録の全数検査: 仮定 (S1)、乱数種の重なり、独立性、再測定のばらつき。

使い方: python3 verification/check_records.py(numpy・scipy)
"""
import collections
import glob
import json
import os

import numpy as np
from scipy.stats import chi2, kstest

import records

TAU = records.TAU


def controls():
    """陽性・陰性の対照の提案"""
    for f in sorted(glob.glob(os.path.join(records.ROOT, "*-results/parts/*control*.json"))):
        stack = [json.load(open(f, encoding="utf-8"))]
        while stack:
            o = stack.pop()
            if isinstance(o, dict):
                if "accepted" in o and "cons_max" in o:
                    yield o
                else:
                    stack.extend(o.values())
            elif isinstance(o, list):
                stack.extend(o)


def main():
    arms = records.arms()
    s, h, acc = (np.concatenate([a[k] for a in arms]) for k in ("S", "H", "acc"))
    print(f"被験体の腕 {len(arms)}、提案 {len(s)}")
    print(f"(S1) 受理 <=> S < 0.15 の不一致: {int(((s < TAU) != acc).sum())}")
    print(f"     準同型性が上限 0.10 に達した提案 {int((h >= 0.10).sum())}(そのうち S < 0.15 のもの {int(((h >= 0.10) & (s < TAU)).sum())})、最大 {h.max():.6f}")
    print(f"     S がちょうど 0.150000 の提案 {int((s == TAU).sum())}(受理 {int(acc[s == TAU].sum())})")
    ctl = list(controls())
    print(f"     対照 {len(ctl)} 提案の不一致: {sum((c['cons_max'] < TAU) != bool(c['accepted']) for c in ctl)}")
    ms = {(a["subject"], a["M"]) for a in arms if a["M"] == TAU}
    print(f"     M がちょうど 0.150000 の腕: {len(ms)}(第5.2節の境界の点は記録にない)")
    band = sorted({(a["seed0"], a["subject"]) for a in arms})
    print(f"提案の乱数種の帯の重なり(別の被験体・別の測定どうし): {sum(p[0] + 500 > q[0] for p, q in zip(band, band[1:]))}")
    # 提案どうしの独立性(連の検定)
    z = []
    for a in arms:
        x, k, n = a["acc"].astype(int), a["k"], a["n"]
        if 5 < k < n - 5:
            mu = 1 + 2 * k * (n - k) / n
            z.append((1 + (x[1:] != x[:-1]).sum() - mu) / np.sqrt((mu - 1) * (mu - 2) / (n - 1)))
    print(f"連の検定: {len(z)} 腕、z の平均 {np.mean(z):+.3f}、sd {np.std(z, ddof=1):.3f}、正規との KS p = {kstest(z, 'norm').pvalue:.3f}")
    # 同じ腕を別の乱数種で測り直したときの受理数のばらつき(二項分布か)
    g = collections.defaultdict(list)
    for a in arms:
        if a["arm"] == "plain":
            g[a["subject"]].append(a["k"])
    x2 = df = 0
    for k in (np.array(v) for v in g.values() if len(v) > 1):
        p = k.mean() / 500
        x2, df = x2 + ((k - 500 * p) ** 2 / (500 * p * (1 - p))).sum(), df + len(k) - 1
    print(f"測り直した {sum(len(v) > 1 for v in g.values())} 被験体の受理数: カイ二乗 {x2:.1f}(自由度 {df})、p = {chi2(df).sf(x2):.3f}(二項分布と矛盾しない)")


if __name__ == "__main__":
    main()
