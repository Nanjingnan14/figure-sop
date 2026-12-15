# -*- coding: utf-8 -*-
"""从学科文献库已下载的 PDF 里截取图与表，并记录可量化的排版参数。

用法：
    python extract_figures.py [--limit N]
输出：
    01-文献图库/中文|英文/<pdfkey>_p012_图3.png
    01-文献图库/_整页/<pdfkey>_p012.png      （仅在裁切走兜底时保存）
    01-文献图库/图目.csv
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
from collections import Counter

import fitz  # PyMuPDF

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = r"F:\APPF\workbuddy工作空间\project-064-学科文献库"
OUT = os.path.join(ROOT, "01-文献图库")

CJK = re.compile(r"[\u4e00-\u9fff]")
CAP_CN = re.compile(r"(图|表)\s*([0-9]{1,2})(?:\s*[-–—.]\s*([0-9]{1,2}))?")
CAP_EN = re.compile(r"(Figure|Fig\.?|Table)\s*([0-9]{1,2})(?:\s*[.\-–—]\s*([0-9]{1,2}))?", re.I)


def pdf_key(path):
    base = os.path.splitext(os.path.basename(path))[0]
    base = re.sub(r"[^\w\u4e00-\u9fff\-]+", "_", base)
    return base[:60]


def page_lang(doc):
    txt = ""
    for i in range(min(3, doc.page_count)):
        txt += doc[i].get_text("text")
    cjk = len(CJK.findall(txt))
    letters = len(re.findall(r"[A-Za-z]", txt))
    return "中文" if cjk > 0 and cjk * 4 > letters else "英文"


def find_captions(page):
    """返回 [(kind, label, bbox, text)]。kind: 图/表"""
    out = []
    d = page.get_text("dict")
    for b in d["blocks"]:
        if b.get("type") != 0:
            continue
        for ln in b["lines"]:
            spans = ln.get("spans", [])
            if not spans:
                continue
            line = "".join(s["text"] for s in spans).strip()
            if not line or len(line) < 3:
                continue
            m = CAP_EN.search(line) or CAP_CN.search(line)
            if not m:
                continue
            # 只认行首出现的编号，避免正文引用被当成图题
            if m.start() > 6:
                continue
            tail = line[m.end(): m.end() + 3].lstrip()
            if tail[:1] in {",", ";", "，", "；", ")", "）"}:
                continue
            if m.group(1).lower() in {"fig", "fig.", "figure"} and tail[:1].islower():
                continue
            kw = m.group(1).lower()
            kind = "表" if kw.startswith("t") or kw == "表" else "图"
            num = m.group(2) + ("-" + m.group(3) if m.group(3) else "")
            label = ("表" if kind == "表" else "图") + num
            out.append((kind, label, fitz.Rect(ln["bbox"]), line[:120]))
    return out


def column_bounds(page, rect):
    """按正文块估计双栏时的栏边界。"""
    d = page.get_text("dict")
    xs = []
    for b in d["blocks"]:
        if b.get("type") != 0:
            continue
        xs.append((b["bbox"][0], b["bbox"][2]))
    if not xs:
        return page.rect.x0, page.rect.x1
    mid = (page.rect.x0 + page.rect.x1) / 2
    left = [x for x in xs if x[1] <= mid + 6]
    right = [x for x in xs if x[0] >= mid - 6]
    wide = [x for x in xs if x[1] - x[0] > (page.rect.width * 0.62)]
    if wide or not left or not right:
        return page.rect.x0 + 24, page.rect.x1 - 24
    if rect.x0 < mid:
        return min(x[0] for x in left) - 4, max(x[1] for x in left) + 4
    return min(x[0] for x in right) - 4, max(x[1] for x in right) + 4


def content_bbox(page, region, x0, x1):
    """region 内图像块与矢量块的外包框。"""
    boxes = []
    for info in page.get_image_info():
        r = fitz.Rect(info["bbox"])
        if r.intersects(region) and (r & region).get_area() > 0.25 * r.get_area():
            boxes.append(r & region)
    for dr in page.get_drawings():
        r = fitz.Rect(dr["rect"])
        if r.width < 8 or r.height < 8:
            continue
        if r.intersects(region) and (r & region).get_area() > 0.3 * r.get_area():
            boxes.append(r & region)
    if not boxes:
        return None
    u = fitz.Rect(boxes[0])
    for r in boxes[1:]:
        u |= r
    u = u & region
    u = fitz.Rect(max(u.x0, x0), u.y0, min(u.x1, x1), u.y1)
    if u.width < 40 or u.height < 30:
        return None
    return u


def analyse(page, rect):
    """区内矢量与文字参数。"""
    fills, strokes, widths = Counter(), Counter(), Counter()
    for dr in page.get_drawings():
        r = fitz.Rect(dr["rect"])
        if not r.intersects(rect):
            continue
        col = dr.get("fill")
        if col:
            fills["#%02X%02X%02X" % tuple(int(c * 255) for c in col)] += 1
        sc = dr.get("color")
        if sc:
            strokes["#%02X%02X%02X" % tuple(int(c * 255) for c in sc)] += 1
        if dr.get("width"):
            widths[round(float(dr["width"]), 1)] += 1
    sizes, chars = Counter(), 0
    d = page.get_text("dict")
    for b in d["blocks"]:
        if b.get("type") != 0:
            continue
        for ln in b["lines"]:
            for s in ln.get("spans", []):
                sr = fitz.Rect(s["bbox"])
                if not sr.intersects(rect):
                    continue
                t = s["text"].strip()
                if not t:
                    continue
                sizes[round(s["size"], 1)] += len(t)
                chars += len(t)
    return fills, strokes, widths, sizes, chars


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--min-area", type=float, default=0.02)
    args = ap.parse_args()

    pdfs = []
    for dirpath, _, names in os.walk(LIB):
        for n in names:
            if n.lower().endswith(".pdf"):
                p = os.path.join(dirpath, n)
                if os.path.getsize(p) > 20000:
                    pdfs.append(p)
    pdfs.sort()
    if args.limit:
        pdfs = pdfs[: args.limit]

    rows = []
    seen_hash = {}
    for idx, path in enumerate(pdfs, 1):
        try:
            doc = fitz.open(path)
        except Exception as e:
            print("OPEN FAIL", path, e)
            continue
        lang = page_lang(doc)
        key = pdf_key(path)
        os.makedirs(os.path.join(OUT, lang), exist_ok=True)
        n_found = 0
        for pno in range(doc.page_count):
            page = doc[pno]
            caps = find_captions(page)
            if not caps:
                continue
            for kind, label, crect, ctext in caps:
                x0, x1 = column_bounds(page, crect)
                top_lim = page.rect.y0 + 18
                bot_lim = page.rect.y1 - 18
                if kind == "表":
                    region = fitz.Rect(x0, crect.y1 + 2, x1, min(bot_lim, crect.y1 + page.rect.height * 0.55))
                else:
                    region = fitz.Rect(x0, top_lim, x1, crect.y0 - 2)
                if region.width < 40 or region.height < 40:
                    continue
                mode = "vector"
                bb = content_bbox(page, region, x0, x1)
                if bb is None:
                    mode = "fallback"
                    h = region.height
                    if kind == "图":
                        bb = fitz.Rect(x0, max(top_lim, crect.y0 - h * 0.55), x1, crect.y0 - 2)
                    else:
                        bb = fitz.Rect(x0, crect.y1 + 2, x1, min(bot_lim, crect.y1 + page.rect.height * 0.42))
                area_ratio = (bb.width * bb.height) / (page.rect.width * page.rect.height)
                if area_ratio < args.min_area:
                    continue
                pad = 5
                clip = fitz.Rect(bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad) & page.rect
                pix = page.get_pixmap(clip=clip, dpi=200, colorspace=fitz.csRGB)
                data = pix.tobytes("png")
                h = hashlib.md5(data).hexdigest()
                if h in seen_hash:
                    continue
                seen_hash[h] = True
                name = "%s_p%03d_%s.png" % (key, pno + 1, label)
                fp = os.path.join(OUT, lang, name)
                with open(fp, "wb") as f:
                    f.write(data)
                if mode == "fallback":
                    p2 = page.get_pixmap(dpi=110)
                    with open(os.path.join(OUT, "_整页", "%s_p%03d.png" % (key, pno + 1)), "wb") as f:
                        f.write(p2.tobytes("png"))
                fills, strokes, widths, sizes, chars = analyse(page, clip)
                rows.append({
                    "id": "%s_p%03d_%s" % (key, pno + 1, label),
                    "语种": lang,
                    "PDF": os.path.relpath(path, LIB),
                    "页码": pno + 1,
                    "类型": kind,
                    "编号": label,
                    "题注": re.sub(r"\s+", " ", ctext),
                    "宽": pix.width,
                    "高": pix.height,
                    "裁切方式": mode,
                    "主填充": "|".join(c for c, _ in fills.most_common(3)),
                    "主描边": "|".join(c for c, _ in strokes.most_common(3)),
                    "线宽": "|".join(str(w) for w, _ in widths.most_common(3)),
                    "字号": "|".join(str(s) for s, _ in sizes.most_common(3)),
                    "字数": chars,
                    "文件": os.path.relpath(fp, ROOT),
                })
                n_found += 1
        print("[%d/%d] %s  语种=%s  图%d" % (idx, len(pdfs), os.path.basename(path)[:40], lang, n_found), flush=True)
        doc.close()

    csv_path = os.path.join(OUT, "图目.csv")
    # 同一 PDF 内同一编号只留面积最大的一张，去掉正文引用被误认成图题那几张
    best = {}
    for r in rows:
        k = (r["PDF"], r["编号"])
        a = r["宽"] * r["高"]
        if k not in best or a > best[k]["宽"] * best[k]["高"]:
            best[k] = r
    dropped = [r for r in rows if best[(r["PDF"], r["编号"])] is not r]
    rows = [r for r in rows if best[(r["PDF"], r["编号"])] is r]
    for r in dropped:
        fp = os.path.join(ROOT, r["文件"])
        if os.path.exists(fp):
            os.remove(fp)
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"])
        w.writeheader()
        w.writerows(rows)
    print("共 %d 件，写入 %s" % (len(rows), csv_path))


if __name__ == "__main__":
    main()
