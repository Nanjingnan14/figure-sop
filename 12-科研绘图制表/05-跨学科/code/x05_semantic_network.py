# -*- coding: utf-8 -*-
"""x05 传播学 · 语义共现网络图（60 节点、180 边、4 社区；节点按加权度中心性定大小；导出 Gephi 两表）

所属学科：传播学（D9 单模网络扩参：社区着色、度中心性定大小、节点／边双表导出 Gephi）
承担论证：文本主题的聚类结构——哪些词共现成簇、哪个社区居中、跨社区桥接词是谁。
最小输入数据：
    data/x05_network_nodes.csv，列 id,label_zh,label_en,community（节点表：60 行＝4 社区×15 词）。
    data/x05_network_edges.csv，列 source,target,weight（边表：180 行无向加权边，端点写节点 id）。
    边与权重为自造示例；布局为社区分象限的确定性排布（示意）。
输出件名：renders/x05_semantic_network_zh.png|pdf、x05_semantic_network_en.png|pdf（通栏，180／170 mm，300 dpi）；
    renders/x05_gephi_nodes.csv、renders/x05_gephi_edges.csv（Gephi 可读节点表与边表）。
运行：python x05_semantic_network.py --lang zh|en（缺省 zh）。
"""
import argparse
import csv
import os

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt

import xcommon as X

STEM = "x05_semantic_network"
META = {
    "code": "x05", "discipline": "传播学", "template": "语义共现网络图（社区＋度中心性）",
    "width_mm": {"en": 180, "zh": 170}, "height_mm": 162, "span": "通栏",
    "colors": [X.PAL[1], X.PAL[2], X.PAL[3], X.PAL[4]],
    "data": "data/x05_network_nodes.csv（自造 60 行）＋data/x05_network_edges.csv（自造 180 行）",
}
COMM = {
    1: ("算法与平台", "Algorithm & platform"),
    2: ("健康传播", "Health communication"),
    3: ("环境与气候", "Environment & climate"),
    4: ("舆论与情感", "Public opinion & affect"),
}
CCOL = {1: X.PAL[1], 2: X.PAL[2], 3: X.PAL[3], 4: X.PAL[4]}
CENTER = {1: (0.245, 0.735), 2: (0.755, 0.735), 3: (0.245, 0.265), 4: (0.755, 0.265)}


