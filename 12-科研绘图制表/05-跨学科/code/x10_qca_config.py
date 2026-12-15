# -*- coding: utf-8 -*-
"""x10 管理学 · QCA 组态表转图（6 条件 × 4 组态＝24 格，实心／空心两档符号＋核心／边缘大小；PPTX）

所属学科：管理学（P5 类型学矩阵建格内符号变体：B9 真值表／组态表的图形化）
承担论证：哪些条件组合构成充分组态、核心条件与边缘条件各是什么，以及各解的一致性、原始／唯一覆盖度与案例数。
最小输入数据：data/x10_qca_config.csv，列
    row_type（condition／fit／solution）、condition_zh,condition_en（条件名或指标名／解指标名）、
    config（组态编号 C1–C4）、presence（1＝存在／0＝缺失，仅 condition 行用）、
    role（core／peripheral，核心或边缘条件，仅 condition 行用）、value（fit／solution 行的数值）。
    共 42 行＝条件 6×4＝24 行＋拟合 4 指标×4 组态＝16 行＋解指标 2 行。
输出件名：renders/x10_qca_config_zh.pptx|pdf|png、x10_qca_config_en.pptx|pdf|png（PPTX，180／170 mm，PNG 300 dpi）。
复用：03-模板复现/code/struct_templates.py 的 rect（shape=ellipse 作格内符号）／label／line 与 _no_style；FS 阶梯重标定。
运行：python x10_qca_config.py --lang zh|en（缺省 zh）。
"""
import argparse
import os
import sys
from collections import OrderedDict

from pptx import Presentation
from pptx.util import Cm
from pptx.enum.text import PP_ALIGN

import xcommon as X

sys.path.insert(0, os.path.abspath(os.path.join(X.HERE, "..", "..", "03-模板复现", "code")))
import struct_templates as st  # noqa: E402

STEM = "x10_qca_config"
META = {
    "code": "x10", "discipline": "管理学", "template": "QCA 组态图（实心／空心符号矩阵）",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 130, "span": "通栏",
    "colors": ["#000000", "#D9D9D9", "#FFFFFF"],
    "data": "data/x10_qca_config.csv（自造 42 行）",
}
LADDER = {
    "zh": {0: 11.0, 1: 10.0, 2: 9.0, 3: 8.5, 4: 7.5},
    "en": {0: 10.6, 1: 9.6, 2: 8.6, 3: 8.0, 4: 7.0},
}


def resolve_pptx_font(lang):
    if lang == "zh":
        if os.path.exists(r"C:\Windows\Fonts\msyh.ttc"):
            return "Microsoft YaHei", "zh 字体命中：Microsoft YaHei"
        if os.path.exists(r"C:\Windows\Fonts\simsun.ttc"):
            return "SimSun", "zh msyh.ttc 缺，换 SimSun"
        return "DejaVu Sans", "zh 缺 msyh/simsun，回退 DejaVu Sans"
    if os.path.exists(r"C:\Windows\Fonts\arial.ttf"):
        return "Arial", "en 字体命中：Arial"
    return "DejaVu Sans", "en 缺 Arial，回退 DejaVu Sans"


