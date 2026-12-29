"""段階B(PREREG-B.md): 段階Aで固定した位置曲線を、これまで一度も使っていない新しい被験体で試す。

  python3 stage_b.py design  <分割数> <番号> <作業先>   新規学習・(kappa) の当てはめ・位置 (M) の測定(受理率は測らない)
  python3 stage_b.py predict <作業先> <段階Aの結果> <予測表>  予測表を書く(この JSON を push して登録する)
  python3 stage_b.py measure <分割数> <番号> <作業先>   提案10,000個の S を測る(登録の後に実行する)
  python3 stage_b.py judge   <作業先> <予測表> <結果>
"""
import json
import os
import random
import sys

import numpy as np
from scipy.special import ndtr, ndtri
from scipy.stats import binomtest, ttest_1samp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "port"))
from port import Net, THETAS, quat, rungs

TAU = 0.15
FAMILIES = {"both3x": ((8,) + (72,) * 6 + (4,), 8), "width2x": ((8, 48, 48, 4), 8), "both2x": ((8,) + (48,) * 4 + (4,), 4), "width3x": ((8, 72, 72, 4), 4)}
TRAININGS = ("orig", "fixed")  # 元の学習(第1隠れ層の誤差が入力の長さ8で打ち切られる)と、正しい勾配での学習
SEED_NET, SEED_KAPPA, SEED_PILOT, SEED_M, SEED_S = 2000000, 2100000, 2200000, 2300000, 3000000
N_M, N_S, BLOCK, MAX_STEPS = 200, 10000, 100, 40000
# 焼きなまし: (段, 反復, 当てはめ標本の入力数, 攪動数)。回帰: (段, 標本数) で、出力 f(x) から正解の積への最小二乗
KAPPAS = (("affine20", 400, 40, 30), ("affine20", 400, 6, 4), ("hidden192", 800, 40, 30), ("hidden192", 800, 6, 4), ("affine20", 4000), ("hidden192", 4000))
KIND = ("plain", "affine", "affine", "hidden", "hidden", "affine", "hidden")
GROUPS = {"affine": (1, 2, 5), "hidden_anneal": (3, 4), "hidden_regress": (6,)}
OLD = {"a0": -0.2522227, "c": 0.4375633, "b": 39.915474, "seed": 9802}  # THEORY-TRUST.md 第10.2節の曲線


def subjects():
    out = []
    for tr in TRAININGS:
        for fam, (sizes, n) in FAMILIES.items():
            for i, target in enumerate(np.geomspace(0.115, 0.185, n)):
                out.append({"name": f"{tr}_{fam}_{i}", "training": tr, "family": fam, "sizes": sizes, "target": float(target), "idx": len(out)})
    return out


def kappa_anneal(net, seed, rung, iters, n_x, n_g):
    """第6回までの容量階梯と同じ焼きなまし(rungs.high_optimize、恒等減衰なし)"""
    from nichika_scorer import GaugeScorer
    cache = rungs.build_opt_cache(net, opt_n_x=n_x, opt_n_g=n_g, seed=seed)
    sc = GaugeScorer(rung=rung, lam=0.0, thetas=[float(t) for t in THETAS], cache=cache)
    return rungs.high_optimize(net, rung=rung, lam=0.0, iters=iters, seed=seed, cache=cache, scorer=sc).params


def _lmul(p, u):
    a, b, c, d = np.asarray(p, float)
    e, f, g, h = u.T
    return np.c_[a * e - b * f - c * g - d * h, a * f + b * e + c * h - d * g, a * g - b * h + c * e + d * f, a * h + b * g - c * f + d * e]


