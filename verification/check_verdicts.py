"""予測 (P1)〜(P14) を、封印ブロックの本文と提案ごとの生記録から判定し直す(repo の判定コードは使わない)。

区間・予測は THEORY-TRUST.md の封印ブロックから正規表現で読み、受理数は (cons_max < 0.15) を数える。
使い方: python3 verification/check_verdicts.py(numpy・scipy)
"""
import os
import random
import re

import numpy as np
from scipy.special import ndtr, ndtri
from scipy.stats import binom, binomtest, ttest_ind

import records

ARMS = records.arms()
TEXT = open(os.path.join(records.ROOT, "THEORY-TRUST.md"), encoding="utf-8").read()
BLOCK = {re.match(r"登録版: (\S+)", b).group(1): b for b in re.findall(r"```text\n(登録版:.*?)```", TEXT, re.S)}
REPORTED = {}
A0, C3, B, Q = -0.2522227, 0.4375633, 39.915474, 0.8050119  # 第10.2節・第10.3節の登録値


def get(batch, subject, arm="plain"):
    return [a for a in ARMS if (a["batch"], a["subject"], a["arm"]) == (batch, subject, arm)]


def count(a):
    return int((a["S"] < records.TAU).sum())


def z_of(k):
    return ndtri(min(max(k, 0.5), 499.5) / 500)


def verdict(name, ok, detail):
    REPORTED[name] = bool(ok)
    print(f"{name}: {'支持' if ok else '不支持'}  {detail}")


def bootstrap(batch, subject, seed, b=2000):
    """登録された対のブートストラップ(random.Random、2000回、95%)"""
    p, k = get(batch, subject)[0], get(batch, subject, "kappa")[0]
    d = ((k["S"] < 0.15).astype(int) - (p["S"] < 0.15).astype(int)).tolist()
    n, rng = len(d), random.Random(seed)
    m = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(b))
    return d, m[int(0.025 * b)], m[int(0.975 * b)]


SIGN = re.compile(r"^\s+([UVW]\d+)\s+(\S+)\s+\S+ lambda=[\d.]+\s+(?:NON_CLOSURE\s+)?([\d.]+)\s+([\d.]+)\s+([+-][\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([+-])$", re.M)
INTERVAL = re.compile(r"^\s+([UV]\d+) (\S+): (\d+) 以上 (\d+) 以下\(受理率", re.M)


def signs(name, batch, block, seed):
    rows, hit, worst = SIGN.findall(block), 0, (0, "")
    for pt, s, m, mk, dm, _, _, sg in rows:
        p, k = get(batch, s)[0], get(batch, s, "kappa")[0]
        assert abs(p["M"] - float(m)) < 1e-9 and abs(k["M"] - float(mk)) < 1e-9
        d, lo, hi = bootstrap(batch, s, seed)
        hit += ("+" if lo > 0 else "-" if hi < 0 else "0") == sg
        up, down = d.count(1), d.count(-1)
        worst = max(worst, (binomtest(up, up + down).pvalue, f"{pt} {s}: 増 {up}・減 {down}、95%区間 [{lo:+.3f}, {hi:+.3f}]"))
    need = float(re.search(r"期待個数: 各点の Phi\(D\) の和 = ([\d.]+)", block).group(1))
    verdict(name, hit >= need, f"符号の一致 {hit}/{len(rows)}(期待個数 {need})。最も弱い点 {worst[1]}、符号検定 p = {worst[0]:.2g}")
    return hit, len(rows)


def intervals(batch, block):
    out = {pt: (count(get(batch, s)[0]), int(lo), int(hi)) for pt, s, lo, hi in INTERVAL.findall(block)}
    return out, [p for p, (k, lo, hi) in out.items() if not lo <= k <= hi]


def center(m, fam):
    return A0 + C3 * (fam == "both3x") + B * (0.15 - m)


def band(z):
    return int(np.ceil(500 * ndtr(z - Q))), int(np.floor(500 * ndtr(z + Q)))


def rho(name, batch, block, tag, reg):
    pat = re.compile(r"^\s+(%s\d+)\s+(\S+)\s+(\S+)\s+([\d.]+)\s+\S+\s+[\d.]+\s+([\d.]+)\s+[\d.]+\s+(\d+)\s+(\d+)〜(\d+)\s+(\d+)〜(\d+)$" % tag, re.M)
    x, y, inside = [], [], 0
    for pt, s, fam, m, mk, base, lo, hi, lo2, hi2 in pat.findall(block):
        p, k = get(batch, s)[0], get(batch, s, "kappa")[0]
        assert p["seed0"] == int(base) == k["seed0"]
        assert band(center(float(m), fam)) == (int(lo), int(hi)) and band(center(float(mk), fam)) == (int(lo2), int(hi2))
        x.append(z_of(count(p)) - center(float(m), fam))
        y.append(z_of(count(k)) - center(float(mk), fam))
        inside += (int(lo) <= count(p) <= int(hi)) + (int(lo2) <= count(k) <= int(hi2))
    r, n = np.corrcoef(x, y)[0, 1], len(x)
    lo, hi = np.tanh(np.arctanh(reg) + np.array([-1, 1]) * 1.959964 / np.sqrt(n - 3))
    verdict(name, lo <= r <= hi, f"n = {n}、rho^ = {r:.7f}、登録値 {reg} のまわりの95%区間 {lo:.4f}〜{hi:.4f}。区間内の腕 {inside}/{2 * n}")


