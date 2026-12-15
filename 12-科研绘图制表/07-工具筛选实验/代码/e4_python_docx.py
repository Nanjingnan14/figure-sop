# -*- coding: utf-8 -*-
"""E4 三线表·python-docx 复现。模板：CN-04 p018 表9（回归结果，5 列 7 行）。
版式照原图：顶线 1.5 pt、表头下 1.0 pt、R² 上 1.0 pt、底线 1.5 pt，无竖线。"""
import os
import subprocess
import pymupdf
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "04-三线表", "python-docx")
OUT = os.path.join(OUTDIR, "三线表")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.5)
sec.top_margin = sec.bottom_margin = Cm(2.5)

HEAD = ["", "(1) OLS", "(2) OLS", "(3) OLS", "(4) OLS"]
SUB = ["", "收入差距\n感知指数", "社会保障\n满意度", "收入差距\n感知指数", "社会保障\n满意度"]
ROWS = [
    ["社会支出占\nGDP 百分比", "0.170***\n(0.019)", "2.874***\n(0.212)", "0.428***\n(0.018)", "7.085***\n(0.274)", None],
    ["控制变量", "否", "否", "是", "是", None],
    ["常数项", "0.383***\n(0.003)", "6.033***\n(0.037)", "0.139***\n(0.048)", "−10.954***\n(0.707)", 6],
    ["R²", "0.004", "0.005", "0.45", "0.09", None],
    ["N", "35 011", "35 011", "35 011", "35 011", 12],
]


def set_border(cell, edge, sz):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    el = OxmlElement("w:" + edge)
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")
    borders.append(el)


def fill(cell, text, align, size=9, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    for i, ln in enumerate(text.split("\n")):
        r = p.add_run(("\n" if i else "") + ln)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.bold = bold
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


tbl = doc.add_table(rows=7, cols=5)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.autofit = False
widths = [4.0, 2.9, 2.9, 2.9, 2.9]
for row in tbl.rows:
    for c, w in zip(row.cells, widths):
        c.width = Cm(w)
        c.vertical_alignment = 1  # center

for i, h in enumerate(HEAD):
    fill(tbl.cell(0, i), h, WD_ALIGN_PARAGRAPH.CENTER)
    set_border(tbl.cell(0, i), "top", 12)
for i, h in enumerate(SUB):
    fill(tbl.cell(1, i), h, WD_ALIGN_PARAGRAPH.CENTER)
    set_border(tbl.cell(1, i), "bottom", 8)
for r, row in enumerate(ROWS, start=2):
    for i in range(5):
        fill(tbl.cell(r, i), row[i], WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER)
        if row[5]:
            set_border(tbl.cell(r, i), "bottom", row[5])

note = doc.add_paragraph()
note.paragraph_format.space_before = Pt(6)
r = note.add_run("注：* ")
r.font.size = Pt(8.5); r.font.name = "Times New Roman"
for txt, it in [("p", True), ("<0.10，** ", False), ("p", True), ("<0.05，*** ", False), ("p", True), ("<0.01。", False)]:
    rr = note.add_run(txt)
    rr.font.size = Pt(8.5)
    rr.font.italic = it
    rr.font.name = "Times New Roman"
    rr._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

docx_path = OUT + ".docx"
doc.save(docx_path)
subprocess.run([
    r"F:\Tools\LibreOffice\program\soffice.exe", "--headless",
    "-env:UserInstallation=file:///C:/Users/HP/AppData/Local/Temp/lo_e4_py",
    "--convert-to", "pdf", "--outdir", OUTDIR, docx_path,
], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
doc_pdf = pymupdf.open(OUT + ".pdf")
doc_pdf[0].get_pixmap(dpi=300).save(OUT + ".png")
print("ok", OUT, "pages", doc_pdf.page_count)
