# -*- coding: utf-8 -*-
"""
结构图模板库 v3 —— T01–T14（沿用 v2 骨架）＋ P1–P9（本批 457 件实测新增）
画布 33.87 × 19.05 cm，四边各留 1.5 cm。只用 rect / label / line / elbow 四个原语。
字号只走 FS 阶梯；每页填充 ≤2 色；形状不直接 add_shape / add_textbox。
用法：
    python struct_templates.py                 # 23 页 → renders/struct/struct_all.pptx ＋ 逐页 PNG
    python struct_templates.py T05             # 单页 → renders/struct/T05.pptx ＋ PNG
    python struct_templates.py --lang en T05   # 英文套（Arial）
    python struct_templates.py --list
"""
import os
import sys
import json
import shutil
import subprocess

from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree

# ══════════════════════════════════════════════════════════════════════
# PARAMS —— 中英文两套，全部可调参数集中在此
# 出处：绘图模板库（v2）§四「通用参数」；hex 值取 v2 §一 主色频次前五位
# ══════════════════════════════════════════════════════════════════════
PARAMS = {
    "zh": {
        "font": "Microsoft YaHei",
        "canvas": (33.87, 19.05),      # v2 §四 画布
        "margin": 1.5,                  # v2 §四 安全边
        "box_lw": 1.0,                  # v2 §四 框线 1.0–1.5
        "arrow_lw": 1.5,                # v2 §四 箭头线 1.5–2.0
        "head": "lg",                   # v2 §四 箭头头部 中等
        "fill": "#D9D9D9",              # v2 §一 主色第 2 位（38 次）
        "fill2": "#BFBFBF",             # v2 §一 主色第 5 位（14 次）
        "gray": "#595959",              # 层级小字（v2 §一 灰阶）
        "note_color": "#000000",        # v2 §6.1 图注 11 pt 全黑
        "title_lv": 0, "node_lv": 1, "sub_lv": 2, "meta_lv": 3, "note_lv": 4,
        "max_chars": 15,                # v2 §四 框内字数
        "note_lines": 3,                # v2 §6.3 图注三句以内
    },
    "en": {
        "font": "Arial",
        "canvas": (33.87, 19.05),
        "margin": 1.5,
        "box_lw": 1.0,
        "arrow_lw": 1.5,
        "head": "lg",
        "fill": "#D9D9D9",
        "fill2": "#BFBFBF",
        "gray": "#595959",
        "note_color": "#000000",
        "title_lv": 0, "node_lv": 1, "sub_lv": 2, "meta_lv": 3, "note_lv": 4,
        "max_chars": 15,
        "note_lines": 3,
    },
}

LANG = os.environ.get("STRUCT_LANG", "zh")

