"""報告書の図(SVG)。数値は results/ の JSON と、explain_params.py・check_procedures.py と同じ計算から取る。"""
import io
import json
import os
import re
import sys

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
from scipy.special import ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
RES = os.path.join(HERE, "..", "results")
BLUE, ORANGE, AQUA, INK, SUB, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e4e4e4"
TAU, WIDTH = 0.15, 6.85  # WIDTH は本文の幅(インチ)。図の文字の大きさを本文とそろえる
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 9, "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.8, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": SUB, "ytick.color": SUB, "xtick.labelcolor": SUB, "ytick.labelcolor": SUB, "axes.spines.top": False, "axes.spines.right": False,
                     "svg.fonttype": "none", "axes.unicode_minus": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False})


def svg(fig, name):
    b = io.StringIO()
    fig.savefig(b, format="svg", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    s = b.getvalue()
    s = s[s.index("<svg"):]
    ids = set(re.findall(r'id="([^"]+)"', s))  # 図どうしで id が重ならないようにする
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{name}-{m[1]}"', s)
    s = re.sub(r'(url\(#|href="#)([^")]+)', lambda m: m[1] + (f"{name}-" if m[2] in ids else "") + m[2], s)
    return re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', 'width="100%"', s, count=1)


def load(name):
    with open(os.path.join(RES, name), encoding="utf-8") as fh:
        return json.load(fh)


def rate_axis(ax, which, ticks=(1, 5, 20, 50, 80, 95, 99)):
    pos, lab = [ndtri(t / 100) for t in ticks], [f"{t}%" for t in ticks]
    (ax.set_xticks if which == "x" else ax.set_yticks)(pos, lab)


def dots(ax, x, y, color, label, size=26):
    ax.scatter(x, y, s=size, color=color, edgecolor="white", linewidth=0.7, label=label, zorder=3)


def kind(r):
    return "plain" if r["arm"] == "plain" else "hidden" if r["stage"][0].startswith("hidden") else "affine"


def fig_position():
    """段階Aの (kappa) なしの腕: 位置を1標本で測ったときと、200標本の平均で測ったとき"""
    d = load("stage-a.json")
    c0, b = d["judgement"]["curve"]["intercept"], d["judgement"]["curve"]["slope"]
    rows = [r for r in d["arms"] if r["arm"] == "plain" and 0.01 <= r["k"] / r["n"] <= 0.99]
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.1), sharey=True, gridspec_kw={"wspace": 0.07, "left": 0.082, "right": 0.998})
    for ax, f, title, sd in ((axes[0], lambda r: r["M_reg"], "もとの測り方: 検定標本1個", d["judgement"]["A2"]["resid_sd_M_registered"]),
                             (axes[1], lambda r: np.exp(r["logM_mean"]), "検定標本200個の平均", d["judgement"]["A2"]["resid_sd_M_averaged"])):
        for fam, color, lab in ((True, BLUE, "both3x"), (False, ORANGE, "ほかの族")):
            use = [r for r in rows if (r["family"] == "both3x") == fam]
            dots(ax, [np.log(f(r)) for r in use], [ndtri(r["k"] / r["n"]) for r in use], color, lab)
        x = np.log(np.array([0.106, 0.211]))
        ax.plot(x, c0 + b * (np.log(TAU) - x), color=SUB, lw=1.5, zorder=2)
        ax.set_xticks(np.log([0.11, 0.13, 0.15, 0.17, 0.2]), ["0.11", "0.13", "0.15", "0.17", "0.20"])
        ax.set_xlim(*np.log([0.105, 0.213]))
        ax.set_ylim(-2.45, 2.45)
        rate_axis(ax, "y")
        ax.set_title(title, fontsize=9.5, loc="left", pad=8, fontweight="bold")
        ax.set_xlabel("位置 M(小さいほど規則に近い。対数の目盛)")
        ax.text(0.98, 0.95, f"直線からのずれ {sd:.3f}", transform=ax.transAxes, ha="right", va="top", fontsize=9)
    axes[0].set_ylabel("受理率(提案10,000個)")
    axes[0].legend(loc="lower left", fontsize=8.5, handletextpad=0.2, borderpad=0)
    return svg(fig, "f1")


