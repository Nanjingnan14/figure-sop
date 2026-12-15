# -*- coding: utf-8 -*-
"""流程 5：断点回归（RDD）图 —— 分箱散点 + 两侧线性拟合 + 断点标注。
输入：data/rdd.csv（running variable、outcome），首次运行按固定种子生成。
输出：out/断点图.png/.pdf
运行：python f5_rdd.py
"""
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
import common

CUT = 0.0
JUMP = 0.62


def get_data():
    p = os.path.join(common.DATA, "rdd.csv")
    if not os.path.exists(p):
        rng = np.random.default_rng(7)
        x = rng.uniform(-1, 1, 1200)
        y = 1.2 + 0.55 * x + JUMP * (x >= CUT) + rng.normal(0, 0.42, x.size)
        with open(p, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["x", "y"])
            for a, b in zip(x, y):
                w.writerow([round(float(a), 4), round(float(b), 4)])
    with open(p, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    return (np.array([float(r["x"]) for r in rows]), np.array([float(r["y"]) for r in rows]))


def binned(x, y, side, bins=18, lo=-1, hi=1):
    a, b = (lo, CUT) if side == "L" else (CUT, hi)
    edges = np.linspace(a, b, bins + 1)
    idx = np.digitize(x, edges) - 1
    xs, ys, es = [], [], []
    for i in range(bins):
        m = (idx == i) & (x >= a) & (x <= b)
        if m.sum() >= 5:
            xs.append(x[m].mean())
            ys.append(y[m].mean())
            es.append(y[m].std(ddof=1) / np.sqrt(m.sum()))
    return np.array(xs), np.array(ys), np.array(es)


def main():
    common.setup()
    x, y = get_data()
    fig, ax = plt.subplots(figsize=(3.35, 2.6))     # 85 mm
    for side, col in (("L", common.C_GRAY), ("R", common.C_BLACK)):
        bx, by, be = binned(x, y, side)
        ax.errorbar(bx, by, yerr=1.96 * be, fmt="o", ms=2.6, color=col,
                    ecolor=col, elinewidth=0.6, capsize=0, alpha=0.85)
        m = (x < CUT) if side == "L" else (x >= CUT)
        k, c = np.polyfit(x[m], y[m], 1)
        xx = np.linspace(-1, CUT, 50) if side == "L" else np.linspace(CUT, 1, 50)
        ax.plot(xx, k * xx + c, color=col, lw=1.4)
    ax.axvline(CUT, color=common.C_BLACK, lw=0.7, ls=(0, (5, 2)))
    ax.annotate("", xy=(0.0, 1.2 + JUMP), xytext=(0.0, 1.2),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color=common.C_BLACK))
    ax.text(0.03, 1.2 + JUMP / 2, "断点效应\n{:.2f}".format(JUMP), fontsize=7.5, va="center")
    ax.set_xlabel("驱动变量（距资格线得分，中心化）")
    ax.set_ylabel("结果变量")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    common.save(fig, "断点图", colors=[common.C_BLACK, common.C_GRAY])
    # 局部线性估计：断点两侧各自拟合的截距差
    lm = x < CUT
    k1, c1 = np.polyfit(x[lm], y[lm], 1)
    k2, c2 = np.polyfit(x[~lm], y[~lm], 1)
    print("局部线性断点估计 = {:.3f}（真值 {:.2f}）".format(c2 - c1, JUMP))


if __name__ == "__main__":
    main()