W, H = 33.87, 19.05
M = 1.5
BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x59, 0x59, 0x59)
LGRAY = RGBColor(0xD9, 0xD9, 0xD9)
DGRAY = RGBColor(0xBF, 0xBF, 0xBF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FS = {0: 24, 1: 20, 2: 16, 3: 14, 4: 11}   # 字号阶梯（v2 §四）
FILLS = {"LGRAY": LGRAY, "DGRAY": DGRAY}

TITLE_Y, TITLE_H = 1.5, 1.0
NOTE_Y, NOTE_H = 15.2, 1.9
BODY_TOP = 3.0
USABLE_W = W - 2 * M                      # 30.87
CX = M + USABLE_W / 2                     # 16.935

GEO = []          # 记录本页所有形状，供自检打印


def P(k):
    return PARAMS[LANG][k]


def tx(zh, en):
    return zh if LANG == "zh" else en


# ══════════════════════════════════════════════════════════════════════
# 四个原语
# ══════════════════════════════════════════════════════════════════════
def _no_style(sp):
    """删 p:style，否则主题带出灰影（v2 §四 硬约束 1）"""
    el = sp._element
    st = el.find(qn("p:style"))
    if st is not None:
        el.remove(st)


def _font(run, size, bold, color):
    run.font.size = Pt(FS[min(size, 4)])
    run.font.bold = bold
    run.font.name = P("font")
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", P("font"))


def rect(slide, x, y, w, h, text="", level=2, shape="box", fill=None, dash=False,
         bold=False, lw=None, align=PP_ALIGN.CENTER, gid=None):
    lw = P("box_lw") if lw is None else lw
    shp = {"box": MSO_SHAPE.RECTANGLE, "ellipse": MSO_SHAPE.OVAL,
           "chevron": MSO_SHAPE.CHEVRON, "diamond": MSO_SHAPE.DIAMOND,
           "rbrace": MSO_SHAPE.RIGHT_BRACE}[shape]
    s = slide.shapes.add_shape(shp, Cm(x), Cm(y), Cm(w), Cm(h))
    s.name = "B|" + str(gid or "-")      # 层标签：自检按此判「同层等宽等高」
    _no_style(s)
    s.line.width = Pt(lw)
    s.line.color.rgb = BLACK
    if dash:
        s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if fill is not None:
        s.fill.solid()
        s.fill.fore_color.rgb = FILLS[fill] if isinstance(fill, str) else fill
    else:
        s.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Cm(0.12)
    tf.margin_top = tf.margin_bottom = Cm(0.04)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    _font(r, level, bold, BLACK)
    GEO.append({"kind": "box", "x": x, "y": y, "w": w, "h": h, "gid": gid,
                "dash": dash, "fill": fill, "lv": level, "shape": shape, "text": text})
    return {"x": x, "y": y, "w": w, "h": h}


def label(slide, x, y, w, h, text, level=3, align=PP_ALIGN.LEFT, bold=False, color=None):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.name = "L"
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Cm(0)
    tf.margin_top = tf.margin_bottom = Cm(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    _font(r, level, bold, color or BLACK)
    GEO.append({"kind": "label", "x": x, "y": y, "w": w, "h": h, "gid": None,
                "dash": False, "fill": None, "lv": level, "text": text})
    return {"x": x, "y": y, "w": w, "h": h}


def line(slide, x1, y1, x2, y2, arrow=False, dash=False, lw=None, head=None, deco=False):
    lw = P("arrow_lw") if lw is None else lw
    head = head or P("head")
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    c.name = "D" if deco else "C"      # D＝装饰线（时间轴等），自检不按结构箭头判
    _no_style(c)
    c.line.width = Pt(lw)
    c.line.color.rgb = BLACK
    if dash:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if arrow:
        ln = c.line._get_or_add_ln()
        te = etree.SubElement(ln, qn("a:tailEnd"))
        te.set("type", "triangle")
        te.set("w", head)
        te.set("len", head)
    GEO.append({"kind": "line", "p1": (x1, y1), "p2": (x2, y2), "arrow": arrow,
                "dash": dash, "lw": lw})
    return c


def elbow(slide, pts, arrow=True, dash=False, lw=None, head=None):
    for i in range(len(pts) - 1):
        line(slide, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
             arrow=(arrow and i == len(pts) - 2), dash=dash, lw=lw, head=head)


# ══════════════════════════════════════════════════════════════════════
# 排版助手（只调用上面四个原语）
# ══════════════════════════════════════════════════════════════════════
def _side(b, s):
    if s == "t":
        return (b["x"] + b["w"] / 2, b["y"])
    if s == "b":
        return (b["x"] + b["w"] / 2, b["y"] + b["h"])
    if s == "l":
        return (b["x"], b["y"] + b["h"] / 2)
    if s == "r":
        return (b["x"] + b["w"], b["y"] + b["h"] / 2)


def arw(slide, a, b, sa=None, sb=None, dash=False, lw=None, label_text=None,
        lv=4, lx=None, ly=None, lw_box=4.2, head=None):
    """从 a 的 sa 边到 b 的 sb 边画直角折线；端点严格落在框边"""
    ax, ay = a["x"] + a["w"] / 2, a["y"] + a["h"] / 2
    bx, by = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    if sa is None:
        sa = "b" if by > ay else ("t" if by < ay else "r" if bx > ax else "l")
    if sb is None:
        sb = {"b": "t", "t": "b", "r": "l", "l": "r"}[sa]
    p1, p2 = _side(a, sa), _side(b, sb)
    if abs(p1[0] - p2[0]) < 0.02 or abs(p1[1] - p2[1]) < 0.02:
        line(slide, p1[0], p1[1], p2[0], p2[1], arrow=True, dash=dash, lw=lw, head=head)
    elif sa in ("b", "t"):
        my = (p1[1] + p2[1]) / 2
        elbow(slide, [p1, (p1[0], my), (p2[0], my), p2], dash=dash, lw=lw, head=head)
    else:
        mx = (p1[0] + p2[0]) / 2
        elbow(slide, [p1, (mx, p1[1]), (mx, p2[1]), p2], dash=dash, lw=lw, head=head)
    if label_text:
        label(slide, (lx if lx is not None else (p1[0] + p2[0]) / 2 - lw_box / 2),
              (ly if ly is not None else (p1[1] + p2[1]) / 2 - 0.55), lw_box, 0.55,
              label_text, lv, align=PP_ALIGN.CENTER, color=GRAY)


def row(x0, y, w, h, n, gap, gid, texts, level=3, **kw):
    out = []
    for i in range(n):
        out.append(rect(CUR[0], x0 + i * (w + gap), y, w, h, texts[i], level, gid=gid, **kw))
    return out


def col(x, y0, w, h, n, gap, gid, texts, level=3, **kw):
    out = []
    for i in range(n):
        out.append(rect(CUR[0], x, y0 + i * (h + gap), w, h, texts[i], level, gid=gid, **kw))
    return out


CUR = [None]      # 当前 slide，供 row/col 用


def head(s, text):
    label(s, M, TITLE_Y, USABLE_W, TITLE_H, text, 0, bold=True)


def note(s, text):
    label(s, M, NOTE_Y, USABLE_W, NOTE_H, text, 4, color=BLACK)


# ══════════════════════════════════════════════════════════════════════
# T01–T14（骨架沿用 v2 §二；坐标按安全边与等宽等高重排）
# ══════════════════════════════════════════════════════════════════════
def T01(s):
    """T01 三层夹一带｜两组条件汇到同一结果的概览＋展开｜S01-20  S03-013  S07-022"""
    head(s, tx("T01  三层夹一带：上层概览／中层条件／下层结果",
               "T01  Three bands: overview / conditions / outcomes"))
    n = 4
    w, gap = 6.0, 1.2
    x0 = M + (USABLE_W - (n * w + (n - 1) * gap)) / 2
    x0 = round(x0, 2)
    top = [rect(s, x0 + i * (w + gap), 3.1, w, 1.6, tx(f"阶段 {i+1}", f"Stage {i+1}"),
                2, "ellipse", gid="L1") for i in range(n)]
    for i in range(n - 1):
        arw(s, top[i], top[i + 1], "r", "l")
    line(s, M, 5.45, W - M, 5.45, dash=True, lw=0.75)
    label(s, M, 5.55, 8.0, 0.55, tx("细版：条件与其判据", "detail: condition and its test"), 4, color=GRAY)
    up = [rect(s, x0 + i * (w + gap), 6.25, w, 1.5, tx(f"条件 {i+1}", f"Condition {i+1}"),
               2, gid="L2") for i in range(n)]
    dn = [rect(s, x0 + i * (w + gap), 8.55, w, 1.5, tx(f"判据 {i+1}", f"Test {i+1}"),
               3, "box", dash=True, gid="L3") for i in range(n)]
    for i in range(n):
        arw(s, up[i], dn[i])
    agg = rect(s, M, 11.05, USABLE_W, 1.35,
               tx("四个条件的联合判据：同时满足才进入结果", "Joint test: all four conditions hold"),
               3, gid="AGG")
    for i in range(n):
        px = x0 + i * (w + gap) + w / 2
        arw(s, dn[i], {"x": px - 0.01, "y": agg["y"], "w": 0.02, "h": agg["h"]}, "b", "t")
    ex = rect(s, 19.6, 13.0, 5.4, 1.6, tx("退出：不再申请", "Exit"), 2, fill="LGRAY", gid="OUT")
    st = rect(s, 26.2, 13.0, 5.4, 1.6, tx("留下：继续使用", "Stay"), 2, gid="OUT")
    arw(s, agg, ex, "b", "t")
    arw(s, agg, st, "b", "t")
    note(s, tx("读法：上层横读即结论，中层展开条件与判据，下层两个框是结果分岔。"
               "浅底框为本组新增项。虚线框＝判据层，不代表证据弱（v2 §5.1）。",
               "Read: top band is the claim, middle expands conditions, bottom splits outcomes. "
               "Shaded box is added by this group. Dashed = layer, not weaker evidence."))


def T02(s):
    """T02 回字四区块｜场景—成因—机制—结果—未决压进一页｜S03-020"""
    head(s, tx("T02  回字四区块：顶带／左列／中央／右列／底带",
               "T02  Four blocks: top band / left / centre / right / bottom"))
    tb = rect(s, M, 3.0, USABLE_W, 1.5, "", 2, dash=True, gid="BAND")
    label(s, M + 0.3, 3.0, 18.0, 1.5, tx("研究场景：这套制度是什么", "Research setting: what this case is"), 2)
    lc = rect(s, M, 4.85, 5.1, 7.85, "", 2, dash=True, gid="LC")
    cc = rect(s, 7.45, 4.85, 17.6, 7.85, "", 2, dash=True, gid="CC")
    rc = rect(s, 25.9, 4.85, 6.0, 7.85, "", 2, dash=True, gid="RC")
    for i in range(4):
        rect(s, 1.8, 5.15 + i * 1.85, 4.5, 1.5, tx(f"成因 {i+1}", f"Origin {i+1}"), 3, gid="OR")
    for i in range(4):
        rect(s, 26.2, 5.15 + i * 1.85, 5.4, 1.5, tx(f"结果 {i+1}", f"Result {i+1}"), 3, gid="RE")
    f1 = rect(s, 8.0, 5.15, 8.2, 2.2, tx("面向 1", "Field 1"), 3, gid="FLD")
    f2 = rect(s, 16.6, 5.15, 8.2, 2.2, tx("面向 2", "Field 2"), 3, gid="FLD")
    core = rect(s, 8.0, 7.95, 16.8, 1.8, tx("核心机制（结论只落在这里）", "Core mechanism (claim lives here)"),
                2, fill="LGRAY", bold=True, gid="CORE")
    f3 = rect(s, 8.0, 10.25, 8.2, 2.2, tx("面向 3", "Field 3"), 3, gid="FLD")
    f4 = rect(s, 16.6, 10.25, 8.2, 2.2, tx("面向 4", "Field 4"), 3, gid="FLD")
    bb = rect(s, M, 13.0, USABLE_W, 1.5, "", 2, dash=True, gid="BAND")
    label(s, M + 0.3, 13.0, 24.0, 1.5, tx("这张图不管什么：边界与未决问题", "What this framework does not settle"), 2)
    arw(s, tb, cc, "b", "t")
    arw(s, lc, cc, "r", "l")
    arw(s, cc, rc, "r", "l")
    arw(s, cc, bb, "b", "t")
    note(s, tx("读法：顶带与底带只交代语境与边界，不写结论；结论只能在中央核心带。"
               "左右列各四框与中央两排无法逐行对齐，改用容器级连线（本批实测同此）。",
               "Read: bands state context and boundaries only; the claim sits on the core band. "
               "Side columns cannot row-align with the 2x2 centre, so arrows join containers."))


def T03(s):
    """T03 双栏镜像＋中轴槽位｜两侧一一对应、逐行比较｜S04-033"""
    head(s, tx("T03  双栏镜像＋中轴槽位：左右各一套，中列逐行对位",
               "T03  Mirrored columns with a central slot column"))
    lw_, gap = 11.6, 1.3
    total = 2 * lw_ + gap * 2 + 4.0
    x0 = round(M + (USABLE_W - total) / 2, 2)
    xL, xM, xR = x0, x0 + lw_ + gap, x0 + lw_ + gap + 4.0 + gap
    label(s, xL, 3.05, lw_, 0.7, tx("制度：设定的条件", "Institution"), 2, PP_ALIGN.CENTER, bold=True)
    label(s, xR, 3.05, lw_, 0.7, tx("使用者：手上的能力", "People"), 2, PP_ALIGN.CENTER, bold=True)
    rect(s, xL, 3.9, lw_, 10.0, "", 2, dash=True, gid="C1")
    rect(s, xR, 3.9, lw_, 10.0, "", 2, dash=True, gid="C2")
    for i in range(4):
        y = 4.3 + i * 2.3
        a = rect(s, xL + 0.3, y, lw_ - 0.6, 2.0, tx(f"制度项 {i+1}", f"Item A{i+1}"), 3, gid="LA")
        b = rect(s, xR + 0.3, y, lw_ - 0.6, 2.0, tx(f"能力项 {i+1}", f"Item B{i+1}"), 3, gid="LB")
        m = rect(s, xM, y + 0.25, 4.0, 1.5, tx(f"维度 {i+1}", f"Slot {i+1}"), 2, "ellipse",
                 gid="SL", fill="LGRAY")
        arw(s, a, m, "r", "l")
        arw(s, m, b, "r", "l")
    note(s, tx("读法：一行一个维度，行数＝维度数；左右行数必须相等且严格对齐（v2 §二 T03）。",
               "Read: one dimension per row; both sides must have equal rows, strictly aligned."))


def T04(s):
    """T04 编号路径＋梗阻标记｜谁走通了几条、卡在哪｜S04-020"""
    head(s, tx("T04  编号路径＋梗阻标记：哪条路走得通、哪条卡住",
               "T04  Numbered pathways with blocked gates"))
    rect(s, M, 4.4, 2.6, 8.4, tx("制度边界", "Boundary"), 3, fill="LGRAY", gid="BAR")
    mid = rect(s, 4.6, 4.4, 10.0, 8.4, "", 2, dash=True, gid="MID")
    label(s, 4.75, 12.05, 9.7, 0.5, tx("内部：使用者手里有什么", "Internal: what the user has"), 4, color=GRAY)
    sup = rect(s, 4.9, 5.9, 4.0, 1.9, tx("供给", "Supply"), 3, gid="IN")
    dem = rect(s, 10.1, 5.9, 4.0, 1.9, tx("需求", "Demand"), 3, gid="IN")
    mis = rect(s, 4.9, 9.4, 9.2, 1.9, tx("中间失配：对不上的那一环", "Mismatch in the middle"),
               3, dash=True, gid="MIS")
    arw(s, sup, dem, "r", "l", label_text=tx("申领", "claim"), lx=8.9, ly=5.3, lw_box=1.2)
    arw(s, mis, sup, "t", "b")
    gc = rect(s, 16.4, 3.6, 14.0, 9.4, "", 2, dash=True, gid="GC")
    label(s, 16.6, 3.65, 13.4, 0.5, tx("外部：制度要求过哪些关", "External: what the system requires"), 4, color=GRAY)
    gates = [rect(s, 17.0, 4.2 + i * 3.0, 12.8, 2.0, tx(f"第 {i+1} 关", f"Gate {i+1}"), 2, gid="GATE")
             for i in range(3)]
    for i in (0, 1):
        label(s, 17.15, 4.45 + i * 3.0, 1.8, 1.4, "✕", 0, PP_ALIGN.CENTER, bold=True)
    for i, g in enumerate(gates):
        arw(s, mid, g, "r", "l", label_text=tx(f"路径 {i+1}", f"path {i+1}"),
            lx=14.5, ly=g["y"] - 0.15, lw_box=1.8)
    note(s, tx("读法：编号给路径，✕ 给梗阻点，✕ 不超过半数（v2 §二 T04）。"
               "浅底竖条＝制度边界，不表示强弱。", "Read: numbers give paths, crosses mark blocked gates, "
               "never more than half. Shaded bar is the institutional boundary."))


def T05(s):
    """T05 左层级／中括号清单／右分岔｜三种语法并存｜S18-008"""
    head(s, tx("T05  左层级／中括号清单／右分岔：三种语法一张图",
               "T05  Hierarchy / brace list / branching in one frame"))
    lv = [rect(s, 1.9, 3.5 + i * 2.5, 4.2, 1.7, tx(f"层级 {i+1}", f"Level {i+1}"), 2, gid="LV")
          for i in range(3)]
    for i in range(2):
        arw(s, lv[i], lv[i + 1])
    rect(s, 6.35, 3.50, 0.7, 6.75, "", 4, "rbrace", gid="BR")
    cond = [rect(s, 7.6, 3.5 + i * 1.72, 5.6, 1.55, tx(f"条件 {i+1}", f"Condition {i+1}"), 3, gid="CD")
            for i in range(4)]
    arw(s, {"x": 6.35, "y": 3.50, "w": 0.7, "h": 6.75}, cond[1], "r", "l")
    line(s, 14.3, 3.4, 14.3, 13.0, dash=True, lw=0.75)
    ctr = rect(s, 15.4, 3.4, 13.4, 9.6, "", 2, dash=True, gid="CT")
    label(s, 15.6, 3.45, 12.9, 0.55, tx("谁落到哪里", "Who ends up where"), 3)
    for i in range(3):
        y = 4.2 + i * 2.9
        g = rect(s, 15.9, y, 5.6, 2.2, tx(f"人群 {i+1}", f"Group {i+1}"), 3, gid="GR")
        o = rect(s, 22.1, y, 5.4, 2.2, tx(f"结局 {i+1}", f"Outcome {i+1}"), 3, gid="OU", fill="LGRAY")
        arw(s, g, o, "r", "l")
    arw(s, cond[1], ctr, "r", "l", label_text=tx("过筛", "filter"), lx=13.3, ly=5.05, lw_box=1.9)
    note(s, tx("读法：左边层层定规则，中间括号列条件，右边按人群给结局。"
               "括号里只能括同一层级的并列项（v2 §二 T05）。",
               "Read: levels set rules, brace lists parallel conditions, right side branches outcomes."))


def T06(s):
    """T06 泳道纵列｜一个主体面对多条并行通道｜S03-045"""
    head(s, tx("T06  泳道纵列：一个主体，四条通道", "T06  Swimlanes: one actor, four channels"))
    act = rect(s, 13.6, 3.1, 6.6, 1.4, tx("主体", "Actor"), 2, fill="LGRAY", bold=True, gid="ACT")
    n = 4
    lw_, gap = 7.0, 0.6
    x0 = round(M + (USABLE_W - (n * lw_ + (n - 1) * gap)) / 2, 2)
    lanes = []
    for i in range(n):
        x = x0 + i * (lw_ + gap)
        lanes.append(rect(s, x, 6.0, lw_, 8.6, "", 2, dash=True, gid="LANE"))
        label(s, x + 0.2, 6.1, lw_ - 0.4, 0.6, tx(f"通道 {i+1}", f"Lane {i+1}"), 3, PP_ALIGN.CENTER, bold=True)
        for k in range(3):
            rect(s, x + 0.4, 6.9 + k * 2.7, lw_ - 0.8, 1.6, tx(f"条件 {k+1}", f"Item {k+1}"), 3, gid="IN")
        if i < n - 1:
            line(s, x + lw_, 10.4, x + lw_ + gap, 10.4, arrow=True, lw=2.0)
    for ln in lanes:
        arw(s, act, ln, "b", "t")
    note(s, tx("读法：顶部主体向下扇出，四条通道各自把关，通道间粗箭头串联。"
               "每条通道内框数要接近（v2 §二 T06）。",
               "Read: one actor fans out into four gated lanes; lanes chained by thick arrows."))


def T07(s):
    """T07 矩阵行列｜行＝层面、列＝阶段，格子出交叉结果｜S03-038  S04-056  S09-019"""
    head(s, tx("T07  矩阵行列：行＝层面，列＝阶段", "T07  Matrix: rows are levels, columns are stages"))
    rows = [rect(s, M, 4.2 + i * 2.7, 4.2, 2.2, tx(f"层面 {i+1}", f"Row {i+1}"), 3, gid="RW")
            for i in range(3)]
    cells = {}
    for r in range(3):
        for c in range(3):
            cells[(r, c)] = rect(s, 6.6 + c * 8.0, 4.2 + r * 2.7, 7.2, 2.2,
                                 tx(f"格 {r+1}-{c+1}", f"C{c+1}R{r+1}"), 3, gid="CELL",
                                 fill=("LGRAY" if (r, c) == (1, 1) else None))
    for r in range(3):
        for c in range(2):
            arw(s, cells[(r, c)], cells[(r, c + 1)], "r", "l")
    for c in range(3):
        label(s, 6.6 + c * 8.0, 12.2, 7.2, 0.6, tx(f"阶段 {c+1}", f"Column {c+1}"), 3,
              PP_ALIGN.CENTER, color=GRAY)
    note(s, tx("读法：列名压在格下不占位；行数＝几个层面，列数＝几步。格内四到六个字，句子留给图注（v2 §二 T07）。",
               "Read: column names sit under the grid; four to six words per cell at most."))


def T08(s):
    """T08 阶梯递进｜有明确先后、每级内部并列｜S14-018  S01-22"""
    head(s, tx("T08  阶梯递进：每级右移，先后不用读字就懂", "T08  Staircase: each step shifts right"))
    step, w, h = 1.2, 4.0, 1.9
    for i in range(5):
        y = 3.4 + i * 2.35
        ch = rect(s, M + i * step, y, w, h, tx(f"级 {i+1}", f"Step {i+1}"), 3, "chevron", gid="CH")
        rect(s, 12.1, y, 32.37 - 12.1, h, tx(f"该级的并列条目 {i+1}", f"Items at step {i+1}"), 3,
             gid="BX", fill=("LGRAY" if i == 4 else None))
        if i < 4:
            arw(s, ch, {"x": M + (i + 1) * step, "y": y + 2.35, "w": w, "h": h}, "b", "t", lw=2.0)
    note(s, tx("读法：左侧标签是级名，右侧横框放该级并列条目。级内必须是并列，不是因果（v2 §二 T08）。",
               "Read: chevron is the stage name, the bar holds parallel items. Never causal inside a step."))


def T09(s):
    """T09 树状分解｜一个问题往下拆到底层证据｜S03-056  S15-006"""
    head(s, tx("T09  树状分解：一分二、二分四、四落底", "T09  Tree: one splits into two, two into four"))
    root = rect(s, 13.2, 3.1, 7.4, 1.7, tx("研究问题", "Question"), 1, bold=True, gid="ROOT", fill="LGRAY")
    br = [rect(s, x, 5.9, 6.6, 1.9, tx(f"主线 {i+1}", f"Branch {i+1}"), 2, "ellipse", gid="BR")
          for i, x in enumerate([4.4, 22.4])]
    for b in br:
        elbow(s, [(16.9, 4.8), (16.9, 5.3), (b["x"] + b["w"] / 2, 5.3), (b["x"] + b["w"] / 2, 5.9)],
              arrow=False, lw=0.75)
    xs = [1.7, 8.6, 17.6, 24.5]
    items = [rect(s, x, 8.7, 6.4, 1.9, tx(f"具体项 {i+1}", f"Item {i+1}"), 3, gid="IT")
             for i, x in enumerate(xs)]
    for i, it in enumerate(items):
        p = br[0] if i < 2 else br[1]
        elbow(s, [(p["x"] + p["w"] / 2, 7.8), (p["x"] + p["w"] / 2, 8.2),
                  (it["x"] + it["w"] / 2, 8.2), (it["x"] + it["w"] / 2, 8.7)], arrow=False, lw=0.75)
    for i, it in enumerate(items):
        ev = rect(s, it["x"], 11.6, 6.4, 2.6, tx(f"证据来源 {i+1}", f"Evidence {i+1}"), 4,
                  "box", dash=True, gid="EV")
        line(s, it["x"] + 3.2, 10.6, ev["x"] + 3.2, 11.6, arrow=False, lw=0.75)
    note(s, tx("读法：无箭头细线＋逐层缩框，靠分叉形状表示归属。树状图不加箭头（v2 §二 T09）。",
               "Read: thin lines without heads; branching encodes belonging, not sequence."))


def T10(s):
    """T10 环形回路｜四主体互为条件，结果回过来影响起点｜S03-004  S05-003"""
    head(s, tx("T10  环形回路：四主体互为条件，边上写关系词",
               "T10  Feedback loop: four actors condition each other"))
    n = rect(s, 13.4, 3.3, 7.1, 2.0, tx("主体 A", "Actor A"), 2, fill="LGRAY", gid="N")
    e = rect(s, 25.2, 7.9, 7.1, 2.0, tx("主体 B", "Actor B"), 2, fill="LGRAY", gid="SIDE")
    so = rect(s, 13.4, 12.4, 7.1, 2.0, tx("主体 C", "Actor C"), 2, fill="LGRAY", gid="N")
    w_ = rect(s, 1.5, 7.9, 7.1, 2.0, tx("主体 D", "Actor D"), 2, fill="LGRAY", gid="SIDE")
    med = rect(s, 12.9, 8.3, 8.1, 1.9, tx("中介：互为条件", "Mediator: mutual condition"), 3, dash=True, gid="MED")
    elbow(s, [(20.5, 4.3), (22.85, 4.3), (22.85, 8.9), (25.2, 8.9)])
    elbow(s, [(28.75, 9.9), (28.75, 11.55), (16.95, 11.55), (16.95, 12.4)])
    elbow(s, [(13.4, 13.4), (10.75, 13.4), (10.75, 8.9), (8.6, 8.9)])
    elbow(s, [(5.05, 7.9), (5.05, 6.55), (16.95, 6.55), (16.95, 5.3)])
    arw(s, med, n, "t", "b", dash=True, label_text=tx("中介", "mediates"), lx=17.2, ly=6.9)
    arw(s, so, med, "t", "b", dash=True)
    label(s, 21.4, 3.9, 6.0, 0.5, tx("规定", "sets"), 4, PP_ALIGN.CENTER, color=GRAY)
    label(s, 21.0, 11.6, 6.6, 0.5, tx("回馈", "feeds back"), 4, PP_ALIGN.CENTER, color=GRAY)
    label(s, 9.6, 13.55, 5.4, 0.5, tx("执行", "delivers"), 4, PP_ALIGN.CENTER, color=GRAY)
    label(s, 9.6, 6.1, 5.4, 0.5, tx("供给", "funds"), 4, PP_ALIGN.CENTER, color=GRAY)
    note(s, tx("读法：边线上的词才是论点，框只是主体。回路不适合回答单向的「能不能出去」，用前先定终点（v2 §二 T10）。",
               "Read: the words on the edges carry the claim. A loop cannot answer a one-way question."))


def T11(s):
    """T11 蛇形时间轴｜时间长、节点多，一行放不下｜S09-004  S01-03"""
    head(s, tx("T11  蛇形时间轴：长脉络折成三行", "T11  Serpentine timeline: three rows"))
    rows_y = [3.4, 7.4, 11.4]
    nodes = []
    for ri, y in enumerate(rows_y):
        rect(s, M, y, 3.4, 2.2, tx(f"阶段 {ri+1}", f"Phase {ri+1}"), 3, dash=True, gid="PH")
        rn = []
        for k in range(4):
            rn.append(rect(s, 5.4 + k * 6.2, y, 5.2, 2.2, tx(f"{2012 + ri * 4 + k}", str(2012 + ri * 4 + k)),
                           3, gid="ND", fill=("LGRAY" if ri == 2 else None)))
        nodes.append(rn)
        for k in range(3):
            arw(s, rn[k], rn[k + 1], "r", "l")
    for ri in range(2):
        y = rows_y[ri]
        elbow(s, [(29.2, y + 2.2), (31.9, y + 2.2), (31.9, y + 3.0),
                  (3.2, y + 3.0), (3.2, rows_y[ri + 1])])
    note(s, tx("读法：行末折回下一行，块内写年份。节点超过 12 个就别用（v2 §二 T11）；本页 12 个为上限。",
               "Read: rows fold back; years inside blocks. Never more than twelve nodes."))


def T12(s):
    """T12 双图并置｜左右两套逻辑，中间只放关系｜S05-009  S12-014"""
    head(s, tx("T12  双图并置：左右两套逻辑，中间只放关系",
               "T12  Two panels side by side, relations in between"))
    cw = 14.2
    c1 = rect(s, M, 3.4, cw, 10.6, "", 2, dash=True, gid="P1")
    c2 = rect(s, 17.2, 3.4, cw, 10.6, "", 2, dash=True, gid="P2")
    label(s, M, 3.5, cw, 0.7, tx("体系 A", "System A"), 2, PP_ALIGN.CENTER, bold=True)
    label(s, 17.2, 3.5, cw, 0.7, tx("体系 B", "System B"), 2, PP_ALIGN.CENTER, bold=True)
    for i in range(3):
        a = rect(s, 2.6, 4.8 + i * 2.6, 12.0, 2.0, tx(f"A 项 {i+1}", f"A item {i+1}"), 3, gid="IA")
        b = rect(s, 18.3, 4.8 + i * 2.6, 12.0, 2.0, tx(f"B 项 {i+1}", f"B item {i+1}"), 3, gid="IB", fill="LGRAY")
        if i < 2:
            arw(s, a, {"x": 2.6, "y": 4.8 + (i + 1) * 2.6, "w": 12.0, "h": 2.0}, "b", "t")
            arw(s, b, {"x": 18.3, "y": 4.8 + (i + 1) * 2.6, "w": 12.0, "h": 2.0}, "b", "t")
    for i, lab in enumerate([tx("推动", "drives"), tx("约束", "constrains"), tx("启用", "enables")]):
        y = 5.8 + i * 2.6
        line(s, 15.7, y, 17.2, y, arrow=True, lw=2.0)
        label(s, 14.9, y - 0.8, 3.1, 0.5, lab, 4, PP_ALIGN.CENTER, color=GRAY)
    note(s, tx("读法：两栏各自独立，中间箭头就是全部论点。每边超过 4 个要素就别用（v2 §二 T12）。",
               "Read: the arrows between panels are the whole claim; four elements per side at most."))


def T13(s):
    """T13 象限｜两轴切四格，给一个定性定位｜S06-018  S18-005"""
    head(s, tx("T13  象限：两轴切四格，每格一条小流程", "T13  Quadrant: two axes cut four cells"))
    x, y, w, h = 7.0, 3.6, 20.0, 9.8
    rect(s, x, y, w, h, "", 2, gid="FR")
    line(s, x + w / 2, y, x + w / 2, y + h, lw=1.25)
    line(s, x, y + h / 2, x + w, y + h / 2, lw=1.25)
    for i, (dx, dy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        rect(s, x + 0.5 + dx * 10.0, y + 0.5 + dy * 4.9, 9.0, 4.0,
             tx(f"第 {i+1} 象限", f"Q{i+1}"), 3, gid="QD", fill=("LGRAY" if i == 3 else None))
    label(s, M, y + 4.0, 5.2, 1.0, tx("纵轴：自主性", "Axis Y"), 3, PP_ALIGN.CENTER)
    label(s, x, y + h + 0.4, w, 0.7, tx("横轴：正式化程度", "Axis X"), 3, PP_ALIGN.CENTER)
    note(s, tx("读法：两轴一标的，四格各一条小流程。最不容易出错，但撑不起主图（v2 §二 T13）。",
               "Read: two axes, four cells, one mini-flow each. A locator figure, not a framework."))


def T14(s):
    """T14 中心辐射｜一个决策点牵动四方｜S01-07  S07-004"""
    head(s, tx("T14  中心辐射：一个节点串起四方", "T14  Hub and spokes: one node drives four"))
    ctr = rect(s, 13.6, 7.5, 6.6, 2.4, tx("决策点", "Decision"), 1, "ellipse", fill="LGRAY", bold=True, gid="CEN")
    pos = [(2.0, 3.6), (23.4, 3.6), (2.0, 11.8), (23.4, 11.8)]
    names = [tx("方向 1", "Side 1"), tx("方向 2", "Side 2"), tx("方向 3", "Side 3"), tx("方向 4", "Side 4")]
    for i, (px, py) in enumerate(pos):
        b = rect(s, px, py, 6.6, 2.2, names[i], 2, gid="SP")
        sa = "l" if px < 13.6 else "r"
        sb = "r" if px < 13.6 else "l"
        arw(s, ctr, b, sa, sb)
    note(s, tx("读法：中心是唯一发散点，四角是它牵动的对象。四角无轻重时用它（v2 §二 T14）。",
               "Read: the centre is the only source; the four corners are equally weighted."))


# ══════════════════════════════════════════════════════════════════════
# P1–P9（本批 457 件实测新增；骨架见 02-模板解析/03-结构图与表要素解析.md）
# ══════════════════════════════════════════════════════════════════════
def P1(s):
    """P1 研究框架｜制度—家庭—政策三段纵向分带＋右侧反馈线｜CN-22 p045 图2-2  NE-01 p002 图1"""
    head(s, tx("P1  研究框架：四段分带＋右侧回路", "P1  Research framework: four bands with a return line"))
    bh, bgap = 2.0, 0.9
    ys = [3.3, 3.3 + bh + bgap, 3.3 + 2 * (bh + bgap), 3.3 + 3 * (bh + bgap)]
    bands = [rect(s, M, y, 28.9, bh, "", 2, dash=True, gid="BAND") for y in ys]
    names = [tx("制度环境", "Institutional setting"), tx("家庭结构", "Household structure"),
             tx("功能实现", "Functioning"), tx("政策产出", "Policy output")]
    subs = [[tx("人口流动", "migration"), tx("政策供给", "provision"), tx("市场照护", "market care")],
            [tx("规模缩小", "smaller"), tx("居住分离", "apart"), tx("女性就业", "female work")],
            [tx("经济供给", "income"), tx("日常照料", "daily care"), tx("情感支持", "emotional")],
            [tx("支持政策", "support"), tx("服务递送", "delivery"), tx("能力建设", "capacity")]]
    for bi, band in enumerate(bands):
        label(s, M + 0.25, band["y"], 3.9, bh, names[bi], 2, bold=True)
        for k in range(3):
            rect(s, 5.9 + k * 7.8, band["y"] + 0.3, 7.4, bh - 0.6, subs[bi][k], 3,
                 gid=("RES" if bi == 3 else "INB"), fill=("LGRAY" if bi == 3 else None))
    for bi in range(3):
        for k in range(3):
            a = {"x": 5.9 + k * 7.8, "y": bands[bi]["y"] + 0.3, "w": 7.4, "h": bh - 0.6}
            b = {"x": 5.9 + k * 7.8, "y": bands[bi + 1]["y"] + 0.3, "w": 7.4, "h": bh - 0.6}
            arw(s, a, b, "b", "t")
    elbow(s, [(30.4, 4.3), (31.9, 4.3), (31.9, 12.9), (30.4, 12.9)], dash=True, lw=1.0)
    label(s, 30.55, 8.05, 1.3, 0.6, tx("反馈", "feedback"), 4, PP_ALIGN.CENTER, color=GRAY)
    note(s, tx("读法：四带自上而下是同一套论证的四个环节，带间每列一条箭头，右侧虚线是反馈。"
               "带宽等距、每带三框等宽等高（v2 §5.1 同层同形）。",
               "Read: four bands, one arrow per column, the dashed line on the right is the feedback path."))


def P2(s):
    """P2 机制路径｜一个机制核＋四个结果菱形，侧翼两方参与｜PT-37 p006 图2  CN-22 p170 图7-2"""
    head(s, tx("P2  机制路径：机制核＋四方参与＋四类结果",
               "P2  Mechanism: one core, four participants, four outcomes"))
    top = rect(s, 13.4, 3.2, 7.0, 1.7, tx("制度环境", "Institutional context"), 2, "ellipse", gid="TOP")
    ctr = rect(s, 13.0, 7.2, 7.8, 2.1, tx("机制核：可及性生成", "Core: access is produced"), 1, bold=True,
               gid="CORE", fill="LGRAY")
    lf = rect(s, 2.0, 7.3, 6.2, 1.9, tx("市场", "Market"), 2, "ellipse", gid="SAT")
    rt = rect(s, 25.6, 7.3, 6.2, 1.9, tx("志愿组织", "Voluntary"), 2, "ellipse", gid="SAT")
    arw(s, top, ctr, label_text=tx("授权", "mandates"), lx=14.4, ly=5.55)
    arw(s, lf, ctr, "r", "l", label_text=tx("参与", "engages"), lx=9.5, ly=7.1)
    arw(s, rt, ctr, "l", "r", label_text=tx("参与", "engages"), lx=20.1, ly=7.1)
    outs = [rect(s, 2.4 + i * 6.6, 11.7, 4.8, 2.0, tx(f"结果 {i+1}", f"Outcome {i+1}"), 3, "diamond", gid="OUT")
            for i in range(4)]
    for o in outs:
        arw(s, ctr, o, "b", "t")
    note(s, tx("读法：上方授权、两翼参与汇到机制核，核再分出四类结果。"
               "菱形只写名词短语；关系词在线上，不在框里（v2 §5.2 反馈箭头）。",
               "Read: mandate and participation converge on the core, which then splits into four outcomes."))


def P3(s):
    """P3 流程步骤｜五步主干＋两处侧向剔除＋阶段名在左｜EN-02 p004 图1  HK-E-04 p005 图1"""
    head(s, tx("P3  流程步骤：主干五步、两处剔除、阶段名在左",
               "P3  Process: five steps, two side exits, stage names at left"))
    steps = [tx("筛查问卷", "Screener"), tx("确认资格", "Eligibility"), tx("纳入样本", "Sample"),
             tx("资料采集", "Collection"), tx("分析样本", "Analytic sample")]
    boxes = [rect(s, 10.4, 3.3 + i * 2.3, 9.6, 1.7, steps[i], 3, gid="ST",
                  fill=("LGRAY" if i == 4 else None)) for i in range(5)]
    for i in range(4):
        arw(s, boxes[i], boxes[i + 1])
    label(s, M, 3.3, 8.4, 1.7, tx("阶段一：筛查", "Stage 1"), 2, PP_ALIGN.RIGHT, bold=True)
    label(s, M, 7.9, 8.4, 1.7, tx("阶段二：复核", "Stage 2"), 2, PP_ALIGN.RIGHT, bold=True)
    ex1 = rect(s, 22.2, 5.6, 5.6, 1.6, tx("剔除：未申领", "Excluded: no claim"), 3, dash=True, gid="EX")
    ex2 = rect(s, 22.2, 10.2, 5.6, 1.6, tx("剔除：无使用记录", "Excluded: no use"), 3, dash=True, gid="EX")
    arw(s, boxes[1], ex1, "r", "l", label_text=tx("否", "no"), lx=20.4, ly=5.45, lw_box=0.9)
    arw(s, boxes[3], ex2, "r", "l", label_text=tx("否", "no"), lx=20.4, ly=10.05, lw_box=0.9)
    note(s, tx("读法：主干竖排一路向下，剔除框挂在判断点的右侧，阶段名放左边不占框。"
               "剔除框用虚线＝非主体层（v2 §5.1）。",
               "Read: main chain runs down; side exits hang at the right of each decision point."))


def P4(s):
    """P4 阶段时序｜三条轨道＋下方时间轴＋两处灰底区间｜长护险多源流 p012 图1  NE-12 p014 图2"""
    head(s, tx("P4  阶段时序：三条轨道、一条时间轴、两处区间",
               "P4  Timeline: three tracks, one axis, two shaded intervals"))
    tracks = [5.3, 8.1, 10.9]
    names = [tx("问题指标", "Problem stream"), tx("政策文本", "Policy stream"), tx("焦点事件", "Events")]
    for i, y in enumerate(tracks):
        rect(s, M, y - 0.6, 3.8, 1.2, names[i], 3, gid="TN")
        line(s, 5.4, y, 32.2, y, lw=1.0)
    band_x = [9.9, 16.1]
    for bx in band_x:
        rect(s, bx, 4.2, 1.0, 8.4, "", 3, fill="LGRAY", gid="BD")
    for i in range(3):
        for k in range(4):
            rect(s, 5.7 + k * 6.2, tracks[i] - 0.5, 3.4, 1.0, tx(f"事 {k+1}", f"e{k+1}"), 4, gid="EV")
    line(s, 5.4, 13.4, 32.2, 13.4, lw=1.5, arrow=True, deco=True)
    for k in range(4):
        label(s, 5.7 + k * 6.2, 13.6, 3.4, 0.55, tx(f"{2012 + k * 4}", str(2012 + k * 4)), 4, PP_ALIGN.CENTER)
    note(s, tx("读法：三条轨道共用一条时间轴，灰底竖带标出两个窗口期，节点只写事件名。"
               "轨道线的粗细分层：轴 1.5 pt，轨道 1.0 pt。",
               "Read: three tracks share one axis; shaded bands mark two windows."))


def P5(s):
    """P5 类型学矩阵｜三行三列，行标签独立成列，列名压在格下｜CN-22 p034 图2-1  NE-03 p021 图3"""
    head(s, tx("P5  类型学矩阵：三行三列，格子给交叉类型",
               "P5  Typology: three rows by three columns"))
    rw = [rect(s, M, 4.3 + i * 2.6, 4.6, 2.2, tx(f"类型 {i+1}", f"Type {i+1}"), 3, gid="RW") for i in range(3)]
    cells = {}
    for r in range(3):
        for c in range(3):
            cells[(r, c)] = rect(s, 6.8 + c * 7.6, 4.3 + r * 2.6, 6.8, 2.2,
                                 tx(f"{r+1}-{c+1}", f"{r+1}-{c+1}"), 3, gid="CELL",
                                 fill=("LGRAY" if (r, c) == (1, 1) else None))
    for r in range(3):
        for c in range(2):
            arw(s, cells[(r, c)], cells[(r, c + 1)], "r", "l")
    for c in range(3):
        label(s, 6.8 + c * 7.6, 12.1, 6.8, 0.6, tx(f"列 {c+1}", f"Column {c+1}"), 3, PP_ALIGN.CENTER, color=GRAY)
    box = rect(s, 6.8, 13.0, 22.2, 1.4, tx("每一格的类型由行维度与列维度同时定义", "Each cell is defined by row and column"),
               3, dash=True, gid="CAP")
    note(s, tx("读法：行维度与列维度各自独立，格内只放类型名，不放句子（v2 §二 T07 同源限制）。",
               "Read: rows and columns are independent dimensions; only type names inside cells."))


def P6(s):
    """P6 概念界定｜上下两带＋一条重横线＋条目框｜EN-03 p015 图2  HK-E-05 p003 图1"""
    head(s, tx("P6  概念界定：两条带＋一条重线，条目分栏",
               "P6  Concept definition: two bands split by a heavy rule"))
    tag1 = rect(s, M, 3.4, 6.1, 1.5, tx("纳入界定", "Present"), 2, fill="LGRAY", bold=True, gid="TAG")
    wide = rect(s, 8.6, 3.4, 23.7, 3.4,
                tx("① 定义项一　② 定义项二　③ 定义项三　④ 定义项四",
                   "① element one   ② element two   ③ element three   ④ element four"),
                3, gid="WIDE")
    line(s, M, 7.6, W - M, 7.6, lw=2.0)
    tag2 = rect(s, M, 8.4, 6.1, 1.5, tx("排除界定", "Absent"), 2, fill="LGRAY", bold=True, gid="TAG")
    subs = [rect(s, 8.6 + i * 8.0, 8.0, 7.4, 3.6,
                 tx(f"分项 {i+1}：判据写在框内", f"Sub-item {i+1}: criterion here"), 3, gid="SUB") for i in range(3)]
    rect(s, M, 12.4, USABLE_W, 1.4, tx("边界：不在本界定之内的相近概念", "Boundary: adjacent concepts excluded"),
         3, dash=True, gid="BND")
    arw(s, tag1, wide, "r", "l")
    arw(s, tag2, subs[0], "r", "l")
    note(s, tx("读法：重横线是分界，不是强调；上带给纳入项，下带给排除项与判据。"
               "概念界定图允许框内多行，但每项不超过两行（本批 3 件均如此）。",
               "Read: the heavy rule divides present from absent; multi-line text is allowed here."))


def P7(s):
    """P7 混合方法设计｜三阶段容器＋容器内并列小框＋阶段间大箭头｜CN-01 胡晓东 p004 图1"""
    head(s, tx("P7  混合方法设计：三阶段容器，容器内并列步骤",
               "P7  Mixed-method design: three stage containers"))
    cw, gap = 9.4, 1.1
    x0 = round(M + (USABLE_W - (3 * cw + 2 * gap)) / 2, 2)
    phases = [tx("第一阶段：质化", "Stage 1"), tx("第二阶段：量化", "Stage 2"), tx("第三阶段：整合", "Stage 3")]
    inner = [[tx("抽样", "Sampling"), tx("访谈", "Interviews"), tx("编码", "Coding")],
             [tx("问卷设计", "Instrument"), tx("测量", "Measurement"), tx("建模", "Modelling")],
             [tx("对照", "Comparison"), tx("三角验证", "Triangulation"), tx("写作", "Writing")]]
    conts = []
    for i in range(3):
        x = x0 + i * (cw + gap)
        c = rect(s, x, 4.2, cw, 8.2, "", 2, dash=True, gid="CT")
        conts.append(c)
        label(s, x + 0.2, 4.35, cw - 0.4, 0.6, phases[i], 3, PP_ALIGN.CENTER, bold=True)
        for k in range(3):
            rect(s, x + 0.8, 5.4 + k * 2.2, cw - 1.6, 1.6, inner[i][k], 3, gid="IN",
                 fill=("LGRAY" if i == 2 else None))
        if i < 2:
            rect(s, x + cw + 0.02, 7.6, gap - 0.04, 1.4, "", 3, "chevron", gid="AR")
    note(s, tx("读法：一个阶段一个容器，容器内是并列步骤，容器间是先后。"
               "容器内框数必须接近，缺一块就读成缺口（v2 §二 T06 同源限制）。",
               "Read: one container per stage, parallel steps inside, sequence between containers."))


def P8(s):
    """P8 案例比较｜四案例列×三比较维度，底部一条共同框架｜PT-37 p004 图1  EN-02 p006 图2"""
    head(s, tx("P8  案例比较：四个案例并排，三个维度逐行对齐",
               "P8  Case comparison: four cases, three dimensions"))
    dims = [tx("照护主体", "Care provider"), tx("筹资来源", "Funding"), tx("覆盖范围", "Coverage")]
    for i in range(3):
        rect(s, M, 4.4 + i * 2.7, 4.4, 2.2, dims[i], 3, gid="DIM")
    for c in range(4):
        x = 6.5 + c * 6.4
        label(s, x, 3.6, 5.8, 0.6, tx(f"案例 {c+1}", f"Case {c+1}"), 3, PP_ALIGN.CENTER, bold=True)
        for r in range(3):
            rect(s, x, 4.4 + r * 2.7, 5.8, 2.2, tx(f"特征 {r+1}", f"Trait {r+1}"), 3, gid="CELL",
                 fill=("LGRAY" if c == 3 else None))
    bot = rect(s, M, 12.9, USABLE_W, 1.5, tx("共同分析框架：同一套维度把四个案例读出可比性",
                                             "Shared frame: one set of dimensions makes cases comparable"),
               3, dash=True, gid="BOT")
    note(s, tx("读法：案例在列，维度在行，同一行横读即比较。案例超过五个改用表格，不再用图（本批 10 件均 ≤4 列）。",
               "Read: cases in columns, dimensions in rows; beyond five cases use a table."))


def P9(s):
    """P9 指标体系分解｜一级指标→四个二级→八个三级，权重单列｜CN-22 p159 图6-1  HK-R-32 p008 图2"""
    head(s, tx("P9  指标体系分解：一级四子八叶，权重单列",
               "P9  Indicator tree: one index, four dimensions, eight items"))
    root = rect(s, 12.9, 3.2, 8.0, 1.8, tx("总指标", "Composite index"), 1, bold=True, gid="ROOT", fill="LGRAY")
    dims = [rect(s, 1.7 + i * 7.55, 6.1, 6.3, 1.7, tx(f"维度 {i+1}", f"Dim {i+1}"), 2, gid="DIM") for i in range(4)]
    for d in dims:
        arw(s, root, d, "b", "t")
    rect(s, M, 8.8, USABLE_W, 3.6, "", 2, dash=True, gid="CT")
    for i in range(4):
        for k in range(2):
            x = 2.1 + (i * 2 + k) * 3.75
            it = rect(s, x, 9.2, 3.4, 1.4, tx(f"题 {i*2+k+1}", f"i{i*2+k+1}"), 4, gid="IT")
            arw(s, dims[i], it, "b", "t")
            label(s, x, 12.5, 3.4, 0.6, tx("权重 0.13", "w 0.13"), 4, PP_ALIGN.CENTER, color=GRAY)
    note(s, tx("读法：母指标在上，四个维度等权，八个题项挂在维度下，权重写在题项下方一行。"
               "虚线容器＝测量层，不是证据层（v2 §5.1）。",
               "Read: composite on top, four equal dimensions, eight items below, weights on their own line."))


TEMPLATES = {
    "T01": T01, "T02": T02, "T03": T03, "T04": T04, "T05": T05, "T06": T06, "T07": T07,
    "T08": T08, "T09": T09, "T10": T10, "T11": T11, "T12": T12, "T13": T13, "T14": T14,
    "P1": P1, "P2": P2, "P3": P3, "P4": P4, "P5": P5, "P6": P6, "P7": P7, "P8": P8, "P9": P9,
}

ORDER = ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11", "T12",
         "T13", "T14", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9"]


def build(keys, path):
    prs = Presentation()
    prs.slide_width = Cm(W)
    prs.slide_height = Cm(H)
    blank = prs.slide_layouts[6]
    for k in keys:
        s = prs.slides.add_slide(blank)
        GEO.clear()
        CUR[0] = s
        TEMPLATES[k](s)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    prs.save(path)
    return path


def _soffice():
    cand = [os.environ.get("FIG_SOFFICE", ""),
            r"F:\Tools\LibreOffice\program\soffice.exe",
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            "/Applications/LibreOffice.app/Contents/MacOS/soffice",
            "/usr/bin/soffice", "/usr/bin/libreoffice"]
    for c in cand:
        if c and os.path.exists(c):
            return c
    return ""


def to_pdf(pptx_path, outdir):
    soffice = _soffice()
    if not soffice:
        print("未找到 LibreOffice，跳过 PDF 与 PNG。装好后或设 FIG_SOFFICE 再跑。")
        return ""
    profile = "file:///" + os.path.join(outdir, "_lo_profile").replace("\\", "/")
    cmd = [soffice, "--headless", "-env:UserInstallation=" + profile,
           "--convert-to", "pdf", "--outdir", outdir, pptx_path]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(pptx_path))[0] + ".pdf")
    shutil.rmtree(os.path.join(outdir, "_lo_profile"), ignore_errors=True)
    return pdf


def to_png(pdf, outdir, prefix=None, dpi=110):
    import pymupdf
    doc = pymupdf.open(pdf)
    outs = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=dpi)
        name = (prefix + f"_{i+1:02d}.png") if prefix else f"{os.path.splitext(os.path.basename(pdf))[0]}_{i+1:02d}.png"
        p = os.path.join(outdir, name)
        pix.save(p)
        outs.append(p)
    doc.close()
    return outs


