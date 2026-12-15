# -*- coding: utf-8 -*-
"""x01 心理学 · SEM 路径图（六潜变量、十八指标、九条结构路径、两组标准化系数＋拟合指标脚注）

所属学科：心理学（P9 指标体系／SEM 路径的扩展件）
承担论证：潜变量由哪些指标承载（标准化载荷）、结构路径的方向与大小（高／低两组标准化系数及显著性）、
          模型整体拟合（CFI／TLI／RMSEA／SRMR／χ²/df）一图交代测量与结构两层证据。
最小输入数据：data/x01_sem_path.csv，列 kind,group,src,dst,estimate,se,p
    kind=loading：src 潜变量→dst 指标，estimate 为合并样本标准化载荷；18 行。
    kind=path ：src 潜变量→dst 潜变量，group=high/low 各 9 行，estimate 为标准化路径系数，p 定星号。
    kind=fit  ：src 为拟合指标名（CFI／TLI／RMSEA／SRMR／chisq_df），group=high/low 各 5 行，estimate 为取值。
    共 46 行（18＋18＋10）。
输出件名：renders/x01_sem_path_zh.png|pdf、x01_sem_path_en.png|pdf（通栏，180／170 mm，300 dpi）。
运行：python x01_sem_path.py --lang zh|en（缺省 zh）。
"""
import argparse
import textwrap
from collections import defaultdict

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

import xcommon as X

STEM = "x01_sem_path"
META = {
    "code": "x01", "discipline": "心理学", "template": "SEM 路径图",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 140, "span": "通栏",
    "colors": [X.PAL[0], X.PAL[1], "#D9D9D9"],
    "data": "data/x01_sem_path.csv（自造 46 行）",
}

LATENT = {
    "X1": ("制度环境", "Institution"),
    "X2": ("资源可及", "Access"),
    "X3": ("组织支持", "Org. support"),
    "M1": ("认知评价", "Cognition"),
    "M2": ("情感认同", "Affect"),
    "Y": ("参与意愿", "Intention"),
}
POS = {"X1": (0.185, 0.80), "X2": (0.185, 0.50), "X3": (0.185, 0.20),
       "M1": (0.46, 0.66), "M2": (0.46, 0.30), "Y": (0.80, 0.48)}
EW, EH = 0.13, 0.13
IND = {
    "X1": [(0.045, 0.848, "x11"), (0.045, 0.800, "x12"), (0.045, 0.752, "x13")],
    "X2": [(0.045, 0.548, "x21"), (0.045, 0.500, "x22"), (0.045, 0.452, "x23")],
    "X3": [(0.045, 0.248, "x31"), (0.045, 0.200, "x32"), (0.045, 0.152, "x33")],
    "M1": [(0.410, 0.785, "m11"), (0.460, 0.785, "m12"), (0.510, 0.785, "m13")],
    "M2": [(0.410, 0.185, "m21"), (0.460, 0.185, "m22"), (0.510, 0.185, "m23")],
    "Y": [(0.955, 0.520, "y11"), (0.955, 0.480, "y12"), (0.955, 0.440, "y13")],
}
LABEL_AT = {
    ("X1", "M1"): (0.300, 0.755),
    ("X1", "M2"): (0.255, 0.650),
    ("X2", "M1"): (0.350, 0.615),
    ("X2", "M2"): (0.355, 0.375),
    ("X3", "M1"): (0.330, 0.515),
    ("X3", "M2"): (0.315, 0.285),
    ("X2", "Y"): (0.575, 0.490),
    ("M1", "Y"): (0.645, 0.605),
    ("M2", "Y"): (0.645, 0.355),
}


def stars(p):
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""


def fmt(b):
    s = "%.2f" % b
    return s.lstrip("0") if s.startswith("0.") else s.replace("-0.", "-.")


def fmt_fit(val, key):
    return ("%.2f" % val) if key == "chisq_df" else ("%.3f" % val).lstrip("0")