def kappa_regress(net, seed, rung, n):
    """出力から正解の積への最小二乗。隠れ層つきの段は、恒等の2ユニットと乱数で固定した残りのユニットの出力側の係数だけを当てる"""
    rng = random.Random(seed)
    pairs = [(quat.rand_unit_q(rng), quat.rand_unit_q(rng)) for _ in range(n)]
    x, y = np.array([net(list(a) + list(b)) for a, b in pairs]), np.array([quat.qmul(a, b) for a, b in pairs])
    if rung == "affine20":
        c = np.linalg.lstsq(np.c_[x, np.ones(n)], y, rcond=None)[0]
        return tuple(c[:4].T.ravel()) + tuple(c[4])
    h = rungs._layer_width(rung)
    w = [quat.E, tuple(-v for v in quat.E)] + [tuple(rng.gauss(0, 0.5) for _ in range(4)) for _ in range(h - 2)]
    c = [(0.0,) * 4] * 2 + [tuple(rng.gauss(0, 0.5) for _ in range(4)) for _ in range(h - 2)]
    cols = [_lmul(e, np.maximum(_lmul(wj, x) + np.array(cj), 0)).ravel() for wj, cj in zip(w, c) for e in np.eye(4)]
    v = np.linalg.lstsq(np.array(cols).T, y.ravel(), rcond=None)[0].reshape(h, 4)
    return tuple(np.c_[np.array(w), np.array(c), v].ravel())


def kappa_params(net, idx, j):
    rung, *cfg = KAPPAS[j]
    if len(cfg) == 1:
        return kappa_regress(net, SEED_KAPPA + 1000 + 10 * idx + j, rung, *cfg)
    return kappa_anneal(net, SEED_KAPPA + 10 * idx + 2 * j, rung, *cfg)


def design(n, i, out):
    os.makedirs(out, exist_ok=True)
    for s in subjects()[i::n]:
        path = os.path.join(out, s["name"] + ".design.npz")
        res = dict(np.load(path)) if os.path.exists(path) else {}
        if f"M{len(KAPPAS)}" in res:
            continue
        net = Net(s["sizes"], SEED_NET + 10 * s["idx"])
        if res:
            net.set_weights([(res[f"W{j}"], res[f"b{j}"]) for j in range(len(s["sizes"]) - 1)])
        else:
            rng, steps = random.Random(SEED_NET + 10 * s["idx"] + 1), 0
            while steps < MAX_STEPS:
                net.train(BLOCK, None, trunc=s["training"] == "orig", rng=rng)
                steps += BLOCK
                if net.cons(SEED_PILOT) <= s["target"]:
                    break
            res = {f"W{j}": w for j, (w, _) in enumerate(net.weights())} | {f"b{j}": b for j, (_, b) in enumerate(net.weights())} | {"steps": np.array(steps)}
        for j in range(len(KAPPAS) + 1):
            if f"M{j}" in res:
                continue
            f = net
            if j:
                res[f"kappa{j}"] = np.array(kappa_params(net, s["idx"], j - 1))
                f = net.with_kappa(KAPPAS[j - 1][0], res[f"kappa{j}"].tolist())
            res[f"M{j}"], res[f"Mold{j}"] = np.array([f.cons(SEED_M + t) for t in range(N_M)]), np.array(f.cons(OLD["seed"]))
        np.savez(path + ".tmp.npz", **res)
        os.replace(path + ".tmp.npz", path)
        print(s["name"], int(res["steps"]), flush=True)


def load(out, s):
    z = np.load(os.path.join(out, s["name"] + ".design.npz"))
    net = Net(s["sizes"], SEED_NET + 10 * s["idx"])
    net.set_weights([(z[f"W{j}"], z[f"b{j}"]) for j in range(len(s["sizes"]) - 1)])
    return z, [net] + [net.with_kappa(k[0], z[f"kappa{j + 1}"].tolist()) for j, k in enumerate(KAPPAS)]


def measure(n, i, out):
    for s in subjects()[i::n]:
        path = os.path.join(out, s["name"] + ".S.npz")
        if os.path.exists(path):
            continue
        z, arms = load(out, s)
        base = SEED_S + N_S * s["idx"]
        assert all(f.cons(SEED_M) == z[f"M{j}"][0] for j, f in enumerate(arms))
        np.savez(path + ".tmp.npz", **{f"S{j}": np.array([f.cons(base + t, n_x=6, n_g=4) for t in range(N_S)]) for j, f in enumerate(arms)})
        os.replace(path + ".tmp.npz", path)
        print(s["name"], flush=True)


TAUS = (0.12, 0.18)  # 受理器の閾値を変えたときの予測(曲線の定数は tau = 0.15 で決めたものをそのまま使う)
IN = lambda p: 0.01 <= p <= 0.99