def build(lang):
    zh = lang == "zh"
    font, note = resolve_pptx_font(lang)
    st.LANG = lang
    st.PARAMS[lang]["font"] = font
    st.FS = dict(LADDER[lang])
    st.GEO.clear()

    rows = X.read_csv("x10_qca_config.csv")
    conds = OrderedDict()
    configs = OrderedDict()
    cells = {}
    fit = {}
    fitnames = OrderedDict()
    sol = {}
    for r in rows:
        k = r["row_type"]
        if k == "condition":
            ck = (r["condition_zh"], r["condition_en"])
            cd = r["config"]
            conds[ck] = 1
            configs[cd] = 1
            cells[(ck, cd)] = (int(r["presence"]), r["role"])
        elif k == "fit":
            mk = (r["condition_zh"], r["condition_en"])
            fitnames[mk] = 1
            fit[(mk, r["config"])] = float(r["value"])
        elif k == "solution":
            sol[r["condition_zh"]] = float(r["value"])
    cks = list(conds.keys())
    cgs = list(configs.keys())
    mks = list(fitnames.keys())

    Wcm = META["width_mm"][lang] / 10.0
    Hcm = META["height_mm"] / 10.0
    prs = Presentation()
    prs.slide_width = Cm(Wcm)
    prs.slide_height = Cm(Hcm)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    m, label_w, gap = 0.45, 3.35, 0.12
    x0 = m + label_w + 0.22
    col_w = (Wcm - x0 - 0.35 - 3 * gap) / 4.0
    xc = [x0 + i * (col_w + gap) for i in range(4)]
    cxs = [x + col_w / 2.0 for x in xc]

    title = ("图 10  QCA 组态图：6 条件×4 组态（实心＝存在，空心＝缺失；大＝核心，小＝边缘）"
             if zh else
             "Figure 10  QCA configuration chart: 6 conditions x 4 configurations")
    st.label(slide, m, 0.28, Wcm - 2 * m, 0.66, title, 0, bold=True)

    # 表头
    y_head, h_head = 1.55, 0.56
    st.label(slide, m, y_head, label_w, h_head, "条件" if zh else "Condition", 2, bold=True)
    for j, cd in enumerate(cgs):
        st.rect(slide, xc[j], y_head, col_w, h_head,
                "组态 %s" % cd if zh else "Config. %s" % cd, 2, fill="LGRAY", bold=True, gid="HEAD")

    # 条件行与格内符号
    y0, row_h, row_gap = 2.28, 0.74, 0.10
    for i, ck in enumerate(cks):
        yi = y0 + i * (row_h + row_gap)
        st.rect(slide, m, yi, label_w, row_h, ck[0 if zh else 1], 3, gid="COND")
        for j, cd in enumerate(cgs):
            pre, role = cells[(ck, cd)]
            size = 0.44 if role == "core" else 0.26
            cx = cxs[j]
            cy = yi + row_h / 2.0
            fill = st.BLACK if pre == 1 else None
            st.rect(slide, cx - size / 2, cy - size / 2, size, size, "", 4, shape="ellipse",
                    fill=fill, lw=1.0, gid="SYM")

    y_cond_bot = y0 + len(cks) * (row_h + row_gap) - row_gap

    # 图例：2 档填充 × 2 档大小
    y_leg = y_cond_bot + 0.20
    lh = 0.42
    items = [("存在·核心" if zh else "Present, core", 1, 0.44),
             ("存在·边缘" if zh else "Present, peripheral", 1, 0.28),
             ("缺失·核心" if zh else "Absent, core", 0, 0.44),
             ("缺失·边缘" if zh else "Absent, peripheral", 0, 0.28)]
    xs_leg = [m, m + 4.15, m + 8.30, m + 12.45]
    for (txt, pre, s), xl in zip(items, xs_leg):
        cy = y_leg + lh / 2.0
        st.rect(slide, xl, cy - s / 2, s, s, "", 4, shape="ellipse",
                fill=(st.BLACK if pre == 1 else None), lw=1.0, gid="LEG")
        st.label(slide, xl + 0.62, y_leg, 3.35, lh, txt, 4, align=PP_ALIGN.LEFT)

    # 拟合表（4 指标 × 4 组态）
    y_top_rule = y_leg + lh + 0.22
    st.line(slide, m, y_top_rule, Wcm - 0.35, y_top_rule, arrow=False, lw=1.1)
    y_tab = y_top_rule + 0.08
    th = 0.56
    for j, cd in enumerate(cgs):
        st.label(slide, xc[j], y_tab, col_w, th, cd, 3, align=PP_ALIGN.CENTER, bold=True)
    st.label(slide, m, y_tab, label_w, th, "指标" if zh else "Indicator", 3, bold=True)
    for ri, mk in enumerate(mks):
        yi = y_tab + (ri + 1) * th
        st.label(slide, m, yi, label_w, th, mk[0 if zh else 1], 3)
        for j, cd in enumerate(cgs):
            v = fit[(mk, cd)]
            txt = "%d" % int(round(v)) if mk[0] == "案例数" else "%.2f" % v
            st.label(slide, xc[j], yi, col_w, th, txt, 3, align=PP_ALIGN.CENTER)
    y_bot_rule = y_tab + (len(mks) + 1) * th + 0.02
    st.line(slide, m, y_bot_rule, Wcm - 0.35, y_bot_rule, arrow=False, lw=0.8)

    # 解指标
    sc = sol.get("解的一致性", 0.0)
    sco = sol.get("解的总覆盖度", 0.0)
    y_sol = y_bot_rule + 0.10
    sol_txt = ("解的总体一致性 = %.3f；总体覆盖度 = %.3f。" % (sc, sco) if zh else
               "Solution consistency = %.3f; solution coverage = %.3f." % (sc, sco))
    st.label(slide, m, y_sol, Wcm - 2 * m, 0.42, sol_txt, 2, bold=True)

    # 脚注
    if zh:
        notes = [
            "读法：列＝组态 C1—C4，行＝6 个条件；实心＝存在，空心＝缺失；大＝核心，小＝边缘；",
            "表为一致性／原始覆盖度／唯一覆盖度／案例数；示例数据自造（42 行），未附真值表。",
        ]
    else:
        notes = [
            "Read: columns = configurations C1-C4, rows = 6 conditions; filled = present, hollow = absent; "
            "large = core, small = peripheral;",
            "table = consistency / raw coverage / unique coverage / N cases; synthetic data (42 rows), no truth table.",
        ]
    for i, ln in enumerate(notes):
        st.label(slide, m, y_sol + 0.48 + i * 0.40, Wcm - 2 * m, 0.36, ln, 4)

    base = "%s_%s" % (STEM, lang)
    pptx = os.path.join(X.RENDERS, base + ".pptx")
    prs.save(pptx)
    pdf, png = X.convert_pptx(pptx, dpi=300)
    meta = dict(META)
    meta["font_note"] = note
    X.register(STEM, lang, meta, [base + ".pptx", base + ".pdf", base + ".png"])
    print("写出", base + ".pptx / .pdf / .png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = ap.parse_args()
    build(args.lang)


if __name__ == "__main__":
    main()
