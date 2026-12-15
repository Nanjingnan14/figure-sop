# -*- coding: utf-8 -*-
"""三线表 → .docx，不依赖 python-docx。

输入一份 CSV（首行表头，其余为表体），输出符合中文期刊惯例的三线表：
顶线 1.5 磅、栏目线 0.75 磅、底线 1.5 磅，无竖线，表题在上、表注在下。

用法：
    python gen_table.py --data 表2.csv --title "表 2  回归结果" --note "注：括号内为稳健标准误。" \
        --out "<fig_out>/table" --lang zh --name 表2
    python gen_table.py --data t.csv --title "Table 2  Regression results" --lang en --name table2

参数：
    --size 10.5/9/8   表头／表体／表注字号（pt），缺省中文 10.5/9/8、英文 10/9/8
    --widths 2100,700 逐列宽（twips），缺省按字符数估
"""
import argparse
import csv
import os
import zipfile

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def run(text, bold=False, sz=18, lang="zh"):
    ea = "宋体" if lang == "zh" else "Times New Roman"
    rpr = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
           'w:eastAsia="{}"/>{}{}<w:sz w:val="{}"/><w:szCs w:val="{}"/></w:rPr>'
           ).format(ea, "<w:b/>" if bold else "", "", sz, sz)
    return '<w:r>{}<w:t xml:space="preserve">{}</w:t></w:r>'.format(rpr, esc(text))


def para(text, bold=False, align="center", sz=18, before=0, after=0, lang="zh"):
    return ('<w:p><w:pPr><w:spacing w:before="{}" w:after="{}" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="{}"/></w:pPr>{}</w:p>').format(before, after, align, run(text, bold, sz, lang))


def cell(text, w, top=None, bottom=None, bold=False, align="center", sz=18, lang="zh"):
    b = ""
    if top or bottom:
        b = "<w:tcBorders>"
        if top:
            b += '<w:top w:val="{}" w:sz="{}" w:space="0" w:color="000000"/>'.format(*top)
        if bottom:
            b += '<w:bottom w:val="{}" w:sz="{}" w:space="0" w:color="000000"/>'.format(*bottom)
        b += "</w:tcBorders>"
    return ('<w:tc><w:tcPr><w:tcW w:w="{}" w:type="dxa"/>{}</w:tcPr>'
            '<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="{}"/></w:pPr>{}</w:p></w:tc>').format(
        w, b, align, run(text, bold, sz, lang))


def widths_from(head, rows, given):
    if given:
        return [int(x) for x in given.split(",")]
    n = len(head)
    span = []
    for i in range(n):
        m = len(head[i])
        for r in rows:
            if i < len(r):
                m = max(m, len(r[i]))
        span.append(m)
    total = 9000
    w = [max(700, min(3200, total * s / sum(span))) for s in span]
    k = total / sum(w)
    return [int(x * k) for x in w]


def build(head, rows, title, note, lang, sizes, colw):
    thick, thin = ("single", 12), ("single", 8)
    x = ['<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
         '<w:tblBorders>'
         '<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
         '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
         '<w:left w:val="none"/><w:right w:val="none"/>'
         '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
         '</w:tblBorders>'
         '<w:tblLayout w:type="fixed"/>'
         '<w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>'
         '<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
         'w:lastColumn="0" w:noHBand="0" w:noVBand="0"/></w:tblPr><w:tblGrid>']
    x += ['<w:gridCol w:w="{}"/>'.format(w) for w in colw]
    x.append("</w:tblGrid>")
    x.append("<w:tr>")
    for i, h in enumerate(head):
        x.append(cell(h, colw[i], bottom=thin, bold=True,
                      align="left" if i == 0 else "center", sz=sizes[0], lang=lang))
    x.append("</w:tr>")
    for r, row in enumerate(rows):
        x.append("<w:tr>")
        for i in range(len(head)):
            v = row[i] if i < len(row) else ""
            x.append(cell(v, colw[i], align="left" if i == 0 else "center",
                          sz=sizes[1], lang=lang))
        x.append("</w:tr>")
    x.append("</w:tbl>")
    head_para = para(title, bold=True, sz=(21 if lang == "zh" else 20), after=120, lang=lang) if title else ""
    note_para = para(note, align="left", sz=sizes[2], before=80, lang=lang) if note else ""
    return "".join(x), head_para, note_para


DOC = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
       '<w:document {}><w:body>{}{}{}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
       '<w:pgMar w:top="1440" w:right="1247" w:bottom="1440" w:left="1247" '
       'w:header="851" w:footer="992" w:gutter="0"/></w:sectPr></w:body></w:document>')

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
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=".")
    ap.add_argument("--name", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--lang", default="zh", choices=["zh", "en"])
    ap.add_argument("--size", default="")
    ap.add_argument("--widths", default="")
    a = ap.parse_args()

    rows = list(csv.reader(open(a.data, encoding="utf-8-sig")))
    rows = [r for r in rows if any(c.strip() for c in r)]
    head, body = rows[0], rows[1:]
    colw = widths_from(head, body, a.widths)
    if a.size:
        sizes = [int(float(x) * 2) for x in a.size.split("/")]
    else:
        sizes = [21, 18, 16] if a.lang == "zh" else [20, 18, 16]

    tbl, hp, np_ = build(head, body, a.title, a.note, a.lang, sizes, colw)
    doc = DOC.format(NS, hp, tbl, np_)
    os.makedirs(a.out, exist_ok=True)
    stem = a.name or os.path.splitext(os.path.basename(a.data))[0]
    path = os.path.join(a.out, stem + ("_zh" if a.lang == "zh" else "_en") + ".docx")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DRELS)
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", STYLES)
    print("写出", path, os.path.getsize(path), "字节，", len(body), "行 ×", len(head), "列")


if __name__ == "__main__":
    main()
