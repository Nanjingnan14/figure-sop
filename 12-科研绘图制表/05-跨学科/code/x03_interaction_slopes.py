# -*- coding: utf-8 -*-
"""x03 管理学／心理学 · 调节效应交互图（高低两组斜率＋简单斜率检验）

所属学科：管理学、心理学（D2 族折线＋误差带扩建：调节变量 −1SD／均值／+1SD 三条预测线＋6 个取值点）
承担论证：调节的方向、强弱与交叉点；在调节变量低／均值／高三档上，x→y 的简单斜率是否显著（t、p）。
最小输入数据：data/x03_interaction_slopes.csv，列 kind,name,value,se,t,p
    kind=coef ：name=intercept／x／w／x_x_w，value 为回归系数（x、w 已标准化），se 为标准误。
    kind=slope：name=low／mean／high，value 为 w=−1SD／0／+1SD 处的简单斜率，se、t、p 为检验值；3 行。
    kind=desc ：name=sd_x／sd_w／mean_x／mean_w，value 为原始量表标准差与均值（仅作换算交代）。
    共 11 行（4＋3＋4）。
输出件名：renders/x03_interaction_slopes_zh.png|pdf、x03_interaction_slopes_en.png|pdf（单栏，90／80 mm，300 dpi）。
运行：python x03_interaction_slopes.py --lang zh|en（缺省 zh）。
"""
import argparse

import numpy as np
import matplotlib.pyplot as plt

import xcommon as X

STEM = "x03_interaction_slopes"
META = {
    "code": "x03", "discipline": "管理学、心理学", "template": "调节效应交互图（简单斜率）",
    "width_mm": {"en": 90, "zh": 80}, "height_mm": 88, "span": "单栏",
    "colors": [X.PAL[0], X.PAL[1], X.PAL[2]],
    "data": "data/x03_interaction_slopes.csv（自造 11 行）",
}


def fp(p):
    return "<.001" if p < 0.001 else ("%.3f" % p).lstrip("0")


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    rows = X.read_csv("x03_interaction_slopes.csv")
    coef, cstat, slopes, desc = {}, {}, {}, {}
    for r in rows:
        k, nm, v = r["kind"], r["name"], float(r["value"])
        if k == "coef":
            coef[nm] = v
            cstat[nm] = (float(r["se"]), float(r["t"]), float(r["p"]))
        elif k == "slope":
            slopes[nm] = (v, float(r["se"]), float(r["t"]), float(r["p"]))
        elif k == "desc":
            desc[nm] = v

    w_mm = META["width_mm"][lang]
    fig = plt.figure(figsize=(w_mm * X.MM, META["height_mm"] * X.MM))
    ax = fig.add_axes([0.155, 0.225, 0.815, 0.665])
    xs = np.linspace(-2, 2, 81)
    spec = [("low", -1.0, X.PAL[1], (0, (4, 2))), ("mean", 0.0, X.PAL[0], "-"),
            ("high", 1.0, X.PAL[2], (0, (5, 1.5, 1, 1.5)))]
    names = {"low": ("低（−1 SD）", "Low (−1 SD)"), "mean": ("均值", "Mean"),
             "high": ("高（+1 SD）", "High (+1 SD)")}
    for key, z, col, ls in spec:
        b_slope = coef["x"] + coef["x_x_w"] * z
        b0 = coef["intercept"] + coef["w"] * z
        ys = b0 + b_slope * xs
        ax.plot(xs, ys, color=col, ls=ls, lw=1.35, label=names[key][0 if zh else 1], zorder=3)
        xp = np.array([-1.0, 1.0])
        yp = b0 + b_slope * xp
        ax.plot(xp, yp, ls="none", marker="o", ms=4.0, mfc=col, mec="white", mew=0.6, zorder=4)

    ax.axvline(0.0, color=X.GRAY, lw=0.7, ls=(0, (1, 2.5)), zorder=1)
    ax.set_xlim(-2.08, 2.08)
    ax.set_ylim(1.95, 4.28)
    ax.set_xticks([-2, -1, 0, 1, 2])
    ax.set_yticks([2.0, 2.5, 3.0, 3.5, 4.0])
    ax.set_xlabel("工作自主性（标准化，SD）" if zh else "Job autonomy (standardised, SD)", labelpad=2)
    ax.set_ylabel("创新行为（标准化）" if zh else "Innovative behaviour (standardised)", labelpad=2)
    ax.tick_params(pad=2)
    ax.grid(axis="y", lw=0.4, color="#DDDDDD")
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)

    # 简单斜率检验注记（左上）
    fs_a = 7.0 if zh else 6.2
    lab = {"low": ("低（−1 SD）", "Low (−1 SD)"), "mean": ("均值", "Mean"),
           "high": ("高（+1 SD）", "High (+1 SD)")}
    tx = []
    tx.append(("简单斜率（x→y）" if zh else "Simple slopes (x -> y)"))
    for key, _, _, _ in spec:
        b, se, t, p = slopes[key]
        stem = ("%s：b = %.2f，t = %.2f，p < .001" if p < 0.001 else "%s：b = %.2f，t = %.2f，p = %s") if zh else ("%s: b = %.2f, t = %.2f, p < .001" if p < 0.001 else "%s: b = %.2f, t = %.2f, p = %s")
        pv = fp(p)
        tx.append((stem % (lab[key][0 if zh else 1], b, t)) if p < 0.001 else (stem % (lab[key][0 if zh else 1], b, t, pv)))
    ax.text(0.015, 0.975, "\n".join(tx), transform=ax.transAxes, ha="left", va="top",
            fontsize=fs_a, linespacing=1.45,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.92), zorder=6)

    leg = ax.legend(title="组织支持感（调节变量）" if zh else "Org. support (moderator)",
                    loc="lower right", fontsize=7.0 if zh else 6.4,
                    title_fontsize=7.0 if zh else 6.4, borderaxespad=0.3,
                    handlelength=1.8, labelspacing=0.25)
    leg._legend_box.align = "left"

    title = ("图 3  简单斜率图：调节变量的三个取值" if zh else
             "Figure 3  Simple slopes at low, mean and high moderator levels")
    fig.text(0.012, 0.972, title, fontsize=9.4 if zh else 8.2, fontweight="bold", va="top")

    se_i, t_i, p_i = cstat["x_x_w"]
    if zh:
        lines = [
            "注：交互项 b = %.2f，SE = %.3f，t = %.2f，%s；" % (coef["x_x_w"], se_i, t_i, ("p < .001" if p_i < 0.001 else "p = " + fp(p_i))),
            "w 取 −1SD／均值／+1SD，协变量取均值；点为 x = ±1 SD（6 点）；",
            "x、w 已标准化（原始 SD：%.2f／%.2f）；示例数据自造（11 行）。" % (desc["sd_x"], desc["sd_w"]),
        ]
        fs_foot, y0, step = 7.0, 0.115, 0.032
    else:
        lines = [
            "Note. Interaction b = %.2f, SE = %.3f, t = %.2f, %s;" % (coef["x_x_w"], se_i, t_i, ("p < .001" if p_i < 0.001 else "p = " + fp(p_i))),
            "w at -1 SD / mean / +1 SD; covariates at means; dots at x = +/-1 SD.",
            "x and w standardised (raw SD: %.2f, %.2f); synthetic data (11 rows)." % (desc["sd_x"], desc["sd_w"]),
        ]
        fs_foot, y0, step = 6.3, 0.112, 0.030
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
