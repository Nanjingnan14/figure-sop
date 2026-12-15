# -*- coding: utf-8 -*-
"""数据图 D1–D11 复现（中英两套样式，单文件）。

调色板（5 色，Okabe-Ito / Wong 变体；sRGB 灰度 0 / 74 / 109 / 137 / 171，两两最小差 28）：
    P0 #000000  P1 #0072B2  P2 #E69F00  P3 #009E73  P4 #882255
顺序色阶（5 档，灰度 240 / 205 / 166 / 107 / 45，相邻差 ≥35，用于 D5 / D6）：
    R0 #E8F0F7  R1 #B7D2E8  R2 #6FA8CE  R3 #2C6EA8  R4 #08306B

用法：
    python data_charts.py D4 --lang en        出单图（renders/data/D4_en.png|.pdf）
    python data_charts.py D4 --lang zh --figsize 80x107
    python data_charts.py --all               22 张（11 类 × 中英）
    python data_charts.py --all --journal     另加 D7 / D8 的中文期刊样式（共 24 张）
    python data_charts.py --list

字体：英文 Arial（缺则 Helvetica，再缺 DejaVu Sans）；中文 Microsoft YaHei（msyh.ttc），
      中文期刊样式 SimSun（simsun.ttc）。缺字体时在 stdout 记一行并以 DejaVu Sans 兜底。
画布：英文单栏 90 mm / 通栏 180 mm；中文 80 mm / 170 mm；300 dpi；savefig.bbox=None（不裁边，
      像素宽 = 名义宽，供 verify_data.py 反算 mm）。
"""
import os
import sys
import csv
import json
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import RegularPolygon, Rectangle
from matplotlib.ticker import MultipleLocator, FuncFormatter, FixedLocator, NullLocator, NullFormatter
import networkx as nx

