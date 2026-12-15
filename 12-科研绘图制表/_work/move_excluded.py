# -*- coding: utf-8 -*-
"""把 是否可用=no 的图件移入 01-文献图库/_剔除/中文|英文，保留文件名。"""
import csv, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "01-文献图库")
moved = missing = 0
for r in csv.DictReader(open(os.path.join(OUT, "图目.csv"), encoding="utf-8-sig")):
    if r["是否可用"] != "no":
        continue
    src = os.path.join(ROOT, r["文件"])
    if not os.path.exists(src):
        missing += 1
        continue
    dst_dir = os.path.join(OUT, "_剔除", r["语种"])
    os.makedirs(dst_dir, exist_ok=True)
    shutil.move(src, os.path.join(dst_dir, os.path.basename(src)))
    moved += 1
print("移出", moved, "缺文件", missing)
