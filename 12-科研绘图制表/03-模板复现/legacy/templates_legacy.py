# -*- coding: utf-8 -*-
"""
绘图模板库 v1 —— 14 个可复用骨架
画布 33.87 × 19.05 cm（16:9），安全边 1.5 cm。
每个模板用「矩形 + 连线」声明式描述，渲染器统一画。
用法：
    python templates.py            # 生成全部 14 页到一个 pptx
    python templates.py T03        # 只出某一个
"""
import sys, os
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree

W, H = 33.87, 19.05
BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(0x59, 0x59, 0x59)
LGRAY = RGBColor(0xD9, 0xD9, 0xD9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Arial"

FS = {0: 24, 1: 20, 2: 16, 3: 14, 4: 11}   # 字号阶梯，级差 ≤4pt（库内统计中位比 20:16:13）


def _no_style(sp):
    """删掉 p:style，否则主题会带出右下灰影"""
    el = sp._element
    st = el.find(qn("p:style"))
    if st is not None:
        el.remove(st)


def rect(slide, x, y, w, h, text="", level=2, shape="box", fill=None, dash=False,
         bold=False, lw=1.0, align=PP_ALIGN.CENTER, rot=0):
    if shape == "dashed":      # 允许把 "dashed" 当样式位传进来
        shape, dash = "box", True
    shp = {"box": MSO_SHAPE.RECTANGLE, "ellipse": MSO_SHAPE.OVAL,
           "chevron": MSO_SHAPE.CHEVRON, "diamond": MSO_SHAPE.DIAMOND,
           "rbrace": MSO_SHAPE.RIGHT_BRACE}[shape]
    s = slide.shapes.add_shape(shp, Cm(x), Cm(y), Cm(w), Cm(h))
    _no_style(s)
    s.line.width = Pt(lw)
    s.line.color.rgb = BLACK
    if dash:
        s.line.dash_style = 4  # DASH
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    else:
        s.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Cm(0.12)
    tf.margin_top = tf.margin_bottom = Cm(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(FS[min(level, 4)])
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = BLACK
    return s


def label(slide, x, y, w, h, text, level=3, align=PP_ALIGN.LEFT, bold=False, color=None):
    """无框纯文字"""
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Cm(0)
    tf.margin_top = tf.margin_bottom = Cm(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(FS[min(level, 4)])
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = color or BLACK
    return tb


def line(slide, x1, y1, x2, y2, arrow=False, dash=False, lw=1.0, head="lg"):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    _no_style(c)
    c.line.width = Pt(lw)
    c.line.color.rgb = BLACK
    if dash:
        c.line.dash_style = 4
    if arrow:
        ln = c.line._get_or_add_ln()
        te = etree.SubElement(ln, qn("a:tailEnd"))
        te.set("type", "triangle")
        te.set("w", head)
        te.set("len", head)
    return c


def elbow(slide, pts, arrow=True, dash=False, lw=1.0, head="lg"):
    """直角折线，pts 为坐标序列"""
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        line(slide, x1, y1, x2, y2, arrow=(arrow and i == len(pts) - 2), dash=dash, lw=lw, head=head)


# ══════════════════════════════════════════════════════════
# 模板定义：R = 矩形(id, x, y, w, h, text, level, sp)
#           A = 箭头 (x1,y1,x2,y2, sp)
#  sp: ellipse 椭圆 / dashed 虚线 / fill 填色
# ══════════════════════════════════════════════════════════

def T01(s):
    """三层夹一带（双侧汇聚）｜原型 S01-20 · 5分"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T01  三层夹一带：上层概览 / 中层条件 / 下层结果", 0, bold=True)
    xs = [3.135, 10.335, 17.535, 24.735]
    for i, x in enumerate(xs):
        rect(s, x, 2.5, 6.0, 1.8, f"Stage {i+1}", 2, "ellipse")
        if i < 3:
            line(s, x + 6.0, 3.4, x + 7.2, 3.4, arrow=True)
    line(s, 1.7, 5.0, 32.17, 5.0, dash=True, lw=0.75)
    label(s, 1.5, 5.1, 6.0, 0.7, "detail", 3, color=GRAY)
    for i, x in enumerate(xs):
        rect(s, x, 6.0, 6.0, 1.6, "Condition A", 2)
        rect(s, x, 8.0, 6.0, 1.6, "Condition B", 2, "dashed")
        line(s, x + 3.0, 7.6, x + 3.0, 8.0, arrow=True)
        if i < 3:
            line(s, x + 6.0, 6.8, x + 7.2, 6.8, arrow=True)
    for x in xs[-1:]:
        pass
    line(s, 27.735, 9.6, 27.735, 10.6, arrow=True)
    rect(s, 22.7, 10.6, 5.0, 1.6, "Exit", 2, fill=RGBColor(0xBD, 0xD7, 0xEE))
    rect(s, 28.3, 10.6, 5.0, 1.6, "Stay", 2)
    line(s, 25.2, 11.4, 28.3, 11.4, arrow=True)
    label(s, 1.5, 12.6, 30.87, 2.2,
          "读法：上层一路横读即全图结论；下层是四个条件的展开；右下两框是结果分岔。"
          "带浅底的那个是本文新增项，其余同源。", 4, color=GRAY)


def T02(s):
    """回字四区块｜原型 S03-020 · 5分"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T02  回字四区块：顶带 / 左列 / 中央 / 右列 / 底带", 0, bold=True)
    rect(s, 1.5, 2.4, 30.87, 1.8, "", 2, "dashed")
    label(s, 1.8, 2.4, 30.0, 1.8, "Research setting: what this case is", 2)
    rect(s, 1.5, 4.6, 5.1, 8.1, "", 2, "dashed")
    for i in range(4):
        rect(s, 1.75, 5.0 + i * 1.95, 4.6, 1.55, f"Origin {i+1}", 3)
    rect(s, 7.8, 4.6, 17.6, 8.1, "", 2, "dashed")
    rect(s, 8.2, 5.1, 7.4, 2.2, "Field 1", 3)
    rect(s, 17.6, 5.1, 7.4, 2.2, "Field 2", 3)
    rect(s, 8.2, 7.9, 16.8, 1.9, "Core", 1, fill=LGRAY, bold=True)
    rect(s, 8.2, 10.3, 7.4, 2.2, "Field 3", 3)
    rect(s, 17.6, 10.3, 7.4, 2.2, "Field 4", 3)
    rect(s, 26.6, 4.6, 5.77, 8.1, "", 2, "dashed")
    for i in range(4):
        rect(s, 26.85, 5.0 + i * 1.95, 5.3, 1.55, f"Result {i+1}", 3)
    rect(s, 1.5, 13.1, 30.87, 1.8, "", 2, "dashed")
    label(s, 1.8, 13.1, 30.0, 1.8, "What this framework does not settle", 2)
    line(s, 16.6, 4.2, 16.6, 4.6, arrow=True)
    line(s, 6.6, 8.7, 7.8, 8.7, arrow=True)
    line(s, 25.4, 8.7, 26.6, 8.7, arrow=True)
    line(s, 6.6, 6.8, 7.8, 6.8, arrow=True)
    line(s, 25.4, 10.6, 26.6, 10.6, arrow=True)
    line(s, 16.6, 12.7, 16.6, 13.1, arrow=True)


def T05(s):
    """左层级链 + 中括号清单 + 右分岔｜原型 S18-008 · 5分"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T05  左层级 / 中括号清单 / 右分岔：三种语法一张图", 0, bold=True)
    for i, t in enumerate(["Level 1", "Level 2", "Level 3"]):
        rect(s, 1.5, 2.8 + i * 2.5, 4.4, 1.7, t, 2)
        if i < 2:
            line(s, 3.7, 4.5 + i * 2.5, 3.7, 5.3 + i * 2.5, arrow=True)
    rect(s, 6.3, 2.8, 0.7, 6.7, "", 4, "rbrace")
    for i in range(4):
        rect(s, 8.6, 2.8 + i * 2.1, 5.8, 1.7, f"Condition {i+1}", 3)
    line(s, 7.0, 6.15, 8.6, 6.15, arrow=True)
    line(s, 15.4, 2.8, 15.4, 11.4, dash=True, lw=0.75)
    line(s, 15.4, 7.0, 17.0, 7.0, arrow=True)
    rect(s, 17.0, 2.6, 14.4, 10.6, "", 2, "dashed")
    label(s, 17.3, 2.75, 13.8, 0.7, "Who ends up where", 3)
    for i in range(3):
        y = 3.7 + i * 3.1
        rect(s, 17.4, y, 7.4, 2.3, f"Group {i+1}", 3)
        rect(s, 25.6, y, 5.4, 2.3, f"Outcome {i+1}", 3)
        line(s, 24.8, y + 1.15, 25.6, y + 1.15, arrow=True)
    label(s, 1.5, 14.4, 30.87, 1.8,
          "读法：左边层层定规则，中间括号列条件，右边按人群给出不同结局。"
          "一张图同时有层级、清单、分岔。", 4, color=GRAY)


def T04(s):
    """编号路径 + ✕ 梗阻｜原型 S04-020 · 5分"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T04  编号路径 + 梗阻标记：哪条路走得通、哪条卡住", 0, bold=True)
    rect(s, 1.5, 4.2, 1.6, 8.2, "", 3, fill=LGRAY)
    label(s, 0.9, 4.2, 2.8, 8.2, "Boundary", 3, align=PP_ALIGN.CENTER)
    rect(s, 4.4, 4.6, 12.4, 7.4, "", 2, "dashed")
    label(s, 4.4, 4.0, 12.4, 0.6, "Internal: what the user has", 3, color=GRAY)
    rect(s, 5.0, 5.2, 5.2, 2.2, "Supply", 3)
    rect(s, 12.0, 5.2, 4.2, 2.2, "Demand", 3)
    line(s, 10.2, 6.3, 12.0, 6.3, arrow=True)
    line(s, 12.0, 6.5, 10.2, 6.5, arrow=True)
    rect(s, 5.0, 9.0, 11.2, 2.2, "Mismatch in the middle", 3, "dashed")
    line(s, 7.8, 7.4, 7.8, 9.0, arrow=True)
    rect(s, 18.6, 2.6, 13.7, 12.0, "", 2, "dashed")
    label(s, 18.6, 2.0, 13.7, 0.6, "External: what the system requires", 3, color=GRAY)
    for i in range(3):
        rect(s, 19.2, 3.4 + i * 3.5, 12.5, 2.6, f"Gate {i+1}", 2)
    label(s, 19.6, 3.9, 2.0, 1.4, "✕", 0, bold=True)
    label(s, 19.6, 7.4, 2.0, 1.4, "✕", 0, bold=True)
    line(s, 16.8, 6.3, 18.6, 4.6, arrow=True)
    line(s, 16.8, 6.6, 18.6, 8.0, arrow=True)
    line(s, 16.8, 9.5, 18.6, 11.0, arrow=True)
    label(s, 1.5, 15.2, 30.87, 1.6,
          "读法：编号给路径，✕ 给梗阻点。一张图同时说「有哪几条路」和「哪条走不通」，"
          "这是全库最贴本课题的语法。", 4, color=GRAY)


def T03(s):
    """双栏镜像 + 中轴槽位｜原型 S04-033 · 5分"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T03  双栏镜像 + 中轴槽位：左右各一套，中列逐行对齐", 0, bold=True)
    rect(s, 1.5, 2.6, 12.0, 12.0, "", 2, "dashed")
    rect(s, 4.4, 2.45, 3.2, 0.8, "Institution", 3, fill=LGRAY, bold=True)
    for i in range(4):
        rect(s, 1.9, 3.7 + i * 2.7, 11.2, 2.2, f"Side A item {i+1}", 3)
    rect(s, 19.8, 2.6, 12.0, 12.0, "", 2, "dashed")
    rect(s, 27.1, 2.45, 2.4, 0.8, "People", 3, fill=LGRAY, bold=True)
    for i in range(4):
        rect(s, 20.2, 3.7 + i * 2.7, 11.2, 2.2, f"Side B item {i+1}", 3)
    for i in range(4):
        rect(s, 14.5, 4.4 + i * 2.7, 4.3, 1.6, f"Slot {i+1}", 2, "ellipse")
    for i in range(4):
        y = 5.2 + i * 2.7
        line(s, 14.5, y, 13.1, y, arrow=True)
        line(s, 18.8, y, 20.2, y, arrow=True)
    label(s, 1.5, 15.0, 30.87, 1.6,
          "读法：左栏是制度设定的条件，右栏是使用者手上的能力，中间一列是两侧对位的槽位。"
          "一行一个维度，行数＝维度数。", 4, color=GRAY)


def T06(s):
    """泳道纵列｜原型 S03-045"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T06  泳道纵列：一个主体，四条通道", 0, bold=True)
    rect(s, 13.9, 2.2, 6.0, 1.6, "Actor", 2, fill=LGRAY, bold=True)
    xs = [2.0 + i * 7.6 for i in range(4)]
    for i, x in enumerate(xs):
        elbow(s, [(16.9, 3.8), (16.9, 4.4), (x + 3.5, 4.4), (x + 3.5, 4.9)], arrow=True)
    for i, x in enumerate(xs):
        rect(s, x, 4.9, 7.0, 10.0, "", 2, "dashed")
        label(s, x + 0.2, 5.0, 6.6, 0.9, f"Lane {i+1}", 2, align=PP_ALIGN.CENTER, bold=True)
        rect(s, x + 0.4, 6.2, 6.2, 2.4, "Item", 3)
        rect(s, x + 0.4, 9.0, 6.2, 2.0, "Item", 3)
        rect(s, x + 0.4, 11.4, 6.2, 2.0, "Item", 3)
        if i < 3:
            line(s, x + 7.0, 9.9, x + 7.6, 9.9, arrow=True, lw=2.0)
    label(s, 1.5, 15.6, 30.87, 1.2,
          "读法：顶部一个主体向下扇出，四条通道各自把关，最后一条通道给出两个出口。", 4, color=GRAY)