def constants(stage_a):
    """段階Aの結果だけから決まる定数: 曲線、許容幅((kappa) なしとアフィン型の (z) の残差の絶対値の95%点)、対の差の残差の二乗平均平方根"""
    d = json.load(open(stage_a, encoding="utf-8"))
    kind = lambda r: "plain" if r["arm"] == "plain" else "hidden" if r["stage"][0].startswith("hidden") else "affine"
    c0, b = d["judgement"]["curve"]["intercept"], d["judgement"]["curve"]["slope"]
    ok = [r for r in d["arms"] if IN(r["k"] / r["n"])]
    e = lambda r: ndtri(r["k"] / r["n"]) - c0 - b * (np.log(TAU) - r["logM_mean"])
    first = {r["subject"]: r for r in ok if r["arm"] == "plain"}
    diff = {k: [e(r) - e(first[r["subject"]]) for r in ok if kind(r) == k and r["subject"] in first] for k in ("affine", "hidden")}
    std = [e(r) for r in ok if kind(r) != "hidden"]
    return {"c0": c0, "b": b, "tol": float(np.quantile(np.abs(std), 0.95)), "n_arms": len(std),
            "pair_rms": {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in diff.items()}, "n_pairs": {k: len(v) for k, v in diff.items()}}


def predict(out, stage_a, path):
    c, rows = constants(stage_a), []
    for s in subjects():
        z = np.load(os.path.join(out, s["name"] + ".design.npz"))
        for j, kind in enumerate(KIND):
            lm, mo = float(np.log(z[f"M{j}"]).mean()), float(z[f"Mold{j}"])
            zp = c["c0"] + c["b"] * (np.log(TAU) - lm)
            r = {"name": s["name"], "training": s["training"], "family": s["family"], "steps": int(z["steps"]), "arm": j, "kind": kind, "M": float(np.exp(lm)), "logM_mean": lm, "z": zp,
                 "alpha": float(ndtr(zp)), "interval": [int(np.ceil(N_S * ndtr(zp - c["tol"]))), int(np.floor(N_S * ndtr(zp + c["tol"])))],
                 "other_tau": {str(t): c["c0"] + c["b"] * (np.log(t) - lm) for t in TAUS}, "M_9802": mo,
                 "z_old": OLD["a0"] + OLD["c"] * (s["family"] == "both3x") + OLD["b"] * (TAU - mo)}
            if j == 0:
                plain = r
            else:
                r["identity"] = bool(np.allclose(np.log(z[f"M{j}"]), np.log(z["M0"]), rtol=0, atol=1e-9))  # 焼きなましが1回も受理しなかった写像
                dz = zp - plain["z"]
                r["D"] = abs(dz) / c["pair_rms"][kind]
                r["sign"] = ("+" if dz > 0 else "-") if r["D"] >= 2 and all(0.05 <= q["alpha"] <= 0.95 for q in (r, plain)) else None
            rows.append(r)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"constants": c, "arms": rows}, fh, ensure_ascii=False, indent=0)
    print(json.dumps(c))
    for tr in TRAININGS:
        t = [r for r in rows if r["training"] == tr]
        sg = [r["kind"] + r["sign"] for r in t if r.get("sign")]
        print(tr, "腕", len(t), "予測した受理率が 0.01〜0.99 の (kappa) なし・アフィン型", sum(IN(r["alpha"]) and r["kind"] != "hidden" for r in t), "符号予言", len(sg), {k: sg.count(k) for k in sorted(set(sg))})


