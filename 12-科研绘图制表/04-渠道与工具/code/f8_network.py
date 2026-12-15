# -*- coding: utf-8 -*-
"""流程 8：社会网络图（共现网络）——同时导出 Gephi 可直接导入的节点表与边表。
输入：data/net_nodes.csv、data/net_edges.csv（首次运行按固定规则生成）。
输出：out/网络图.png/.pdf、data/net_nodes_gephi.csv、data/net_edges_gephi.csv
运行：python f8_network.py
"""
import os
import csv
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import common

NODES = ["长期护理保险", "医保统筹", "经办能力", "基层卫生", "家庭照护",
         "养老服务", "财政投入", "部门协同", "数字平台", "资格评估",
         "失能等级", "服务包", "定点机构", "照护者支持", "喘息服务",
         "医养结合", "待遇水平", "覆盖范围"]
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


def write_tables():
    pn = os.path.join(common.DATA, "net_nodes.csv")
    pe = os.path.join(common.DATA, "net_edges.csv")
    if not os.path.exists(pn):
        with open(pn, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["Id", "Label"])
            for i, n in enumerate(NODES, 1):
                w.writerow(["n{:02d}".format(i), n])
    if not os.path.exists(pe):
        with open(pe, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["Source", "Target", "Weight", "Type"])
            idx = {n: "n{:02d}".format(i) for i, n in enumerate(NODES, 1)}
            for a, b, wgt in EDGES:
                w.writerow([idx[a], idx[b], wgt, "Undirected"])
    return pn, pe


def main():
    common.setup()
    pn, pe = write_tables()
    G = nx.Graph()
    G.add_nodes_from(NODES)
    for a, b, w in EDGES:
        G.add_edge(a, b, weight=w)
    pos = nx.spring_layout(G, seed=42, k=0.9, iterations=300)
    deg = dict(G.degree(weight="weight"))
    dmax = max(deg.values())

    fig, ax = plt.subplots(figsize=(3.9, 3.3))     # 99 mm
    for a, b, d in G.edges(data=True):
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]],
                color=common.C_GRAY, lw=0.25 + 0.22 * d["weight"], alpha=0.75, zorder=1)
    xs = [pos[n][0] for n in G.nodes()]
    ys = [pos[n][1] for n in G.nodes()]
    sizes = [26 + 120 * deg[n] / dmax for n in G.nodes()]
    ax.scatter(xs, ys, s=sizes, facecolor="white", edgecolor=common.C_BLACK,
               linewidth=0.9, zorder=2)
    for n in G.nodes():
        ax.text(pos[n][0], pos[n][1] - 0.085, n, fontsize=6.6, ha="center", va="top",
                zorder=3)
    ax.set_axis_off()
    ax.margins(0.12)
    fig.tight_layout()
    common.save(fig, "网络图", colors=[common.C_BLACK, common.C_GRAY])

    # Gephi 用：节点表带 degree，边表带 Weight
    gp_n = os.path.join(common.DATA, "net_nodes_gephi.csv")
    gp_e = os.path.join(common.DATA, "net_edges_gephi.csv")
    idx = {n: "n{:02d}".format(i) for i, n in enumerate(NODES, 1)}
    with open(gp_n, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Id", "Label", "Degree", "WeightedDegree"])
        for n in NODES:
            w.writerow([idx[n], n, G.degree(n), deg[n]])
    with open(gp_e, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Source", "Target", "Weight", "Type"])
        for a, b, d in G.edges(data=True):
            w.writerow([idx[a], idx[b], d["weight"], "Undirected"])
    print("节点 {} 个，边 {} 条，加权度最大 {}（{}）".format(
        G.number_of_nodes(), G.number_of_edges(), dmax, max(deg, key=deg.get)))
    print("Gephi 导入件：", os.path.basename(gp_n), os.path.basename(gp_e))


if __name__ == "__main__":
    main()