MM = 1 / 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.environ.get("FIG_OUT") or os.path.join(HERE, "..", "renders"))
OUT = os.path.join(BASE, "data")
DATA = os.path.join(OUT, "_data")
os.makedirs(OUT, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

P = ["#000000", "#0072B2", "#E69F00", "#009E73", "#882255"]
RAMP = ["#E8F0F7", "#B7D2E8", "#6FA8CE", "#2C6EA8", "#08306B"]

CN_FONT_FILES = [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc"]
EN_FONT_FILES = [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
_font_note = []


def _register():
    for f in CN_FONT_FILES + EN_FONT_FILES:
        if os.path.exists(f):
            try:
                font_manager.fontManager.addfont(f)
            except Exception:
                pass
    have = {f.name for f in font_manager.fontManager.ttflist}
    en = "Arial" if "Arial" in have else ("Helvetica" if "Helvetica" in have else "DejaVu Sans")
    if en != "Arial":
        _font_note.append("英文 Arial 未命中，回退 %s" % en)
    zh = "Microsoft YaHei" if os.path.exists(CN_FONT_FILES[0]) else "DejaVu Sans"
    zhj = "SimSun" if os.path.exists(CN_FONT_FILES[1]) else zh
    if zh == "DejaVu Sans":
        _font_note.append("中文 msyh.ttc 未命中，回退 DejaVu Sans")
    return en, zh, zhj


EN, ZH, ZHJ = _register()

# 样式：轴标题 / 刻度 / 图例 / 注释 / 线宽 / 轴框宽 / 误差线宽 / 标记直径 / 分图标签
STYLE = {
    "en": dict(fam=[EN, "DejaVu Sans"], axis=8, tick=7, leg=7, ann=6,
               lw=1.0, alw=0.8, elw=0.7, ms=3.8, panel=10),
    "zh": dict(fam=[ZH, ZHJ, "DejaVu Sans"], axis=9, tick=8, leg=8, ann=7.5,
               lw=1.0, alw=0.8, elw=0.8, ms=4.0, panel=9),
    "zh_journal": dict(fam=[ZHJ, "DejaVu Sans"], axis=9, tick=7.5, leg=7.5, ann=7,
                       lw=1.0, alw=1.0, elw=0.8, ms=3.6, panel=8),
}
# 目标宽（mm）与高度（mm）
WIDTH = {"en": {"single": 90, "double": 180},
         "zh": {"single": 80, "double": 170},
         "zh_journal": {"single": 80, "double": 170}}
SIZE = {
    "D1": (56, 50), "D2": (70, 62), "D3": (53, 47), "D4": (120, 108),
    "D5": (123, 116), "D6": (129, 121), "D7": (70, 62), "D8": (80, 76),
    "D9": (70, 62), "D10": (132, 125), "D11": (90, 80),
}
SPAN = {"D1": "single", "D2": "single", "D3": "single", "D4": "single",
        "D5": "double", "D6": "double", "D7": "single", "D8": "double",
        "D9": "single", "D10": "double", "D11": "single"}

TXT = {
    "D1": {"x": ("年份", "Year"), "y": ("服务使用率（%）", "Service use rate (%)"),
           "s": (["总体", "城镇", "农村"], ["Overall", "Urban", "Rural"]),
           "v": ("政策实施（2016）", "Policy introduced (2016)")},
    "D2": {"x": ("占比（%）", "Share (%)"),
           "s": (["子女无暇", "价格可负担", "地点便利", "服务时间灵活", "有专业人员",
                  "离家近", "口碑推荐", "有同龄人", "可短期托付", "交通接送", "其他", "无回答"],
                 ["Carer unavailable", "Affordable", "Convenient location", "Flexible hours",
                  "Qualified staff", "Close to home", "Recommended", "Peers present",
                  "Short-term relief", "Transport provided", "Other", "No answer"]),
           "n": ("N = 482（2023 年电话调查）", "N = 482 (2023 telephone survey)")},
    "D3": {"x": ("人均 GDP（千美元，对数轴）", "GDP per capita (thousand USD, log)"),
           "y": ("长护支出占 GDP（%）", "LTC spending (% of GDP)"),
           "r": ("R² = 0.41", "R² = 0.41"),
           "n": ("气泡面积∝65 岁以上人口", "Bubble area ∝ population aged 65+")},
    "D4": {"x1": ("人数", "Persons"), "x2": ("题目（按难度排列）", "Items (ordered by difficulty)"),
           "y": ("Logit（人能力／题目难度）", "Logit (person ability / item difficulty)"),
           "t": (["ADL 穿衣", "ADL 洗澡", "ADL 如厕", "ADL 转移", "IADL 购物", "IADL 做饭",
                  "IADL 用药", "IADL 理财", "认知 记忆", "认知 定向", "情绪 低落", "情绪 焦虑"],
                 ["ADL dressing", "ADL bathing", "ADL toileting", "ADL transfer",
                  "IADL shopping", "IADL cooking", "IADL medication", "IADL finance",
                  "Cognition memory", "Cognition orientation", "Mood depressed",
                  "Mood anxious"]),
           "n": ("N = 468 人、12 题", "N = 468 persons, 12 items")},
    "D5": {"cb": ("覆盖率（%）", "Coverage (%)"),
           "row": (["中西区", "湾仔", "东区", "南区", "油尖旺", "深水埗", "九龙城", "黄大仙",
                    "观塘", "葵青", "荃湾", "屯门", "元朗", "北区"],
                   ["Central", "Wan Chai", "Eastern", "Southern", "Yau Tsim Mong",
                    "Sham Shui Po", "Kowloon City", "Wong Tai Sin", "Kwun Tong",
                    "Kwai Tsing", "Tsuen Wan", "Tuen Mun", "Yuen Long", "North"]),
           "col": (["资助学额", "非资助学额", "资助中心", "非资助中心", "合计"],
                   ["Aided places", "Non-aided places", "Aided centres",
                    "Non-aided centres", "Total"])},
    "D6": {"note": ("分档填色示意（无地理底图，非行政边界）",
                    "Binned fill schematic (no basemap; not administrative boundaries)"),
           "cb": ("覆盖率分档（五等分）", "Coverage quintile"),
           "row": (["中西区", "湾仔", "东区", "南区", "油尖旺", "深水埗", "九龙城", "黄大仙",
                    "观塘", "葵青", "荃湾", "屯门", "元朗", "北区", "大埔", "沙田", "西贡", "离岛"],
                   ["Central", "Wan Chai", "Eastern", "Southern", "Yau Tsim Mong",
                    "Sham Shui Po", "Kowloon City", "Wong Tai Sin", "Kwun Tong",
                    "Kwai Tsing", "Tsuen Wan", "Tuen Mun", "Yuen Long", "North",
                    "Tai Po", "Sha Tin", "Sai Kung", "Islands"])},
    "D7": {"x": ("系数估计值（95% 置信区间）", "Coefficient (95% CI)"),
           "s": (["模型 1", "模型 2"], ["Model 1", "Model 2"]),
           "v": (["政策知晓度", "服务可及性", "经办负担", "制度信任", "城镇", "年龄",
                  "受教育年限", "家庭收入（对数）"],
                 ["Policy awareness", "Service access", "Admin burden", "Institutional trust",
                  "Urban", "Age", "Years of schooling", "Log household income"]),
           "cap": ("图 7　各变量对服务使用概率的系数（95% 置信区间，N = 468）", None)},
    "D8": {"x": ("政策实施相对年份（年）", "Years relative to policy"),
           "y": ("政策效应估计值", "Estimated effect"),
           "v": ("政策实施", "Policy"), "n": ("事前联合检验 F = 0.74（p = 0.60）",
                                            "Pre-trend joint test F = 0.74 (p = 0.60)"),
           "cap": ("图 8　政策实施前后各年效应估计（基准年 -1；浅色带为 95% 置信区间）", None)},
    "D9": {"l": ("年龄组与议题的共现网络", "Co-occurrence network of age groups and issues"),
           "n": ("节点大小＝加权度", "Node size = weighted degree")},
    "D10": {"s": (["第 1 组", "第 2 组"], ["Group 1", "Group 2"]),
            "x1": ("年份", "Year"), "y1": ("参与率（%）", "Participation (%)"),
            "y2": ("占比（%）", "Share (%)"), "x2": "x",
            "x3": ("人均 GDP（千美元）", "GDP per capita (thousand USD)"),
            "y3": ("长护支出（千美元）", "LTC spending (thousand USD)"),
            "row": (["A 区", "B 区", "C 区", "D 区"], ["District A", "District B",
                                                       "District C", "District D"]),
            "col": (["2020", "2021", "2022", "2023", "2024"],
                    ["2020", "2021", "2022", "2023", "2024"])},
    "D11": {"x": ("年龄（岁）", "Age (years)"), "y": ("相对水平", "Relative level"),
            "s": (["神经系统可塑性", "投入需求"], ["Neural plasticity", "Investment required"]),
            "st": (["0—3 岁", "3—6 岁", "6—12 岁", "12—18 岁"],
                   ["0–3 y", "3–6 y", "6–12 y", "12–18 y"])},
}


def _pick(pair, i):
    return pair[i]


def setup(lang):
    st = STYLE[lang]
    plt.rcParams.update({
        "font.family": st["fam"],
        "font.size": st["tick"],
        "axes.titlesize": st["axis"],
        "axes.labelsize": st["axis"],
        "xtick.labelsize": st["tick"],
        "ytick.labelsize": st["tick"],
        "legend.fontsize": st["leg"],
        "axes.unicode_minus": False,
        "axes.linewidth": st["alw"],
        "axes.edgecolor": P[0],
        "axes.labelcolor": P[0],
        "text.color": P[0],
        "xtick.color": P[0], "ytick.color": P[0],
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.width": st["alw"], "ytick.major.width": st["alw"],
        "xtick.major.size": 3.0, "ytick.major.size": 3.0,
        "xtick.minor.width": st["alw"] * 0.75, "ytick.minor.width": st["alw"] * 0.75,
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
        "figure.constrained_layout.use": False,
    })


def _fig(code, lang, figsize=None, extra_h=0):
    setup(lang)
    w = WIDTH[lang][SPAN[code]]
    h = (SIZE[code][0] if lang == "en" else SIZE[code][1]) + extra_h
    if figsize:
        w, h = figsize
    fig = plt.figure(figsize=(w * MM, h * MM))
    if lang == "zh_journal":
        fig.set_layout_engine("constrained", w_pad=0.02, h_pad=0.02,
                              wspace=0.02, hspace=0.02, rect=(0, 0.11, 1, 1))
    else:
        fig.set_layout_engine("constrained", w_pad=0.02, h_pad=0.02,
                              wspace=0.02, hspace=0.02)
    fig._target_w = WIDTH[lang][SPAN[code]] if not figsize else figsize[0]
    fig._w_mm, fig._h_mm = w, h
    return fig


def _caption(fig, text, lang):
    """中文期刊样式：图注压在图的下一行（v2 §6.1「图注在下」）。"""
    if lang != "zh_journal" or not text:
        return
    fig.text(0.012, 0.010, text, fontsize=STYLE[lang]["tick"], ha="left", va="bottom")


def _spines(ax, keep=("left", "bottom"), width=None):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)
        if s in keep:
            ax.spines[s].set_linewidth(width or plt.rcParams["axes.linewidth"])


def _place_labels(fig, ax, nodes, labels, rad_px, fontsize):
    """节点标签定位：16 方向 × 2 距贪心择位，避开节点圆与已放标签，不出轴。"""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    axb = ax.get_window_extent()
    inv = ax.transData.inverted()
    texts = [ax.text(0, 0, lab, fontsize=fontsize, ha="center", va="center", zorder=3)
             for lab in labels]
    fig.canvas.draw()
    boxes = [t.get_window_extent(renderer=r) for t in texts]
    sizes = [(b.x1 - b.x0, b.y1 - b.y0) for b in boxes]
    pts = [ax.transData.transform(p) for p in nodes]
    angles = np.deg2rad(np.arange(0, 360, 22.5))
    placed = []
    for i in sorted(range(len(nodes)), key=lambda k: -rad_px[k]):
        w, h = sizes[i]
        best, bestscore = None, None
        for mult in (1.0, 1.45):
            for a in angles:
                dx, dy = np.cos(a), np.sin(a)
                dist = rad_px[i] + 2 + mult * (abs(dx) * w / 2 + abs(dy) * h / 2)
                cx, cy = pts[i][0] + dx * dist, pts[i][1] + dy * dist
                x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
                sc = 0.0
                if x0 < axb.x0 + 1 or x1 > axb.x1 - 1 or y0 < axb.y0 + 1 or y1 > axb.y1 - 1:
                    sc += 1e5
                for (bx0, by0, bx1, by1) in placed:
                    ox = min(x1, bx1) - max(x0, bx0)
                    oy = min(y1, by1) - max(y0, by0)
                    if ox > 0 and oy > 0:
                        sc += 0.12 * ox * oy
                for j, (px, py) in enumerate(pts):
                    if j == i:
                        continue
                    ex = ((cx - px) / (w / 2 + rad_px[j] + 1.5)) ** 2
                    ey = ((cy - py) / (h / 2 + rad_px[j] + 1.5)) ** 2
                    if ex + ey < 1:
                        sc += 20.0 * rad_px[j] * (1 - (ex + ey))
                if bestscore is None or sc < bestscore:
                    bestscore, best = sc, (cx, cy)
        texts[i].set_position(inv.transform(best))
        cx, cy = best
        placed.append((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return texts


# ---------------------------------------------------------------- D1 折线／时序
def D1(lang="en", figsize=None):
    fig = _fig("D1", lang, figsize)
    ax = fig.add_subplot(111)
    t = TXT["D1"]
    years = np.arange(2004, 2024)
    base = [[38.2, 39.1, 39.6, 40.4, 41.2, 41.0, 42.3, 43.1, 43.8, 44.6,
             47.9, 48.6, 49.4, 50.1, 50.8, 51.0, 52.6, 53.4, 54.1, 55.2],
            [31.5, 32.4, 33.1, 34.0, 34.8, 34.6, 35.9, 36.8, 37.5, 38.4,
             41.6, 42.4, 43.3, 44.1, 44.9, 45.2, 46.9, 47.8, 48.6, 49.7],
            [44.0, 44.9, 45.4, 46.2, 47.0, 47.1, 48.2, 49.0, 49.7, 50.5,
             53.4, 54.1, 54.9, 55.6, 56.3, 56.4, 57.9, 58.7, 59.4, 60.4]]
    st = STYLE[lang]
    for i, y in enumerate(base):
        ax.plot(years, y, "-o", color=P[i + 1], lw=st["lw"], ms=st["ms"],
                mfc="white", mew=0.8, label=t["s"][0 if lang != "en" else 1][i])
    ax.axvline(2016, color=P[0], lw=0.8, ls=(0, (4, 2)), zorder=1)
    if lang == "zh":
        ax.annotate(t["v"][0], xy=(2016.3, 0.04), xycoords=("data", "axes fraction"),
                    fontsize=st["ann"], ha="left", va="bottom")
        for yr in (2004, 2008, 2012, 2016, 2020):
            j = int(yr - 2004)
            for i, y in enumerate(base):
                ax.annotate("%.1f" % y[j], (yr, y[j]),
                            xytext=(2, 4) if yr == 2004 else (0, 4),
                            textcoords="offset points",
                            ha="left" if yr == 2004 else "center", va="bottom",
                            fontsize=st["ann"])
    else:
        ax.annotate(t["v"][1], xy=(2016, ax.get_ylim()[1]),
                    xytext=(4, -2), textcoords="offset points", fontsize=st["ann"],
                    ha="left", va="top")
        for i, y in enumerate(base):
            ax.annotate("%.1f" % y[-1], (years[-1], y[-1]), xytext=(3, 0),
                        textcoords="offset points", ha="left", va="center",
                        fontsize=st["ann"])
    ax.set_xlabel(t["x"][0 if lang != "en" else 1])
    ax.set_ylabel(t["y"][0 if lang != "en" else 1])
    ax.set_xlim(2004, 2022.2 if lang == "en" else 2023.6)
    ax.xaxis.set_major_locator(MultipleLocator(4))
    ax.xaxis.set_minor_locator(MultipleLocator(2))
    _spines(ax)
    ax.margins(y=0.14)
    if lang == "zh":
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=3, fontsize=st["leg"])
    else:
        ax.legend(loc="upper left", ncol=1, fontsize=st["leg"])
    return fig, [P[1], P[2], P[3]]


# ---------------------------------------------------------------- D2 柱／条形
def D2(lang="en", figsize=None):
    fig = _fig("D2", lang, figsize)
    ax = fig.add_subplot(111)
    t = TXT["D2"]
    names = t["s"][0 if lang != "en" else 1]
    share = np.array([88.5, 76.5, 70.7, 67.0, 48.2, 48.2, 47.6, 47.6,
                      46.8, 38.0, 17.2, 4.7])
    ci = np.array([2.1, 2.7, 3.0, 3.1, 3.3, 3.3, 3.3, 3.3, 3.3, 3.2, 2.4, 1.4])
    y = np.arange(len(names))[::-1]
    st = STYLE[lang]
    cols = [P[1]] * len(names)
    for i in range(3):
        cols[i] = P[2]
    ax.barh(y, share, height=0.66, color=cols, edgecolor="none")
    ax.errorbar(share, y, xerr=ci, fmt="none", ecolor=P[0], elinewidth=st["elw"],
                capsize=2.0, capthick=st["elw"])
    for s, yy, c in zip(share, y, ci):
        ax.annotate("%.1f" % s, (s + c + 0.8, yy), va="center", ha="left",
                    fontsize=st["ann"])
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_xlabel(t["x"][0 if lang != "en" else 1])
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_locator(MultipleLocator(20))
    ax.grid(axis="x", zorder=0)
    ax.set_axisbelow(True)
    _spines(ax, ("bottom",))
    ax.tick_params(axis="y", length=0)
    fig.supxlabel(t["n"][0 if lang != "en" else 1], x=0.01, ha="left",
                  fontsize=st["ann"], color=P[0])
    return fig, [P[1], P[2], P[0]]


# ---------------------------------------------------------------- D3 散点／气泡
def D3(lang="en", figsize=None):
    fig = _fig("D3", lang, figsize)
    ax = fig.add_subplot(111)
    t = TXT["D3"]
    rng = np.random.default_rng(20261215)
    n = 24
    gdp = np.array([5.2, 6.1, 7.4, 8.9, 10.4, 12.8, 14.2, 16.5, 18.9, 21.3,
                    23.8, 26.4, 28.9, 31.2, 34.6, 37.8, 41.2, 45.9, 51.3, 56.7,
                    62.4, 68.9, 74.2, 81.5])
    spend = 0.42 + 0.0062 * gdp + rng.normal(0, 0.18, n) + 0.35 * (gdp > 40)
    spend = np.clip(spend, 0.25, 2.6)
    pop = np.array([126, 51, 84, 67, 21, 83, 46, 10, 38, 5.4,
                    17, 60, 9.8, 8.6, 4.2, 11, 2.7, 5.9, 4.6, 3.9,
                    2.6, 8.4, 1.4, 5.3])
    st = STYLE[lang]
    ax.scatter(gdp, spend, s=8 + 1.9 * pop, facecolor=P[1], edgecolor="white",
               linewidth=0.5, alpha=0.9, zorder=2)
    b, a = np.polyfit(np.log10(gdp), spend, 1)
    xx = np.linspace(gdp.min(), gdp.max(), 100)
    ax.plot(xx, a + b * np.log10(xx), color=P[0], lw=0.9, ls="-", zorder=3)
    ax.set_xscale("log")
    ax.set_xlabel(t["x"][0 if lang != "en" else 1])
    ax.set_ylabel(t["y"][0 if lang != "en" else 1])
    ax.annotate(t["r"][0 if lang != "en" else 1], (0.03, 0.94), xycoords="axes fraction",
                fontsize=st["ann"], va="top", ha="left")
    ax.annotate(t["n"][0 if lang != "en" else 1], (0.03, 0.86), xycoords="axes fraction",
                fontsize=st["ann"], va="top", ha="left")
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 20, 30, 50, 80]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "%g" % v))
    ax.xaxis.set_minor_locator(NullLocator())
    _spines(ax)
    ax.margins(x=0.06, y=0.12)
    return fig, [P[1], P[0]]


