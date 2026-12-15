# -*- coding: utf-8 -*-
"""x04 教育学 · 效应量图（15 项研究、2 层、Cohen's d 点估计＋95% CI，按研究分层）

所属学科：教育学（D7 系数森林图扩参：横轴改为 Cohen's d、零线与 0.2／0.5／0.8 参照、层头与分层合并菱形）
承担论证：干预效果的大小与一致性，替代显著性叙述；层间（基础教育／高等教育）效应量是否同一量级。
最小输入数据：data/x04_effect_size_edu.csv，列
    study_zh,study_en（研究标签）、layer_zh,layer_en（分层标签，2 层）、
    n_treat,n_control（两组样本量，定点面积并展示）、d,ci_low,ci_high（Cohen's d 与 95% CI）。
    共 15 行（基础教育 8、高等教育 7）。
    合并 d 与 I² 由脚本按 DerSimonian–Laird 由 d 与 CI 反算（se = (hi − lo) / (2×1.96)）。
输出件名：renders/x04_effect_size_edu_zh.png|pdf、x04_effect_size_edu_en.png|pdf（通栏，180／170 mm，300 dpi）。
运行：python x04_effect_size_edu.py --lang zh|en（缺省 zh）。
"""
import argparse
import math
from collections import OrderedDict

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

import xcommon as X

STEM = "x04_effect_size_edu"
META = {
    "code": "x04", "discipline": "教育学", "template": "效应量图（Cohen's d，按研究分层）",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 150, "span": "通栏",
    "colors": [X.PAL[0], X.PAL[1], X.PAL[2]],
    "data": "data/x04_effect_size_edu.csv（自造 15 行）",
}
LCOL = [X.PAL[1], X.PAL[2]]


def gammaincc(a, x):
    if x <= 0:
        return 1.0
    if x < a + 1.0:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(300):
            ap += 1.0
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-12:
                break
        p = s * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, 1.0 - p)
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-12:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def fp(p):
    return "p < .001" if p < 0.001 else ("p = " + ("%.3f" % p).lstrip("0"))


