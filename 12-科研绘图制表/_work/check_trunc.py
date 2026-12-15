# -*- coding: utf-8 -*-
"""对可用表件做横向截断复核：裁切宽 < 单栏正文宽 75% 判为半张。"""
import csv, json, os
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = r"F:/APPF/workbuddy工作空间/project-064-学科文献库"
man = {m["id"]: m for m in json.load(open(os.path.join(ROOT, "_work", "manifest_v2.json"), encoding="utf-8"))}
rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "01-文献图库", "图目.csv"), encoding="utf-8-sig"))
        if r["是否可用"] == "yes" and r["类型"] == "表"]
docs = {}
out = []
for r in rows:
    m = man[r["id"]]
    pw = m["page_w"]
    wpt = m["w"] / 200 * 72
    if wpt >= 0.6 * pw:
        continue
    p = os.path.join(LIB, m["pdf"])
    if p not in docs:
        docs[p] = fitz.open(p)
    page = docs[p][m["page"] - 1]
    widths = [b["bbox"][2] - b["bbox"][0] for b in page.get_text("dict")["blocks"] if b.get("type") == 0]
    if not widths:
        continue
    widest = max(widths)
    if widest > 0.62 * pw and wpt < 0.75 * widest:
        out.append({"id": r["id"], "w_pt": round(wpt, 1), "text_w": round(widest, 1),
                    "page_w": pw, "ratio": round(wpt / widest, 2)})
json.dump(out, open(os.path.join(ROOT, "_work", "trunc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("复核", len(rows), "件表，判为半张", len(out))
for o in out[:10]:
    print(" ", o["id"][:70], o["w_pt"], o["text_w"], o["ratio"])
