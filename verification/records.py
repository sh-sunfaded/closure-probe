"""全ての腕(被験体 x (kappa) なし/付き)の生記録と、学習条件・ゲージ写像を集める。

受理数・(cons_max)・(M) は部品(*-results/parts)から直接読む(各段階の解析コードは使わない)。
学習条件と (kappa) の (params) は repo の選定関数と探索部品から読み、(params) は部品のハッシュと照合する。
"""
import glob
import importlib
import json
import os
import re
import sys

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
TAU = 0.15
FAMILY = re.compile(r"both3x|both2x|width2p5x|width2x|width3x|width1p5x|depth3x|depth2x|depth1p5x|current")


def _load(path):
    with open(path if os.path.isabs(path) else os.path.join(ROOT, path), encoding="utf-8") as fh:
        return json.load(fh)


def arms() -> list:
    """腕の一覧。batch, point, subject, family, arm, M, k, n, S((cons_max)), H((hom_max)), acc, seed0, part, sha, rung"""
    out = []

    def add(batch, point, subject, arm, m, recs, part, sha=None, rung=None):
        seeds = [a["seed"] for a in recs]
        assert seeds == list(range(seeds[0], seeds[0] + len(seeds)))
        out.append({"batch": batch, "point": point, "subject": subject, "family": FAMILY.match(subject).group(0), "arm": arm, "M": float(m),
                    "k": sum(bool(a["accepted"]) for a in recs), "n": len(recs), "S": np.array([a["cons_max"] for a in recs]),
                    "H": np.array([a["hom_max"] for a in recs]), "acc": np.array([bool(a["accepted"]) for a in recs]),
                    "seed0": seeds[0], "part": part, "sha": sha, "rung": rung})

    def parts(d):
        for f in sorted(glob.glob(os.path.join(ROOT, d, "parts", "*.json"))):
            if "control" not in os.path.basename(f):
                yield f, _load(f)

    m2 = _load("m2-results/m2-report.json")["subjects"]
    m2r = _load("m2r-results/m2r2-report.json")["subjects"]
    t1 = _load("t1-results/t1-report.json")["subjects"]
    for f, j in parts("m2-results"):
        s, k = j["part_key"], m2[j["part_key"]]["kappa"]
        add("M2", s, s, "plain", k["identity_cons"], j["plain"], f)
        add("M2", s, s, "kappa", k["recovered_cons"], j["with_kappa"], f, j["kappa_params_sha"], k["rung"])
    for f, j in parts("m2r-results"):
        s = j["part_key"]
        add("M2R", s, s, "plain", m2r[s]["identity_cons"], j["plain"], f)
        add("M2R", s, s, "kappa", m2r[s]["recovered_cons"], j["with_kappa"], f, j["kappa_params_sha"], m2r[s]["kappa"]["rung"])
    for f, j in parts("t1-results"):
        s = j["part_key"]
        add("T1", s, s, "plain", j["identity"]["identity_cons_max"], j["plain"], f)
        if "with_kappa" in j:
            add("T1", s, s, "kappa", t1[s]["kappa"]["recovered_cons"], j["with_kappa"], f, j["kappa_params_sha"], t1[s]["kappa"]["rung"])
    for b in ("T2", "T3", "T4", "REV1", "T5", "T6"):
        for f, j in parts(b.lower() + "-results"):
            r, chk = j.get("selection") or j.get("row") or j.get("remeasure"), j["m_check"]
            if "bands" in j:
                for band in j["bands"]:
                    add(b + "re", r["point"], r["subject"], "plain", chk["identity_cons_max"], band.get("plain") or band["arm"], f)
                continue
            add(b + "far" if j["kind"] == "far" else b, r["point"], r["subject"], "plain", chk["identity_cons_max"], j["plain"], f)
            if "with_kappa" in j:
                rung = r["rung"] if "rung" in r else (r.get("p7") or r["kappa"])["rung"]
                add(b, r["point"], r["subject"], "kappa", chk["kappa_cons_max"], j["with_kappa"], f, j["kappa_params_sha"], rung)
    return out


def _mods():
    return {m: importlib.import_module("nichika." + m) for m in ("m1h", "m2", "m2r", "m2r2", "t2", "t3", "t4")}


def trains() -> dict:
    """被験体名 → 学習条件(sizes, seed_subject, seed_train, steps)"""
    n = _mods()
    keep = lambda c, steps: {"sizes": list(c["sizes"]), "seed_subject": c["seed_subject"], "seed_train": c["seed_train"], "steps": steps}
    out = {g["key"]: keep(g, 19200) for g in n["m1h"].GRID}
    for m in n["t4"].materials(ROOT):
        out.setdefault(m["subject"], m["train"])
    for c in list(n["m2r"].SEARCH_CANDIDATES) + list(n["t2"].all_candidates(ROOT)) + list(n["t3"].SEARCH_CANDIDATES):
        out.setdefault(c["key"], keep(c, c["steps"]))
    return out


def kappa_of(a) -> tuple:
    """(kappa) 付きの腕の (rung, lam, params)。(params) は部品に記録されたハッシュと照合する。"""
    n = _mods()
    if a["batch"] in ("M2", "M2R", "T1"):
        k = n["m2"].load_kappa(a["subject"], root=ROOT) if a["batch"] == "M2" else n["m2r2"].load_kappa(a["subject"])
        out = k["rung"], float(k["lam"]), list(k["params"])
    else:
        j = _load(a["part"])
        r = j.get("selection") or j["row"]
        st = r if "rung" in r else (r.get("p7") or r["kappa"])
        if r["source"] == "m1g-results/m1g-report.json":
            src = next(p for t in _load(r["source"])["tasks"] if t["task"] == "product" for p in t["points"] if p["point_key"] == r["subject"])
        else:
            src = _load(r["file"] if "file" in r else f"{r['source']}/ladder_{r['subject']}.json")
        hit = next(s for s in src["stages"] if s["rung"] == st["rung"] and float(s["lam"]) == float(st["lam"]))
        out = st["rung"], float(st["lam"]), list(hit["params"])
    assert n["m2r"].params_sha(out[2]) == a["sha"], a["subject"]
    return out


def table() -> list:
    """arms() に学習条件(train)と (kappa) 付きの腕の写像(kap)を足したもの"""
    out, t = arms(), trains()
    for a in out:
        a["train"] = t[a["subject"]]
        a["kap"] = kappa_of(a) if a["arm"] == "kappa" else None
    return out


def unique_arms(tab=None) -> list:
    """被験体・腕・(kappa) 段が同じ腕を1つにまとめた一覧(登録時の提案の帯は最初のもの)"""
    seen = {}
    for a in tab or table():
        seen.setdefault((a["subject"], a["arm"], a["kap"][:2] if a["kap"] else None), a)
    return [seen[k] for k in sorted(seen, key=lambda k: (k[0], k[1] != "plain", str(k[2])))]
