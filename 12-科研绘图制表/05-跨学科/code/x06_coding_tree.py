# -*- coding: utf-8 -*-
"""x06 人类学与质性研究 · 编码树（一级 5、二级 14、三级 30、引语叶 30；括号＋缩进、无箭头；PPTX）

所属学科：人类学与质性研究（T09 树状分解扩叶位：30 个三级叶挂引语与编码员一致性 κ）
承担论证：从材料到概念的归纳路径——一级范畴如何分为二级、落到哪些三级码，每个三级码由哪条引语与何等级信度支撑。
最小输入数据：data/x06_coding_tree.csv，列
    L1_zh,L1_en（一级范畴）、L2_zh,L2_en（二级类目）、L3_zh,L3_en（三级码）、
    quote_id（引语编号 Q01–Q30）、quote_zh,quote_en（引语短句）、kappa（两编码员 Cohen's κ）。
    共 30 行（每行＝1 个三级码＋1 条引语叶）；5 个 L1、14 个 L2 由前两列分组去重得到。
输出件名：renders/x06_coding_tree_zh.pptx|pdf|png、x06_coding_tree_en.pptx|pdf|png（PPTX，180／170 mm，PNG 300 dpi）。
复用：03-模板复现/code/struct_templates.py 的 rect／label／line 原语与 _no_style，FS 阶梯按 180／170 mm 重标定。
运行：python x06_coding_tree.py --lang zh|en（缺省 zh）。
"""
import argparse
import csv
import os
import sys
from collections import OrderedDict

from pptx import Presentation
from pptx.util import Cm
from pptx.enum.text import PP_ALIGN

import xcommon as X

sys.path.insert(0, os.path.abspath(os.path.join(X.HERE, "..", "..", "03-模板复现", "code")))
import struct_templates as st  # noqa: E402

STEM = "x06_coding_tree"
META = {
    "code": "x06", "discipline": "人类学与质性研究", "template": "编码树（三级范畴＋引语叶）",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 130, "span": "通栏",
    "colors": ["#000000", "#D9D9D9", "#FFFFFF"],
    "data": "data/x06_coding_tree.csv（自造 30 行）",
}
LADDER = {
    "zh": {0: 12.0, 1: 10.5, 2: 9.5, 3: 8.5, 4: 7.5},
    "en": {0: 11.5, 1: 10.0, 2: 9.0, 3: 8.0, 4: 7.0},
}


def resolve_pptx_font(lang):
    """确认字体文件后再写入 PPTX 字体名。"""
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

    rows = X.read_csv("x06_coding_tree.csv")
    tree = OrderedDict()
    for r in rows:
        l1 = (r["L1_zh"], r["L1_en"])
        l2 = (r["L2_zh"], r["L2_en"])
        tree.setdefault(l1, OrderedDict()).setdefault(l2, []).append(r)

    Wcm = META["width_mm"][lang] / 10.0
    Hcm = META["height_mm"] / 10.0
    prs = Presentation()
    prs.slide_width = Cm(Wcm)
    prs.slide_height = Cm(Hcm)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    m, gap = 0.45, 0.18
    col_w = (Wcm - 2 * m - 4 * gap) / 5.0
    y_title, h_title = 0.30, 0.72
    y_l1, h_l1 = 1.14, 0.62
    l2_h, leaf_h, blk_gap = 0.42, 1.08, 0.10
    y_start = 2.06

    title = ("图 6  编码树：5 个一级、14 个二级、30 个三级码，叶挂引语（括号＋缩进）"
             if zh else
             "Figure 6  Coding tree: 5 - 14 - 30 codes, quote leaves, brackets and indentation")
    st.label(slide, m, y_title, Wcm - 2 * m, h_title, title, 0, bold=True)

    for c, (l1, l2s) in enumerate(tree.items()):
        x = m + c * (col_w + gap)
        cx = x + col_w / 2.0
        nm1 = l1[0 if zh else 1]
        st.rect(slide, x, y_l1, col_w, h_l1, nm1, 1, fill="LGRAY", bold=True, gid="L1")
        # 一级→二级 干支括号（无箭头）
        blocks = []
        cur = y_start
        for l2, leaves in l2s.items():
            blocks.append((l2, leaves, cur))
            cur += l2_h + len(leaves) * leaf_h + blk_gap
        y_last_bottom = cur - blk_gap
        trunk_x = x + 0.13
        st.line(slide, trunk_x, y_l1 + h_l1, trunk_x, y_last_bottom, arrow=False, lw=0.75)
        for l2, leaves, y0 in blocks:
            # 干支短横到二级标签
            st.line(slide, trunk_x, y0 + l2_h / 2.0, x + 0.22, y0 + l2_h / 2.0,
                    arrow=False, lw=0.75)
            nm2 = l2[0 if zh else 1]
            st.label(slide, x + 0.25, y0, col_w - 0.32, l2_h, nm2, 2, bold=True)
            # 二级→三级 引语括号
            leaf_x = x + 0.29
            y_leaf_top = y0 + l2_h
            y_leaf_bot = y_leaf_top + len(leaves) * leaf_h
            st.line(slide, leaf_x, y_leaf_top, leaf_x, y_leaf_bot, arrow=False, lw=0.6)
            for i, r in enumerate(leaves):
                yi = y_leaf_top + i * leaf_h
                st.line(slide, leaf_x, yi + 0.20, x + 0.40, yi + 0.20, arrow=False, lw=0.6)
                l3 = r["L3_zh" if zh else "L3_en"]
                st.label(slide, x + 0.41, yi + 0.02, col_w - 1.42, 0.36, l3, 3)
                st.label(slide, x + col_w - 1.02, yi + 0.02, 0.98, 0.36,
                         "κ=%.2f" % float(r["kappa"]), 4, align=PP_ALIGN.RIGHT)
                qt = "%s “%s”" % (r["quote_id"], r["quote_zh" if zh else "quote_en"])
                st.label(slide, x + 0.41, yi + 0.42, col_w - 0.46, 0.38, qt, 4)

    if zh:
        notes = [
            "读法：一级 5 → 二级 14 → 三级 30，每个三级码挂 1 条引语与两编码员 Cohen's κ；",
            "细线为括号、无箭头，缩进表层级；示例数据自造（30 行），非真实访谈。",
        ]
        fs_n = 7.5
    else:
        notes = [
            "Read: 5 -> 14 -> 30 codes; each third-order code carries one quote and two-coder Cohen's kappa;",
            "thin lines are brackets, no arrowheads; indentation shows level; synthetic illustration (30 rows).",
        ]
        fs_n = 7.0
    for i, ln in enumerate(notes):
        st.label(slide, m, 11.35 + i * 0.46, Wcm - 2 * m, 0.40, ln, 4)
    # 脚注字号按 lang 阶梯 4 档（已在 LADDER 中），覆盖为显式 Pt 以对齐设置
    # 说明：上两行 level=4 已取 LADDER[lang][4]，此处不再改字号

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
