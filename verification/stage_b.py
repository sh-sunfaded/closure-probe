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
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "port"))
from port import Net, THETAS, rungs

TAU = 0.15
FAMILIES = {"both3x": ((8,) + (72,) * 6 + (4,), 8), "width2x": ((8, 48, 48, 4), 8), "both2x": ((8,) + (48,) * 4 + (4,), 4), "width3x": ((8, 72, 72, 4), 4)}
TRAININGS = ("orig", "fixed")  # 元の学習(第1隠れ層の誤差が入力の長さ8で打ち切られる)と、正しい勾配での学習
SEED_NET, SEED_KAPPA, SEED_PILOT, SEED_M, SEED_S = 2000000, 2100000, 2200000, 2300000, 3000000
N_M, N_S, BLOCK, MAX_STEPS = 200, 10000, 100, 40000
KAPPAS = (("affine20", 40, 30), ("hidden48", 6, 4))  # (段, 当てはめ標本の入力数, 攪動数)。2つ目は小さい標本に合わせすぎた写像
OLD = {"a0": -0.2522227, "c": 0.4375633, "b": 39.915474, "seed": 9802}  # THEORY-TRUST.md 第10.2節の曲線


def subjects():
    out = []
    for tr in TRAININGS:
        for fam, (sizes, n) in FAMILIES.items():
            for i, target in enumerate(np.geomspace(0.115, 0.185, n)):
                out.append({"name": f"{tr}_{fam}_{i}", "training": tr, "family": fam, "sizes": sizes, "target": float(target), "idx": len(out)})
    return out


def kappa_fit(net, rung, n_x, n_g, seed):
    from nichika_scorer import GaugeScorer
    cache = rungs.build_opt_cache(net, opt_n_x=n_x, opt_n_g=n_g, seed=seed)
    sc = GaugeScorer(rung=rung, lam=0.0, thetas=[float(t) for t in THETAS], cache=cache)
    return rungs.high_optimize(net, rung=rung, lam=0.0, iters=400, seed=seed, cache=cache, scorer=sc)


def design(n, i, out):
    os.makedirs(out, exist_ok=True)
    for s in subjects()[i::n]:
        path = os.path.join(out, s["name"] + ".design.npz")
        if os.path.exists(path):
            continue
        base = 10 * s["idx"]
        net, rng, steps = Net(s["sizes"], SEED_NET + base), random.Random(SEED_NET + base + 1), 0
        while steps < MAX_STEPS:
            net.train(BLOCK, None, trunc=s["training"] == "orig", rng=rng)
            steps += BLOCK
            if net.cons(SEED_PILOT) <= s["target"]:
                break
        res = {f"W{j}": w for j, (w, _) in enumerate(net.weights())} | {f"b{j}": b for j, (_, b) in enumerate(net.weights())}
        arms = [net]
        for j, (rung, n_x, n_g) in enumerate(KAPPAS):
            o = kappa_fit(net, rung, n_x, n_g, SEED_KAPPA + base + 2 * j)
            res[f"kappa{j + 1}"], res[f"fit{j + 1}"] = np.array(o.params), np.array([o.opt_cons_max, o.accepts])
            arms.append(net.with_kappa(rung, o.params))
        for j, f in enumerate(arms):
            res[f"M{j}"], res[f"Mold{j}"] = np.array([f.cons(SEED_M + t) for t in range(N_M)]), np.array(f.cons(OLD["seed"]))
        np.savez(path + ".tmp.npz", steps=np.array(steps), **res)
        os.replace(path + ".tmp.npz", path)
        print(s["name"], steps, flush=True)


def load(out, s):
    z = np.load(os.path.join(out, s["name"] + ".design.npz"))
    net = Net(s["sizes"], SEED_NET + 10 * s["idx"])
    net.set_weights([(z[f"W{j}"], z[f"b{j}"]) for j in range(len(s["sizes"]) - 1)])
    return z, [net] + [net.with_kappa(r, z[f"kappa{j + 1}"].tolist()) for j, (r, *_) in enumerate(KAPPAS)]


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
    """段階Aの結果だけから決まる定数: 曲線、許容幅((z) の残差の絶対値の95%点)、対の差の残差の標準偏差"""
    d = json.load(open(stage_a, encoding="utf-8"))
    c0, b = d["judgement"]["curve"]["intercept"], d["judgement"]["curve"]["slope"]
    ok = [r for r in d["arms"] if IN(r["k"] / r["n"])]
    e = lambda r: ndtri(r["k"] / r["n"]) - c0 - b * (np.log(TAU) - r["logM_mean"])
    first = {r["subject"]: r for r in ok if r["arm"] == "plain"}
    diff = [e(r) - e(first[r["subject"]]) for r in ok if r["arm"] == "kappa" and r["subject"] in first]
    return {"c0": c0, "b": b, "tol": float(np.quantile(np.abs([e(r) for r in ok]), 0.95)), "pair_sd": float(np.sqrt(np.mean(np.square(diff)))),
            "n_arms": len(ok), "n_pairs": len(diff)}


