# -*- coding: utf-8 -*-
"""流程 1：三线表 → Word（.docx），不依赖 python-docx。

本机未装 python-docx，这里直接写 OOXML 包（zip），Word/WPS/LibreOffice 均可打开。
线宽按中文期刊惯例：顶线、底线 1.5 磅（w:sz=12），栏目线 0.75 磅（w:sz=6），无竖线。
运行：python f1_three_line_docx.py
"""
import os
import zipfile
import csv
import common

TITLE = "表 1  主要变量的描述统计与相关矩阵（N = 468）"
NOTE = "注：* p < 0.05，** p < 0.01，*** p < 0.001；对角线为 1，下三角为 Pearson 相关系数。"

HEAD = ["变量", "M", "SD", "1", "2", "3", "4"]
ROWS = [
    ["1 政策知晓度", "3.42", "0.78", "1", "", "", ""],
    ["2 服务可及性", "3.05", "0.91", "0.46***", "1", "", ""],
    ["3 经办负担", "2.78", "0.84", "-0.31***", "-0.38***", "1", ""],
    ["4 制度信任", "3.61", "0.73", "0.42***", "0.35***", "-0.44***", "1"],
]
COLS_W = [2100, 700, 700, 1100, 1100, 1100, 1100]

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')


def run(text, bold=False, sz=18):
    # XML 转义：注里的 "p < 0.05" 含小于号，不转义会让整份 docx 打不开
    text = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    rpr = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
           'w:eastAsia="宋体"/>{}{}<w:sz w:val="{}"/><w:szCs w:val="{}"/></w:rPr>'
           ).format("<w:b/>" if bold else "", "", sz, sz)
    return '<w:r>{}<w:t xml:space="preserve">{}</w:t></w:r>'.format(rpr, text)


def para(text, bold=False, align="center", sz=18, before=0, after=0):
    return ('<w:p><w:pPr><w:spacing w:before="{}" w:after="{}" w:line="240" '
            'w:lineRule="auto"/><w:jc w:val="{}"/></w:pPr>{}</w:p>'
            ).format(before, after, align, run(text, bold, sz))


def cell(text, w, top=None, bottom=None, bold=False, align="center"):
    b = "<w:tcBorders>"
    b += '<w:top w:val="{}" w:sz="{}" w:space="0" w:color="000000"/>'.format(*top) if top else '<w:top w:val="nil"/>'
    b += '<w:bottom w:val="{}" w:sz="{}" w:space="0" w:color="000000"/>'.format(*bottom) if bottom else '<w:bottom w:val="nil"/>'
    b += '<w:left w:val="nil"/><w:right w:val="nil"/></w:tcBorders>'
    return ('<w:tc><w:tcPr><w:tcW w:w="{}" w:type="dxa"/>{}</w:tcPr>'
            '<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="{}"/></w:pPr>{}</w:p></w:tc>'
            ).format(w, b, align, run(text, bold))


def build_table():
    THICK = ("single", 12)   # 1.5 磅
    THIN = ("single", 6)     # 0.75 磅
    x = ['<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
         '<w:tblBorders>'
         '<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/>'
         '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
         '<w:tblLayout w:type="fixed"/>'
         '<w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>'
         '<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
         'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/>'
         '</w:tblPr><w:tblGrid>']
    x += ['<w:gridCol w:w="{}"/>'.format(w) for w in COLS_W]
    x.append("</w:tblGrid>")
    # 表头：顶线粗 + 栏目线细
    x.append("<w:tr>")
    for i, h in enumerate(HEAD):
        x.append(cell(h, COLS_W[i], top=THICK, bottom=THIN, bold=True,
                      align="left" if i == 0 else "center"))
    x.append("</w:tr>")
    # 表身
    for r, row in enumerate(ROWS):
        last = (r == len(ROWS) - 1)
        x.append("<w:tr>")
        for i, v in enumerate(row):
            x.append(cell(v, COLS_W[i], bottom=THICK if last else None,
                          align="left" if i == 0 else "center"))
        x.append("</w:tr>")
    x.append("</w:tbl>")
    return "".join(x)


DOC = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
       '<w:document {}><w:body>{}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
       '<w:pgMar w:top="1440" w:right="1247" w:bottom="1440" w:left="1247" '
       'w:header="851" w:footer="992" w:gutter="0"/></w:sectPr></w:body></w:document>'
       ).format(NS, para(TITLE, bold=True, sz=21, after=120) + build_table()
                + para(NOTE, align="left", sz=16, before=80))

STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<w:styles {}><w:docDefaults><w:rPrDefault><w:rPr>'
          '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="宋体"/>'
          '<w:sz w:val="18"/></w:rPr></w:rPrDefault></w:docDefaults></w:styles>').format(NS)

CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
      '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
      '</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>')

DRELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
         '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
         '</Relationships>')


def main():
    out = os.path.join(common.OUT, "表1_三线表.docx")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DRELS)
        z.writestr("word/document.xml", DOC)
        z.writestr("word/styles.xml", STYLES)
    print("写出", out, os.path.getsize(out), "字节")
    # 同时把表数据存一份 CSV，供 LaTeX 版复用
    p = os.path.join(common.DATA, "table1.csv")
    with open(p, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(HEAD)
        w.writerows(ROWS)
    print("写出", p)


if __name__ == "__main__":
    main()
