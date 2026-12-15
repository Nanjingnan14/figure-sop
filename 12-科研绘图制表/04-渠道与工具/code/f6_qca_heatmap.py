# -*- coding: utf-8 -*-
"""流程 6：QCA 组态热力图（fsQCA 真值表 / 组态呈现）。
输入：data/qca.csv（案例、5 个条件隶属度、结果、一致性、覆盖度），首次运行生成。
输出：out/QCA组态热力图.png/.pdf
运行：python f6_qca_heatmap.py
"""
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import common

CONDS = ["C1 财政投入", "C2 部门协同", "C3 基层能力", "C4 社会参与", "C5 数字工具"]
CASES = ["NE-11 案例A", "NE-11 案例B", "NE-12 案例C", "NE-12 案例D",
         "HK-C-04 案例E", "HK-C-04 案例F"]
# 1 = 完全隶属，0 = 完全不隶属，0.5 = 交叉点
M = np.array([
    [1, 1, 1, 0, 1],
    [1, 1, 0, 1, 1],
    [0, 1, 1, 0, 0],
    [1, 0, 1, 0, 1],
    [0, 0, 1, 1, 0],
    [0, 1, 0, 0, 1],
], dtype=float)
OUT = np.array([1, 1, 0, 1, 0, 0], dtype=float)
CONS = [0.92, 0.88, 0.83, 0.86, 0.79, 0.81]
COV = [0.71, 0.64, 0.58, 0.61, 0.52, 0.49]


def get_data():
    p = os.path.join(common.DATA, "qca.csv")
    if not os.path.exists(p):
        with open(p, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["case"] + CONDS + ["outcome", "consistency", "coverage"])
            for i, c in enumerate(CASES):
                w.writerow([c] + list(M[i]) + [OUT[i], CONS[i], COV[i]])
    return M, OUT


def main():
    common.setup()
    m, out = get_data()
    data = np.hstack([m, out.reshape(-1, 1)])
    n_r, n_c = data.shape
    fig, ax = plt.subplots(figsize=(4.3, 2.9))     # 109 mm
    # 三值 → 灰度：1 深、0.5 中灰、0 白
    shade = {1.0: 0.15, 0.5: 0.55, 0.0: 1.0}
    for i in range(n_r):
        for j in range(n_c):
            v = float(data[i, j])
            g = shade.get(v, 0.55)
            ax.add_patch(Rectangle((j, n_r - 1 - i), 1, 1,
                                   facecolor=str(g), edgecolor="black", lw=0.5))
            mark = {1.0: "●", 0.5: "◐", 0.0: "○"}[v]
            ax.text(j + 0.5, n_r - 1 - i + 0.5, mark, ha="center", va="center",
                    fontsize=8, color="white" if g < 0.5 else "black")
    ax.set_xlim(0, n_c)
    ax.set_ylim(0, n_r)
    ax.set_xticks(np.arange(n_c) + 0.5)
    ax.set_xticklabels(CONDS[:5] + ["结果\n（高可及性）"], fontsize=7.5,
                       rotation=32, ha="right", rotation_mode="anchor")
    ax.set_yticks(np.arange(n_r) + 0.5)
    ax.set_yticklabels(CASES[::-1], fontsize=7.5)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_linewidth(0.8)
    # 右侧一致性 / 覆盖度
    # 右侧一致性 / 覆盖度：表头放在轴外，避免与上框线打架
    ax.plot([n_c, n_c], [0, n_r], color="black", lw=0.8, clip_on=False)
    ax.text(n_c + 0.35, n_r + 0.06, "一致性", fontsize=7, va="bottom", ha="center",
            clip_on=False)
    ax.text(n_c + 1.05, n_r + 0.06, "覆盖度", fontsize=7, va="bottom", ha="center",
            clip_on=False)
    for i in range(n_r):
        ax.text(n_c + 0.35, n_r - 1 - i + 0.5, "{:.2f}".format(CONS[i]),
                fontsize=7, va="center", ha="center")
        ax.text(n_c + 1.05, n_r - 1 - i + 0.5, "{:.2f}".format(COV[i]),
                fontsize=7, va="center", ha="center")
    ax.set_xlim(0, n_c + 1.45)
    ax.set_ylim(0, n_r)
    fig.tight_layout()
    common.save(fig, "QCA组态热力图", colors=[common.C_BLACK])
    # 一致性阈值 0.80 的判定
    passed = sum(c >= 0.80 for c in CONS)
    print("一致性阈值 0.80：{}/{} 条组态通过".format(passed, len(CONS)))


if __name__ == "__main__":
    main()