def fig_params(items):
    """登録された値と、測定誤差だけから出る範囲と、精密な位置で測り直した値。items = [(名前, 登録値, 下端, 上端, 訂正後 or None)]"""
    fig, ax = plt.subplots(figsize=(WIDTH, 0.33 * len(items) + 0.7), gridspec_kw={"left": 0.235, "right": 0.985})
    for i, (name, reg, lo, hi, new) in enumerate(items[::-1]):
        ax.plot([lo, hi], [i, i], color="#b6d5f8", lw=9, solid_capstyle="round", zorder=2)
        ax.scatter([reg], [i], s=52, color=BLUE, edgecolor="white", linewidth=1.2, zorder=4)
        if new is not None:
            ax.scatter([new], [i], s=52, marker="D", color=ORANGE, edgecolor="white", linewidth=1.2, zorder=4)
    ax.set_yticks(range(len(items)), [n for n, *_ in items[::-1]])
    ax.tick_params(axis="y", labelcolor=INK)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.6, len(items) - 0.4)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[Line2D([], [], color=BLUE, marker="o", ls="", ms=7, label="登録された値"), Patch(color="#b6d5f8", lw=0, label="測定誤差だけで出る95%範囲"),
                       Line2D([], [], color=ORANGE, marker="D", ls="", ms=6.5, label="位置を200標本の平均にしたときの値")],
              loc="lower right", bbox_to_anchor=(1.02, 0.98), ncol=3, fontsize=8.5, handletextpad=0.6, columnspacing=1.8)
    return svg(fig, "f2")


def fig_stage_b():
    """段階B: 登録した予測と観測"""
    d = load("stage-b.json")
    tol, rows = d["constants"]["tol"], [r for r in d["arms"] if 0.01 <= r["alpha"] <= 0.99]
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.35), sharey=True, gridspec_kw={"wspace": 0.07, "left": 0.082, "right": 0.998})
    lim = (-2.6, 2.6)
    groups = ((axes[0], "κ なし・アフィン型の κ", (("元の学習コード", BLUE, BLUE, lambda r: r["kind"] != "hidden" and r["training"] == "orig"), ("不具合を直した学習コード", ORANGE, ORANGE, lambda r: r["kind"] != "hidden" and r["training"] == "fixed"))),
              (axes[1], "隠れ層つきの κ", (("焼きなましで当てた κ", AQUA, AQUA, lambda r: r["arm"] in (3, 4) and not r["identity"]), ("回帰で当てた κ", "white", AQUA, lambda r: r["arm"] == 6))))
    for ax, title, series in groups:
        ax.fill_between(lim, [lim[0] - tol, lim[1] - tol], [lim[0] + tol, lim[1] + tol], color="#dcdcdc", lw=0, zorder=1)
        ax.plot(lim, lim, color=SUB, lw=1.2, zorder=2)
        for lab, face, edge, f in series:
            use = [r for r in rows if f(r)]
            ax.scatter([r["z"] for r in use], [r["z_obs"] for r in use], s=22, color=face, edgecolor="white" if face == edge else edge, linewidth=0.7 if face == edge else 1.2, label=f"{lab}({len(use)}本)", zorder=3)
        ax.set_xlim(*lim)
        ax.set_ylim(*lim)
        rate_axis(ax, "x")
        rate_axis(ax, "y")
        ax.set_title(title, fontsize=9.5, loc="left", pad=8, fontweight="bold")
        ax.set_xlabel("測定の前に登録した予測")
        ax.legend(loc="upper left", fontsize=8.5, handletextpad=0.2, borderpad=0)
    axes[0].set_ylabel("観測した受理率(提案10,000個)")
    return svg(fig, "f3")


