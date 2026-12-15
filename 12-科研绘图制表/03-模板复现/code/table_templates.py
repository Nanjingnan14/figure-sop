# -*- coding: utf-8 -*-
"""B1 / B2 / B5 / B10 四类三线表样例（.docx），中英两套
线宽：顶线 1.5 pt、栏目线 1.0 pt、底线 1.5 pt（出处：本批 342 件实测，见 02-模板解析/03-结构图与表要素解析.md §三）
字号：中文 宋体 五号 10.5／小五 9；英文 Times New Roman 10／9
表注在表下，句式按 绘图模板库（v2）§6：`注：` / `Note.` ＋ 三句以内
用法：python table_templates.py            # 8 份 docx ＋ PDF
      python table_templates.py B2         # 只出 B2（中英两套）
"""
import os
import sys
import json
import shutil
import subprocess

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "renders", "table")
SOFFICE = r"F:\Tools\LibreOffice\program\soffice.exe"

PARAMS = {
    "zh": {"font": "宋体", "head_pt": 10.5, "body_pt": 9.0, "note_pt": 9.0,
           "top": 1.5, "mid": 1.0, "bottom": 1.5,
           "num_align": WD_ALIGN_PARAGRAPH.RIGHT, "txt_align": WD_ALIGN_PARAGRAPH.LEFT,
           "cap": "表 {}　{}", "note": "注：{}"},
    "en": {"font": "Times New Roman", "head_pt": 10.0, "body_pt": 9.0, "note_pt": 9.0,
           "top": 1.5, "mid": 1.0, "bottom": 1.5,
           "num_align": WD_ALIGN_PARAGRAPH.RIGHT, "txt_align": WD_ALIGN_PARAGRAPH.LEFT,
           "cap": "Table {}. {}", "note": "Note. {}"},
}

TABLE_W = 16.0      # cm，A4 版心（2.5 cm 边距）

