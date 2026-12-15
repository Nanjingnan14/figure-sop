# -*- coding: utf-8 -*-
"""流程 4：平行趋势 / 事件研究图。
输入：data/event.csv（相对年份、系数、标准误），首次运行按固定种子生成。
输出：out/事件研究图.png/.pdf（双栏 180 mm）
运行：python f4_event_study.py
"""
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
import common

K = list(range(-5, 6))            # 相对年份
TRUE = [0.02, -0.03, 0.01, 0.00, 0.00, 0.18, 0.26, 0.31, 0.35, 0.34, 0.33]
BASE = -1                          # 基准年


def get_data():
    p = os.path.join(common.DATA, "event.csv")
    if not os.path.exists(p):
        rng = np.random.default_rng(20261215)
        with open(p, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["k", "coef", "se"])
            for k, t in zip(K, TRUE):
                se = 0.055 + 0.004 * abs(k)
                coef = 0.0 if k == BASE else t + rng.normal(0, se * 0.45)
                w.writerow([k, round(coef, 4), round(se, 4)])
    with open(p, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    return ([int(r["k"]) for r in rows], np.array([float(r["coef"]) for r in rows]),
            np.array([float(r["se"]) for r in rows]))


def main():
    common.setup()
    k, b, se = get_data()
    fig, ax = plt.subplots(figsize=(7.09, 2.9))        # 180 mm 双栏
    ax.axhline(0, color=common.C_BLACK, lw=0.8, ls="-")
    ax.axvline(0, color=common.C_GRAY, lw=0.8, ls=(0, (5, 2)))
    ax.fill_between(k, b - 1.96 * se, b + 1.96 * se, color=common.C_BLUE,
                    alpha=0.18, lw=0)
    ax.plot(k, b - 1.96 * se, color=common.C_BLUE, lw=0.7, ls=(0, (3, 2)))
    ax.plot(k, b + 1.96 * se, color=common.C_BLUE, lw=0.7, ls=(0, (3, 2)))
    ax.plot(k, b, "-o", color=common.C_BLACK, mfc="white", mew=0.9, ms=4.2, lw=1.0)
    ax.annotate("政策实施", xy=(0, ax.get_ylim()[1] if False else max(b + 1.96 * se)),
                xytext=(0.4, max(b + 1.96 * se) * 0.92), fontsize=8, color=common.C_BLACK)
    ax.set_xlabel("政策实施相对年份（年）")
    ax.set_ylabel("政策效应估计值")
    ax.set_xticks(k)
    ax.spines[["top", "right"]].set_visible(False)
    ax.margins(x=0.02)
    fig.tight_layout()
    common.save(fig, "事件研究图", colors=[common.C_BLACK, common.C_BLUE])
    # 事前联合检验（手工 F 近似：Wald / q）
    pre = [(bb, ss) for kk, bb, ss in zip(k, b, se) if kk < BASE]
    wald = sum((bb / ss) ** 2 for bb, ss in pre) / len(pre)
    print("事前 {} 期联合检验近似 F = {:.3f}（自由度 {}）".format(len(pre), wald, len(pre)))


if __name__ == "__main__":
    main()
