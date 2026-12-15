# -*- coding: utf-8 -*-
"""流程 3：系数图 / 森林图（含中文期刊黑白版）。
输入：data/coef.csv（变量、系数、标准误）——本脚本首次运行会按固定随机种子生成。
输出：out/系数图_彩色.png/.pdf、out/系数图_中文期刊黑白.png/.pdf
运行：python f3_coefplot.py
"""
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import common

VARS = [("政策知晓度", 0.312, 0.071), ("服务可及性", 0.186, 0.062),
        ("经办负担", -0.145, 0.058), ("制度信任", 0.254, 0.066),
        ("城乡（城镇=1）", 0.092, 0.049), ("年龄", -0.038, 0.021),
        ("受教育年限", 0.061, 0.030), ("家庭收入（对数）", 0.118, 0.044)]
EN = ["Policy awareness", "Service access", "Admin burden", "Institutional trust",
      "Urban", "Age", "Years of schooling", "Log household income"]


def get_data():
    p = os.path.join(common.DATA, "coef.csv")
    if not os.path.exists(p):
        with open(p, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["variable", "beta", "se"])
            for (cn, b, se), en in zip(VARS, EN):
                w.writerow([cn, b, se])
    with open(p, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    return [(r["variable"], float(r["beta"]), float(r["se"])) for r in rows]


def plot(rows, names, chinese, fname):
    common.setup()
    n = len(rows)
    y = np.arange(n)[::-1]
    beta = np.array([r[1] for r in rows])
    se = np.array([r[2] for r in rows])
    lo, hi = beta - 1.96 * se, beta + 1.96 * se

    fig, ax = plt.subplots(figsize=(3.35, 2.6))       # 85 mm 单栏
    if chinese:
        ax.errorbar(beta, y, xerr=1.96 * se, fmt="o", color=common.C_BLACK,
                    ecolor=common.C_BLACK, elinewidth=0.8, capsize=2,
                    markersize=0, linestyle="none")
        ax.plot(beta, y, "o", mfc="white", mec=common.C_BLACK, mew=0.9, ms=4.5)
        ax.axvline(0, color=common.C_BLACK, lw=0.8, ls=(0, (4, 2, 1, 2)))
    else:
        for b, l, h, yy in zip(beta, lo, hi, y):
            c = common.C_BLUE if b > 0 else common.C_ORANGE
            ax.plot([l, h], [yy, yy], color=c, lw=1.2, solid_capstyle="butt")
            ax.plot(b, yy, "o", color=c, ms=4.5, zorder=3)
        ax.axvline(0, color=common.C_GRAY, lw=0.8, ls=":")
    ax.set_yticks(y)
    ax.set_yticklabels([nm for nm in names])
    ax.set_xlabel("系数估计值与 95% 置信区间" if chinese else "Coefficient (95% CI)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.xaxis.set_major_locator(MultipleLocator(0.2))
    ax.margins(y=0.06)
    fig.tight_layout()
    colors = [common.C_BLACK] if chinese else [common.C_BLUE, common.C_ORANGE]
    common.save(fig, fname, colors=colors)
    return fig


def main():
    rows = get_data()
    plot(rows, EN, False, "系数图_彩色")
    plot(rows, [r[0] for r in rows], True, "系数图_中文期刊黑白")


if __name__ == "__main__":
    main()
