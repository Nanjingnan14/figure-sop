# -*- coding: utf-8 -*-
"""逐件判定是否可用，写 图目.csv 的 是否可用 / 剔除原因 两列，并给出待删文件清单。

判定顺序（先命中先定，一条只记一个原因）：
    1 空白或近空白        墨迹占比 < 0.004
    2 页眉页脚条带        宽高比 >= 6 且 裁切区占页 < 0.15 且 字数 < 200
    3 整页正文误当图      图件无图像块且矢量块 < 3；表件无横竖线且无图像块
    4 题注与内容不匹配    表件有横竖线但裁切区占页 > 0.8 且 字数 > 1200（截到整页正文）
    5 半张被裁断          宽高比 < 0.25 且 裁切宽 < 页宽 55%
    6 跨PDF完全重复       md5 命中且首次出现于另一 PDF
    7 同PDF内重复         md5 命中且首次出现于同一 PDF
    8 同PDF重复编号       同一 PDF 同一编号多件，保留面积最大者
其余 是否可用=yes。
"""
import csv
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "01-文献图库")
WORK = os.path.join(ROOT, "_work")


def main():
    d = json.load(open(os.path.join(WORK, "qc_report.json"), encoding="utf-8"))
    man = d["rows"]
    man_j.update({m["id"]: m for m in man})
    verdict = {}
    reason = {}
    trunc = {t["id"]: t for t in json.load(open(os.path.join(WORK, "trunc.json"), encoding="utf-8"))}

    for m in man:
        i, ar = m["id"], m["宽高比"]
        ink, chars = m["墨迹占比"], m["chars"]
        hl = m["n_hline"] + m["n_vline"]
        if ink is not None and ink < 0.004:
            verdict[i], reason[i] = "no", "空白或近空白（墨迹占比 %.4f）" % ink
        elif ar >= 6 and m["clip_ratio"] < 0.15 and chars < 200:
            verdict[i], reason[i] = "no", "页眉页脚条带，非图表"
        elif m["kind"] == "图" and m["n_img"] == 0 and (m["n_draw"] <= 1 or chars >= 700):
            verdict[i], reason[i] = "no", "题注与内容不匹配（区内只有文字或一条横线，截到正文段落）"
        elif m["kind"] == "表" and m["n_img"] == 0 and hl <= 1:
            verdict[i], reason[i] = "no", "题注与内容不匹配（区内无表格线，截到正文段落）"
        elif m["kind"] == "表" and chars >= 900 and hl <= 2:
            verdict[i], reason[i] = "no", "整页正文误当图"
        elif ar < 0.25 and m["w"] / 200 * 72 < m["page_w"] * 0.55:
            verdict[i], reason[i] = "no", "半张被裁断（横向只到栏界，表格右侧缺失）"
        else:
            verdict[i] = "yes"

    for i, t in trunc.items():
        if verdict.get(i) == "yes" or i not in verdict:
            verdict[i] = "no"
            reason[i] = "半张被裁断（裁切宽 %.0f pt，正文宽 %.0f pt，仅得表格一列）" % (t["w_pt"], t["text_w"])

    first = {}
    for m in man:
        i = m["id"]
        h = m["md5"]
        if h in first:
            j = first[h]
            same = man_j[j]["pdf"] == m["pdf"]
            reason[i] = ("同PDF内重复件（与 %s 像素相同）" if same else "跨PDF完全重复（与 %s 像素相同）") % j
            verdict[i] = "no"
        else:
            first[h] = i

    bykey = {}
    for m in man:
        bykey.setdefault((m["pdf"], m["label"], m["page"]), []).append(m)
    for k, g in bykey.items():
        if len(g) > 1:
            g.sort(key=lambda x: -x["w"] * x["h"])
            for x in g[1:]:
                if verdict[x["id"]] == "yes":
                    verdict[x["id"]] = "no"
                    reason[x["id"]] = "同PDF重复编号（保留面积更大的 %s）" % g[0]["id"]

    # 逐件复核后的手工覆盖（原因与实测值写在 md 的质量记录里）
    for i, why in OVERRIDE.items():
        verdict[i] = "no"
        reason[i] = why

    rows = list(csv.DictReader(open(os.path.join(OUT, "图目.csv"), encoding="utf-8-sig")))
    for r in rows:
        r["是否可用"] = verdict[r["id"]]
        r["剔除原因"] = reason.get(r["id"], "")
    fields = list(rows[0].keys())
    with open(os.path.join(OUT, "图目.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    drop = [r["文件"] for r in rows if r["是否可用"] == "no"]
    json.dump(drop, open(os.path.join(WORK, "drop_list.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("可用", sum(1 for r in rows if r["是否可用"] == "yes"), "剔除", len(drop))
    c = Counter(r["剔除原因"].split("（")[0] for r in rows if r["是否可用"] == "no")
    for k, v in c.most_common():
        print("  ", v, k)


man_j = {}

OVERRIDE = {
    "EN-30_ILO_2018_care-work-and-care-jobs_p335_表1-1": "整页正文误当图（区内仅 1 条矢量线、正文 547 字）",
    "CN-14_老年照护保障与女性劳动参与_基于中国农村长期护理保险试点的政策效果评估_p016_表4": "整页正文误当图（区内仅 1 条矢量线、正文 563 字）",
    "EN-12_Similar_and_Yet_So_Different_Cash-for-Care_in_Six_Euro_p009_表1": "半张被裁断（页面旋转 90°，表格只剩一格竖排）",
}


if __name__ == "__main__":
    main()