def fig_residuals():
    """(kappa) の作り方ごとの、曲線からのずれ"""
    a, b = load("stage-a.json"), load("stage-b.json")
    c0, sl = a["judgement"]["curve"]["intercept"], a["judgement"]["curve"]["slope"]
    ra = {k: [ndtri(r["k"] / r["n"]) - c0 - sl * (np.log(TAU) - r["logM_mean"]) for r in a["arms"] if kind(r) == k and 0.01 <= r["k"] / r["n"] <= 0.99] for k in ("plain", "affine", "hidden")}
    use = [r for r in b["arms"] if 0.01 <= r["alpha"] <= 0.99 and not r.get("identity")]
    rb = lambda *arms: [r["z_obs"] - r["z"] for r in use if r["arm"] in arms]
    groups = [("段階A: κ なし", ra["plain"]), ("線形・アフィン型", ra["affine"]), ("隠れ層つき、焼きなまし", ra["hidden"]), ("段階B: κ なし", rb(0)), ("アフィン型、焼きなまし", rb(1, 2)),
              ("アフィン型、回帰", rb(5)), ("隠れ層つき、焼きなまし", rb(3, 4)), ("隠れ層つき、回帰", rb(6))]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.95), gridspec_kw={"left": 0.255, "right": 0.925})
    rng = np.random.default_rng(1)
    for i, (name, e) in enumerate(groups[::-1]):
        e = np.array(e)
        ax.scatter(e, i + rng.uniform(-0.2, 0.2, len(e)), s=9, color="#84b9f3", lw=0, zorder=2)
        ax.scatter([e.mean()], [i], s=60, color=BLUE, edgecolor="white", linewidth=1.4, zorder=4)
        ax.text(1.01, i, f"{e.mean():+.3f}".replace("-", "−"), transform=ax.get_yaxis_transform(), va="center", fontsize=8.5)
    ax.text(1.01, len(groups) - 0.45, "平均", transform=ax.get_yaxis_transform(), va="bottom", fontsize=8.5, color=SUB)
    ax.axvline(0, color=SUB, lw=1.5, ls=(0, (4, 2.6)), zorder=1)
    ax.set_yticks(range(len(groups)), [f"{n}({len(e)}本)" for n, e in groups[::-1]])
    ax.tick_params(axis="y", labelcolor=INK)
    ax.axhline(4.5, color="#bdbdbd", lw=0.8, zorder=1)
    ax.set_ylim(-0.6, len(groups) - 0.4)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace("-", "−")))
    ax.set_xlabel("観測の z − 式の z(0 なら式どおり。負なら受理率が式より低い)")
    return svg(fig, "f4")


def fig_wilson():
    """(Wilson) 区間の厳密な被覆"""
    from check_procedures import coverage, wilson
    lo, hi = wilson(np.arange(501.0), 500)
    ps = np.unique(np.r_[np.geomspace(1e-4, 0.5, 1500), np.nextafter(lo[1:], 0), np.nextafter(hi[:-1], 1)])
    ps = ps[(ps >= 1e-4) & (ps <= 0.5)]
    c = coverage(wilson, 500, ps)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.2), gridspec_kw={"left": 0.085, "right": 0.985})
    ax.plot(ps, c, color=BLUE, lw=1.1, zorder=3)
    ax.axhline(0.95, color=SUB, lw=1.5, ls=(0, (4, 2.6)), zorder=2)
    ax.text(1.05e-4, 0.955, "名目 95%", ha="left", va="bottom", fontsize=8.5, color=SUB)
    i = c.argmin()
    ax.annotate(f"最小 {100 * c[i]:.1f}%(受理率 {ps[i]:.5f})", (ps[i], c[i]), (ps[i] * 2.2, c[i] + 0.004), fontsize=8.5, arrowprops={"arrowstyle": "-", "color": SUB, "lw": 0.8})
    ax.set_xscale("log")
    ax.set_xticks([1e-4, 1e-3, 1e-2, 1e-1, 0.5], ["0.01%", "0.1%", "1%", "10%", "50%"])
    ax.minorticks_off()
    ax.set_yticks([0.85, 0.9, 0.95, 1.0], ["85%", "90%", "95%", "100%"])
    ax.set_xlabel("真の受理率(対数の目盛)")
    ax.set_ylabel("区間が真の値を含む確率")
    return svg(fig, "f5")