def main():
    b = BLOCK["theory-trust-2026-12-14"]
    sub = dict(re.findall(r"(T\d) (\S+)\s+恒等段", b))
    iv = {t: (int(lo), int(hi)) for t, lo, hi in re.findall(r"(T\d):\s+(\d+) 以上 (\d+) 以下", b)}
    ks = {t: count(get("T1", sub[t])[0]) for t in iv}
    verdict("P1", all(iv[t][0] <= ks[t] <= iv[t][1] for t in iv), f"受理数 {ks}、区間 {iv}")
    lo, hi = map(int, re.search(r"は (\d+) 以上 (\d+) 以下\(平均", b).groups())
    verdict("P2", lo <= sum(ks.values()) <= hi, f"合計 {sum(ks.values())}、区間 {lo}〜{hi}")
    b = BLOCK["theory-trust-t2-2026-12-14"]
    s3 = signs("P3", "T2", b, 59500)
    ks, bad = intervals("T2", b)
    verdict("P4", not bad, f"受理数 {[v[0] for v in ks.values()]}、外れ {bad}")
    b = BLOCK["theory-trust-t3-2026-12-14"]
    s5 = signs("P5", "T3", b, 74500)
    ks, bad = intervals("T3", b)
    x = 3 + 5 + len(ks) - len(bad)
    verdict("P6", not bad, f"外れ {[(p, ks[p]) for p in bad]}。累積 {x}/21、P(X <= {x}) = {binom(21, 0.95).cdf(x):.3f}(較正そのものは棄却しない)")
    b = BLOCK["theory-trust-t4-2026-12-16"]
    s7 = signs("P7", "T4", b, 89000)
    re4 = {pt: ([count(a) for a in get("T4re", s)], int(lo), int(hi)) for pt, s, lo, hi in re.findall(r"(V\d) (\S+): (\d+) 以上 (\d+) 以下\(3帯", b)}
    verdict("P8", all(sum(lo <= k <= hi for k in v) >= 2 for v, lo, hi in re4.values()), f"{re4}")
    b = BLOCK["theory-trust-rev1-2026-12-17"]
    rows = re.findall(r"^\s+(\S+)\s+(both3x|width2x)\s+([\d.]+)\s+([\d.]+)\s+(\d+)〜(\d+)$", b, re.M)
    assert len(rows) == 32 and all(band(center(float(m), f)) == (int(lo), int(hi)) for _, f, m, _, lo, hi in rows)
    out = [s for s, _, _, _, lo, hi in rows if not int(lo) <= count(get("REV1", s)[0]) <= int(hi)]
    verdict("P9", len(out) <= 4, f"区間の外れ {len(out)}/32")
    e = np.array([z_of(count(get("REV1", s)[0])) - A0 - B * (0.15 - float(m)) for s, _, m, *_ in rows])
    f3 = np.array([r[1] == "both3x" for r in rows])
    w = ttest_ind(e[f3], e[~f3], equal_var=False, alternative="greater")
    verdict("P10", w.pvalue < 0.05, f"差 {e[f3].mean() - e[~f3].mean():.6f}、t = {w.statistic:.6f}、自由度 {w.df:.2f}、p = {w.pvalue:.4f}")
    b = BLOCK["theory-trust-t5-2026-12-17"]
    rho("P11", "T5", b, "K", 0.6)
    ks = [count(a) for a in get("T5re", "both3x_k83")]
    verdict("P12", sum(104 <= k <= 392 for k in ks) >= 2, f"受理数 {ks}、区間 104〜392")
    rows = re.findall(r"^\s+(F\d)\s+(\S+)\s+\S+\s+[\d.]+\s+[\d.]+\s+[+-][\d.]+\s+\d+\s+(\d+)〜(\d+)$", b, re.M)
    out = [(p, count(get("T5far", s)[0])) for p, s, lo, hi in rows if not int(lo) <= count(get("T5far", s)[0]) <= int(hi)]
    verdict("P13", len(rows) == 8 and len(out) <= 2, f"外れ {out}(8点中)")
    rho("P14", "T6", BLOCK["theory-trust-rev2-2026-12-18"], "J", 0.8494)
    print(f"符号予言の累積(P3・P5・P7): {s3[0] + s5[0] + s7[0]}/{s3[1] + s5[1] + s7[1]}")
    expected = {f"P{i}": i not in (6, 8, 11) for i in range(1, 15)}
    print("報告済みの判定(P6・P8・P11 が不支持、ほかは支持)との一致:", REPORTED == expected)
    # P3 の最も弱い点: ブートストラップの乱数種を変えたとき、区間が0を含む割合
    weak = min((abs(count(get("T2", a["subject"], "kappa")[0]) - count(a)), a["subject"]) for a in ARMS if a["batch"] == "T2" and a["arm"] == "plain")[1]
    d = np.array(bootstrap("T2", weak, 59500)[0])
    m = np.sort(d[np.random.default_rng(1).integers(0, 500, (400 * 2000, 500), dtype=np.int16)].mean(1).reshape(400, 2000), 1)
    lo, hi = m[:, 50], m[:, 1950]
    print(f"P3 の {weak}: 乱数種を400通りに変えると、95%区間が0を含む割合 {100 * np.mean((lo <= 0) & (hi >= 0)):.1f}%(登録の乱数種 59500 では含まない)")


if __name__ == "__main__":
    main()
