# -*- coding: utf-8 -*-
"""x08 人口学 · 人口金字塔（2 年份×18 年龄组×2 性别）＋ Lexis 示意（年龄—时期网格，5 条队列线）

所属学科：人口学（D2 单向条改双向金字塔＋新增年龄—时期 Lexis 几何示意）
承担论证：年龄×性别的存量结构（2010 与 2020 两期对比）；Lexis 网格交代年龄、时期与出生队列三者的几何关系。
最小输入数据：data/x08_population_pyramid.csv，列
    year（年份 2010／2020，2 个）、sex（male／female）、age_group（用户界面标签 18 组：0–4…85+）、
    age_low（起始年龄，用于排序）、population_thousands（该年龄组该性别人口，千人）。
    共 72 行（2 年 × 2 性别 × 18 年龄组）；示例数据自造。
    Lexis 面板为几何示意：年龄 0—80、时期 2000—2050（10 个 5 年格）、队列线 5 条（2000—2020 每 5 年出生），
    常量写在代码内，不引死亡或暴露数据。
输出件名：renders/x08_population_lexis_zh.png|pdf、x08_population_lexis_en.png|pdf（通栏，180／170 mm，300 dpi）。
运行：python x08_population_lexis.py --lang zh|en（缺省 zh）。
"""
import argparse
from collections import OrderedDict

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Patch

import xcommon as X

