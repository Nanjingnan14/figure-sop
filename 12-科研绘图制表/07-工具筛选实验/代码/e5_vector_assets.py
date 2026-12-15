# -*- coding: utf-8 -*-
"""E5 矢量图样测试：同一开源 SVG 图标（Tabler heart-rate-monitor，MIT）在各生成工具中的可嵌入性。
记录每工具的实测结果到 矢量测试结果.json；生成 matplotlib 嵌图样例。"""
import os
import json
import subprocess
import pymupdf
from PIL import Image
from pptx import Presentation
from pptx.util import Cm

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "05-矢量图样测试")
SVG = os.path.join(BASE, "资产", "heart-rate-monitor.svg")
PNG = os.path.join(BASE, "资产", "heart-rate-monitor_1200dpi.png")
OUT = os.path.join(BASE, "产物")
res = {}

# 0. 矢量源渲染为高分辨率 PNG、转 PDF（PyMuPDF）
doc = pymupdf.open(SVG)
doc[0].get_pixmap(dpi=1200).save(PNG)
pdf_bytes = doc.convert_to_pdf()
open(os.path.join(BASE, "资产", "heart-rate-monitor.pdf"), "wb").write(pdf_bytes)
res["pymupdf_svg_open"] = {"drawings": len(doc[0].get_drawings()),
                           "images": len(doc[0].get_images(full=True))}

# 1. python-pptx
rec = {}
try:
    prs = Presentation(); s = prs.slides.add_slide(prs.slide_layouts[6])
    try:
        s.shapes.add_picture(SVG, Cm(1), Cm(1), Cm(2), Cm(2))
        rec["svg"] = "ok"
    except Exception as e:
        rec["svg"] = type(e).__name__ + ": " + str(e)[:80]
    s.shapes.add_picture(PNG, Cm(4), Cm(1), Cm(2), Cm(2))
    rec["png"] = "ok"
    pptx_path = os.path.join(OUT, "python-pptx_嵌PNG.pptx")
    prs.save(pptx_path)
    subprocess.run([r"F:\Tools\LibreOffice\program\soffice.exe", "--headless",
                    "-env:UserInstallation=file:///C:/Users/HP/AppData/Local/Temp/lo_e5",
                    "--convert-to", "pdf", "--outdir", OUT, pptx_path],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    d = pymupdf.open(os.path.join(OUT, "python-pptx_嵌PNG.pdf"))[0]
    rec["pdf_images"] = len(d.get_images(full=True))
except Exception as e:
    rec["err"] = str(e)
res["python_pptx"] = rec

# 2. matplotlib：imread 直接读 SVG 失败；读 PNG 用 OffsetImage 可嵌
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
rec = {}
try:
    plt.imread(SVG)
    rec["svg"] = "ok"
except Exception as e:
    rec["svg"] = type(e).__name__ + ": " + str(e)[:80]
fig, ax = plt.subplots(figsize=(16.0 / 2.54, 7.0 / 2.54))
ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
ax.add_patch(plt.Rectangle((0.6, 1.3), 3.4, 1.4, fill=False, lw=0.9))
ax.text(2.3, 2.0, "服务可及性", ha="center", va="center", fontsize=9,
        fontfamily=["Arial", "Microsoft YaHei"])
ax.annotate("", xy=(5.6, 2.0), xytext=(4.0, 2.0),
            arrowprops=dict(arrowstyle="-|>", lw=1.0, color="#2E75B6"))
im = plt.imread(PNG)
ab = AnnotationBbox(OffsetImage(im, zoom=0.30), (6.6, 2.0), frameon=False)
ax.add_artist(ab)
fig.savefig(os.path.join(OUT, "matplotlib_图标合成.png"), dpi=300)
fig.savefig(os.path.join(OUT, "matplotlib_图标合成.pdf"))
rec["png"] = "ok, shape %s" % (im.shape,)
res["matplotlib"] = rec

with open(os.path.join(BASE, "矢量测试结果.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=1))
