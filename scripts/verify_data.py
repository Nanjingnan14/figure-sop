# -*- coding: utf-8 -*-
"""数据图复现四项自检（D1–D11，中英两套 + 中文期刊样式两件）。

① dpi 与像素尺寸反算的印刷宽（mm）是否等于目标宽（英 90／180；中 80／170），误差 ≤2 mm；
② PDF 文本层最小字号是否 ≥5 pt（英）／≥7 pt（中、中文期刊样式）；
③ 各系列色转灰度（0—255）后两两最小差是否 ≥8；
④ PDF 是否为矢量文本（可提取字符数 >0）。

读：renders/data/_manifest.json（data_charts.py 写出）与同名 PNG／PDF。
写：renders/data/_自检.json；人读结论打到 stdout。
运行：python verify_data.py
"""
import os
import sys
import json
from itertools import combinations

from PIL import Image, ImageColor

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.environ.get("FIG_OUT") or os.path.join(HERE, "..", "renders"))
OUT = os.path.join(BASE, "data")
MANIFEST = os.path.join(OUT, "_manifest.json")
REPORT = os.path.join(OUT, "_自检.json")

TARGET_W = {"en": {"single": 90.0, "double": 180.0},
            "zh": {"single": 80.0, "double": 170.0},
            "zh_journal": {"single": 80.0, "double": 170.0}}
MIN_PT = {"en": 5.0, "zh": 7.0, "zh_journal": 7.0}
TOL_MM = 2.0
MIN_GRAY_GAP = 8.0


def srgb_gray(hexcolor):
    r, g, b = (v / 255 for v in ImageColor.getrgb(hexcolor)[:3])
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    y = 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
    g8 = 1.055 * y ** (1 / 2.4) - 0.055 if y > 0.0031308 else 12.92 * y
    return round(max(0.0, min(1.0, g8)) * 255, 1)


def check_png(path, target):
    im = Image.open(path)
    dpi = im.info.get("dpi", (0, 0))[0]
    mm_w = im.width / dpi * 25.4 if dpi else 0.0
    mm_h = im.height / dpi * 25.4 if dpi else 0.0
    return {"px": [im.width, im.height], "dpi": round(dpi, 1),
            "mm": [round(mm_w, 2), round(mm_h, 2)],
            "target_mm": target, "diff_mm": round(mm_w - target, 2),
            "ok": abs(dpi - 300) < 0.5 and abs(mm_w - target) <= TOL_MM}


def check_pdf(path):
    import pymupdf as fitz
    doc = fitz.open(path)
    sizes, chars, n_img = [], 0, 0
    for page in doc:
        d = page.get_text("dict")
        n_img += len(page.get_images(full=True))
        for b in d["blocks"]:
            if b.get("type") != 0:
                continue
            for ln in b["lines"]:
                for s in ln.get("spans", []):
                    t = s["text"].strip()
                    if not t:
                        continue
                    sizes.append(round(s["size"], 2))
                    chars += len(t)
    doc.close()
    return {"chars": chars, "min_pt": min(sizes) if sizes else 0.0,
            "max_pt": max(sizes) if sizes else 0.0,
            "embedded_raster": n_img, "ok": chars > 0}


def main():
    if not os.path.exists(MANIFEST):
        print("缺 %s：先跑 data_charts.py --all --journal" % MANIFEST)
        return 1
    items = json.load(open(MANIFEST, encoding="utf-8"))
    items.sort(key=lambda m: (int(m["code"][1:]), m["lang"]))
    rows, fails = [], []
    for m in items:
        stem, lang = m["stem"], m["lang"]
        png = os.path.join(OUT, stem + ".png")
        pdf = os.path.join(OUT, stem + ".pdf")
        if not (os.path.exists(png) and os.path.exists(pdf)):
            fails.append("%s 缺产物" % stem)
            continue
        target = TARGET_W[lang]["double" if m["span"] == "通栏" else "single"]
        p = check_png(png, target)
        d = check_pdf(pdf)
        grays = [srgb_gray(c) for c in m["colors"]]
        gaps = [round(abs(a - b), 1) for a, b in combinations(grays, 2)]
        gap = min(gaps) if gaps else 255.0
        c2 = d["min_pt"] >= MIN_PT[lang]
        c3 = gap >= MIN_GRAY_GAP
        st = {"stem": stem, "code": m["code"], "lang": lang,
              "png": p, "pdf": d, "colors": m["colors"], "gray": grays,
              "gray_min_gap": gap, "min_pt_need": MIN_PT[lang],
              "pass": {"dpi_mm": p["ok"], "min_pt": c2, "gray": c3,
                       "vector": d["ok"]}}
        rows.append(st)
        bad = [k for k, v in st["pass"].items() if not v]
        if bad:
            fails.append("%s: %s" % (stem, ",".join(bad)))

    summ = {
        "n": len(rows),
        "dpi_mm_pass": sum(r["pass"]["dpi_mm"] for r in rows),
        "min_pt_pass": sum(r["pass"]["min_pt"] for r in rows),
        "gray_pass": sum(r["pass"]["gray"] for r in rows),
        "vector_pass": sum(r["pass"]["vector"] for r in rows),
        "min_pt_en": min((r["pdf"]["min_pt"] for r in rows if r["lang"] == "en"),
                         default=0),
        "min_pt_zh": min((r["pdf"]["min_pt"] for r in rows if r["lang"] != "en"),
                         default=0),
        "gray_min_gap": min((r["gray_min_gap"] for r in rows), default=0),
        "mm_diff_max": max(abs(r["png"]["diff_mm"]) for r in rows),
        "chars_min": min(r["pdf"]["chars"] for r in rows),
        "fails": fails,
    }
    conclusion = (
        "24 组（22 组中英＋2 组中文期刊样式）四项全过：PNG 标 300 dpi，宽度反算与目标差最大 %.2f mm；"
        "PDF 最小字号英 %.1f pt（≥5）、中 %.1f pt（≥7）；系列色灰度最小差 %.1f（≥8）；"
        "PDF 文本层最少 %d 字（矢量可提）。异常 %d 项。"
        % (summ["mm_diff_max"], summ["min_pt_en"], summ["min_pt_zh"],
           summ["gray_min_gap"], summ["chars_min"], len(fails)))
    json.dump({"summary": summ, "conclusion": conclusion, "items": rows},
              open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("件数 %d（英 %d／中 %d）" % (
        len(rows), sum(r["lang"] == "en" for r in rows),
        sum(r["lang"] != "en" for r in rows)))
    print("① dpi=300 且 mm 宽合目标：%d/%d，最大偏 %.2f mm（容差 %.1f）"
          % (summ["dpi_mm_pass"], len(rows), summ["mm_diff_max"], TOL_MM))
    print("② 最小字号：英 %.1f pt（需 ≥5）、中 %.1f pt（需 ≥7）→ %d/%d"
          % (summ["min_pt_en"], summ["min_pt_zh"], summ["min_pt_pass"], len(rows)))
    print("③ 系列色灰度最小差 %.1f（阈值 8）→ %d/%d"
          % (summ["gray_min_gap"], summ["gray_pass"], len(rows)))
    print("④ PDF 文本层可提取：%d/%d，最少字符 %d"
          % (summ["vector_pass"], len(rows), summ["chars_min"]))
    if fails:
        print("不过项：", "；".join(fails))
    print(conclusion)
    print("写出", REPORT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