# ---------------------------------------------------------------- D4 箱线／分布（Wright map）
def D4(lang="en", figsize=None):
    fig = _fig("D4", lang, figsize)
    t = TXT["D4"]
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.45])
    axL = fig.add_subplot(gs[0, 0])
    axR = fig.add_subplot(gs[0, 1], sharey=axL)
    rng = np.random.default_rng(7)
    persons = np.concatenate([rng.normal(-0.25, 0.85, 380), rng.normal(0.55, 0.55, 88)])
    bins = np.arange(-3.0, 3.26, 0.25)
    cnt, edges = np.histogram(persons, bins=bins)
    ctr = (edges[:-1] + edges[1:]) / 2
    st = STYLE[lang]
    axL.barh(ctr, -cnt, height=0.24, color=P[1], edgecolor="white", linewidth=0.4)
    axL.set_xlim(-cnt.max() * 1.12, 0)
    axL.xaxis.set_major_locator(MultipleLocator(20))
    axL.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "%d" % abs(int(v))))
    axL.set_xlabel(t["x1"][0 if lang != "en" else 1], fontsize=st["axis"])
    axL.set_ylabel(t["y"][0 if lang != "en" else 1])
    axL.set_ylim(-3.2, 3.2)
    axL.yaxis.set_major_locator(MultipleLocator(1))
    _spines(axL, ("left", "bottom"))
    axL.tick_params(axis="y", labelleft=True)

    diffs = np.array([-1.85, -1.55, -1.20, -0.95, -0.60, -0.35,
                      0.05, 0.30, 0.55, 0.85, 1.15, 1.50])
    labels = t["t"][0 if lang != "en" else 1]
    order = np.argsort(diffs)
    for rank, i in enumerate(order):
        col = rank % 3
        x0 = 0.06 + 0.315 * col
        axR.plot([x0, x0 + 0.035], [diffs[i]] * 2, color=P[0], lw=0.8)
        axR.text(x0 + 0.045, diffs[i], labels[i], fontsize=st["ann"],
                 va="center", ha="left")
    axR.set_xlim(0, 1)
    axR.set_xticks([])
    axR.set_xlabel(t["x2"][0 if lang != "en" else 1])
    _spines(axR, ("left", "bottom"))
    axR.tick_params(axis="y", left=False, labelleft=False)
    for ax in (axL, axR):
        ax.axhline(0.0, color=P[0], lw=0.6, ls=(0, (2, 2)))
    axL.annotate(t["n"][0 if lang != "en" else 1], (0.02, 1.01), xycoords="axes fraction",
                 fontsize=st["ann"], va="bottom", ha="left")
    return fig, [P[1], P[0]]


