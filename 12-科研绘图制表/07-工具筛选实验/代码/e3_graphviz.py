# -*- coding: utf-8 -*-
"""E3 网络图·Graphviz（circo）复现：生成四个 panel 的 DOT 文件，再拼 2×2 版。
节点词为读图辨认的近似，边与权重为自造示例，与 e3_networkx.py 同一生成器。"""
import os
import random
import subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "03-网络图", "graphviz")
DOT = r"F:\Tools\Graphviz\Graphviz-16.1.3-win64\bin\circo.exe"

TOPICS = [
    ("topic1", "Topic 1: Professionalised Childcare and Age-Specific Experience (25.94%)",
     ["children", "care", "age", "childcare", "professional", "nanny", "mother",
      "baby", "experience", "time", "work", "family"], 0.30),
    ("topic2", "Topic 2: Affective, Play-Oriented Childcare (12.19%)",
     ["play", "care", "love", "child", "affective", "games", "parents", "emotional",
      "attention", "nursery", "teachers", "support"], 0.30),
    ("topic3", "Topic 3: Elder and Patient Care (7.38%)",
     ["care", "elderly", "patient", "hospital", "nurse", "health", "help", "family",
      "elder", "resident", "assistance", "age"], 0.26),
    ("topic4", "Topic 4: Multi-Task Domestic Care (12.81%)",
     ["care", "work", "house", "child", "parent", "food", "clean", "year", "mother",
      "help", "age", "home"], 0.30),
]

for name, title, words, seed in TOPICS:
    rng = random.Random(sum(ord(c) for c in title) % 9999)
    lines = ['digraph %s {' % name,
             '  graph [rankdir=LR, overlap=false, splines=true, bgcolor="white", pad=0.05, fontname="Arial", fontsize=10, label="%s", labelloc=t];' % title,
             '  node [shape=point, width=0.06, color="#555555", xlabel="%s", fontname="Arial", fontsize=8];']
    lines = ['digraph %s {' % name,
             '  graph [layout=circo, overlap=false, bgcolor="white", pad=0.05, fontname="Arial", fontsize=10, label="%s", labelloc=t];' % title,
             '  node [shape=point, width=0.06, color="#555555", fontname="Arial", fontsize=8];']
    for i, w in enumerate(words):
        bold = i < 3
        lines.append('  n%d [xlabel="%s"%s];' % (i, w, ', fontname="Arial-Bold"' if bold else ''))
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if rng.random() < seed:
                wgt = rng.randint(1, 9)
                lines.append('  n%d -> n%d [dir=none, penwidth=%.1f, color="#66666688"];' % (i, j, 0.4 + 0.25 * wgt))
    lines.append('}')
    with open(os.path.join(OUT, name + ".dot"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

# 渲染每个 panel 为 300 dpi PNG，再拼 2×2
for name, *_ in TOPICS:
    subprocess.run([DOT, "-Tpng", "-Gdpi=300", "-o",
                    os.path.join(OUT, name + ".png"),
                    os.path.join(OUT, name + ".dot")], check=True, timeout=120)
imgs = [Image.open(os.path.join(OUT, n + ".png")).convert("RGB") for n, *_ in TOPICS]
w = max(i.width for i in imgs)
rows = []
for r in range(2):
    row = Image.new("RGB", (w * 2, max(imgs[2 * r].height, imgs[2 * r + 1].height)), "white")
    row.paste(imgs[2 * r], (0, 0)); row.paste(imgs[2 * r + 1], (w, 0))
    rows.append(row)
canvas = Image.new("RGB", (w * 2, sum(r.height for r in rows)), "white")
y = 0
for r in rows:
    canvas.paste(r, (0, y)); y += r.height
canvas.save(os.path.join(OUT, "网络图.png"))
print("ok", os.path.join(OUT, "网络图.png"), canvas.size)
