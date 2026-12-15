# -*- coding: utf-8 -*-
"""x07 法学与政策研究 · 政策文本「主题—工具—时间」热力矩阵（4 主题×3 工具×3 时段＝36 格）

所属学科：法学与政策研究（D5 热力／P5 矩阵扩一维：主题×政策工具×时段三面并置）
承担论证：政策文本在哪些主题上使用哪类工具、工具组合随时间如何迁移（供给／需求／环境型的使用重心）。
最小输入数据：data/x07_policy_matrix.csv，列
    theme_zh,theme_en（主题，4 个）、tool_zh,tool_en（政策工具，3 个）、
    period_zh,period_en（时段，3 个）、clauses（条款数，格内数值与分箱依据）、docs（配套文件数，仅登记）。
    共 36 行（4 主题 × 3 工具 × 3 时段）。
输出件名：renders/x07_policy_matrix_zh.png|pdf、x07_policy_matrix_en.png|pdf（通栏，180／170 mm，300 dpi）。
运行：python x07_policy_matrix.py --lang zh|en（缺省 zh）。
"""
import argparse
from collections import OrderedDict

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.cm import ScalarMappable

import xcommon as X

STEM = "x07_policy_matrix"
META = {
    "code": "x07", "discipline": "法学与政策研究", "template": "政策文本「主题—工具—时间」热力矩阵",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 110, "span": "通栏",
    "colors": list(X.RAMP),
    "data": "data/x07_policy_matrix.csv（自造 36 行）",
}
BINS = [0, 5, 10, 15, 20, 1000]
BIN_LAB = ["<5", "5–9", "10–14", "15–19", "≥20"]
BIN_LAB_EN = ["<5", "5–9", "10–14", "15–19", "≥20"]


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    rows = X.read_csv("x07_policy_matrix.csv")
    themes, tools, periods = OrderedDict(), OrderedDict(), OrderedDict()
    cube = {}
    for r in rows:
        th = (r["theme_zh"], r["theme_en"])
        tl = (r["tool_zh"], r["tool_en"])
        pd_ = (r["period_zh"], r["period_en"])
        themes[th] = 1
        tools[tl] = 1
        periods[pd_] = 1
        cube[(th, tl, pd_)] = int(r["clauses"])
    tk = list(themes.keys())
    ok = list(tools.keys())
    pk = list(periods.keys())

    w_mm = META["width_mm"][lang]
    H = META["height_mm"]
    fig = plt.figure(figsize=(w_mm * X.MM, H * X.MM))
    cmap = ListedColormap(X.RAMP)
    norm = BoundaryNorm(BINS, cmap.N)

    x0, x1, gap = 0.142, 0.986, 0.034
    pw = (x1 - x0 - 2 * gap) / 3.0
    bottom, ph = 0.315, 0.505
    fs_cell = 7.8 if zh else 7.2
    for pi, pkv in enumerate(pk):
        mat = np.array([[cube[(tk[i], ok[j], pkv)] for j in range(len(ok))] for i in range(len(tk))])
        ax = fig.add_axes([x0 + pi * (pw + gap), bottom, pw, ph])
        ax.imshow(mat, cmap=cmap, norm=norm, aspect="auto", interpolation="nearest")
        ax.set_xticks(range(len(ok)))
        ax.set_xticklabels([o[0 if zh else 1] for o in ok], fontsize=7.4 if zh else 6.7)
        ax.set_yticks(range(len(tk)))
        if pi == 0:
            ax.set_yticklabels([t[0 if zh else 1] for t in tk], fontsize=7.6 if zh else 7.0)
        else:
            ax.set_yticklabels([])
        ax.set_xticks(np.arange(-0.5, len(ok), 1), minor=True)
        ax.set_yticks(np.arange(-0.5, len(tk), 1), minor=True)
        ax.grid(which="minor", color="white", lw=1.3)
        ax.tick_params(which="minor", length=0)
        ax.tick_params(which="major", length=0, pad=4)
        for sp in ax.spines.values():
            sp.set_color("#8C8C8C")
            sp.set_linewidth(0.6)
        for i in range(len(tk)):
            for j in range(len(ok)):
                v = int(mat[i, j])
                ax.text(j, i, str(v), ha="center", va="center", fontsize=fs_cell,
                        color=("white" if v >= 15 else X.PAL[0]), fontweight="bold" if v >= 20 else "normal")
        ax.set_title(pkv[0 if zh else 1], fontsize=8.6 if zh else 7.8, pad=6)

    title = ("图 7  政策文本的主题×工具×时段热力矩阵（条款数）"
             if zh else "Figure 7  Policy-text heatmap: theme x instrument x period (clause counts)")
    fig.text(0.012, 0.973, title, fontsize=10.5 if zh else 9.4, fontweight="bold", va="top")

    # 色阶条
    cax = fig.add_axes([0.142, 0.165, 0.43, 0.032])
    cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal",
                      ticks=[2.5, 7.5, 12.5, 17.5, 22.5], spacing="uniform")
    cb.ax.set_xticklabels(BIN_LAB if zh else BIN_LAB_EN, fontsize=7.0 if zh else 6.4)
    cb.outline.set_linewidth(0.6)
    cb.ax.tick_params(length=2, pad=2)
    fig.text(0.142, 0.208, "底色分箱（条款数）" if zh else "Shade bins (clause count)",
             fontsize=7.4 if zh else 6.8, va="bottom")

    if zh:
        lines = [
            "注：格内为条款数，底色五档按 <5／5–9／10–14／15–19／≥20 分箱（浅→深）；行＝主题 4、列＝工具 3、面板＝时段 3（36 格）；",
            "政策文本示例数据自造（36 行），非真实文件计数；docs 列为配套文件数，图未映射。",
        ]
        fs_foot, y0, step = 7.0, 0.108, 0.030
    else:
        lines = [
            "Note. Cells are clause counts, shaded in five bins: <5 / 5-9 / 10-14 / 15-19 / >=20; rows = 4 themes, "
            "columns = 3 instruments, panels = 3 periods (36 cells).",
            "Synthetic policy-text data (36 rows), not real document counts; the docs column is not mapped.",
        ]
        fs_foot, y0, step = 6.3, 0.104, 0.028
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