# ---------------------------------------------------------------- D5 热力
def D5(lang="en", figsize=None):
    fig = _fig("D5", lang, figsize)
    t = TXT["D5"]
    rng = np.random.default_rng(51)
    M = np.array([
        [42, 55, 61, 48, 51], [70, 38, 66, 52, 55], [88, 72, 79, 64, 71],
        [35, 41, 44, 30, 36], [91, 77, 83, 70, 79], [58, 49, 54, 45, 51],
        [76, 63, 69, 58, 66], [62, 44, 57, 40, 49], [96, 81, 88, 74, 84],
        [47, 36, 42, 33, 38], [66, 58, 60, 49, 57], [83, 69, 74, 61, 70],
        [54, 30, 47, 36, 42], [29, 22, 31, 25, 27]], dtype=float)
    st = STYLE[lang]
    ax = fig.add_subplot(111)
    k_r, k_c = M.shape
    cut = [0, 20, 40, 60, 80, 100.1]
    for i in range(k_r):
        for j in range(k_c):
            v = M[i, j]
            idx = int(np.searchsorted(cut, v, side="right") - 1)
            ax.add_patch(Rectangle((j, k_r - 1 - i), 1, 1, facecolor=RAMP[idx],
                                   edgecolor="white", lw=0.6))
            ax.text(j + 0.5, k_r - 1 - i + 0.5, "%d" % v, ha="center", va="center",
                    fontsize=st["ann"] if lang == "en" else st["tick"],
                    color="white" if idx >= 3 else P[0])
    ax.set_xlim(0, k_c)
    ax.set_ylim(0, k_r)
    ax.set_xticks(np.arange(k_c) + 0.5)
    ax.set_xticklabels(t["col"][0 if lang != "en" else 1], rotation=30, ha="right",
                       rotation_mode="anchor")
    ax.set_yticks(np.arange(k_r) + 0.5)
    ax.set_yticklabels(t["row"][0 if lang != "en" else 1][::-1])
    ax.tick_params(length=0)
    _spines(ax, ())

    from matplotlib.patches import Patch
    handles = [Patch(facecolor=RAMP[i], edgecolor="white",
                     label=["0—19", "20—39", "40—59", "60—79", "80—100"][i]) for i in range(5)]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.20),
              ncol=5, fontsize=st["leg"], title=t["cb"][0 if lang != "en" else 1],
              title_fontsize=st["leg"], columnspacing=1.0, handlelength=1.2)
    return fig, RAMP


