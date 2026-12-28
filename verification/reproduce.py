"""全記録の再現: 93被験体を学習し直し、208腕 x 500提案の (M)・(cons_max)・(hom_max)・受理数を記録と照合する。

使い方: python3 verification/reproduce.py <分割数> <番号> [重みの置き場所](4分割で約25分)
"""
import sys

import numpy as np

from measure_a import SEED_REGISTERED, subject_net
import records

TAU = records.TAU


def proposal(f, seed):
    m = f.measure(seed, n_x=6, n_g=4).values()
    return max(v[1] for v in m), max(v[2] for v in m)


def main(n, i, cache):
    tab = records.table()
    names = sorted({a["subject"] for a in tab})[i::n]
    bad = done = 0
    for s in names:
        net = None
        for a in (a for a in tab if a["subject"] == s):
            net = net or subject_net(a["train"], cache, s)
            f = net.with_kappa(a["kap"][0], a["kap"][2]) if a["kap"] else net
            r = np.array([proposal(f, a["seed0"] + j) for j in range(a["n"])])
            miss = [round(f.cons(SEED_REGISTERED), 6) != round(a["M"], 6), int((r[:, 0] != a["S"]).sum()), int((r[:, 1] != a["H"]).sum()), int((r[:, 0] < TAU).sum()) != a["k"]]
            bad, done = bad + any(miss), done + 1
            if any(miss):
                print("不一致", s, a["batch"], a["arm"], miss, flush=True)
    print(f"照合した腕 {done}、不一致のある腕 {bad}")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "weights")