def export_gephi(nodes, edges, G, wdeg):
    """导出 Gephi 两表（UTF-8-SIG，带回读列）。"""
    pn = os.path.join(X.RENDERS, "x05_gephi_nodes.csv")
    pe = os.path.join(X.RENDERS, "x05_gephi_edges.csv")
    wmax = max(wdeg.values()) if wdeg else 1.0
    with open(pn, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Id", "Label", "Label_en", "Community", "Degree", "WeightedDegree",
                    "DegreeCentrality", "WeightedDegreeCentrality"])
        for r in nodes:
            nid = r["id"]
            w.writerow([nid, r["label_zh"], r["label_en"], r["community"],
                        G.degree(nid), int(wdeg[nid]),
                        round(G.degree(nid) / (len(G) - 1), 4),
                        round(wdeg[nid] / wmax, 4)])
    with open(pe, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Source", "Target", "Weight", "Type"])
        for r in edges:
            w.writerow([r["source"], r["target"], int(r["weight"]), "Undirected"])
    return pn, pe


def build(lang):
    note = X.setup(lang)
    zh = lang == "zh"
    nodes = X.read_csv("x05_network_nodes.csv")
    edges = X.read_csv("x05_network_edges.csv")
    G = nx.Graph()
    for r in nodes:
        G.add_node(r["id"], zh=r["label_zh"], en=r["label_en"], comm=int(r["community"]))
    for r in edges:
        G.add_edge(r["source"], r["target"], weight=int(r["weight"]))
    wdeg = {r["id"]: sum(d["weight"] for _, _, d in G.edges(r["id"], data=True)) for r in nodes}
    wmax = max(wdeg.values())
    pn, pe = export_gephi(nodes, edges, G, wdeg)

    # 社区分象限的确定性排布：每社区 15 节点，内环 6、外环 9
    pos = {}
    offsets = {1: 15, 2: 55, 3: 35, 4: 75}
    for c in (1, 2, 3, 4):
        cx, cy = CENTER[c]
        members = [r["id"] for r in nodes if int(r["community"]) == c]
        for i, nid in enumerate(members):
            if i < 6:
                ang = np.deg2rad(offsets[c] + i * 60.0)
                rx, ry = 0.070, 0.100
            else:
                ang = np.deg2rad(offsets[c] + (i - 6) * 40.0)
                rx, ry = 0.146, 0.212
            pos[nid] = (cx + rx * np.cos(ang), cy + ry * np.sin(ang))

    w_mm = META["width_mm"][lang]
    fig = plt.figure(figsize=(w_mm * X.MM, META["height_mm"] * X.MM))
    ax = fig.add_axes([0.015, 0.115, 0.97, 0.80])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("auto")
    ax.axis("off")

    # 边：社区内深灰、跨社区浅灰，线宽随权重
    for a, b, d in G.edges(data=True):
        same = G.nodes[a]["comm"] == G.nodes[b]["comm"]
        wt = d["weight"]
        col = "#9A9A9A" if same else "#CFCFCF"
        lw = (0.22 + 0.62 * wt / 9.0) if same else (0.18 + 0.32 * wt / 4.0)
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=col, lw=lw,
                alpha=0.78, zorder=1, solid_capstyle="round")

    # 节点：面积∝加权度中心性（加权度／最大加权度）
    for r in nodes:
        nid = r["id"]
        c = int(r["community"])
        size = 16 + 150 * (wdeg[nid] / wmax)
        ax.scatter([pos[nid][0]], [pos[nid][1]], s=size, color=CCOL[c],
                   edgecolor="white", linewidth=0.55, zorder=3)

    # 标签：按节点所在环带向外轻推
    fs_lab = 7.0 if zh else 5.9
    for r in nodes:
        nid = r["id"]
        c = int(r["community"])
        cx, cy = CENTER[c]
        px, py = pos[nid]
        dx = px - cx
        dy = py - cy
        nx_ = dx / (abs(dx) + abs(dy) + 1e-9)
        ny_ = dy / (abs(dx) + abs(dy) + 1e-9)
        tx = px + 0.018 * nx_ + (0.004 if nx_ >= 0 else -0.004)
        ty = py + 0.022 * ny_
        ax.text(tx, ty, r["label_zh" if zh else "label_en"], ha="center", va="center",
                fontsize=fs_lab, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.25, alpha=0.72))

    title = ("图 5  语义共现网络：60 词、180 条共现边、4 个社区（节点面积∝加权度中心性）"
             if zh else
             "Figure 5  Semantic co-occurrence network: 60 terms, 180 edges, 4 communities")
    fig.text(0.012, 0.975, title, fontsize=10.0 if zh else 8.9, fontweight="bold", va="top")

    # 图例（社区）
    xs = [0.025, 0.270, 0.515, 0.760]
    for i, c in enumerate((1, 2, 3, 4)):
        nm = COMM[c][0 if zh else 1]
        cnt = sum(1 for r in nodes if int(r["community"]) == c)
        fig.text(xs[i], 0.097, "● " + nm + ("（%d）" if zh else " (%d)") % cnt,
                 fontsize=7.4 if zh else 6.6, color=CCOL[c], va="center")
    if zh:
        notes = [
            "注：节点大小＝加权度中心性（加权度／最大加权度 %.0f）；边线深浅区分社区内／跨社区，线宽∝共现权重；" % wmax,
            "布局为社区分象限的确定性排布（示意，非力导向唯一解）；节点、边与权重为自造示例（60＋180 行）。",
            "Gephi 两表：renders/x05_gephi_nodes.csv、renders/x05_gephi_edges.csv。",
        ]
        fs_n, y0, step = 7.0, 0.066, 0.022
    else:
        notes = [
            "Note. Node size = weighted degree centrality (weighted degree / max %.0f); edge shade = within vs "
            "between community, width ∝ weight." % wmax,
            "Layout is a deterministic community-quadrant arrangement (schematic, not a unique force-directed solution).",
            "Nodes, edges and weights are synthetic (60 + 180 rows); Gephi tables: renders/x05_gephi_nodes.csv, "
            "renders/x05_gephi_edges.csv.",
        ]
        fs_n, y0, step = 6.1, 0.064, 0.0205
    for i, ln in enumerate(notes):
        fig.text(0.012, y0 - i * step, ln, fontsize=fs_n, va="center", color=X.PAL[0])

    meta = dict(META)
    meta["font_note"] = note
    meta["exports"] = [os.path.basename(pn), os.path.basename(pe)]
    X.save_fig(fig, STEM, lang, meta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = ap.parse_args()
    build(args.lang)


if __name__ == "__main__":
    main()