def predict(out, stage_a, path):
    c, rows = constants(stage_a), []
    for s in subjects():
        z = np.load(os.path.join(out, s["name"] + ".design.npz"))
        for j in range(3):
            lm, mo = float(np.log(z[f"M{j}"]).mean()), float(z[f"Mold{j}"])
            zp = c["c0"] + c["b"] * (np.log(TAU) - lm)
            r = {"name": s["name"], "training": s["training"], "family": s["family"], "steps": int(z["steps"]), "arm": j, "M": float(np.exp(lm)), "logM_mean": lm, "z": zp,
                 "alpha": float(ndtr(zp)), "interval": [int(np.ceil(N_S * ndtr(zp - c["tol"]))), int(np.floor(N_S * ndtr(zp + c["tol"])))],
                 "other_tau": {str(t): c["c0"] + c["b"] * (np.log(t) - lm) for t in TAUS}, "M_9802": mo,
                 "z_old": OLD["a0"] + OLD["c"] * (s["family"] == "both3x") + OLD["b"] * (TAU - mo)}
            if j == 0:
                plain = r
            else:
                dz = zp - plain["z"]
                r["D"] = abs(dz) / c["pair_sd"]
                r["sign"] = ("+" if dz > 0 else "-") if r["D"] >= 2 and all(0.05 <= q["alpha"] <= 0.95 for q in (r, plain)) else None
            rows.append(r)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"constants": c, "arms": rows}, fh, ensure_ascii=False, indent=0)
    sg = [r["sign"] for r in rows if r.get("sign")]
    print(json.dumps(c), "腕", len(rows), "区間の判定に使う腕", sum(IN(r["alpha"]) for r in rows), "符号予言", len(sg), {k: sg.count(k) for k in "+-"})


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
        use = [r for r in rows if r["training"] == tr and IN(r["alpha"])]
        hit = sum(r["interval"][0] <= r["k"] <= r["interval"][1] for r in use)
        res[key] = {"inside": hit, "of": len(use), "rms": float(np.sqrt(np.mean([(r["z_obs"] - r["z"]) ** 2 for r in use]))), "bias": float(np.mean([r["z_obs"] - r["z"] for r in use])), "verdict": word(hit >= 0.9 * len(use))}
    p = [r for r in rows if r["arm"] == 0 and IN(r["alpha"])]
    e, f = np.array([r["z_obs"] - r["z"] for r in p]), np.array([r["family"] == "both3x" for r in p])
    res["B3"] = {"c_both3x": float(e[f].mean() - e[~f].mean()), "se": float(np.sqrt(e[f].var(ddof=1) / f.sum() + e[~f].var(ddof=1) / (~f).sum())), "n": len(p)}
    res["B3"]["verdict"] = word(abs(res["B3"]["c_both3x"]) <= 0.15)
    sg = [r for r in rows if r.get("sign")]
    bad = [(r["name"], r["arm"], r["sign"], r["gain"], r["loss"]) for r in sg if not r["sign_ok"]]
    res["B4"] = {"pairs": len(sg), "plus": sum(r["sign"] == "+" for r in sg), "wrong": bad, "verdict": word(len(bad) <= 2)}
    sl = float(np.polyfit([r["z"] for r in p], [r["z_obs"] for r in p], 1)[0])
    res["B5"] = {"slope_observed_on_predicted": sl, "verdict": word(0.9 <= sl <= 1.1)}
    res["B6"] = {}
    for t in map(str, TAUS):
        use = [r for r in rows if IN(ndtr(r["other_tau"][t]))]
        res["B6"][t] = {"inside": sum(abs(r["z_obs_other"][t] - r["other_tau"][t]) <= tol for r in use), "of": len(use), "bias": float(np.mean([r["z_obs_other"][t] - r["other_tau"][t] for r in use]))}
    res["B6"]["verdict"] = word(all(v["inside"] >= 0.9 * v["of"] for v in res["B6"].values()))
    new, old = (float(np.sqrt(np.mean([(r["z_obs"] - r[c]) ** 2 for r in p]))) for c in ("z", "z_old"))
    res["B7"] = {"rms_new": new, "rms_rev1": old, "verdict": word(new <= old / 2)}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"judgement": res, "constants": d["constants"], "arms": rows}, fh, ensure_ascii=False, indent=0)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    {"design": lambda: design(int(a[0]), int(a[1]), a[2]), "measure": lambda: measure(int(a[0]), int(a[1]), a[2]),
     "predict": lambda: predict(*a), "judge": lambda: judge(*a)}[cmd]()