def T07(s):
    """矩阵行列｜原型 S03-038 / S04-056"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T07  矩阵行列：行=层面，列=阶段", 0, bold=True)
    rect(s, 2.6, 2.9, 4.4, 9.6, "", 2, "dashed")
    for i in range(3):
        rect(s, 2.8, 3.1 + i * 3.1, 4.0, 2.6, f"Row {i+1}", 3)
    for c in range(3):
        for r in range(3):
            rect(s, 8.2 + c * 8.6, 3.1 + r * 3.1, 7.4, 2.6, f"C{c+1}R{r+1}", 3)
            if c < 2:
                line(s, 15.6 + c * 8.6, 4.4 + r * 3.1, 16.8 + c * 8.6, 4.4 + r * 3.1, arrow=True)
    for c in range(3):
        label(s, 8.2 + c * 8.6, 12.9, 7.4, 0.7, f"Column {c+1}", 3, align=PP_ALIGN.CENTER, color=GRAY)
    label(s, 1.5, 14.2, 30.87, 1.4,
          "读法：列名压在框下不占位。行数＝几个方面，列数＝几步。格子只放四到六个字，"
          "句子留给图注。", 4, color=GRAY)


def T08(s):
    """阶梯递进｜原型 S14-018"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T08  阶梯递进：每级右移，先后不用读字就懂", 0, bold=True)
    for i in range(5):
        x = 1.5 + i * 1.4
        rect(s, x, 2.4 + i * 2.7, 4.2, 3.4, f"Step {i+1}", 3, "chevron")
        rect(s, x + 4.4, 2.4 + i * 2.7, 20.0, 3.4, f"Items at step {i+1}", 3)
        if i < 4:
            line(s, x + 4.4 + 10.0, 5.8 + i * 2.7, x + 4.4 + 10.0, 7.5 + i * 2.7, arrow=True, lw=2.0)
        else:
            rect(s, 26.4, 2.4 + i * 2.7, 6.0, 3.4, "", 3, "dashed")
    label(s, 1.5, 16.2, 30.87, 1.2,
          "读法：左侧标签就是级名，右侧横框放该级的并列条目。最后一级拆成两个出口就是分岔版。", 4, color=GRAY)


