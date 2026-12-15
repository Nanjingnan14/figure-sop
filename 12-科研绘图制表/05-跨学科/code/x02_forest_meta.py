# -*- coding: utf-8 -*-
"""x02 心理学／教育学 · 元分析森林图（12 研究、3 亚组、OR 与 95%CI、I² 与 Q 注记）

所属学科：心理学、教育学（D7 系数森林图扩参：亚组行＋异质性注释＋合并菱形）
承担论证：合并效应有多大、各研究区间是否跨 1、亚组间差异与异质性（I²、Q）是否足以推翻单一合并值。
最小输入数据：data/x02_forest_meta.csv，列
    study_zh,study_en（研究标签）、subgroup_zh,subgroup_en（亚组标签，3 个）、
    n_treat,n_control（两组样本量，用于展示，不参与合并）、or,ci_low,ci_high（优势比及 95% CI）。
    共 12 行（3 亚组 × 4 研究）。
    合并值与 I² 由脚本按 DerSimonian–Laird 由 or 与 CI 反算（se = (ln hi − ln lo) / (2×1.96)），非另填。
输出件名：renders/x02_forest_meta_zh.png|pdf、x02_forest_meta_en.png|pdf（通栏，180／170 mm，300 dpi）。
运行：python x02_forest_meta.py --lang zh|en（缺省 zh）。
"""
import argparse
import math
import textwrap
from collections import OrderedDict

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.ticker import FuncFormatter

import xcommon as X

STEM = "x02_forest_meta"
META = {
    "code": "x02", "discipline": "心理学、教育学", "template": "元分析森林图（亚组＋I²）",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 140, "span": "通栏",
    "colors": [X.PAL[0], X.PAL[1], X.PAL[2], X.PAL[3]],
    "data": "data/x02_forest_meta.csv（自造 12 行）",
}
GCOL = [X.PAL[1], X.PAL[2], X.PAL[3]]


def gammaincc(a, x):
    """上不完全伽马函数 Q(a, x)，用于卡方分布 p 值。"""
    if x <= 0:
        return 1.0
    if x < a + 1.0:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(300):
            ap += 1.0
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-12:
                break
        p = s * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, 1.0 - p)
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-12:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def fmt_p(p):
    return "<.001" if p < 0.001 else ("%.3f" % p).lstrip("0")