# ---------------------------------------------------------------- D6 地图（分档填色示意）
def D6(lang="en", figsize=None):
    fig = _fig("D6", lang, figsize)
    t = TXT["D6"]
    names = t["row"][0 if lang != "en" else 1]
    st = STYLE[lang]
    fig.set_layout_engine("none")
    ax = fig.add_axes([0.025, 0.095, 0.95, 0.865])
    val = [42, 70, 88, 35, 91, 58, 76, 62, 96, 47, 66, 83, 54, 29, 74, 68, 51, 44]
    cut = [0, 20, 40, 60, 80, 100.1]
    pos = []
    for i in range(len(names)):
        row = i // 6
        col = i % 6
        pos.append((col * 1.02 + (0.51 if row % 2 else 0.0), -row * 0.90))
    R = 0.51
    for (x, y), name, v in zip(pos, names, val):
        idx = int(np.searchsorted(cut, v, side="right") - 1)
        ax.add_patch(RegularPolygon((x, y), 6, radius=R, orientation=0,
                                    facecolor=RAMP[idx], edgecolor=P[0], lw=0.4))
        ax.text(x, y, name, ha="center", va="center",
                fontsize=st["ann"], color="white" if idx >= 3 else P[0])
    ax.set_xlim(-0.56, 5.61 + 0.51 + 0.05)
    ax.set_aspect("auto")
    ax.set_axis_off()
    # y 跨度按图幅与轴区尺寸解析算出（1 个 x 单位与 1 个 y 单位等长 → 正六边形不拉伸），
    # 不靠 aspect="equal"，避免把 180 mm 的图挤窄。
    xspan = 5.61 + 0.51 + 0.05 + 0.56
    yspan = xspan * (fig._h_mm * 0.865) / (fig._w_mm * 0.95)
    ax.set_ylim(-2.31 - 0.30 * yspan, -2.31 - 0.30 * yspan + yspan)

    from matplotlib.patches import Patch
    handles = [Patch(facecolor=RAMP[i], edgecolor=P[0], lw=0.4, label=
                     ["0—19", "20—39", "40—59", "60—79", "80—100"][i]) for i in range(5)]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.01),
              ncol=5, fontsize=st["leg"], title=t["cb"][0 if lang != "en" else 1],
              title_fontsize=st["leg"], columnspacing=1.2, handlelength=1.1,
              borderaxespad=0.0)
    ax.annotate(t["note"][0 if lang != "en" else 1], (0.5, 1.0), xycoords="axes fraction",
                ha="center", va="bottom", fontsize=st["ann"])
    return fig, RAMP