def T09(s):
    """树状分解｜原型 S03-056"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T09  树状分解：一分二、二分四、四落底", 0, bold=True)
    rect(s, 13.4, 2.4, 7.0, 1.8, "Question", 1, bold=True)
    for i, x in enumerate([6.0, 20.9]):
        rect(s, x, 5.4, 7.0, 2.0, f"Branch {i+1}", 2, "ellipse")
        elbow(s, [(16.9, 4.2), (16.9, 4.8), (x + 3.5, 4.8), (x + 3.5, 5.4)], arrow=False)
    xs = [2.6, 9.8, 17.2, 24.4]
    for i, x in enumerate(xs):
        rect(s, x, 8.6, 6.6, 2.2, f"Item {i+1}", 3)
        parent = 6.0 if i < 2 else 20.9
        elbow(s, [(parent + 3.5, 7.4), (parent + 3.5, 8.0), (x + 3.3, 8.0), (x + 3.3, 8.6)], arrow=False)
    for i, x in enumerate(xs):
        rect(s, x, 12.0, 6.6, 3.4, f"Evidence {i+1}", 4, "dashed")
        line(s, x + 3.3, 10.8, x + 3.3, 12.0, arrow=False)
    label(s, 1.5, 16.0, 30.87, 1.2,
          "读法：无箭头细线＋逐层缩框，每层只写四五个字。适合做附录页的分解放大图。", 4, color=GRAY)


def T10(s):
    """环形回路｜原型 S03-004"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T10  环形回路：四主体互为条件，边线写关系词", 0, bold=True)
    y1, y2 = 3.0, 11.6
    rect(s, 4.4, y1, 7.6, 2.4, "Actor A", 2, fill=LGRAY)
    rect(s, 22.0, y1, 7.6, 2.4, "Actor B", 2, fill=LGRAY)
    rect(s, 4.4, y2, 7.6, 2.4, "Actor C", 2, fill=LGRAY)
    rect(s, 22.0, y2, 9.6, 2.4, "Actor D", 2, fill=LGRAY)
    rect(s, 14.0, 7.0, 6.0, 2.6, "Mediator", 2)
    line(s, 12.0, 4.2, 22.0, 4.2, arrow=True, lw=1.5)
    line(s, 12.0, 12.8, 22.0, 12.8, arrow=True, lw=1.5)
    line(s, 8.2, 5.4, 8.2, 11.6, arrow=True, lw=1.5)
    line(s, 25.8, 5.4, 25.8, 11.6, arrow=True, lw=1.5)
    label(s, 13.4, 3.3, 7.0, 0.7, "relation", 4, align=PP_ALIGN.CENTER, color=GRAY)
    label(s, 13.4, 12.0, 7.0, 0.7, "relation", 4, align=PP_ALIGN.CENTER, color=GRAY)
    label(s, 9.0, 8.0, 4.6, 0.7, "relation", 4, align=PP_ALIGN.CENTER, color=GRAY)
    label(s, 20.0, 8.0, 4.6, 0.7, "relation", 4, align=PP_ALIGN.CENTER, color=GRAY)
    label(s, 1.5, 14.6, 30.87, 1.6,
          "读法：边线上的词才是论点，框只是主体。注意回路语法天生不适合回答单向的"
          "「能不能出去」，用它之前先想清楚终点在哪。", 4, color=GRAY)