STEM = "x08_population_lexis"
META = {
    "code": "x08", "discipline": "人口学", "template": "人口金字塔＋Lexis 示意",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 168, "span": "通栏",
    "colors": [X.PAL[1], X.PAL[2], "#D9D9D9"],
    "data": "data/x08_population_pyramid.csv（自造 72 行）",
}


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    rows = X.read_csv("x08_population_pyramid.csv")
    ages = OrderedDict()
    for r in rows:
        ages[r["age_group"]] = float(r["age_low"])
    age_list = [k for k, _ in sorted(ages.items(), key=lambda kv: kv[1])]
    pop = {}
    for r in rows:
        pop[(int(r["year"]), r["sex"], r["age_group"])] = float(r["population_thousands"])
    years = sorted({int(r["year"]) for r in rows})

    w_mm = META["width_mm"][lang]
    H = META["height_mm"]
    fig = plt.figure(figsize=(w_mm * X.MM, H * X.MM))

    title = ("图 8  人口金字塔（2010／2020）与 Lexis 示意（年龄—时期网格）"
             if zh else "Figure 8  Population pyramids (2010/2020) and Lexis schematic (age-period grid)")
    fig.text(0.012, 0.975, title, fontsize=10.2 if zh else 9.0, fontweight="bold", va="top")

    xmax = max(v for v in pop.values()) * 1.12
    fs_ytick = 7.0 if zh else 6.3
    fs_title = 8.6 if zh else 7.8
    axes_pos = {"left": [0.112, 0.625, 0.37, 0.295], "right": [0.575, 0.625, 0.385, 0.295]}
    y = np.arange(len(age_list))
    for pi, (yr, pos) in enumerate(zip(years, [axes_pos["left"], axes_pos["right"]])):
        ax = fig.add_axes(pos)
        male = [pop[(yr, "male", a)] for a in age_list]
        female = [pop[(yr, "female", a)] for a in age_list]
        ax.barh(y, [-v for v in male], height=0.78, color=X.PAL[1], edgecolor="none", zorder=2)
        ax.barh(y, female, height=0.78, color=X.PAL[2], edgecolor="none", zorder=2)
        ax.axvline(0, color=X.PAL[0], lw=0.6, zorder=3)
        ax.set_xlim(-xmax, xmax)
        ax.set_ylim(-0.7, len(age_list) - 0.3)
        ax.set_yticks(y)
        if pi == 0:
            ax.set_yticklabels(age_list, fontsize=fs_ytick)
        else:
            ax.set_yticklabels([])
        ax.tick_params(axis="y", length=0, width=0)
        step = 2000 if xmax >= 4000 else 1000
        ticks = np.arange(-int(xmax // step) * step, int(xmax // step) * step + 1, step)
        ax.set_xticks(ticks)
        ax.set_xticklabels([("%d" % abs(t)) for t in ticks], fontsize=7.0 if zh else 6.3)
        ax.set_xlabel("人口（千人）" if zh else "Population (thousands)", labelpad=2)
        ax.set_title(("(%s) %d 年" if zh else "(%s) %d") % ("ab"[pi], yr), loc="left",
                     fontsize=fs_title, pad=4)
        ax.tick_params(axis="y", pad=2, length=0)
        ax.tick_params(axis="x", pad=1.5, length=2.5)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color(X.PAL[0])
        ax.spines["bottom"].set_linewidth(0.7)
        if pi == 0:
            handles = [Patch(facecolor=X.PAL[1], edgecolor="none", label="男" if zh else "Male"),
                       Patch(facecolor=X.PAL[2], edgecolor="none", label="女" if zh else "Female")]
            fig.legend(handles=handles, loc="center", bbox_to_anchor=(0.865, 0.943), ncol=2,
                       fontsize=7.4 if zh else 6.8, handlelength=1.1, columnspacing=1.2)

    # Lexis 示意：年龄 × 时期 网格，斜线为出生队列
    axl = fig.add_axes([0.112, 0.145, 0.848, 0.335])
    p0, p1, a0, a1 = 2000, 2050, 0, 80
    for p in range(p0, p1 + 1, 5):
        axl.plot([p, p], [a0, a1], color="#D9D9D9", lw=0.55, zorder=1)
    for a in range(a0, a1 + 1, 5):
        axl.plot([p0, p1], [a, a], color="#D9D9D9", lw=0.55, zorder=1)
    cohorts = [2000, 2005, 2010, 2015, 2020]
    for b in cohorts:
        xe = min(p1, b + a1)
        axl.plot([b, xe], [0, xe - b], color=X.PAL[1], lw=1.45, zorder=3)
        axl.text(b + 0.6, 2.6, "%d" % b, fontsize=7.0 if zh else 6.2, color=X.PAL[1],
                 ha="left", va="bottom", zorder=4,
                 bbox=dict(facecolor="white", edgecolor="none", pad=0.2, alpha=0.85))
    axl.text(0.985, 0.925, "对角线＝出生队列（每 5 年一条）" if zh else "Diagonals = birth cohorts (every 5 years)",
             transform=axl.transAxes, ha="right", va="top", fontsize=7.2 if zh else 6.4, color=X.PAL[0],
             bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.9))
    axl.set_xlim(p0, p1)
    axl.set_ylim(a0, a1)
    axl.set_xticks([2000, 2010, 2020, 2030, 2040, 2050])
    axl.set_yticks([0, 10, 20, 30, 40, 50, 60, 70, 80])
    axl.tick_params(labelsize=7.0 if zh else 6.3, length=2.5, pad=2)
    axl.set_xlabel("时期（年）" if zh else "Period (year)", labelpad=2)
    axl.set_ylabel("年龄（岁）" if zh else "Age (years)", labelpad=2)
    for sp in ("top", "right"):
        axl.spines[sp].set_visible(False)
    axl.set_title("（c）Lexis 示意：年龄—时期网格与出生队列对角线（几何示意，不含真实死亡或暴露数据）"
                  if zh else "(c) Lexis schematic: age-period grid and birth-cohort diagonals (geometry only, no real death or exposure data)",
                  loc="left", fontsize=fs_title if zh else 7.2, pad=4)

    if zh:
        lines = [
            "注：上两图为分年龄、分性别人口（千人），18 年龄组 × 2 性别 × 2 年份＝72 行，示例数据自造；",
            "下图 Lexis 为年龄 0—80、时期 2000—2050（10 个 5 年格）的几何示意，粗斜线为 5 条出生队列，非真实观测。",
        ]
        fs_foot, y0, step = 7.0, 0.082, 0.030
    else:
        lines = [
            "Note. Top: population by age and sex (thousands), 18 age groups x 2 sexes x 2 years = 72 rows, synthetic data;",
            "bottom: Lexis schematic, ages 0-80, periods 2000-2050 (10 five-year cells), 5 birth-cohort diagonals; no real deaths or exposures.",
        ]
        fs_foot, y0, step = 6.3, 0.078, 0.028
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