# ---------------------------------------------------------------- D7 系数／森林
def D7(lang="en", figsize=None):
    fig = _fig("D7", lang, figsize, extra_h=14 if lang == "zh_journal" else 0)
    t = TXT["D7"]
    st = STYLE[lang]
    if lang == "zh_journal":
        fig.set_layout_engine("none")          # 中文期刊样式：图注与图例各占固定带，手工定轴
        ax = fig.add_axes([0.345, 0.265, 0.60, 0.655])
    else:
        ax = fig.add_subplot(111)
    vars_ = t["v"][0 if lang != "en" else 1]
    b1 = np.array([0.312, 0.186, -0.145, 0.254, 0.092, -0.038, 0.061, 0.118])
    s1 = np.array([0.071, 0.062, 0.058, 0.066, 0.049, 0.021, 0.030, 0.044])
    b2 = np.array([0.281, 0.164, -0.121, 0.223, 0.078, -0.030, 0.055, 0.097])
    s2 = np.array([0.068, 0.060, 0.056, 0.063, 0.047, 0.020, 0.029, 0.042])
    y = np.arange(len(vars_))[::-1].astype(float)
    ax.axvline(0, color=P[0], lw=0.8, ls=(0, (4, 2)), zorder=1)
    ax.errorbar(b1, y - 0.16, xerr=1.96 * s1, fmt="o", ms=st["ms"], mfc="white",
                mew=0.9, mec=P[1], ecolor=P[1], elinewidth=st["elw"], capsize=2.0,
                label=t["s"][0 if lang != "en" else 1][0], zorder=3)
    ax.errorbar(b2, y + 0.16, xerr=1.96 * s2, fmt="s", ms=st["ms"] * 0.85, mfc=P[1],
                mew=0.6, mec=P[1], ecolor=P[1], elinewidth=st["elw"] * 0.9, capsize=2.0,
                alpha=0.85, label=t["s"][0 if lang != "en" else 1][1], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(vars_)
    ax.set_xlabel(t["x"][0 if lang != "en" else 1])
    ax.xaxis.set_major_locator(MultipleLocator(0.2))
    ax.margins(y=0.14)
    if lang == "zh_journal":
        _spines(ax, ("left", "right", "top", "bottom"), 1.0)
        ax.tick_params(direction="in", length=3.0, top=False, right=False)
        ax.legend(loc="lower left", bbox_to_anchor=(0.345, 0.078), ncol=2,
                  bbox_transform=fig.transFigure, fontsize=st["leg"])
    else:
        _spines(ax)
        ax.tick_params(axis="y", length=0)
        ax.legend(loc="lower right", ncol=1, fontsize=st["leg"])
    _caption(fig, t["cap"][0], lang)
    return fig, [P[1]]


# ---------------------------------------------------------------- D8 平行趋势／事件研究
def D8(lang="en", figsize=None):
    fig = _fig("D8", lang, figsize, extra_h=14 if lang == "zh_journal" else 0)
    t = TXT["D8"]
    st = STYLE[lang]
    if lang == "zh_journal":
        fig.set_layout_engine("none")
        ax = fig.add_axes([0.105, 0.295, 0.855, 0.605])
    else:
        ax = fig.add_subplot(111)
    k = np.arange(-5, 6)
    b = np.array([0.02, -0.03, 0.01, 0.00, 0.00, 0.18, 0.26, 0.31, 0.35, 0.34, 0.33])
    se = np.array([0.073, 0.068, 0.061, 0.055, 0.055, 0.066, 0.071, 0.075, 0.079, 0.077, 0.076])
    lo, hi = b - 1.96 * se, b + 1.96 * se
    ax.axhline(0, color=P[0], lw=0.8)
    ax.axvline(0, color=P[0], lw=0.7, ls=(0, (5, 2)))
    ax.fill_between(k, lo, hi, color=P[1], alpha=0.16, lw=0)
    ax.plot(k, lo, color=P[1], lw=0.6, ls=(0, (3, 2)))
    ax.plot(k, hi, color=P[1], lw=0.6, ls=(0, (3, 2)))
    ax.plot(k, b, "-o", color=P[0], mfc="white", mew=0.9, ms=st["ms"] + 0.4,
            lw=st["lw"], zorder=3)
    ax.annotate(t["v"][0 if lang != "en" else 1], xy=(0.35, hi.max() * 0.86),
                fontsize=st["ann"], ha="left", va="bottom")
    ax.set_xlabel(t["x"][0 if lang != "en" else 1])
    ax.set_ylabel(t["y"][0 if lang != "en" else 1])
    ax.set_xticks(k)
    ax.annotate(t["n"][0 if lang != "en" else 1], (0.02, 0.96), xycoords="axes fraction",
                fontsize=st["ann"], va="top", ha="left")
    ax.margins(x=0.02, y=0.16)
    if lang == "zh_journal":
        _spines(ax, ("left", "right", "top", "bottom"), 1.0)
        ax.tick_params(direction="in", length=3.0)
    else:
        _spines(ax)
    _caption(fig, t["cap"][0], lang)
    return fig, [P[0], P[1]]


# ---------------------------------------------------------------- D9 网络
NODES = ["长期护理保险", "医保统筹", "经办能力", "基层卫生", "家庭照护", "养老服务",
         "财政投入", "部门协同", "数字平台", "资格评估", "失能等级", "服务包",
         "定点机构", "照护者支持", "喘息服务", "医养结合", "待遇水平", "覆盖范围"]
NODES_EN = ["LTC insurance", "Health insurance pooling", "Administrative capacity",
            "Primary care", "Family care", "Elderly services", "Fiscal input",
            "Inter-agency coordination", "Digital platform", "Eligibility assessment",
            "Disability grading", "Service package", "Designated providers",
            "Carer support", "Respite care", "Medical-nursing integration",
            "Benefit level", "Coverage"]
EDGES = [("长期护理保险", "医保统筹", 9), ("长期护理保险", "资格评估", 7),
         ("长期护理保险", "失能等级", 6), ("长期护理保险", "服务包", 5),
         ("长期护理保险", "待遇水平", 8), ("长期护理保险", "覆盖范围", 6),
         ("长期护理保险", "定点机构", 5), ("医保统筹", "财政投入", 6),
         ("医保统筹", "部门协同", 7), ("经办能力", "数字平台", 6),
         ("经办能力", "资格评估", 5), ("经办能力", "基层卫生", 4),
         ("基层卫生", "家庭照护", 5), ("基层卫生", "医养结合", 4),
         ("家庭照护", "照护者支持", 6), ("家庭照护", "喘息服务", 5),
         ("家庭照护", "养老服务", 7), ("养老服务", "医养结合", 5),
         ("养老服务", "定点机构", 4), ("财政投入", "服务包", 3),
         ("部门协同", "数字平台", 4), ("部门协同", "定点机构", 3),
         ("数字平台", "资格评估", 4), ("失能等级", "服务包", 5),
         ("失能等级", "资格评估", 6), ("照护者支持", "喘息服务", 4),
         ("待遇水平", "服务包", 3), ("覆盖范围", "待遇水平", 5),
         ("医养结合", "定点机构", 3), ("基层卫生", "数字平台", 3)]


def _graph():
    G = nx.Graph()
    G.add_nodes_from(NODES)
    for a, b, w in EDGES:
        G.add_edge(a, b, weight=w)
    return G


def export_gephi():
    G = _graph()
    idx = {n: "n%02d" % (i + 1) for i, n in enumerate(NODES)}
    deg = dict(G.degree(weight="weight"))
    pn = os.path.join(DATA, "gephi_nodes.csv")
    pe = os.path.join(DATA, "gephi_edges.csv")
    with open(pn, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Id", "Label", "Label_en", "Degree", "WeightedDegree"])
        for i, n in enumerate(NODES):
            w.writerow([idx[n], n, NODES_EN[i], G.degree(n), deg[n]])
    with open(pe, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Source", "Target", "Weight", "Type"])
        for a, b, d in G.edges(data=True):
            w.writerow([idx[a], idx[b], d["weight"], "Undirected"])
    return pn, pe


def D9(lang="en", figsize=None):
    fig = _fig("D9", lang, figsize)
    t = TXT["D9"]
    st = STYLE[lang]
    ax = fig.add_subplot(111)
    G = _graph()
    pos = nx.spring_layout(G, seed=42, k=1.35, iterations=600)
    deg = dict(G.degree(weight="weight"))
    dmax = max(deg.values())
    for a, b, d in G.edges(data=True):
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="#6E6E6E",
                lw=0.25 + 0.14 * d["weight"], alpha=0.85, zorder=1,
                solid_capstyle="round")
    for n in G.nodes():
        size = 18 + 110 * deg[n] / dmax
        ax.scatter(pos[n][0], pos[n][1], s=size, facecolor="white", edgecolor=P[0],
                   linewidth=0.8, zorder=2)
    ax.set_axis_off()
    ax.margins(0.17)
    px_per_pt = fig.dpi / 72.0
    rad = [(18 + 110 * deg[n] / dmax) for n in G.nodes()]
    _place_labels(fig, ax, [pos[n] for n in G.nodes()],
                  NODES if lang != "en" else NODES_EN,
                  [((s / np.pi) ** 0.5) * px_per_pt for s in rad], st["ann"])
    ax.annotate(t["l"][0 if lang != "en" else 1], (0.5, 1.0), xycoords="axes fraction",
                ha="center", va="bottom", fontsize=st["axis"])
    ax.annotate(t["n"][0 if lang != "en" else 1], (0.0, 0.0), xycoords="axes fraction",
                ha="left", va="bottom", fontsize=st["ann"])
    return fig, [P[0], "#6E6E6E"]


# ---------------------------------------------------------------- D10 组合面板
def D10(lang="en", figsize=None):
    fig = _fig("D10", lang, figsize)
    t = TXT["D10"]
    st = STYLE[lang]
    gs = fig.add_gridspec(2, 2, wspace=0.26, hspace=0.34)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 0])
    ax4 = fig.add_subplot(gs[1, 1])

    years = np.arange(2015, 2025)
    s1 = np.array([41.2, 42.4, 43.6, 44.9, 46.1, 47.0, 48.4, 49.9, 51.2, 52.6])
    s2 = np.array([33.8, 34.6, 35.5, 36.6, 37.8, 39.1, 40.5, 41.8, 43.0, 44.4])
    for i, s in enumerate([s1, s2]):
        ax1.plot(years, s, "-o", color=P[i + 1], ms=st["ms"] * 0.85, mfc="white",
                 mew=0.8, lw=st["lw"] * 0.9,
                 label=t["s"][0 if lang != "en" else 1][i])
    ax1.set_xlabel(t["x1"][0 if lang != "en" else 1], fontsize=st["axis"])
    ax1.set_ylabel(t["y1"][0 if lang != "en" else 1], fontsize=st["axis"])
    ax1.set_xticks([2015, 2018, 2021, 2024])
    ax1.legend(loc="upper left", fontsize=st["leg"])
    _spines(ax1)

    xs = np.arange(5)
    v = np.array([22.4, 31.8, 45.6, 58.2, 66.9])
    ax2.bar(xs, v, width=0.62, color=P[3], edgecolor="none")
    ax2.set_xticks(xs)
    ax2.set_xticklabels(t["col"][0 if lang != "en" else 1])
    ax2.set_ylabel(t["y2"][0 if lang != "en" else 1], fontsize=st["axis"])
    for x, yv in zip(xs, v):
        ax2.annotate("%.1f" % yv, (x, yv), xytext=(0, 2), textcoords="offset points",
                     ha="center", va="bottom", fontsize=st["ann"])
    ax2.set_ylim(0, 78)
    ax2.grid(axis="y", zorder=0)
    ax2.set_axisbelow(True)
    _spines(ax2)

    rng = np.random.default_rng(31)
    x3 = np.array([5.4, 7.8, 9.6, 12.1, 14.8, 17.2, 20.5, 23.8, 27.4, 31.6,
                   36.9, 42.2, 48.7, 55.3, 62.8, 71.5])
    y3 = 0.4 + 0.011 * x3 + rng.normal(0, 0.11, len(x3))
    ax3.scatter(x3, y3, s=14, facecolor=P[1], edgecolor="white", linewidth=0.4)
    bb, aa = np.polyfit(x3, y3, 1)
    xx = np.linspace(x3.min(), x3.max(), 50)
    ax3.plot(xx, aa + bb * xx, color=P[0], lw=0.8)
    ax3.set_xlabel(t["x3"][0 if lang != "en" else 1], fontsize=st["axis"])
    ax3.set_ylabel(t["y3"][0 if lang != "en" else 1], fontsize=st["axis"])
    _spines(ax3)

    M = np.array([[62, 48, 71, 55], [44, 58, 39, 61], [76, 52, 68, 47],
                  [51, 66, 43, 72]], dtype=float)
    cut = [0, 20, 40, 60, 80, 100.1]
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            idx = int(np.searchsorted(cut, M[i, j], side="right") - 1)
            ax4.add_patch(Rectangle((j, M.shape[0] - 1 - i), 1, 1, facecolor=RAMP[idx],
                                    edgecolor="white", lw=0.6))
            ax4.text(j + 0.5, M.shape[0] - 1 - i + 0.5, "%d" % M[i, j], ha="center",
                     va="center", fontsize=st["ann"],
                     color="white" if idx >= 3 else P[0])
    ax4.set_xlim(0, 4)
    ax4.set_ylim(0, 4)
    ax4.set_xticks(np.arange(4) + 0.5)
    ax4.set_xticklabels(t["col"][0 if lang != "en" else 1][:4], rotation=0)
    ax4.set_yticks(np.arange(4) + 0.5)
    ax4.set_yticklabels(t["row"][0 if lang != "en" else 1][::-1])
    ax4.tick_params(length=0)
    _spines(ax4, ())

    for ax, lab in zip((ax1, ax2, ax3, ax4), ["(a)", "(b)", "(c)", "(d)"]):
        ax.annotate(lab, (-0.20, 1.08), xycoords="axes fraction", fontsize=st["panel"],
                    fontweight="normal" if lang == "zh_journal" else "bold",
                    va="top", ha="left")
    return fig, [P[1], P[2], P[3], P[0]]


