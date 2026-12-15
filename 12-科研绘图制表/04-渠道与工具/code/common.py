# -*- coding: utf-8 -*-
"""公共设定：字体、字号、线宽、300 dpi 导出、灰度可读性检查。
所有流程脚本 import 本文件，保证同一篇论文里图表的字号与线宽一致。
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "out"))
DATA = os.path.join(HERE, "data")
os.makedirs(OUT, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

# 本机字体：Times New Roman（西文）+ SimSun（中文宋体）+ SimHei（中文黑体）
FONT_FILES = [
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
for _f in FONT_FILES:
    if os.path.exists(_f):
        try:
            font_manager.fontManager.addfont(_f)
        except Exception:
            pass

# 4 色序列：按相对亮度 0.00 / 0.10 / 0.27 / 0.49 排开，两两亮度差 ≥ 0.08，黑白打印可区分
C_BLACK = "#000000"
C_GRAY = "#5a5a5a"
C_BLUE = "#4a90d9"
C_ORANGE = "#e8b04b"
SERIES = [C_BLACK, C_GRAY, C_BLUE, C_ORANGE]


def setup():
    plt.rcParams.update({
        "font.family": ["Times New Roman", "SimSun", "SimHei"],
        "font.size": 9,          # 正文字号；期刊要求 7—9 pt
        "axes.titlesize": 9,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.unicode_minus": False,
        "axes.linewidth": 0.8,
        "axes.edgecolor": "black",
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "lines.linewidth": 1.0,
        "lines.markersize": 4,
        "legend.frameon": False,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42,      # 嵌入 TrueType，投稿可编辑
        "ps.fonttype": 42,
    })


def luminance(hexcolor):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def gray_report(png_path, colors=None, tag=""):
    """灰度可读性：转 L 模式算动态范围；再算各序列色在灰度下的最小亮度差。"""
    from PIL import Image
    im = Image.open(png_path).convert("L")
    a = np.asarray(im, dtype=float)
    lines = ["{:<28s} 尺寸={}×{} px  灰度 min={:.0f} max={:.0f} 标准差={:.1f}".format(
        tag or os.path.basename(png_path), a.shape[1], a.shape[0], a.min(), a.max(), a.std())]
    if colors and len(colors) >= 2:
        lum = [luminance(c) for c in colors]
        d = min(abs(lum[i] - lum[j]) for i in range(len(lum)) for j in range(i + 1, len(lum)))
        ok = "通过" if d >= 0.08 else "不通过"
        lines.append("    序列色灰度亮度差最小={:.3f}（阈值 0.08）→ {}".format(d, ok))
    return "\n".join(lines)


def save(fig, name, colors=None, check=True, tight=True):
    png = os.path.join(OUT, name + ".png")
    pdf = os.path.join(OUT, name + ".pdf")
    if tight:
        fig.savefig(png)
        fig.savefig(pdf)
    else:
        # 保留名义画布尺寸（做版面换算时要精确到 mm，不能被裁边）
        with plt.rc_context({"savefig.bbox": None}):
            fig.savefig(png)
            fig.savefig(pdf)
    plt.close(fig)
    msg = "写出 {} / {}".format(os.path.basename(png), os.path.basename(pdf))
    print(msg)
    if check:
        rep = gray_report(png, colors=colors, tag=name)
        print(rep)
        with open(os.path.join(OUT, "灰度检查.txt"), "a", encoding="utf-8") as fh:
            fh.write(rep + "\n")
    return png