def T11(s):
    """蛇形时间轴｜原型 S09-004"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T11  蛇形时间轴：长脉络折成三行", 0, bold=True)
    rows = [(2.6, 1), (6.6, -1), (10.6, 1)]
    for ri, (y, d) in enumerate(rows):
        rect(s, 1.5, y, 3.4, 2.6, f"Phase {ri+1}", 3, "dashed")
        for k in range(4):
            x = 5.6 + k * 6.4 if d > 0 else 5.6 + (3 - k) * 6.4
            rect(s, x, y, 5.2, 2.6, f"{2010 + ri * 4 + k}", 3)
            if k < 3:
                nx = x + 6.4 if d > 0 else x - 1.2
                line(s, x + 5.2 if d > 0 else x, y + 1.3, nx, y + 1.3, arrow=True, lw=1.75)
        if ri < 2:
            xe = 27.0 if d > 0 else 5.6
            elbow(s, [(xe + (0 if d > 0 else 0), y + 2.6), (xe if d > 0 else 5.6, y + 3.6)], arrow=True)
    label(s, 1.5, 14.4, 30.87, 1.6,
          "读法：行末折回下一行，箭头方向交替。块一多，年份就会掉到 10 pt 以下，"
          "超过 12 个节点就别用这张。", 4, color=GRAY)


def T12(s):
    """双图并置对照｜原型 S05-009 / S12-014"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T12  双图并置：左右两套逻辑，中间只放关系", 0, bold=True)
    rect(s, 1.5, 2.6, 14.4, 12.0, "", 2, "dashed")
    label(s, 5.0, 3.0, 7.4, 0.9, "System A", 2, align=PP_ALIGN.CENTER, bold=True)
    for i in range(3):
        rect(s, 3.0, 4.4 + i * 3.0, 11.4, 2.3, f"A item {i+1}", 3)
        if i < 2:
            line(s, 8.7, 6.7 + i * 3.0, 8.7, 7.4 + i * 3.0, arrow=True)
    rect(s, 17.99, 2.6, 14.4, 12.0, "", 2, "dashed")
    label(s, 21.5, 3.0, 7.4, 0.9, "System B", 2, align=PP_ALIGN.CENTER, bold=True)
    for i in range(3):
        rect(s, 19.5, 4.4 + i * 3.0, 11.4, 2.3, f"B item {i+1}", 3)
        if i < 2:
            line(s, 25.2, 6.7 + i * 3.0, 25.2, 7.4 + i * 3.0, arrow=True)
    for i, (y, lab) in enumerate([(5.2, "drives"), (8.5, "constrains"), (11.8, "enables")]):
        line(s, 15.9, y, 18.0, y, arrow=True, lw=2.0)
        label(s, 15.6, y - 0.75, 2.8, 0.5, lab, 4, align=PP_ALIGN.CENTER, color=GRAY)
    label(s, 1.5, 15.2, 30.87, 1.6,
          "读法：两栏各自独立，中间的箭头就是全部论点。信息量低，撑不起四关，"
          "适合讲「两套逻辑的差别」。", 4, color=GRAY)


