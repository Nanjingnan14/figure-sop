# -*- coding: utf-8 -*-
"""流程 9：PPT 框架图（python-pptx），复用 03-绘图/templates.py 的 _no_style 去阴影做法。
输出：out/框架图_分析框架.pptx，另转 PDF/PNG 供核对。
运行：python f9_framework_pptx.py
"""
import os
import sys
import subprocess
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree
import common

TPL_DIR = os.path.abspath(os.path.join(common.HERE, "..", "..", "..", "03-绘图"))
sys.path.insert(0, TPL_DIR)
try:
    from templates import _no_style          # 直接复用模板库的函数
    REUSE = "import 03-绘图/templates.py"
except Exception:                            # 模板库被移动时退回本地同名实现
    def _no_style(sp):
        el = sp._element
        st = el.find(qn("p:style"))
        if st is not None:
            el.remove(st)
    REUSE = "本地同名实现"

W, H = 33.87, 19.05
BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x59, 0x59, 0x59)
LGRAY = RGBColor(0xE8, 0xE8, 0xE8)
FONT = "SimSun"
FS = {0: 20, 1: 16, 2: 13, 3: 11}
SOFFICE = r"F:\Tools\LibreOffice\program\soffice.exe"


def rect(s, x, y, w, h, text, level=2, fill=None, dash=False, bold=False):
    sp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(h))
    _no_style(sp)
    sp.line.width = Pt(0.9)
    sp.line.color.rgb = BLACK
    if dash:
        sp.line.dash_style = 4
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    sp.shadow.inherit = False
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.size = Pt(FS[level])
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = BLACK
    return sp


def label(s, x, y, w, h, text, level=3, color=None, bold=False):
    tb = s.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.shadow.inherit = False
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.size = Pt(FS[level])
    r.font.name = FONT
    r.font.color.rgb = color or BLACK
    r.font.bold = bold
    return tb


def arrow(s, x1, y1, x2, y2):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    _no_style(c)
    c.shadow.inherit = False
    c.line.width = Pt(1.0)
    c.line.color.rgb = BLACK
    ln = c.line._get_or_add_ln()
    te = etree.SubElement(ln, qn("a:tailEnd"))
    te.set("type", "triangle")
    te.set("w", "med")
    te.set("len", "med")
    return c


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Cm(W), Cm(H)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    label(s, 1.5, 0.7, 30.0, 1.0, "图 1  长期护理保险经办能力的分析框架", 0, bold=True)

    # 上带：制度环境
    rect(s, 1.5, 2.4, 30.87, 2.0, "", 2, dash=True)
    label(s, 1.8, 2.45, 8.0, 0.7, "制度环境", 3, GRAY)
    for i, t in enumerate(["筹资与统筹层次", "资格与失能评估", "服务包与定点"]):
        rect(s, 4.2 + i * 9.6, 3.0, 8.6, 1.1, t, 2)

    # 中间：经办过程
    rect(s, 1.5, 5.6, 30.87, 6.2, "", 2, dash=True)
    label(s, 1.8, 5.65, 8.0, 0.7, "经办过程", 3, GRAY)
    for i, t in enumerate(["基层受理能力", "数字平台与信息共享", "部门协同"]):
        x = 2.0 + i * 10.1
        rect(s, x, 6.4, 9.2, 1.5, t, 2)
        if i < 2:
            arrow(s, x + 9.2, 7.15, x + 10.1, 7.15)
    rect(s, 2.0, 8.6, 29.4, 1.4, "经办负担（时间成本 × 材料成本 × 心理成本）", 1, fill=LGRAY, bold=True)
    for i in range(3):
        arrow(s, 6.6 + i * 10.1, 7.9, 6.6 + i * 10.1, 8.6)

    # 下：结果
    for i, t in enumerate(["服务可及性", "制度信任"]):
        rect(s, 6.0 + i * 13.0, 13.6, 11.0, 1.5, t, 1)
    arrow(s, 17.8, 10.0, 11.5, 13.6)
    arrow(s, 17.8, 10.0, 24.5, 13.6)
    label(s, 1.5, 16.6, 30.87, 1.6,
          "读法：上带定规则，中段三项能力决定经办负担，负担再分岔到可及性与信任两个结果。"
          "框内只放短语，句子留给图注。", 3, GRAY)
    out = os.path.join(common.OUT, "框架图_分析框架.pptx")
    prs.save(out)
    return out


def verify(path):
    prs = Presentation(path)
    shapes = list(prs.slides[0].shapes)
    bad_style = sum(1 for sp in shapes if sp._element.find(qn("p:style")) is not None)
    bad_shadow = 0
    for sp in shapes:
        try:
            if sp.shadow.inherit:
                bad_shadow += 1
        except Exception:
            pass
    print("回读：{} 个形状，残留 p:style {} 个，阴影继承开 {} 个".format(
        len(shapes), bad_style, bad_shadow))


def main():
    print("_no_style 来源：", REUSE)
    path = build()
    print("写出", path, os.path.getsize(path), "字节")
    verify(path)
    r = subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf",
                        "--outdir", common.OUT, path],
                       capture_output=True, text=True, timeout=300)
    pdf = path.replace(".pptx", ".pdf")
    print("soffice 转换：", "成功" if os.path.exists(pdf) else "失败",
          ((r.stdout or "") + (r.stderr or "")).strip()[:80])
    if os.path.exists(pdf):
        import pymupdf
        d = pymupdf.open(pdf)
        pix = d[0].get_pixmap(dpi=150)
        png = os.path.join(common.OUT, "框架图_分析框架.png")
        pix.save(png)
        print("写出", png, pix.width, "×", pix.height)


if __name__ == "__main__":
    main()