def judge(out, table, path):
    d = json.load(open(table, encoding="utf-8"))
    tol, rows = d["constants"]["tol"], d["arms"]
    zo = lambda k: float(ndtri(min(max(k, 0.5), N_S - 0.5) / N_S))
    for r in rows:
        s = np.load(os.path.join(out, r["name"] + ".S.npz"))[f"S{r['arm']}"]
        assert len(s) == N_S
        acc = s < TAU
        r["k"], r["z_obs"], r["logS_sd"] = int(acc.sum()), zo(int(acc.sum())), float(np.log(s).std(ddof=1))
        r["z_obs_other"] = {str(t): zo(int((s < t).sum())) for t in TAUS}
        if r["arm"] == 0:
            plain = acc
        else:
            g, l = int((acc & ~plain).sum()), int((~acc & plain).sum())
            r["gain"], r["loss"] = g, l
            r["sign_ok"] = None if r["sign"] is None else bool(binomtest(g, g + l).pvalue < 0.05 and (g > l) == (r["sign"] == "+"))
    word = lambda c: "支持" if c else "不支持"
    res = {}
    for key, tr in (("B1", "orig"), ("B2", "fixed")):
        use = [r for r in rows if r["training"] == tr and r["kind"] != "hidden" and IN(r["alpha"])]
        hit = sum(r["interval"][0] <= r["k"] <= r["interval"][1] for r in use)
        res[key] = {"inside": hit, "of": len(use), "rms": float(np.sqrt(np.mean([(r["z_obs"] - r["z"]) ** 2 for r in use]))), "bias": float(np.mean([r["z_obs"] - r["z"] for r in use])), "verdict": word(hit >= 0.9 * len(use))}
    p = [r for r in rows if r["arm"] == 0 and IN(r["alpha"])]
    e, f = np.array([r["z_obs"] - r["z"] for r in p]), np.array([r["family"] == "both3x" for r in p])
    res["B3"] = {"c_both3x": float(e[f].mean() - e[~f].mean()), "se": float(np.sqrt(e[f].var(ddof=1) / f.sum() + e[~f].var(ddof=1) / (~f).sum())), "n": len(p)}
    res["B3"]["verdict"] = word(abs(res["B3"]["c_both3x"]) <= 0.15)
    sg = [r for r in rows if r.get("sign")]
    bad = [(r["name"], r["arm"], r["sign"], r["gain"], r["loss"]) for r in sg if not r["sign_ok"]]
    res["B4"] = {"pairs": len(sg), "plus": sum(r["sign"] == "+" for r in sg), "hidden": sum(r["kind"] == "hidden" for r in sg), "wrong": bad, "verdict": word(len(bad) <= 2)}
    sl = float(np.polyfit([r["z"] for r in p], [r["z_obs"] for r in p], 1)[0])
    res["B5"] = {"slope_observed_on_predicted": sl, "verdict": word(0.9 <= sl <= 1.1)}
    res["B6"] = {}
    for t in map(str, TAUS):
        use = [r for r in rows if r["kind"] != "hidden" and IN(ndtr(r["other_tau"][t]))]
        res["B6"][t] = {"inside": sum(abs(r["z_obs_other"][t] - r["other_tau"][t]) <= tol for r in use), "of": len(use), "bias": float(np.mean([r["z_obs_other"][t] - r["other_tau"][t] for r in use]))}
    res["B6"]["verdict"] = word(all(v["inside"] >= 0.8 * v["of"] for v in res["B6"].values()))
    new, old = (float(np.sqrt(np.mean([(r["z_obs"] - r[c]) ** 2 for r in p]))) for c in ("z", "z_old"))
    res["B7"] = {"rms_new": new, "rms_rev1": old, "verdict": word(new <= old / 2)}
    shift = {}
    for k, arms in GROUPS.items():  # 被験体ごとに残差を平均してから、平均が0かを調べる。恒等写像のままの腕は (kappa) なしと同じ関数なので除く
        g = {}
        for r in rows:
            if r["arm"] in arms and IN(r["alpha"]) and not r["identity"]:
                g.setdefault(r["name"], []).append(r["z_obs"] - r["z"])
        v = np.array([np.mean(x) for x in g.values()])
        shift[k] = {"mean": float(v.mean()), "se": float(v.std(ddof=1) / len(v) ** 0.5), "n": len(v), "p_less": float(ttest_1samp(v, 0, alternative="less").pvalue)}
    res["B8"] = {**shift, "verdict": word(shift["hidden_anneal"]["p_less"] < 0.05 and shift["hidden_anneal"]["mean"] <= -0.05 and abs(shift["affine"]["mean"]) <= 0.05)}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"judgement": res, "constants": d["constants"], "arms": rows}, fh, ensure_ascii=False, indent=0)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    {"design": lambda: design(int(a[0]), int(a[1]), a[2]), "measure": lambda: measure(int(a[0]), int(a[1]), a[2]),
     "predict": lambda: predict(*a), "judge": lambda: judge(*a)}[cmd]()
