# -*- coding: utf-8 -*-
"""跨学科 10 类专用模板公共件（x01–x10 共用）。

字体核验：先确认字体文件存在，再把字体族名写进 rcParams。
    zh：msyh.ttc（Microsoft YaHei）→ simsun.ttc（SimSun）→ DejaVu Sans；
    en：arial.ttf（Arial）→ DejaVu Sans。
    缺字体时换下一顺位，并在 code/_manifest.json 的 font_note 与 renders/_自检.json 记一行。

画幅：figsize 直接按 mm 给定，savefig.bbox=None，PNG 宽 px = mm / 25.4 × 300。
清单：每个模板脚本把条目写入 code/_manifest.json，verify_cross.py 只读该清单与 renders 产物。
"""
import os
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

MM = 1.0 / 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.abspath(os.path.join(HERE, "..", "renders"))
DATA = os.path.join(HERE, "data")
MANIFEST = os.path.join(HERE, "_manifest.json")
os.makedirs(RENDERS, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

# 调色板：Okabe–Ito 五色（sRGB 灰度 0 / 108.9 / 172.7 / 138.7 / 75.0，两两最小差 29.8）
PAL = ["#000000", "#0072B2", "#E69F00", "#009E73", "#882255"]
# 顺序色阶五档（sRGB 灰度 238.8 / 206.4 / 161.4 / 106.4 / 50.3，相邻最小差 32.4）
RAMP = ["#E8F0F7", "#B7D2E8", "#6FA8CE", "#2C6EA8", "#08306B"]
GRAY = "#595959"

FONT_SRC = {
    "zh": [(r"C:\Windows\Fonts\msyh.ttc", "Microsoft YaHei"),
           (r"C:\Windows\Fonts\msyhbd.ttc", "Microsoft YaHei"),
           (r"C:\Windows\Fonts\simsun.ttc", "SimSun")],
    "en": [(r"C:\Windows\Fonts\arial.ttf", "Arial"),
           (r"C:\Windows\Fonts\arialbd.ttf", "Arial")],
}
STYLE = {
    "en": dict(axis=8, tick=7, leg=7, ann=6, lw=1.0, alw=0.8, elw=0.7, ms=3.6),
    "zh": dict(axis=9, tick=8, leg=8, ann=7.5, lw=1.0, alw=0.8, elw=0.8, ms=4.0),
}
_resolved = {}


def resolve_font(lang):
    """确认字体文件存在后注册，返回（font.family 列表, 说明）。"""
    if lang in _resolved:
        return _resolved[lang]
    fam, registered = [], []
    for path, name in FONT_SRC[lang]:
        if os.path.exists(path):
            try:
                font_manager.fontManager.addfont(path)
                registered.append(name)
            except Exception:
                pass
    have = {f.name for f in font_manager.fontManager.ttflist}
    for _, name in FONT_SRC[lang]:
        if name in have:
            if name not in fam:
                fam.append(name)
            break                       # 命中首选即止（msyh 在则不挂 simsun，免粗体回退告警）
    if fam:
        note = "%s 字体命中：%s" % (lang, "、".join(fam))
    else:
        fam = ["DejaVu Sans"]
        note = "%s 缺字体（msyh/simsun 或 Arial 未命中），回退 DejaVu Sans" % lang
    fam = fam + ["DejaVu Sans"]
    _resolved[lang] = (fam, note)
    return _resolved[lang]


def setup(lang):
    """设 rcParams；字号阶梯与 03-模板复现/data_charts.py 的 STYLE 一致。"""
    fam, note = resolve_font(lang)
    st = STYLE[lang]
    plt.rcParams.update({
        "font.family": fam,
        "font.size": st["tick"],
        "axes.titlesize": st["axis"],
        "axes.labelsize": st["axis"],
        "xtick.labelsize": st["tick"],
        "ytick.labelsize": st["tick"],
        "legend.fontsize": st["leg"],
        "axes.unicode_minus": False,
        "axes.linewidth": st["alw"],
        "axes.edgecolor": PAL[0],
        "axes.labelcolor": PAL[0],
        "text.color": PAL[0],
        "xtick.color": PAL[0], "ytick.color": PAL[0],
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.width": st["alw"], "ytick.major.width": st["alw"],
        "xtick.major.size": 2.8, "ytick.major.size": 2.8,
        "lines.linewidth": st["lw"],
        "lines.markersize": st["ms"],
        "legend.frameon": False,
        "legend.handlelength": 1.4,
        "legend.handletextpad": 0.5,
        "legend.labelspacing": 0.28,
        "grid.linewidth": 0.4,
        "grid.color": "#DDDDDD",
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
    return note


def read_csv(name):
    with open(os.path.join(DATA, name), "r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def register(stem, lang, meta, files):
    data = {}
    if os.path.exists(MANIFEST):
        try:
            data = json.load(open(MANIFEST, encoding="utf-8"))
        except Exception:
            data = {}
    ent = dict(meta)
    ent.update({"stem": stem, "lang": lang, "files": files})
    data["%s_%s" % (stem, lang)] = ent
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)


def save_fig(fig, stem, lang, meta):
    """存 PNG（300 dpi）与 PDF，不裁边；登记清单。"""
    base = "%s_%s" % (stem, lang)
    png = os.path.join(RENDERS, base + ".png")
    pdf = os.path.join(RENDERS, base + ".pdf")
    with plt.rc_context({"savefig.bbox": None, "savefig.pad_inches": 0.0}):
        fig.savefig(png, dpi=300)
        fig.savefig(pdf)
    plt.close(fig)
    register(stem, lang, meta, [base + ".png", base + ".pdf"])
    print("写出", base + ".png / .pdf")
    return png, pdf


SOFFICE = r"F:/Tools/LibreOffice/program/soffice.exe"


def convert_pptx(pptx_path, dpi=300):
    """PPTX → PDF（LibreOffice，临时 profile 放系统临时目录）→ PNG（PyMuPDF，dpi 写入 pHYs）。"""
    import subprocess
    import tempfile
    import shutil
    import pymupdf
    from PIL import Image

    base = os.path.splitext(os.path.basename(pptx_path))[0]
    profile = tempfile.mkdtemp(prefix="lo_profile_")
    cmd = [SOFFICE, "--headless", "-env:UserInstallation=file:///" + profile.replace("\\", "/"),
           "--convert-to", "pdf", "--outdir", RENDERS, pptx_path]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    pdf = os.path.join(RENDERS, base + ".pdf")
    png = os.path.join(RENDERS, base + ".png")
    doc = pymupdf.open(pdf)
    pix = doc[0].get_pixmap(dpi=dpi)
    pix.save(png)
    doc.close()
    im = Image.open(png)
    im.save(png, dpi=(dpi, dpi))
    im.close()
    return pdf, png