def edge_pt(c, tx, ty, a, b):
    dx, dy = tx - c[0], ty - c[1]
    t = 1.0 / np.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    return c[0] + dx * t, c[1] + dy * t


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    rows = X.read_csv("x01_sem_path.csv")
    loading, paths, fit = {}, defaultdict(dict), defaultdict(dict)
    for r in rows:
        k = r["kind"]
        if k == "loading":
            loading[(r["src"], r["dst"])] = float(r["estimate"])
        elif k == "path":
            paths[(r["src"], r["dst"])][r["group"]] = (float(r["estimate"]), float(r["p"]))
        elif k == "fit":
            fit[r["group"]][r["src"]] = float(r["estimate"])

    w_mm = META["width_mm"][lang]
    fig = plt.figure(figsize=(w_mm * X.MM, META["height_mm"] * X.MM))
    ax = fig.add_axes([0.012, 0.180, 0.976, 0.750])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    title = ("图 1  结构方程模型路径图：标准化载荷、高低分组路径系数与拟合指标"
             if zh else
             "Figure 1  SEM path diagram: standardized loadings, high/low-group paths, fit indices")
    fig.text(0.012, 0.968, title, fontsize=10.5 if zh else 9.6, fontweight="bold", va="top")

    # 潜变量椭圆
    for lid, (cx, cy) in POS.items():
        ax.add_patch(Ellipse((cx, cy), EW, EH, facecolor="#D9D9D9", edgecolor=X.PAL[0],
                             lw=0.9, zorder=3))
        nm = LATENT[lid][0 if zh else 1]
        ax.text(cx, cy, "%s\n%s" % (lid, nm), ha="center", va="center",
                fontsize=7.4 if zh else 6.6, zorder=6, linespacing=1.15)

    fs_load = 7.0 if zh else 5.8
    a_edge, b_edge = EW / 2 + 0.004, EH / 2 + 0.004
    # 指标框与载荷箭头
    for lid, items in IND.items():
        cx, cy = POS[lid]
        for ix, iy, code in items:
            bw, bh = (0.050, 0.038) if abs(ix - cx) > 0.2 else (0.046, 0.038)
            ax.add_patch(Rectangle((ix - bw / 2, iy - bh / 2), bw, bh, facecolor="white",
                                   edgecolor=X.PAL[0], lw=0.8, zorder=4))
            ax.text(ix, iy, code, ha="center", va="center", fontsize=fs_load, zorder=6)
            dx, dy = cx - ix, cy - iy
            if abs(dx) > abs(dy):                      # 左右两侧：水平直连
                sx = ix + (bw / 2 if dx > 0 else -bw / 2)
                sy = iy
                half = a_edge * np.sqrt(max(0.0, 1 - ((iy - cy) / b_edge) ** 2))
                ex = cx - half if dx > 0 else cx + half
                ey = iy
                ax.text((sx + ex) / 2, sy + 0.016, fmt(loading[(lid, code)]), ha="center",
                        va="bottom", fontsize=fs_load, zorder=6)
            else:                                      # 上下两侧：竖直直连
                sx = ix
                sy = iy + (bh / 2 if dy > 0 else -bh / 2)
                half = b_edge * np.sqrt(max(0.0, 1 - ((ix - cx) / a_edge) ** 2))
                ex = ix
                ey = cy - half if dy > 0 else cy + half
                ax.text(sx + 0.004, (sy + ey) / 2, fmt(loading[(lid, code)]), ha="left",
                        va="center", fontsize=fs_load, zorder=6)
            ax.add_patch(FancyArrowPatch((sx, sy), (ex, ey), arrowstyle="-|>",
                                         mutation_scale=5.0, lw=0.65, color="#595959", zorder=2))

    # 结构路径：每条两端分别挂高／低分组标准化系数
    fs_coef = 7.0 if zh else 5.8
    for (a, b), grp in paths.items():
        ca, cb = POS[a], POS[b]
        p1 = edge_pt(ca, cb[0], cb[1], EW / 2 + 0.006, EH / 2 + 0.006)
        p2 = edge_pt(cb, ca[0], ca[1], EW / 2 + 0.006, EH / 2 + 0.006)
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=7.0,
                                     lw=0.95, color=X.PAL[0], zorder=4, shrinkA=0, shrinkB=0))
        lx, ly = LABEL_AT.get((a, b), ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2))
        hi, hp = grp["high"]
        lo, lp = grp["low"]
        bb = dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.90)
        ax.text(lx, ly + 0.011, fmt(hi) + stars(hp), ha="center", va="bottom",
                fontsize=fs_coef, color=X.PAL[0], zorder=8, bbox=bb)
        ax.text(lx, ly - 0.011, fmt(lo) + stars(lp), ha="center", va="top",
                fontsize=fs_coef, color=X.PAL[1], zorder=8, bbox=bb)

    # 拟合指标脚注（由数据 kind=fit 组装）
    order = ["CFI", "TLI", "RMSEA", "SRMR", "chisq_df"]
    if zh:
        h = "、".join("%s=%s" % ("χ²/df" if k == "chisq_df" else k, fmt_fit(fit["high"][k], k)) for k in order)
        l = "、".join("%s=%s" % ("χ²/df" if k == "chisq_df" else k, fmt_fit(fit["low"][k], k)) for k in order)
        lines = [
            "注：系数为标准化解；每条路径上行＝高分组，下行＝低分组（蓝）；*** p<.001，** p<.01，* p<.05。",
            "拟合：高分组 %s；" % h,
            "　　　低分组 %s。" % l,
            "N = 612（高 308／低 304）；潜变量 6、指标 18、路径 9；示例数据自造。",
        ]
        fs_foot = 7.2
    else:
        h = ", ".join("%s=%s" % ("chi2/df" if k == "chisq_df" else k, fmt_fit(fit["high"][k], k)) for k in order)
        l = ", ".join("%s=%s" % ("chi2/df" if k == "chisq_df" else k, fmt_fit(fit["low"][k], k)) for k in order)
        lines = [
            "Note. Standardized solution; each path shows the high group above and the low group below (blue); "
            "*** p<.001, ** p<.01, * p<.05.",
            "Fit - high: %s; low: %s." % (h, l),
            "N = 612 (308/304); 6 latent variables, 18 indicators, 9 paths; synthetic data.",
        ]
        fs_foot = 6.4
    y0, step = (0.152, 0.031) if zh else (0.148, 0.036)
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
