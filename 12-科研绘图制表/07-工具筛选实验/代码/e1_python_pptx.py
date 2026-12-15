# -*- coding: utf-8 -*-
"""E1 框架图·python-pptx 复现（模板：HK-C-01 p054 图2-10，17.0×8.45 cm）"""
import os
import subprocess
import pymupdf
from lxml import etree
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "01-框架图", "python-pptx")
OUT = os.path.join(OUTDIR, "框架图")
W, H = 17.0, 8.45
BLUE = RGBColor(0x2E, 0x75, 0xB6)
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Cm(W), Cm(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])


def drop_style(shape):
    el = shape._element
    for st in el.findall(qn("p:style")):
        el.remove(st)


def rect(x, y, w, h, line_w=0.9):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(h))
    drop_style(sh)
    sh.fill.solid()
    sh.fill.fore_color.rgb = WHITE
    sh.line.color.rgb = BLACK
    sh.line.width = Pt(line_w)
    return sh


def box(x, y, w, h, text, size=8.5):
    sh = rect(x, y, w, h)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Cm(0.05)
    tf.margin_top = tf.margin_bottom = Cm(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = "Arial"
    r.font.size = Pt(size)
    r.font.color.rgb = BLACK
    return sh


def arrow(x1, y1, x2, y2):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    drop_style(c)
    c.line.color.rgb = BLUE
    c.line.width = Pt(0.9)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle"); tail.set("w", "sm"); tail.set("len", "sm")


# 外框
frame = rect(0.25, 0.25, 16.5, 7.95, line_w=1.1)
frame.fill.background()

box(1.50, 0.55, 2.50, 1.05, "Social Welfare\nDepartment")
box(13.20, 0.55, 2.30, 1.05, "Education\nBureau")
box(6.20, 1.95, 4.60, 1.35, "Joint Office for Kindergartens\nand Child Care Centres")
box(0.75, 4.35, 3.10, 1.25, "Standalone Child\nCare Centres")
box(5.80, 4.55, 4.90, 1.35, "Kindergarten-cum-Child\nCare Centres")
box(13.35, 4.35, 2.30, 1.05, "Kindergartens")

arrow(3.00, 1.60, 7.20, 1.95)
arrow(13.90, 1.60, 9.80, 1.95)
arrow(2.75, 1.60, 2.30, 4.35)
arrow(8.40, 3.30, 8.25, 4.55)
arrow(14.35, 1.60, 14.50, 4.35)

pptx = OUT + ".pptx"
prs.save(pptx)
subprocess.run([
    r"F:\Tools\LibreOffice\program\soffice.exe", "--headless",
    "-env:UserInstallation=file:///C:/Users/HP/AppData/Local/Temp/lo_e1_py",
    "--convert-to", "pdf", "--outdir", OUTDIR, pptx,
], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
doc = pymupdf.open(OUT + ".pdf")
doc[0].get_pixmap(dpi=300).save(OUT + ".png")
print("ok", OUT)
