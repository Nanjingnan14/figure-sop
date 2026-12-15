# -*- coding: utf-8 -*-
"""跨学科 10 类专用模板四项自检（20 组＝10 模板 × 中英）。

① 尺寸：PNG 标 300 dpi 且像素宽反算 mm 宽、PDF 页面宽是否等于目标单栏／通栏宽
   （英 90／180 mm 取 Nature formatting guide；中 80／170 mm 为本工程口径，中文社科刊无统一入口），误差 ≤2 mm；
② 最小字号：PDF 文本层全部 span 最小 pt，英 ≥5 pt、中 ≥7 pt；
③ 灰度可分：清单登记的各系列色转 sRGB 灰度（0—255）两两最小差 ≥8；
④ 文字可提取：PDF 文本层可提取字符数 >0。
另核字体命中记录（manifest.font_note），缺字体条目单列。

读：code/_manifest.json 与 renders/<stem>_<lang>.png|pdf|pptx。
写：renders/_自检.json；人读结论打到 stdout。
运行：python verify_cross.py
"""
import json
import os
import sys
from itertools import combinations

from PIL import Image, ImageColor
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.abspath(os.path.join(HERE, "..", "renders"))
MANIFEST = os.path.join(HERE, "_manifest.json")
REPORT = os.path.join(RENDERS, "_自检.json")

TARGET = {"en": {"单栏": 90.0, "通栏": 180.0}, "zh": {"单栏": 80.0, "通栏": 170.0}}
MIN_PT = {"en": 5.0, "zh": 7.0}
TOL_MM = 2.0
MIN_GRAY_GAP = 8.0
EXPECTED = ["x%02d" % i for i in range(1, 11)]
WIDTH_SRC = ("英 90／180 mm：Nature — Formatting guide（04-渠道与工具/01-线上渠道清单.md §二 N2 行，已核）；"
             "中 80／170 mm：本工程口径（中文社科刊无统一入口，同文件 §三，待核）")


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
    return {"px": [im.width, im.height], "dpi": round(float(dpi), 2),
            "mm": [round(mm_w, 2), round(mm_h, 2)], "target_mm": target,
            "diff_mm": round(mm_w - target, 2),
            "ok": abs(dpi - 300) < 0.5 and abs(mm_w - target) <= TOL_MM}


def check_pdf(path, target):
    doc = pymupdf.open(path)
    pg = doc[0]
    mm_w = pg.rect.width / 72.0 * 25.4
    mm_h = pg.rect.height / 72.0 * 25.4
    sizes, chars, small, n_pages = [], 0, [], 0
    for page in doc:
        n_pages += 1
        d = page.get_text("dict")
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
                    small.append((round(s["size"], 2), t[:24]))
    doc.close()
    min_pt = min(sizes) if sizes else 0.0
    return {"pages": n_pages, "mm": [round(mm_w, 2), round(mm_h, 2)],
            "diff_mm": round(mm_w - target, 2),
            "width_ok": abs(mm_w - target) <= TOL_MM,
            "chars": chars, "min_pt": min_pt, "max_pt": max(sizes) if sizes else 0.0,
            "small_spans": sorted(small)[:4]}


