# -*- coding: utf-8 -*-
"""E3 网络图·networkx + matplotlib 复现。模板：EN-01 p011 图1（四组词共现网络，17.0×11.24 cm）。
节点词为读图辨认的近似，边与权重为自造示例，只用于工具对照。"""
import os
import random
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "03-网络图", "networkx", "网络图")

TOPICS = [
    ("Topic 1: Professionalised Childcare and Age-Specific Experience (25.94%)",
     ["children", "care", "age", "childcare", "professional", "nanny", "mother",
      "baby", "experience", "time", "work", "family"], 0.30),
    ("Topic 2: Affective, Play-Oriented Childcare (12.19%)",
     ["play", "care", "love", "child", "affective", "games", "parents", "emotional",
      "attention", "nursery", "teachers", "support"], 0.30),
    ("Topic 3: Elder and Patient Care (7.38%)",
     ["care", "elderly", "patient", "hospital", "nurse", "health", "help", "family",
      "elder", "resident", "assistance", "age"], 0.26),
    ("Topic 4: Multi-Task Domestic Care (12.81%)",
     ["care", "work", "house", "child", "parent", "food", "clean", "year", "mother",
      "help", "age", "home"], 0.30),
]

plt.rcParams["font.family"] = "Arial"
fig, axes = plt.subplots(2, 2, figsize=(17.0 / 2.54, 11.24 / 2.54))
fig.subplots_adjust(left=0.035, right=0.99, top=0.91, bottom=0.03, wspace=0.10, hspace=0.36)
for ax, (title, words, seed) in zip(axes.flat, TOPICS):
    g = nx.Graph()
    for i, w in enumerate(words):
        g.add_node(i, word=w)
    rng = random.Random(sum(ord(c) for c in title) % 9999)
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if rng.random() < seed:
                g.add_edge(i, j, weight=rng.randint(1, 9))
    pos = nx.circular_layout(g)
    weights = [0.3 + 0.55 * g[u][v]["weight"] for u, v in g.edges()]
    nx.draw_networkx_edges(g, pos, ax=ax, width=weights, alpha=0.25, edge_color="#333333")
    sizes = [10 if i < 3 else 5 for i in g.nodes()]
    nx.draw_networkx_nodes(g, pos, ax=ax, node_size=sizes, node_color="#555555")
    for i, (x, y) in pos.items():
        ax.text(x, y, words[i], fontsize=7, ha="center", va="center",
                fontweight="bold" if i < 3 else "normal")
    ax.set_title(title, fontsize=6.2, pad=3, fontweight="bold")
    ax.set_xlim(-1.55, 1.55); ax.set_ylim(-1.55, 1.55); ax.axis("off")
fig.savefig(OUT + ".png", dpi=300)
fig.savefig(OUT + ".pdf")
print("ok", OUT)