# ---------------------------------------------------------------- D11 示意性数值
def D11(lang="en", figsize=None):
    fig = _fig("D11", lang, figsize)
    t = TXT["D11"]
    st = STYLE[lang]
    ax = fig.add_subplot(111)
    age = np.linspace(0, 18, 400)
    plas = 1 / (1 + np.exp((age - 4.2) / 1.6))
    inv = 1 - 1 / (1 + np.exp((age - 2.4) / 2.6))
    ax.plot(age, plas, color=P[1], lw=st["lw"] * 1.4, label=t["s"][0 if lang != "en" else 1][0])
    ax.plot(age, inv, color=P[2], lw=st["lw"] * 1.4, ls=(0, (4, 2)),
            label=t["s"][0 if lang != "en" else 1][1])
    ax.set_xlim(0, 18)
    ax.set_ylim(-0.13, 1.06)          # 底部留一条空带放阶段标签，不压刻度文字
    ax.set_yticks([])
    ax.set_xticks([0, 3, 6, 12, 18])
    ax.set_xticklabels(["0", "3", "6", "12", "18"])
    fig.supxlabel(t["x"][0 if lang != "en" else 1], fontsize=st["axis"])
    ax.set_ylabel(t["y"][0 if lang != "en" else 1])
    for x in (3, 6, 12):
        ax.axvline(x, color="#BBBBBB", lw=0.5, ls=(0, (1, 2)), zorder=0,
                   ymin=0.0, ymax=0.885)
    stg = t["st"][0 if lang != "en" else 1]
    cx = [1.5, 4.5, 9.0, 15.0]
    for c, s in zip(cx, stg):
        ax.annotate(s, (c, -0.085), ha="center", va="top",
                    fontsize=st["ann"], color="#444444")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.10), ncol=2, fontsize=st["leg"])
    _spines(ax)
    return fig, [P[1], P[2]]