def T13(s):
    """象限图｜原型 S06-018 / S18-005"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T13  象限：两轴切四格，每格一条小流程", 0, bold=True)
    x, y, w, h = 8.0, 3.2, 20.0, 10.0
    rect(s, x, y, w, h, "", 2)
    line(s, x + w / 2, y, x + w / 2, y + h, lw=1.25)
    line(s, x, y + h / 2, x + w, y + h / 2, lw=1.25)
    for i, (dx, dy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        rect(s, x + 0.5 + dx * 10.0, y + 0.5 + dy * 5.0, 9.0, 4.0, f"Quadrant {i+1}", 3)
    label(s, 1.0, y, 6.0, h, "Axis Y", 3, align=PP_ALIGN.CENTER)
    label(s, x, y + h + 0.6, w, 0.8, "Axis X", 3, align=PP_ALIGN.CENTER)
    label(s, 1.5, 15.0, 30.87, 1.8,
          "读法：两轴一标的，四格各自一条小流程。极简、最不容易出错，但撑不起主图，"
          "适合作第二页的定位图。", 4, color=GRAY)


def T14(s):
    """中心辐射｜原型 S01-07 / S07-004"""
    label(s, 1.5, 0.9, 30.87, 1.2, "T14  中心辐射：一个节点串起四方", 0, bold=True)
    rect(s, 13.4, 7.8, 7.0, 3.0, "Decision", 1, "ellipse", fill=LGRAY, bold=True)
    pos = [(3.4, 2.8), (23.4, 2.8), (3.4, 12.4), (23.4, 12.4)]
    names = ["Side 1", "Side 2", "Side 3", "Side 4"]
    for (px, py), nm in zip(pos, names):
        rect(s, px, py, 7.0, 2.6, nm, 2)
        cx, cy = px + 3.5, py + 1.3
        tx, ty = (10.8, 8.2) if px < 16 else (23.0, 8.2) if py < 9 else (23.0, 10.4)
        if py < 9:
            tx, ty = (10.8 if px < 16 else 23.0), 8.2
        else:
            tx, ty = (10.8 if px < 16 else 23.0), 10.4
        line(s, tx, ty, cx, cy, arrow=True, lw=1.25)
    rect(s, 12.0, 15.0, 9.8, 2.0, "Boundary", 3, "dashed")
    label(s, 1.5, 17.4, 30.87, 1.2,
          "读法：中心方是唯一发散点，四角是它牵动的对象，边线上写关系词。"
          "缺点是四角无轻重，读者不知道先看哪。", 4, color=GRAY)


TEMPLATES = {"T01": T01, "T02": T02, "T03": T03, "T04": T04, "T05": T05, "T06": T06, "T07": T07,
             "T08": T08, "T09": T09, "T10": T10, "T11": T11, "T12": T12, "T13": T13, "T14": T14}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else r"F:\APPF\workbuddy工作空间\project-024-港理工课程规划\课程工程\APSS502-社会政策分析与社会问责（周一）\06-展示筹备\_绘图模板\模板示意图.pptx"
    only = sys.argv[2] if len(sys.argv) > 2 else None
    prs = Presentation()
    prs.slide_width = Cm(W)
    prs.slide_height = Cm(H)
    blank = prs.slide_layouts[6]
    keys = [only] if only else list(TEMPLATES)
    for k in keys:
        s = prs.slides.add_slide(blank)
        TEMPLATES[k](s)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    prs.save(out)
    print(f"已生成 {len(keys)} 页：{out}")


if __name__ == "__main__":
    main()
