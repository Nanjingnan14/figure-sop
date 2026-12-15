# -*- coding: utf-8 -*-
"""流程 10：多子图拼版 + 300 dpi 导出 + 灰度可读性检查。
版面按双栏 180 mm 宽、高 120 mm，子图标签 (a)—(d) 左上角，字号统一 8—9 pt。
输出：out/四联图_拼版.png/.pdf（300 dpi），并写出一条灰度检查记录。
运行：python f10_panel_export.py
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import common

MM = 1 / 25.4


def main():
    common.setup()
    rng = np.random.default_rng(3)
    fig = plt.figure(figsize=(180 * MM, 120 * MM))     # 双栏宽 180 mm
    gs = GridSpec(2, 2, figure=fig, wspace=0.32, hspace=0.42,
                  left=0.08, right=0.94, top=0.94, bottom=0.10)

    # (a) 系数点图
    ax = fig.add_subplot(gs[0, 0])
    v = ["A", "B", "C", "D"]
    b = np.array([0.31, 0.19, -0.15, 0.25])
    se = np.array([0.07, 0.06, 0.06, 0.07])
    ax.errorbar(b, np.arange(4)[::-1], xerr=1.96 * se, fmt="o", ms=3.5,
                color=common.C_BLACK, ecolor=common.C_BLACK, elinewidth=0.8, capsize=2)
    ax.axvline(0, color=common.C_GRAY, lw=0.7, ls=":")
    ax.set_yticks(np.arange(4)[::-1]); ax.set_yticklabels(v)
    ax.set_xlabel("系数")

    # (b) 事件研究
    ax = fig.add_subplot(gs[0, 1])
    k = np.arange(-4, 5)
    c = np.array([0.01, -0.02, 0.0, 0.17, 0.25, 0.30, 0.33, 0.32, 0.31])
    e = 0.05 + 0.004 * np.abs(k)
    ax.axhline(0, color=common.C_BLACK, lw=0.7)
    ax.fill_between(k, c - 1.96 * e, c + 1.96 * e, color=common.C_BLUE, alpha=0.18, lw=0)
    ax.plot(k, c, "-o", color=common.C_BLACK, mfc="white", ms=3.2, lw=0.9)
    ax.set_xlabel("相对年份"); ax.set_ylabel("估计值")

    # (c) 断点
    ax = fig.add_subplot(gs[1, 0])
    x = rng.uniform(-1, 1, 400)
    y = 1 + 0.5 * x + 0.6 * (x >= 0) + rng.normal(0, 0.35, 400)
    ax.scatter(x[x < 0], y[x < 0], s=4, c=common.C_GRAY, lw=0)
    ax.scatter(x[x >= 0], y[x >= 0], s=4, c=common.C_BLACK, lw=0)
    ax.axvline(0, color=common.C_BLACK, lw=0.7, ls=(0, (5, 2)))
    ax.set_xlabel("驱动变量"); ax.set_ylabel("结果变量")

    # (d) 热力图
    ax = fig.add_subplot(gs[1, 1])
    M = rng.random((4, 4))
    im = ax.imshow(M, cmap="Greys", vmin=0, vmax=1)
    ax.set_xticks(range(4)); ax.set_xticklabels(["C1", "C2", "C3", "C4"])
    ax.set_yticks(range(4)); ax.set_yticklabels(["c1", "c2", "c3", "c4"])
    ax.tick_params(length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label("隶属度", fontsize=8)

    for a, lab in zip(fig.axes[:4], ["(a)", "(b)", "(c)", "(d)"]):
        a.text(-0.22, 1.12, lab, transform=a.transAxes, fontsize=9, fontweight="bold",
               va="top", ha="left")
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(labelsize=7.5)
        a.xaxis.label.set_size(8.5)
        a.yaxis.label.set_size(8.5)

    png = common.save(fig, "四联图_拼版", tight=False,
                      colors=[common.C_BLACK, common.C_GRAY, common.C_BLUE])
    from PIL import Image
    im = Image.open(png)
    print("像素 {}×{}，宽高比 {:.3f}；300 dpi 换算宽 {:.1f} mm".format(
        im.width, im.height, im.width / im.height, im.width / 300 * 25.4))
    print("图幅名义 180×120 mm，比例 1.500")


if __name__ == "__main__":
    main()