FUNCS = {"D1": D1, "D2": D2, "D3": D3, "D4": D4, "D5": D5, "D6": D6,
         "D7": D7, "D8": D8, "D9": D9, "D10": D10, "D11": D11}


def render(code, lang, figsize=None):
    fig, colors = FUNCS[code](lang=lang, figsize=figsize)
    stem = "%s_%s" % (code, lang)
    png = os.path.join(OUT, stem + ".png")
    pdf = os.path.join(OUT, stem + ".pdf")
    fig.savefig(png, dpi=300)
    fig.savefig(pdf)
    w_mm = fig._target_w
    h_mm = fig.get_size_inches()[1] * 25.4
    plt.close(fig)
    meta = {"code": code, "lang": lang, "stem": stem, "target_w_mm": w_mm,
            "figsize_mm": [round(w_mm, 2), round(h_mm, 2)],
            "span": "单栏" if SPAN[code] == "single" else "通栏",
            "colors": list(colors),
            "font_min_pt": min(STYLE[lang][k] for k in ("axis", "tick", "leg", "ann"))}
    print("写出 %-10s %5.1f×%5.1f mm  %s" % (stem, w_mm, h_mm, " ".join(colors)))
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code", nargs="?", help="D1–D11")
    ap.add_argument("--lang", default="en", choices=["en", "zh", "zh_journal"])
    ap.add_argument("--figsize", default="", help="宽x高（mm），如 90x56")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--journal", action="store_true", help="另加 D7/D8 中文期刊样式")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print(" ".join(FUNCS))
        return
    for note in _font_note:
        print("字体：", note)
    if not _font_note:
        print("字体：英文 %s；中文 %s；中文期刊 %s" % (EN, ZH, ZHJ))
    fs = None
    if a.figsize:
        w, h = a.figsize.lower().split("x")
        fs = (float(w), float(h))
    metas = []
    if a.all:
        for code in FUNCS:
            for lang in ("zh", "en"):
                metas.append(render(code, lang))
        if a.journal:
            for code in ("D7", "D8"):
                metas.append(render(code, "zh_journal"))
        export_gephi()
        print("Gephi 导入件：data/gephi_nodes.csv、data/gephi_edges.csv")
    else:
        if not a.code:
            ap.error("给一个 D 码，或 --all")
        metas.append(render(a.code.upper(), a.lang, fs))
    p = os.path.join(OUT, "_manifest.json")
    old = []
    if os.path.exists(p):
        old = json.load(open(p, encoding="utf-8"))
    keep = {(m["stem"]): m for m in old}
    for m in metas:
        keep[m["stem"]] = m
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(list(keep.values()), fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
