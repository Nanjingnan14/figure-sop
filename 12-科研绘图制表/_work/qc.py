# -*- coding: utf-8 -*-
"""对 图目.csv 逐件质检，输出候选问题清单，不改文件。

判定项：
    空白/近空白       PNG 非白像素占比 < 0.4%
    整页正文误当图     裁切区占页面 > 82% 且 字数 > 400 且 无图像块
    题注与内容不匹配   表件无横竖线且无图像块；图件无矢量块无图像块且字数 > 200
    跨PDF完全重复      md5 相同
    同PDF重复编号      同一 PDF 同一编号多件，保留面积最大者
    纵宽比异常         宽/高 > 6 或 < 0.25
输出：_work/qc_report.json
"""
import csv
import json
import os
from collections import Counter, defaultdict

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "01-文献图库")
WORK = os.path.join(ROOT, "_work")


def ink_ratio(path):
    im = Image.open(path).convert("L")
    if max(im.size) > 900:
        im.thumbnail((900, 900))
    px = list(im.getdata())
    dark = sum(1 for v in px if v < 240)
    return dark / len(px)


def main():
    man = json.load(open(os.path.join(WORK, "manifest_v2.json"), encoding="utf-8"))
    rows = list(csv.DictReader(open(os.path.join(OUT, "图目.csv"), encoding="utf-8-sig")))
    assert len(man) == len(rows), (len(man), len(rows))

    issues = defaultdict(list)
    ink = {}
    for m in man:
        fp = os.path.join(ROOT, m["file"])
        if not os.path.exists(fp):
            issues["缺文件"].append(m["id"])
            continue
        ink[m["id"]] = round(ink_ratio(fp), 5)

    for m in man:
        i = m["id"]
        r = ink.get(i)
        ar = m["w"] / m["h"] if m["h"] else 99
        m["宽高比"] = round(ar, 3)
        m["墨迹占比"] = r
        if r is not None and r < 0.004:
            issues["空白"].append(i)
            continue
        if m["kind"] == "图" and m["clip_ratio"] > 0.82 and m["chars"] > 400 and m["n_img"] == 0:
            issues["整页正文"].append(i)
            continue
        if m["kind"] == "表" and m["chars"] > 1500 and m["n_hline"] + m["n_vline"] < 3:
            issues["整页正文"].append(i)
            continue
        if m["kind"] == "表" and m["n_hline"] + m["n_vline"] < 2 and m["n_img"] == 0:
            issues["题注不符"].append(i)
            continue
        if m["kind"] == "图" and m["n_img"] == 0 and m["n_draw"] < 3 and m["chars"] > 200:
            issues["题注不符"].append(i)
            continue
        if ar > 6 or ar < 0.25:
            issues["纵宽比异常"].append(i)

    seen = {}
    for m in man:
        h = m["md5"]
        if h in seen:
            issues["跨PDF重复"].append((m["id"], seen[h]))
        else:
            seen[h] = m["id"]

    bykey = defaultdict(list)
    for m in man:
        bykey[(m["pdf"], m["label"])].append(m)
    for k, g in bykey.items():
        if len(g) > 1:
            g.sort(key=lambda x: -x["w"] * x["h"])
            for x in g[1:]:
                issues["同PDF重复编号"].append((x["id"], g[0]["id"]))

    rep = {k: v for k, v in issues.items()}
    json.dump({"issues": rep, "rows": man}, open(os.path.join(WORK, "qc_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("总件数", len(man))
    for k, v in rep.items():
        print(k, len(v))
    print("--- 纵宽比异常 ---")
    for i in rep.get("纵宽比异常", []):
        m = next(x for x in man if x["id"] == i)
        print(i, m["w"], m["h"], m["宽高比"], m["mode"], m["chars"], m["n_draw"], m["n_img"])
    print("--- 平台型图表 ---")
    print("裁切方式", Counter(m["mode"] for m in man))
    print("类型", Counter(m["kind"] for m in man))


if __name__ == "__main__":
    main()
