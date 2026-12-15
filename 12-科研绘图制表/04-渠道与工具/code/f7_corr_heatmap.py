# -*- coding: utf-8 -*-
"""流程 7：相关矩阵 / 热力图（下三角 + 显著性星号，灰度可读版）。
输入：data/corr.csv（6 个变量的模拟观测，种子固定），首次运行生成。
输出：out/相关矩阵热力图.png/.pdf
运行：python f7_corr_heatmap.py
"""
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import common

NAMES = ["政策知晓度", "服务可及性", "经办负担", "制度信任", "年龄", "受教育年限"]


def get_data():
    p = os.path.join(common.DATA, "corr.csv")
    if not os.path.exists(p):
        rng = np.random.default_rng(11)
        n = 468
        z1 = rng.normal(size=n)
        z2 = 0.46 * z1 + rng.normal(scale=0.9, size=n)
        z3 = -0.31 * z1 - 0.20 * z2 + rng.normal(scale=0.9, size=n)
        z4 = 0.42 * z1 + 0.15 * z2 - 0.30 * z3 + rng.normal(scale=0.8, size=n)
        z5 = rng.normal(45, 12, n)
        z6 = 9 + 0.4 * z1 + rng.normal(scale=2.4, size=n)
        cols = [z1, z2, z3, z4, z5, z6]
        with open(p, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(NAMES)
            for i in range(n):
                w.writerow([round(c[i], 4) for c in cols])
    a = np.genfromtxt(p, delimiter=",", names=True, encoding="utf-8-sig")
    return np.column_stack([a[nm] for nm in a.dtype.names])


def stars(r, n):
    # 双侧检验临界值（正态近似）
    z = abs(r) * np.sqrt(max(n - 2, 1)) / np.sqrt(max(1 - r ** 2, 1e-12))
    return "***" if z > 3.29 else "**" if z > 2.58 else "*" if z > 1.96 else ""


def main():
    common.setup()
    X = get_data()
    n = X.shape[0]
    R = np.corrcoef(X, rowvar=False)
    k = len(NAMES)
    fig, ax = plt.subplots(figsize=(3.9, 3.3))     # 99 mm
    # 单色顺序色标 + 符号示正负：灰度与黑白打印都不产生歧义
    cmap = LinearSegmentedColormap.from_list("seqgrey", ["#ffffff", "#1a1a1a"])
    for i in range(k):
        for j in range(k):
            if j > i:
                continue
            r = float(R[i, j])
            ax.add_patch(plt.Rectangle((j, k - 1 - i), 1, 1,
                                       facecolor=cmap(abs(r)), edgecolor="white", lw=0.8))
            txt = "1" if i == j else "{:.2f}{}".format(r, stars(r, n))
            ax.text(j + 0.5, k - 1 - i + 0.5, txt, ha="center", va="center", fontsize=7,
                    color="white" if abs(r) > 0.55 else "black")
    ax.set_xlim(0, k)
    ax.set_ylim(0, k)
    ax.set_xticks(np.arange(k) + 0.5)
    ax.set_xticklabels(NAMES, rotation=35, ha="right", fontsize=7.5, rotation_mode="anchor")
    ax.set_yticks(np.arange(k) + 0.5)
    ax.set_yticklabels(NAMES[::-1], fontsize=7.5)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    common.save(fig, "相关矩阵热力图", colors=[common.C_BLACK, common.C_GRAY])
    print("样本量 N =", n, "；|r|>0.55 的格子反白显示")


if __name__ == "__main__":
    main()