# ── 四类表的骨架 ────────────────────────────────────────────────
SPECS = {
    "B1": {
        "zh": {
            "caption": "主要变量描述统计（N=1 284）",
            "head": ["变量", "观测值", "均值", "标准差", "最小值", "最大值"],
            "num_cols": [1, 2, 3, 4, 5],
            "widths": [4.6, 2.2, 2.2, 2.2, 2.4, 2.4],
            "widths": [4.6, 2.2, 2.2, 2.2, 2.4, 2.4],
            "rows": [["家庭年收入（对数）", "1 284", "10.42", "0.87", "7.61", "13.05"],
                     ["自评健康", "1 284", "3.21", "0.94", "1", "5"],
                     ["子女数", "1 284", "2.06", "1.12", "0", "7"],
                     ["是否参加长护险", "1 284", "0.38", "0.49", "0", "1"],
                     ["年龄", "1 284", "68.4", "7.9", "60", "94"]],
            "note": "括号内为标准差；连续变量已做 1% 缩尾。样本为 2018—2022 年四期合并数据。",
        },
        "en": {
            "caption": "Descriptive statistics of main variables (N = 1,284)",
            "head": ["Variable", "N", "Mean", "SD", "Min", "Max"],
            "num_cols": [1, 2, 3, 4, 5],
            "widths": [4.6, 2.2, 2.2, 2.2, 2.4, 2.4],
            "widths": [4.6, 2.2, 2.2, 2.2, 2.4, 2.4],
            "rows": [["Household income (log)", "1,284", "10.42", "0.87", "7.61", "13.05"],
                     ["Self-rated health", "1,284", "3.21", "0.94", "1", "5"],
                     ["Number of children", "1,284", "2.06", "1.12", "0", "7"],
                     ["Enrolled in LTCI", "1,284", "0.38", "0.49", "0", "1"],
                     ["Age", "1,284", "68.4", "7.9", "60", "94"]],
            "note": "Standard deviations in parentheses. Continuous variables winsorised at the 1st and 99th percentiles. "
                    "Four waves pooled, 2018-2022.",
        },
    },
    "B2": {
        "zh": {
            "caption": "家庭照护时间的影响因素（OLS 与固定效应）",
            "head": ["变量", "模型 1", "模型 2", "模型 3"],
            "num_cols": [1, 2, 3],
            "widths": [4.6, 3.8, 3.8, 3.8],
            "widths": [4.6, 3.8, 3.8, 3.8],
            "rows": [["是否参加长护险", "−2.14***", "−1.87***", "−1.62**"],
                     ["", "(0.41)", "(0.46)", "(0.52)"],
                     ["年龄", "0.08*", "0.06", "0.05"],
                     ["", "(0.04)", "(0.05)", "(0.05)"],
                     ["女性", "3.26***", "2.94***", "2.71***"],
                     ["", "(0.62)", "(0.68)", "(0.71)"],
                     ["常数项", "12.40***", "10.85***", "9.62***"],
                     ["", "(1.02)", "(1.14)", "(1.20)"],
                     ["个体固定效应", "否", "是", "是"],
                     ["Year FE", "否", "否", "是"],
                     ["R²", "0.128", "0.246", "0.271"],
                     ["N", "1 284", "1 284", "1 284"]],
            "note": "括号内为聚类到个体的稳健标准误；*** p<0.01，** p<0.05，* p<0.1。"
                    "因变量为周照护小时数。控制变量系数从略。",
        },
        "en": {
            "caption": "Determinants of family care hours (OLS and fixed effects)",
            "head": ["Variable", "Model 1", "Model 2", "Model 3"],
            "num_cols": [1, 2, 3],
            "widths": [4.6, 3.8, 3.8, 3.8],
            "widths": [4.6, 3.8, 3.8, 3.8],
            "rows": [["LTCI enrolment", "-2.14***", "-1.87***", "-1.62**"],
                     ["", "(0.41)", "(0.46)", "(0.52)"],
                     ["Age", "0.08*", "0.06", "0.05"],
                     ["", "(0.04)", "(0.05)", "(0.05)"],
                     ["Female", "3.26***", "2.94***", "2.71***"],
                     ["", "(0.62)", "(0.68)", "(0.71)"],
                     ["Constant", "12.40***", "10.85***", "9.62***"],
                     ["", "(1.02)", "(1.14)", "(1.20)"],
                     ["Individual FE", "No", "Yes", "Yes"],
                     ["Year FE", "No", "No", "Yes"],
                     ["R2", "0.128", "0.246", "0.271"],
                     ["N", "1,284", "1,284", "1,284"]],
            "note": "Standard errors clustered at the individual level in parentheses; *** p<0.01, ** p<0.05, * p<0.1. "
                    "Dependent variable is weekly care hours. Controls omitted.",
        },
    },
    "B5": {
        "zh": {
            "caption": "数据来源与样本构成",
            "head": ["数据来源", "年份", "样本量", "抽样方式", "本文用途"],
            "num_cols": [1, 2],
            "widths": [4.2, 2.4, 2.4, 3.6, 3.4],
            "widths": [4.2, 2.4, 2.4, 3.6, 3.4],
            "rows": [["CHARLS 全国基线", "2018", "17 708", "多阶段分层概率抽样", "主分析"],
                     ["CHARLS 追踪调查", "2020", "15 320", "原样本追踪", "主分析"],
                     ["CFPS 家庭库", "2020", "12 046", "分层多阶段", "稳健性检验"],
                     ["民政统计年鉴", "2019—2022", "31 省", "全样本", "宏观变量构造"]],
            "note": "样本量以清理后进入模型的观测数为准；跨库合并按省—年匹配。"
                    "抽查 5% 样本做录入核对。",
        },
        "en": {
            "caption": "Data sources and sample composition",
            "head": ["Source", "Year", "N", "Sampling", "Use in this paper"],
            "num_cols": [1, 2],
            "widths": [4.2, 2.4, 2.4, 3.6, 3.4],
            "widths": [4.2, 2.4, 2.4, 3.6, 3.4],
            "rows": [["CHARLS baseline", "2018", "17,708", "Multistage stratified", "Main analysis"],
                     ["CHARLS follow-up", "2020", "15,320", "Panel re-interview", "Main analysis"],
                     ["CFPS household", "2020", "12,046", "Stratified multistage", "Robustness"],
                     ["Civil affairs yearbook", "2019-2022", "31 provinces", "Census", "Macro controls"]],
            "note": "N refers to observations entering the models after cleaning. Databases merged on province-year. "
                    "Five per cent of records double-entered.",
        },
    },
    "B10": {
        "zh": {
            "caption": "稳健性与异质性检验（本批 0 件实测，骨架按 B2 规格外推）",
            "head": ["设定", "基准模型", "替换因变量", "剔除低龄组", "加省级控制"],
            "num_cols": [1, 2, 3, 4],
            "widths": [4.4, 2.9, 2.9, 2.9, 2.9],
            "widths": [4.4, 2.9, 2.9, 2.9, 2.9],
            "rows": [["长护险系数", "−1.62**", "−1.41**", "−1.88***", "−1.53**"],
                     ["", "(0.52)", "(0.58)", "(0.61)", "(0.55)"],
                     ["控制变量", "是", "是", "是", "是"],
                     ["省固定效应", "否", "否", "否", "是"],
                     ["R²", "0.271", "0.238", "0.284", "0.296"],
                     ["N", "1 284", "1 196", "1 042", "1 284"]],
            "note": "括号内为聚类稳健标准误；** p<0.05，*** p<0.01。"
                    "四种设定逐一替换，未同时施加。本批无 B10 实测件，规格按 B2 三线表外推。",
        },
        "en": {
            "caption": "Robustness and heterogeneity checks (no B10 item in this batch; spec extrapolated from B2)",
            "head": ["Specification", "Baseline", "Alt. outcome", "Drop under 65", "Province controls"],
            "num_cols": [1, 2, 3, 4],
            "widths": [4.4, 2.9, 2.9, 2.9, 2.9],
            "widths": [4.4, 2.9, 2.9, 2.9, 2.9],
            "rows": [["LTCI coefficient", "-1.62**", "-1.41**", "-1.88***", "-1.53**"],
                     ["", "(0.52)", "(0.58)", "(0.61)", "(0.55)"],
                     ["Controls", "Yes", "Yes", "Yes", "Yes"],
                     ["Province FE", "No", "No", "No", "Yes"],
                     ["R2", "0.271", "0.238", "0.284", "0.296"],
                     ["N", "1,284", "1,196", "1,042", "1,284"]],
            "note": "Clustered standard errors in parentheses; ** p<0.05, *** p<0.01. "
                    "Specifications applied one at a time. No B10 item exists in this batch; spec extrapolated from B2.",
        },
    },
}