def main():
    if not os.path.exists(MANIFEST):
        print("缺 %s：先跑 10 个模板脚本" % MANIFEST)
        return 1
    man = json.load(open(MANIFEST, encoding="utf-8"))
    items, fails, missing = [], [], []
    for code in EXPECTED:
        for lang in ("zh", "en"):
            key = None
            for k, v in man.items():
                if v.get("code") == code and v.get("lang") == lang:
                    key = k
                    break
            if key is None:
                missing.append("%s_%s（manifest 无条目）" % (code, lang))
                continue
            m = man[key]
            stem = m["stem"]
            lang2 = m["lang"]
            span = m["span"]
            target = TARGET[lang2][span]
            base = "%s_%s" % (stem, lang2)
            png = os.path.join(RENDERS, base + ".png")
            pdf = os.path.join(RENDERS, base + ".pdf")
            if not (os.path.exists(png) and os.path.exists(pdf)):
                missing.append("%s（缺 png/pdf）" % base)
                continue
            p = check_png(png, target)
            d = check_pdf(pdf, target)
            grays = [srgb_gray(c) for c in m["colors"]]
            gaps = [round(abs(a - b), 1) for a, b in combinations(grays, 2)]
            gap = min(gaps) if gaps else 255.0
            need = MIN_PT[lang2]
            c_minpt = d["min_pt"] >= need
            c_gray = gap >= MIN_GRAY_GAP
            c_vec = d["chars"] > 0
            has_pptx = any(f.endswith(".pptx") for f in m.get("files", []))
            pptx = os.path.join(RENDERS, base + ".pptx")
            c_pptx = (not has_pptx) or os.path.exists(pptx)
            st = {
                "code": code, "discipline": m["discipline"], "template": m["template"],
                "stem": base, "lang": lang2, "span": span, "target_mm": target,
                "width_source": WIDTH_SRC,
                "png": p, "pdf": d,
                "colors": m["colors"], "gray": grays, "gray_min_gap": gap,
                "min_pt_need": need, "font_note": m.get("font_note", ""),
                "has_pptx": has_pptx, "pass": {"dpi_mm": p["ok"], "pdf_width": d["width_ok"],
                         "min_pt": c_minpt, "gray": c_gray, "vector": c_vec},
            }
            if has_pptx:
                st["pass"]["pptx"] = c_pptx
            items.append(st)
            bad = [k for k, v in st["pass"].items() if not v]
            if bad:
                detail = []
                for k in bad:
                    if k == "min_pt":
                        detail.append("min_pt=%.2f<%.1f（%s）" % (d["min_pt"], need, d["small_spans"][:2]))
                    elif k in ("dpi_mm", "pdf_width"):
                        detail.append("%s(diff=%.2fmm)" % (k, (p if k == "dpi_mm" else d)["diff_mm"]))
                    else:
                        detail.append(k)
                fails.append("%s_%s: %s" % (code, lang2, "；".join(detail)))

    font_notes = sorted({it["font_note"] for it in items if it.get("font_note")})
    font_miss = [n for n in font_notes if "缺" in n or "回退" in n]

    def cnt(k):
        return sum(1 for it in items if it["pass"][k])

    summ = {
        "n": len(items), "expected": len(EXPECTED) * 2, "missing": missing,
        "dpi_mm_pass": cnt("dpi_mm"), "pdf_width_pass": cnt("pdf_width"),
        "min_pt_pass": cnt("min_pt"), "gray_pass": cnt("gray"),
        "vector_pass": cnt("vector"),
        "pptx_checked": sum(1 for it in items if it.get("has_pptx")),
        "pptx_pass": sum(1 for it in items if it.get("has_pptx") and it["pass"].get("pptx")),
        "png_diff_mm_max": max((abs(it["png"]["diff_mm"]) for it in items), default=0.0),
        "pdf_diff_mm_max": max((abs(it["pdf"]["diff_mm"]) for it in items), default=0.0),
        "min_pt_en": min((it["pdf"]["min_pt"] for it in items if it["lang"] == "en"), default=0.0),
        "min_pt_zh": min((it["pdf"]["min_pt"] for it in items if it["lang"] == "zh"), default=0.0),
        "gray_min_gap": min((it["gray_min_gap"] for it in items), default=0.0),
        "chars_min": min((it["pdf"]["chars"] for it in items), default=0),
        "fonts": font_notes, "fonts_missing": font_miss,
        "fails": fails,
    }
    conclusion = (
        "%d／%d 组（10 模板 × 中英）四项全过：PNG 300 dpi、宽与目标差最大 %.2f mm，PDF 页宽差最大 %.2f mm；"
        "PDF 最小字号英 %.1f pt（≥5）、中 %.1f pt（≥7）；系列色灰度最小差 %.1f（≥8）；"
        "PDF 文本层最少 %d 字。不过 %d 组；缺字体 %d 项。"
        % (summ["n"] - len(fails), summ["expected"], summ["png_diff_mm_max"], summ["pdf_diff_mm_max"],
           summ["min_pt_en"], summ["min_pt_zh"], summ["gray_min_gap"], summ["chars_min"],
           len(fails) + len(missing), len(font_miss)))
    json.dump({"summary": summ, "conclusion": conclusion, "items": items},
              open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("组数 %d／%d（缺 %d）" % (summ["n"], summ["expected"], len(missing)))
    print("① PNG 300dpi＋宽合目标 %d/%d（最大偏 %.2f mm）；PDF 页宽合目标 %d/%d（最大偏 %.2f mm）"
          % (summ["dpi_mm_pass"], summ["n"], summ["png_diff_mm_max"],
             summ["pdf_width_pass"], summ["n"], summ["pdf_diff_mm_max"]))
    print("② 最小字号 英 %.1f pt／中 %.1f pt → %d/%d" % (summ["min_pt_en"], summ["min_pt_zh"],
                                                        summ["min_pt_pass"], summ["n"]))
    print("③ 系列色灰度最小差 %.1f（阈值 8）→ %d/%d" % (summ["gray_min_gap"], summ["gray_pass"], summ["n"]))
    print("④ PDF 可提字符最少 %d → %d/%d" % (summ["chars_min"], summ["vector_pass"], summ["n"]))
    for n in font_notes:
        print("字体：", n)
    if missing:
        print("缺：", "；".join(missing))
    if fails:
        print("不过：")
        for f in fails:
            print("  -", f)
    print(conclusion)
    print("写出", REPORT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
