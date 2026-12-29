"""段階Aの測定(PREREG-A.md)。既存の93被験体の一意な165腕について、検定標本200個での (M) と提案10,000個での (S) を測る。

使い方: python3 verification/measure_a.py <分割数> <番号> <出力先> [重みの置き場所]
出力先に <被験体>.npz を書く。学習し直した被験体は、登録時の検定標本(乱数種9802)での (M) が記録と一致することを確かめてから測る。
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "port"))
import records
from port import Net

SEED_M, N_M = 200000, 200              # 検定標本の乱数種 200000〜200199(全腕で共通。登録時の M も全被験体で共通の1つの種)
SEED_S, N_S, STEP = 1000000, 10000, 10000  # 提案の乱数種は、名前順で i 番目の被験体が 1000000+10000i から10,000個(2腕で共通)
SEED_REGISTERED = 9802


def subject_net(train, cache, name):
    net = Net(train["sizes"], train["seed_subject"])
    path = os.path.join(cache, name + ".npz")
    if os.path.exists(path):
        z = np.load(path)
        net.set_weights([(z[f"W{i}"], z[f"b{i}"]) for i in range(len(train["sizes"]) - 1)])
        return net
    net.train(train["steps"], train["seed_train"])
    os.makedirs(cache, exist_ok=True)
    np.savez(path, **{f"W{i}": w for i, (w, b) in enumerate(net.weights())}, **{f"b{i}": b for i, (w, b) in enumerate(net.weights())})
    return net


def main(n, i, out, cache):
    arms = records.unique_arms()
    names = sorted({a["subject"] for a in arms})
    os.makedirs(out, exist_ok=True)
    for idx, name in list(enumerate(names))[i::n]:
        path = os.path.join(out, name + ".npz")
        if os.path.exists(path):
            continue
        res, net = {}, None
        for j, a in enumerate([a for a in arms if a["subject"] == name]):
            net = net or subject_net(a["train"], cache, name)
            f = net.with_kappa(a["kap"][0], a["kap"][2]) if a["kap"] else net
            assert round(f.cons(SEED_REGISTERED), 6) == round(a["M"], 6), (name, a["arm"])
            res[f"M{j}"] = np.array([f.cons(SEED_M + s) for s in range(N_M)])
            base = SEED_S + STEP * idx
            res[f"S{j}"] = np.array([f.cons(base + s, n_x=6, n_g=4) for s in range(N_S)])
        np.savez(path + ".tmp.npz", **res)
        os.replace(path + ".tmp.npz", path)
        print(name, len(res) // 2, flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "weights")