# ── docx 构件 ──────────────────────────────────────────────────
def _set_run(run, font, pt, bold=False, color=(0, 0, 0)):
    run.font.name = font
    run.font.size = Pt(pt)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), font)
    rFonts.set(qn("w:hAnsi"), font)
    rFonts.set(qn("w:eastAsia"), font)


def _border(cell_or_row_el, edge, sz_pt, val="single"):
    """给 tcPr / tblPr 写一条边线；sz 单位为 1/8 pt"""
    tag = qn("w:tcBorders") if cell_or_row_el.tag.endswith("tcPr") else qn("w:tblBorders")
    borders = cell_or_row_el.find(tag)
    if borders is None:
        borders = OxmlElement("w:tcBorders" if "tc" in tag else "w:tblBorders")
        cell_or_row_el.append(borders)
    el = OxmlElement("w:" + edge)
    el.set(qn("w:val"), val)
    el.set(qn("w:sz"), str(int(round(sz_pt * 8))))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")
    borders.append(el)


def build_one(code, lang):
    p = PARAMS[lang]
    spec = SPECS[code][lang]
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin = sec.bottom_margin = Cm(2.5)

    # 表题（表上）
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.space_after = Pt(4)
    _set_run(cap.add_run(p["cap"].format(1, spec["caption"])), p["font"], p["head_pt"], bold=True)

    ncol = len(spec["head"])
    tbl = doc.add_table(rows=1 + len(spec["rows"]), cols=ncol)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = spec["widths"]
    tbl.autofit = False
    for row in tbl.rows:
        for j, c in enumerate(row.cells):
            c.width = Cm(widths[j])
    for j, w in enumerate(widths):
        tbl.columns[j].width = Cm(w)

    # 三线：表级只留顶线与底线，内部横线关掉；栏目线单独加在表头行下
    tblPr = tbl._tbl.tblPr
    for edge, sz in (("top", p["top"]), ("bottom", p["bottom"]),
                     ("left", 0), ("right", 0), ("insideH", 0), ("insideV", 0)):
        _border(tblPr, edge, sz, val="single" if sz else "none")

    def fill_cell(cell, text, is_head, col):
        cell.paragraphs[0].alignment = (WD_ALIGN_PARAGRAPH.CENTER if is_head
                                        else (p["num_align"] if col in spec["num_cols"] else p["txt_align"]))
        cell.paragraphs[0].paragraph_format.space_before = Pt(1.5)
        cell.paragraphs[0].paragraph_format.space_after = Pt(1.5)
        _set_run(cell.paragraphs[0].add_run(text), p["font"], p["head_pt"] if is_head else p["body_pt"], bold=is_head)

    for j, h in enumerate(spec["head"]):
        fill_cell(tbl.rows[0].cells[j], h, True, j)
        tcPr = tbl.rows[0].cells[j]._tc.get_or_add_tcPr()
        _border(tcPr, "bottom", p["mid"])
    for i, row in enumerate(spec["rows"], start=1):
        for j, v in enumerate(row):
            fill_cell(tbl.rows[i].cells[j], v, False, j)

    # 表注（表下）
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.LEFT
    note.paragraph_format.space_before = Pt(4)
    _set_run(note.add_run(p["note"].format(spec["note"])), p["font"], p["note_pt"])

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{code}_{lang}.docx")
    doc.save(path)
    return path


def to_pdf(paths):
    profile = "file:///" + os.path.join(OUT, "_lo_profile").replace("\\", "/")
    subprocess.run([SOFFICE, "--headless", "-env:UserInstallation=" + profile,
                    "--convert-to", "pdf", "--outdir", OUT] + paths,
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
    shutil.rmtree(os.path.join(OUT, "_lo_profile"), ignore_errors=True)
    return [os.path.splitext(p)[0] + ".pdf" for p in paths]


def main():
    codes = sys.argv[1:] or list(SPECS)
    files = []
    for code in codes:
        for lang in ("zh", "en"):
            files.append(build_one(code, lang))
    pdfs = to_pdf(files)
    json.dump(files, open(os.path.join(OUT, "_files.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"docx {len(files)} 份 → {OUT}")
    for f in files + pdfs:
        print("  ", os.path.basename(f))


if __name__ == "__main__":
    main()
