# -*- coding: utf-8 -*-
"""统计各实验源文件 cl100k token 数、产物 PDF 页面/字号/文本/矢量，写 01-实验数据.csv。"""
import os
import csv
import json
import re
import tiktoken
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
ENC = tiktoken.get_encoding("cl100k_base")


def tok(paths):
    if isinstance(paths, str):
        paths = [paths]
    text = [open(p, encoding="utf-8").read() for p in paths]
    n = sum(len(ENC.encode(t)) for t in text)
    return n, sum(len(t) for t in text), sum(len(t.encode("utf-8")) for t in text)


def pdf_stats(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return {}
    d = pymupdf.open(p); pg = d[0]
    sizes = set(); txt = ""
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    sizes.add(round(s["size"], 2)); txt += s["text"]
    return {
        "页数": d.page_count,
        "页宽mm": round(pg.rect.width / 72 * 25.4, 1),
        "页高mm": round(pg.rect.height / 72 * 25.4, 1),
        "最小字号": min(sizes) if sizes else None,
        "字号集合": sorted(sizes),
        "提取字数": len(re.sub(r"\s", "", txt)),
        "矢量路径": len(pg.get_drawings()),
        "位图数": len(pg.get_images(full=True)),
    }


def norm(rel):
    d = pymupdf.open(os.path.join(ROOT, rel))
    return re.sub(r"\s", "", "".join(pg.get_text() for pg in d))


ROWS = [
    # 编号, 类型, 工具, 源文件(list), 产物pdf, 产物png, token, 备注
    ("F-pptx", "框架图", "python-pptx 1.0.2", ["代码/e1_python_pptx.py"],
     "01-框架图/python-pptx/框架图.pdf", "01-框架图/python-pptx/框架图.png"),
    ("F-drawio", "框架图", "draw.io 桌面版", ["01-框架图/drawio/框架图.drawio"],
     "01-框架图/drawio/框架图.pdf", "01-框架图/drawio/框架图.png"),
    ("F-dot", "框架图", "Graphviz 16.1.3 (dot)", ["01-框架图/graphviz/框架图.dot"],
     "01-框架图/graphviz/框架图.pdf", "01-框架图/graphviz/框架图.png"),
    ("F-tex", "框架图", "LaTeX/TikZ (Tectonic 0.17)", ["01-框架图/tikz/框架图.tex"],
     "01-框架图/tikz/框架图.pdf", "01-框架图/tikz/框架图.png"),
    ("D-mpl", "数据图", "matplotlib 3.11.2", ["代码/e2_matplotlib.py"],
     "02-数据图/matplotlib/数据图.pdf", "02-数据图/matplotlib/数据图.png"),
    ("D-sns", "数据图", "seaborn 0.13.2", ["代码/e2_seaborn.py"],
     "02-数据图/seaborn/数据图.pdf", "02-数据图/seaborn/数据图.png"),
    ("N-nx", "网络图", "networkx 3.7 + matplotlib", ["代码/e3_networkx.py"],
     "03-网络图/networkx/网络图.pdf", "03-网络图/networkx/网络图.png"),
    ("N-gv", "网络图", "Graphviz 16.1.3 (circo)＋PIL 拼版",
     ["03-网络图/graphviz/topic1.dot", "03-网络图/graphviz/topic2.dot",
      "03-网络图/graphviz/topic3.dot", "03-网络图/graphviz/topic4.dot"],
     None, "03-网络图/graphviz/网络图.png"),
    ("T-docx", "三线表", "python-docx", ["代码/e4_python_docx.py"],
     "04-三线表/python-docx/三线表.pdf", "04-三线表/python-docx/三线表.png"),
    ("T-tex", "三线表", "LaTeX booktabs (Tectonic 0.17)", ["04-三线表/latex/三线表.tex"],
     "04-三线表/latex/三线表.pdf", "04-三线表/latex/三线表.png"),
]

out = []
for rid, typ, tool, srcs, pdf, png in ROWS:
    srcs = [os.path.join(ROOT, s) for s in srcs]
    n, chars, nbytes = tok([os.path.abspath(s) for s in srcs])
    row = {"编号": rid, "类型": typ, "工具": tool,
           "源文件": " + ".join(os.path.basename(s) for s in srcs),
           "源token_cl100k": n, "源字符": chars, "源字节": nbytes}
    if pdf:
        row.update(pdf_stats(pdf))
    if png and os.path.exists(os.path.join(ROOT, png)):
        im = Image.open(os.path.join(ROOT, png))
        row["PNG宽px"] = im.width; row["PNG高px"] = im.height
    out.append(row)

keys = []
for r in out:
    for k in r:
        if k not in keys:
            keys.append(k)
with open(os.path.join(ROOT, "01-实验数据.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(out)

for r in out:
    print(r["编号"], r["工具"][:22], "tok", r["源token_cl100k"], "chars", r["源字符"],
          "| pdf", r.get("页宽mm"), "x", r.get("页高mm"), "minpt", r.get("最小字号"),
          "paths", r.get("矢量路径"), "imgs", r.get("位图数"),
          "png", r.get("PNG宽px"), "x", r.get("PNG高px"))

# 关键文字核对
CHECKS = {
    "01-框架图/python-pptx/框架图.pdf": ["Social Welfare Department", "Education Bureau",
        "Joint Office for Kindergartens and Child Care Centres", "Standalone Child Care Centres",
        "Kindergarten-cum-Child Care Centres", "Kindergartens"],
    "01-框架图/drawio/框架图.pdf": ["Social Welfare Department", "Education Bureau",
        "Joint Office for Kindergartens and Child Care Centres", "Standalone Child Care Centres",
        "Kindergarten-cum-Child Care Centres", "Kindergartens"],
    "01-框架图/graphviz/框架图.pdf": ["Social Welfare Department", "Education Bureau",
        "Joint Office for Kindergartens and Child Care Centres", "Standalone Child Care Centres",
        "Kindergarten-cum-Child Care Centres", "Kindergartens"],
    "01-框架图/tikz/框架图.pdf": ["Social Welfare Department", "Education Bureau",
        "Joint Office for Kindergartens and Child Care Centres", "Standalone Child Care Centres",
        "Kindergarten-cum-Child Care Centres", "Kindergartens"],
    "02-数据图/matplotlib/数据图.pdf": ["Percentage", "百分比", "Male", "Female", "男", "女", "1986", "2016"],
    "02-数据图/seaborn/数据图.pdf": ["Percentage", "百分比", "Male", "Female", "男", "女", "1986", "2016"],
    "03-网络图/networkx/网络图.pdf": ["Topic1", "Topic2", "Topic3", "Topic4", "children", "care", "elderly", "work"],
    "04-三线表/python-docx/三线表.pdf": ["社会支出占", "0.170", "2.874", "7.085", "35 011", "注"],
    "04-三线表/latex/三线表.pdf": ["社会支出占", "0.170", "2.874", "7.085", "35 011", "注"],
}
report = {}
for rel, terms in CHECKS.items():
    t = norm(rel)
    miss = [x for x in terms if x.replace(" ", "") not in t]
    report[rel] = {"缺": miss}
    print("文字", rel.split("/")[-2], "缺", miss)
with open(os.path.join(ROOT, "01-文字核对.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