def main():
    global LANG
    args = [a for a in sys.argv[1:]]
    if "--lang" in args:
        i = args.index("--lang")
        LANG = args[i + 1]
        del args[i:i + 2]
    if "--list" in args:
        for k in ORDER:
            print(k, TEMPLATES[k].__doc__.split("｜")[0])
        return
    here = os.path.dirname(os.path.abspath(__file__))
    base = os.environ.get("FIG_OUT") or os.path.join(os.path.dirname(here), "renders")
    outdir = os.path.join(base, "struct")
    os.makedirs(outdir, exist_ok=True)
    if args:
        keys = [args[0]]
        path = os.path.join(outdir, f"{keys[0]}{'' if LANG=='zh' else '_en'}.pptx")
    else:
        keys = ORDER[:]
        path = os.path.join(outdir, "struct_all" + ("" if LANG == "zh" else "_en") + ".pptx")
    build(keys, path)
    json.dump(keys, open(os.path.join(outdir, "keys.json"), "w", encoding="utf-8"))
    pdf = to_pdf(path, outdir)
    pngs = []
    if pdf:
        try:
            pngs = to_png(pdf, outdir)
        except ImportError:
            print("缺 pymupdf，跳过 PNG：pip install pymupdf")
    print(f"已生成 {len(keys)} 页：{path}")
    print(f"PDF：{pdf or '（跳过）'}｜PNG {len(pngs)} 张")
    for p in pngs:
        print("  ", os.path.basename(p))


if __name__ == "__main__":
    main()