def dl(ys, ses):
    w = np.array([1.0 / s ** 2 for s in ses])
    y = np.array(ys)
    k = len(y)
    fe = np.sum(w * y) / np.sum(w)
    Q = float(np.sum(w * (y - fe) ** 2))
    df = k - 1
    I2 = max(0.0, (Q - df) / Q) * 100 if Q > 0 else 0.0
    pQ = gammaincc(df / 2.0, Q / 2.0) if df > 0 else 1.0
    C = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    ws = 1.0 / (np.array(ses) ** 2 + tau2)
    mu = float(np.sum(ws * y) / np.sum(ws))
    se = float(math.sqrt(1.0 / np.sum(ws)))
    return dict(pool=math.exp(mu), lo=math.exp(mu - 1.96 * se), hi=math.exp(mu + 1.96 * se),
                Q=Q, df=df, pQ=pQ, I2=I2, tau2=tau2)


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    data = X.read_csv("x02_forest_meta.csv")
    for r in data:
        for k in ("n_treat", "n_control"):
            r[k] = int(r[k])
        for k in ("or", "ci_low", "ci_high"):
            r[k] = float(r[k])
        r["y"] = math.log(r["or"])
        r["se"] = (math.log(r["ci_high"]) - math.log(r["ci_low"])) / (2 * 1.96)
    subs = OrderedDict()
    for r in data:
        key = (r["subgroup_zh"], r["subgroup_en"])
        subs.setdefault(key, []).append(r)

    # 权重（固定效应百分比，用于方块面积）
    wsum = sum(1.0 / r["se"] ** 2 for r in data)
    for r in data:
        r["wpct"] = 100.0 / r["se"] ** 2 / wsum

    all_st = dl([r["y"] for r in data], [r["se"] for r in data])
    sub_st = OrderedDict()
    for k, rs in subs.items():
        sub_st[k] = dl([r["y"] for r in rs], [r["se"] for r in rs])
    Qw = sum(v["Q"] for v in sub_st.values())
    dfw = sum(v["df"] for v in sub_st.values())
    Qb = all_st["Q"] - Qw
    dfb = len(subs) - 1
    pb = gammaincc(dfb / 2.0, Qb / 2.0)

    # 行序列
    seq = [("header", None)]
    for si, ((k, rs), st) in enumerate(zip(subs.items(), sub_st.values())):
        seq.append(("subhead", (si, k, rs, st)))
        for r in rs:
            seq.append(("study", (si, r)))
        seq.append(("subtotal", (si, k, st)))
    seq.append(("overall", all_st))
    n = len(seq)

    w_mm = META["width_mm"][lang]
    fig = plt.figure(figsize=(w_mm * X.MM, META["height_mm"] * X.MM))
    ax = fig.add_axes([0.285, 0.185, 0.325, 0.715])
    ylo, yhi = -0.75, n - 0.25
    ax.set_ylim(ylo, yhi)
    ax.set_yticks([])
    lo_x = min(r["ci_low"] for r in data) * 0.92
    hi_x = max(r["ci_high"] for r in data) * 1.08
    ax.set_xscale("log")
    ax.set_xlim(lo_x, hi_x)
    ax.axvline(1.0, color=X.GRAY, lw=0.8, zorder=1)
    ax.axvline(all_st["pool"], color=X.PAL[1], lw=0.8, ls=(0, (3, 2)), zorder=1)
    ticks = [t for t in (0.5, 1.0, 2.0, 3.0, 4.0) if lo_x <= t <= hi_x]
    if not ticks:
        ticks = [1.0]
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "%g" % v))
    ax.xaxis.set_minor_locator(plt.NullLocator())
    ax.set_xlabel("优势比（OR，对数刻度）" if zh else "Odds ratio (OR, log scale)", labelpad=3)
    ax.tick_params(axis="x", pad=2)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)

    ax_b, ax_h = 0.185, 0.715

    def fy(y):
        return ax_b + ax_h * (y - ylo) / (yhi - ylo)

    fs = 7.6 if zh else 7.2
    fs_head = 8.0 if zh else 7.6
    y_of = {}
    for i, (kind, payload) in enumerate(seq):
        y = n - 1 - i
        y_of[i] = y
        if kind == "subhead":
            si, k, rs, st = payload
            fig.add_artist(Rectangle((0.012, fy(y) - 0.0125), 0.976, 0.025,
                                     transform=fig.transFigure, facecolor="#ECECEC",
                                     edgecolor="none", zorder=0))
            name = k[0 if zh else 1]
            fig.text(0.276, fy(y), "%s（k=%d）" % (name, len(rs)) if zh else "%s (k=%d)" % (name, len(rs)),
                     ha="right", va="center", fontsize=fs_head, fontweight="bold")
            itxt = ("I² = %.1f%%，Q = %.2f（df = %d，p = %s）" % (st["I2"], st["Q"], st["df"], fmt_p(st["pQ"]))
                    if zh else "I² = %.1f%%, Q = %.2f (df = %d, p = %s)" % (st["I2"], st["Q"], st["df"], fmt_p(st["pQ"])))
            fig.text(0.622, fy(y), itxt, ha="left", va="center", fontsize=fs - 0.5, color=X.GRAY)
        elif kind == "subtotal":
            si, k, st = payload
            col = GCOL[si]
            ax.add_patch(Polygon([[st["lo"], y], [st["pool"], y + 0.30],
                                  [st["hi"], y], [st["pool"], y - 0.30]],
                                 closed=True, facecolor=col, edgecolor=X.PAL[0], lw=0.7, zorder=4))
            fig.text(0.622, fy(y), "%.2f [%.2f, %.2f]" % (st["pool"], st["lo"], st["hi"]),
                     ha="left", va="center", fontsize=fs, fontweight="bold")
            fig.text(0.855, fy(y), "—", ha="left", va="center", fontsize=fs)
        elif kind == "overall":
            st = payload
            ax.add_patch(Polygon([[st["lo"], y], [st["pool"], y + 0.33],
                                  [st["hi"], y], [st["pool"], y - 0.33]],
                                 closed=True, facecolor=X.PAL[0], edgecolor=X.PAL[0], lw=0.7, zorder=4))
            fig.text(0.276, fy(y), "总体（k=%d）" % len(data) if zh else "Overall (k=%d)" % len(data),
                     ha="right", va="center", fontsize=fs_head, fontweight="bold")
            fig.text(0.622, fy(y), "%.2f [%.2f, %.2f]" % (st["pool"], st["lo"], st["hi"]),
                     ha="left", va="center", fontsize=fs, fontweight="bold")
            fig.text(0.855, fy(y), "100.0", ha="left", va="center", fontsize=fs, fontweight="bold")
        elif kind == "header":
            fig.text(0.276, fy(y), "研究" if zh else "Study", ha="right", va="center",
                     fontsize=fs_head, fontweight="bold")
            fig.text(0.622, fy(y), "OR [95% CI]", ha="left", va="center", fontsize=fs_head, fontweight="bold")
            fig.text(0.855, fy(y), "权重（%）" if zh else "Weight (%)", ha="left", va="center",
                     fontsize=fs_head, fontweight="bold")
        elif kind == "study":
            si, r = payload
            col = GCOL[si]
            ax.errorbar([r["or"]], [y], xerr=[[r["or"] - r["ci_low"]], [r["ci_high"] - r["or"]]],
                        fmt="o", ms=2.4 + 0.14 * r["wpct"], color=col, ecolor=col,
                        elinewidth=0.9, capsize=2.0, capthick=0.9, mfc=col, mec=col, zorder=3)
            fig.text(0.276, fy(y), r["study_zh" if zh else "study_en"], ha="right", va="center",
                     fontsize=fs, color=X.PAL[0])
            fig.text(0.622, fy(y), "%.2f [%.2f, %.2f]" % (r["or"], r["ci_low"], r["ci_high"]),
                     ha="left", va="center", fontsize=fs)
            fig.text(0.855, fy(y), "%.1f" % r["wpct"], ha="left", va="center", fontsize=fs)

    title = ("图 2  元分析森林图：12 项研究、3 个亚组的优势比与异质性"
             if zh else "Figure 2  Meta-analysis forest plot: 12 studies, 3 subgroups, ORs and heterogeneity")
    fig.text(0.012, 0.968, title, fontsize=10.5 if zh else 9.6, fontweight="bold", va="top")

    if zh:
        lines = [
            "注：方块＝研究 OR，横线＝95% CI，方块面积∝固定效应权重；菱形＝DL 随机效应合并值；"
            "虚线＝总体合并值，实线＝OR 1。",
            "总体 I² = %.1f%%，Q = %.2f（df = %d，p = %s）；亚组间 Q = %.2f（df = %d，p = %s）。"
            % (all_st["I2"], all_st["Q"], all_st["df"], fmt_p(all_st["pQ"]), Qb, dfb, fmt_p(pb)),
            "OR 与 95% CI 为输入，合并值与 I² 由输入算得；12 行示例数据自造。",
        ]
        fs_foot, y0, step = 7.0, 0.108, 0.030
    else:
        lines = [
            "Note. Squares = study ORs, whiskers = 95% CIs, area ∝ fixed-effect weight; diamonds = DL "
            "random-effects pooled ORs; dashed line = overall pooled OR, solid line = OR 1.",
            "Overall I² = %.1f%%, Q = %.2f (df = %d, p = %s); between-subgroup Q = %.2f (df = %d, p = %s)."
            % (all_st["I2"], all_st["Q"], all_st["df"], fmt_p(all_st["pQ"]), Qb, dfb, fmt_p(pb)),
            "Inputs are ORs and 95% CIs; pooled values and I² are computed from them; synthetic data (12 rows).",
        ]
        fs_foot, y0, step = 6.4, 0.105, 0.028
    for i, ln in enumerate(lines):
        fig.text(0.012, y0 - i * step, ln, fontsize=fs_foot, va="top", color=X.PAL[0])

    meta = dict(META)
    meta["font_note"] = note
    X.save_fig(fig, STEM, lang, meta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = ap.parse_args()
    build(args.lang)


if __name__ == "__main__":
    main()