def dl(vals, ses):
    w = np.array([1.0 / s ** 2 for s in ses])
    y = np.array(vals)
    k = len(y)
    fe = np.sum(w * y) / np.sum(w)
    Q = float(np.sum(w * (y - fe) ** 2))
    df = k - 1
    I2 = max(0.0, (Q - df) / Q) * 100 if Q > 0 else 0.0
    pQ = gammaincc(df / 2.0, Q / 2.0) if df > 0 else 1.0
    C = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    ws = 1.0 / (np.array(ses) ** 2 + tau2)
    mu = float(np.sum(ws * y) / np.sum(ws))
    se = float(math.sqrt(1.0 / np.sum(ws)))
    return dict(pool=mu, lo=mu - 1.96 * se, hi=mu + 1.96 * se,
                Q=Q, df=df, pQ=pQ, I2=I2)


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    data = X.read_csv("x04_effect_size_edu.csv")
    for r in data:
        r["n_treat"] = int(r["n_treat"])
        r["n_control"] = int(r["n_control"])
        for k in ("d", "ci_low", "ci_high"):
            r[k] = float(r[k])
        r["se"] = (r["ci_high"] - r["ci_low"]) / (2 * 1.96)
    layers = OrderedDict()
    for r in data:
        layers.setdefault((r["layer_zh"], r["layer_en"]), []).append(r)
    wsum = sum(1.0 / r["se"] ** 2 for r in data)
    for r in data:
        r["wpct"] = 100.0 / r["se"] ** 2 / wsum
    all_st = dl([r["d"] for r in data], [r["se"] for r in data])
    lay_st = OrderedDict((k, dl([r["d"] for r in rs], [r["se"] for r in rs])) for k, rs in layers.items())
    Qw = sum(v["Q"] for v in lay_st.values())
    dfw = sum(v["df"] for v in lay_st.values())
    Qb = all_st["Q"] - Qw
    dfb = len(layers) - 1
    pb = gammaincc(dfb / 2.0, Qb / 2.0)

    seq = [("header", None)]
    for li, ((k, rs), st) in enumerate(zip(layers.items(), lay_st.values())):
        seq.append(("subhead", (li, k, rs, st)))
        for r in rs:
            seq.append(("study", (li, r)))
        seq.append(("subtotal", (li, k, st)))
    seq.append(("overall", all_st))
    n = len(seq)

    w_mm = META["width_mm"][lang]
    fig = plt.figure(figsize=(w_mm * X.MM, META["height_mm"] * X.MM))
    ax = fig.add_axes([0.265, 0.190, 0.385, 0.715])
    ylo, yhi = -0.75, n - 0.25
    ax.set_ylim(ylo, yhi)
    ax.set_yticks([])
    lo_x, hi_x = -0.22, 1.04
    ax.set_xlim(lo_x, hi_x)
    ax.axvline(0.0, color=X.GRAY, lw=0.8, zorder=1)
    for b in (0.2, 0.5, 0.8):
        ax.axvline(b, color=X.GRAY, lw=0.6, ls=(0, (2, 2)), zorder=1)
    ax.axvline(all_st["pool"], color=X.PAL[1], lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.set_xticks([-0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xticklabels(["−0.2" if zh else "-0.2", "0", "0.2", "0.4", "0.6", "0.8", "1.0"])
    ax.set_xlabel("效应量 Cohen's d（95% CI）", labelpad=2) if zh else ax.set_xlabel("Effect size Cohen's d (95% CI)", labelpad=2)
    ax.tick_params(axis="x", pad=2)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    for b, t in zip((0.2, 0.5, 0.8), ("小", "中", "大") if zh else ("Small", "Medium", "Large")):
        ax.text(b, yhi - 0.12, t, ha="center", va="top", fontsize=7.0 if zh else 6.0, color=X.GRAY)

    ax_b, ax_h = 0.190, 0.715
    fs = 7.4 if zh else 7.0
    fs_head = 7.9 if zh else 7.4
    xn = 0.874 if zh else 0.860

    def fy(y):
        return ax_b + ax_h * (y - ylo) / (yhi - ylo)

    for i, (kind, payload) in enumerate(seq):
        y = n - 1 - i
        if kind == "header":
            fig.text(0.258, fy(y), "研究" if zh else "Study", ha="right", va="center",
                     fontsize=fs_head, fontweight="bold")
            fig.text(0.665, fy(y), "d [95% CI]", ha="left", va="center", fontsize=fs_head, fontweight="bold")
            fig.text(xn, fy(y), "n（干预／对照）" if zh else "n (treat/ctrl)", ha="left", va="center",
                     fontsize=7.1 if zh else fs_head, fontweight="bold")
        elif kind == "subhead":
            li, k, rs, st = payload
            fig.add_artist(Rectangle((0.012, fy(y) - 0.0115), 0.976, 0.023,
                                     transform=fig.transFigure, facecolor="#ECECEC",
                                     edgecolor="none", zorder=0))
            nm = k[0 if zh else 1]
            fig.text(0.258, fy(y), ("%s（k=%d）" if zh else "%s (k=%d)") % (nm, len(rs)),
                     ha="right", va="center", fontsize=fs_head, fontweight="bold")
            itxt = ("I² = %.1f%%，Q = %.2f（df = %d）" if zh else "I² = %.1f%%, Q = %.2f (df = %d)") % (
                st["I2"], st["Q"], st["df"])
            fig.text(0.665, fy(y), itxt, ha="left", va="center", fontsize=max(7.0, fs - 0.6) if zh else (fs - 0.6), color=X.GRAY)
        elif kind == "study":
            li, r = payload
            col = LCOL[li]
            ax.errorbar([r["d"]], [y], xerr=[[r["d"] - r["ci_low"]], [r["ci_high"] - r["d"]]],
                        fmt="o", ms=2.6 + 0.18 * r["wpct"], color=col, ecolor=col,
                        elinewidth=0.9, capsize=2.0, capthick=0.9, mfc=col, mec=col, zorder=3)
            fig.text(0.258, fy(y), r["study_zh" if zh else "study_en"], ha="right", va="center",
                     fontsize=fs, color=X.PAL[0])
            fig.text(0.665, fy(y), "%.2f [%.2f, %.2f]" % (r["d"], r["ci_low"], r["ci_high"]),
                     ha="left", va="center", fontsize=fs)
            fig.text(xn, fy(y), "%d／%d" % (r["n_treat"], r["n_control"]) if zh else "%d/%d" % (r["n_treat"], r["n_control"]),
                     ha="left", va="center", fontsize=fs)
        elif kind == "subtotal":
            li, k, st = payload
            col = LCOL[li]
            ax.add_patch(Polygon([[st["lo"], y], [st["pool"], y + 0.30],
                                  [st["hi"], y], [st["pool"], y - 0.30]],
                                 closed=True, facecolor=col, edgecolor=X.PAL[0], lw=0.7, zorder=4))
            fig.text(0.665, fy(y), "%.2f [%.2f, %.2f]" % (st["pool"], st["lo"], st["hi"]),
                     ha="left", va="center", fontsize=fs, fontweight="bold")
            fig.text(xn, fy(y), "—", ha="left", va="center", fontsize=fs)
        elif kind == "overall":
            st = payload
            ax.add_patch(Polygon([[st["lo"], y], [st["pool"], y + 0.33],
                                  [st["hi"], y], [st["pool"], y - 0.33]],
                                 closed=True, facecolor=X.PAL[0], edgecolor=X.PAL[0], lw=0.7, zorder=4))
            fig.text(0.258, fy(y), "总体（k=%d）" % len(data) if zh else "Overall (k=%d)" % len(data),
                     ha="right", va="center", fontsize=fs_head, fontweight="bold")
            fig.text(0.665, fy(y), "%.2f [%.2f, %.2f]" % (st["pool"], st["lo"], st["hi"]),
                     ha="left", va="center", fontsize=fs, fontweight="bold")
            nt = sum(r["n_treat"] for r in data)
            nc = sum(r["n_control"] for r in data)
            fig.text(xn, fy(y), "%d／%d" % (nt, nc) if zh else "%d/%d" % (nt, nc),
                     ha="left", va="center", fontsize=fs, fontweight="bold")

    title = ("图 4  效应量图：15 项研究的 Cohen's d 与 95% CI（按教育阶段分层）"
             if zh else "Figure 4  Effect-size plot: Cohen's d and 95% CIs of 15 studies by education level")
    fig.text(0.012, 0.972, title, fontsize=10.5 if zh else 9.4, fontweight="bold", va="top")

    if zh:
        lines = [
            "注：点为 Cohen's d，横线为 95% CI，点面积∝固定效应权重；菱形为 DL 随机效应合并值；"
            "实线为 0，虚线为 0.2／0.5／0.8 效应量参照。",
            "总体合并 d = %.2f [%.2f, %.2f]，I² = %.1f%%，Q = %.2f（df = %d，%s）；层间 Q = %.2f（df = %d，%s）。"
            % (all_st["pool"], all_st["lo"], all_st["hi"], all_st["I2"], all_st["Q"], all_st["df"],
               fp(all_st["pQ"]), Qb, dfb, fp(pb)),
            "基础教育 8 项、高等教育 7 项（15 行，示例数据自造）；d 与 95% CI 为输入，合并值与 I² 由输入算得。",
        ]
        fs_foot, y0, step = 7.0, 0.112, 0.031
    else:
        lines = [
            "Note. Dots = Cohen's d, whiskers = 95% CIs, area ∝ fixed-effect weight; diamonds = DL pooled d; "
            "solid line = 0, dashed = 0.2/0.5/0.8.",
            "Overall d = %.2f [%.2f, %.2f], I² = %.1f%%, Q = %.2f (df = %d, p %s); between-layer Q = %.2f "
            "(df = %d, %s)." % (all_st["pool"], all_st["lo"], all_st["hi"], all_st["I2"], all_st["Q"],
                                  all_st["df"], fp(all_st["pQ"]), Qb, dfb, fp(pb)),
            "8 basic-education and 7 higher-education studies (15 rows, synthetic data); d and CIs are inputs; "
            "pooled d and I² computed from them.",
        ]
        fs_foot, y0, step = 6.4, 0.110, 0.029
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
