# -*- coding: utf-8 -*-
"""x09 经济学 · RD 断点图（散点＋两侧二次拟合＋断点竖线＋左右两段带宽阴影）

所属学科：经济学（D3 散点改识别件：断点、两侧多项式拟合、带宽带与跳跃估计）
承担论证：断点两侧的跳跃即识别结果——在带宽内用两侧拟合的外推差给出 RD 估计，散点只作形状核对。
最小输入数据：data/x09_rdd.csv，列
    id（观测编号）、running（分配变量／断点游标）、outcome（结果变量）、
    cutoff（断点值，全表同值 70）、bandwidth（带宽，全表同值 10）。
    共 180 行；示例数据自造。两侧二次多项式在 [cutoff−bandwidth, cutoff] 与 [cutoff, cutoff+bandwidth] 内分别最小二乘拟合，
    跳跃＝断点处右侧拟合值−左侧拟合值（由输入算得，非另填）。
输出件名：renders/x09_rdd_zh.png|pdf、x09_rdd_en.png|pdf（单栏，90／80 mm，300 dpi）。
运行：python x09_rdd.py --lang zh|en（缺省 zh）。
"""
import argparse

import numpy as np
import matplotlib.pyplot as plt

import xcommon as X

STEM = "x09_rdd"
META = {
    "code": "x09", "discipline": "经济学", "template": "RD 断点图",
    "width_mm": {"en": 90, "zh": 80}, "height_mm": 98, "span": "单栏",
    "colors": [X.PAL[0], X.PAL[1], X.PAL[2]],
    "data": "data/x09_rdd.csv（自造 180 行）",
}


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    rows = X.read_csv("x09_rdd.csv")
    x = np.array([float(r["running"]) for r in rows])
    y = np.array([float(r["outcome"]) for r in rows])
    cutoff = float(rows[0]["cutoff"])
    bw = float(rows[0]["bandwidth"])
    inb = (x >= cutoff - bw) & (x <= cutoff + bw)
    left = inb & (x < cutoff)
    right = inb & (x >= cutoff)
    pl = np.polyfit(x[left] - cutoff, y[left], 2)
    pr = np.polyfit(x[right] - cutoff, y[right], 2)
    yl = float(np.polyval(pl, 0.0))
    yr = float(np.polyval(pr, 0.0))
    jump = yr - yl
    xl = np.linspace(cutoff - bw, cutoff, 80)
    xr = np.linspace(cutoff, cutoff + bw, 80)

    w_mm = META["width_mm"][lang]
    H = META["height_mm"]
    fig = plt.figure(figsize=(w_mm * X.MM, H * X.MM))
    ax = fig.add_axes([0.155, 0.285, 0.815, 0.635])

    ax.axvspan(cutoff - bw, cutoff, color="#E6E6E6", lw=0, zorder=0)
    ax.axvspan(cutoff, cutoff + bw, color="#F2F2F2", lw=0, zorder=0)
    ax.scatter(x, y, s=10, facecolors="none", edgecolors=X.PAL[0], linewidths=0.55,
               alpha=0.8, zorder=2)
    ax.plot(xl, np.polyval(pl, xl - cutoff), color=X.PAL[1], lw=1.5, zorder=3)
    ax.plot(xr, np.polyval(pr, xr - cutoff), color=X.PAL[2], lw=1.5, zorder=3)
    ax.axvline(cutoff, color=X.PAL[0], lw=0.95, ls=(0, (4, 2.2)), zorder=4)
    ax.plot([cutoff - 0.15, cutoff], [yl, yl], color=X.PAL[1], lw=0.8, zorder=4)
    ax.plot([cutoff, cutoff + 0.15], [yr, yr], color=X.PAL[2], lw=0.8, zorder=4)

    # 跳跃双箭头与注记
    ax.annotate("", xy=(cutoff + 0.75, yr), xytext=(cutoff + 0.75, yl),
                arrowprops=dict(arrowstyle="<->", color=X.PAL[0], lw=0.75,
                                shrinkA=0, shrinkB=0), zorder=5)
    ax.text(cutoff + 1.6, (yl + yr) / 2.0, ("跳跃 = %.2f" if zh else "Jump = %.2f") % jump,
            ha="left", va="center", fontsize=7.2 if zh else 6.4, zorder=6,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.92))

    ax.text(cutoff - bw + 0.8, float(np.polyval(pl, -bw + 0.8)) - 1.2,
            "左拟合" if zh else "Left fit", color=X.PAL[1], fontsize=7.0 if zh else 6.2,
            ha="left", va="top", zorder=6,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.90))
    ax.text(cutoff + bw - 0.8, float(np.polyval(pr, bw - 0.8)) + 0.9,
            "右拟合" if zh else "Right fit", color=X.PAL[2], fontsize=7.0 if zh else 6.2,
            ha="right", va="bottom", zorder=6, bbox=dict(facecolor="white", edgecolor="none",
                                                         pad=0.4, alpha=0.85))
    ax.text(cutoff - 0.7, max(y) + 1.2,
            "cutoff = %g" % cutoff, ha="right", va="bottom", fontsize=7.0 if zh else 6.2,
            color=X.PAL[0], zorder=6,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.4, alpha=0.88))

    ax.set_xlim(x.min() - 1.0, x.max() + 1.0)
    y_lo = np.floor((min(y.min(), yl, yr) - 1.0) / 2.0) * 2.0
    y_hi = np.ceil((max(y.max(), yl, yr) + 2.6) / 2.0) * 2.0
    ax.set_ylim(y_lo, y_hi)
    ax.set_yticks(np.arange(y_lo, y_hi + 0.01, 4.0))
    ax.set_xlabel("分配分数（断点 = %g）" % cutoff if zh else "Running variable (cutoff = %g)" % cutoff,
                  labelpad=2)
    ax.set_ylabel("结果变量" if zh else "Outcome", labelpad=2)
    ax.tick_params(pad=2, length=2.6)
    ax.grid(axis="y", lw=0.4, color="#DDDDDD")
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)

    title = ("图 9  RD 断点图：带宽内两侧二次拟合与断点跳跃" if zh else
             "Figure 9  RD plot: jump at the cutoff (quadratic fits, bandwidth)")
    fig.text(0.012, 0.974, title, fontsize=8.8 if zh else 7.8, fontweight="bold", va="top")

    if zh:
        lines = [
            "注：空心圆为 180 个观测（示例数据自造）；",
            "实线为带宽 10 内断点两侧二次拟合，虚线为断点 %g；" % cutoff,
            "浅灰带为 [%g, %g] 与 [%g, %g]；跳跃为断点处两侧拟合值之差。" % (cutoff - bw, cutoff, cutoff, cutoff + bw),
        ]
        fs_foot, y0, step = 7.0, 0.145, 0.031
    else:
        lines = [
            "Note. Hollow circles = 180 observations (synthetic).",
            "Solid lines = quadratic fits within bandwidth 10; dashed = cutoff %g;" % cutoff,
            "shaded bands = [%g, %g] and [%g, %g]; jump = right minus" % (cutoff - bw, cutoff, cutoff, cutoff + bw),
            "left fitted value at the cutoff.",
        ]
        fs_foot, y0, step = 6.1, 0.142, 0.028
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
