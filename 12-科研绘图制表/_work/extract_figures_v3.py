# -*- coding: utf-8 -*-
"""extract_figures.py 的 v3（补样：只扫中文 PDF，输出到 01-文献图库\中文补充）：判读逻辑不变，增加质检所需的量测字段，运行中不删文件。

与 v1 的差别只有三处：
1. 记录每个裁切件的 n_img / n_draw / n_hline / n_vline / 区面积占比 / 页宽页高 / md5，
   供后续质检判定「空白」「整页正文」「题注与内容不匹配」。
2. 同一 PDF 同一编号的多件全部保留并全部登记，不再当场删除较小者。
3. CSV 末尾预留 是否可用 / 剔除原因 两列，默认 yes / 空。

输出：
    01-文献图库/中文|英文/<pdfkey>_pNNN_<图号>.png
    01-文献图库/_整页/<pdfkey>_pNNN.png   （兜底裁切时保存）
    01-文献图库/图目.csv
    _work/manifest_v2.json               （逐件量测，质检脚本读它）
    _work/pdf_lang_v2.json               （逐份 PDF 的语种统计，供语种复核）
"""
import argparse
import csv
import hashlib
import json
import os
import re
from collections import Counter

import fitz  # PyMuPDF

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = r"F:/APPF/workbuddy工作空间/project-063-首篇期刊论文选题"
OUT = os.path.join(ROOT, "01-文献图库", "中文补充")
WORK = os.path.join(ROOT, "_work")

CJK = re.compile(r"[\u4e00-\u9fff]")
KANA = re.compile(r"[\u3040-\u30ff]")
CAP_CN = re.compile(r"(图|圖|表|錶)\s*([0-9]{1,2})(?:\s*[-–—.]\s*([0-9]{1,2}))?")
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
            if m.start() > 6:
                continue
            tail = line[m.end(): m.end() + 3].lstrip()
            if tail[:1] in {",", ";", "，", "；", ")", "）"}:
                continue
            if m.group(1).lower() in {"fig", "fig.", "figure"} and tail[:1].islower():
                continue
            kw = m.group(1).lower()
            kind = "表" if kw.startswith("t") or kw in {"表", "錶"} else "图"
            num = m.group(2) + ("-" + m.group(3) if m.group(3) else "")
            label = ("表" if kind == "表" else "图") + num
            out.append((kind, label, fitz.Rect(ln["bbox"]), line[:120]))
    return out


def column_bounds(page, rect):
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
    fills, strokes, widths = Counter(), Counter(), Counter()
    n_draw = n_hline = n_vline = ovh = ov_img = 0
    for dr in page.get_drawings():
        r = fitz.Rect(dr["rect"])
        # 线段的外包框高度或宽度为 0，Rect.intersects 对空矩形恒为 False，改用坐标比较
        if r.x1 < rect.x0 or r.x0 > rect.x1 or r.y1 < rect.y0 or r.y0 > rect.y1:
            continue
        n_draw += 1
        # 逐条线段/矩形判断横竖线，避免整条路径被当成一个块
        for it in dr.get("items", []):
            if it[0] == "l":
                p1, p2 = it[1], it[2]
                if abs(p1.y - p2.y) < 1.5 and abs(p1.x - p2.x) > 30:
                    n_hline += 1
                    if rect.y0 - 3 <= p1.y <= rect.y1 + 3 and (min(p1.x, p2.x) < rect.x0 - 3 or max(p1.x, p2.x) > rect.x1 + 3):
                        ovh += 1
                elif abs(p1.x - p2.x) < 1.5 and abs(p1.y - p2.y) > 20:
                    n_vline += 1
            elif it[0] == "re":
                q = fitz.Rect(it[1])
                if q.height < 2.5 and q.width > 30:
                    n_hline += 1
                elif q.width < 2.5 and q.height > 20:
                    n_vline += 1
        col = dr.get("fill")
        if col:
            fills["#%02X%02X%02X" % tuple(int(c * 255) for c in col)] += 1
        sc = dr.get("color")
        if sc:
            strokes["#%02X%02X%02X" % tuple(int(c * 255) for c in sc)] += 1
        if dr.get("width"):
            widths[round(float(dr["width"]), 1)] += 1
    n_img = 0
    for info in page.get_image_info():
        r = fitz.Rect(info["bbox"])
        if (r & rect).get_area() > 0.3 * r.get_area():
            n_img += 1
            if r.x0 < rect.x0 - 3 or r.x1 > rect.x1 + 3:
                ov_img += 1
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
    return fills, strokes, widths, sizes, chars, n_draw, n_img, n_hline, n_vline, ovh, ov_img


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
    manifest = []
    langbook = {}
    for idx, path in enumerate(pdfs, 1):
        try:
            doc = fitz.open(path)
        except Exception as e:
            print("OPEN FAIL", path, e)
            continue
        lang = page_lang(doc)
        if lang != "中文":
            doc.close()
            continue
        key = pdf_key(path)
        head = ""
        for i in range(min(2, doc.page_count)):
            head += doc[i].get_text("text")
        langbook[os.path.relpath(path, LIB)] = {
            "语种判定": lang,
            "页数": doc.page_count,
            "前两页汉字数": len(CJK.findall(head)),
            "前两页假名数": len(KANA.findall(head)),
            "前两页拉丁字母数": len(re.findall(r"[A-Za-z]", head)),
            "前两页文本字数": len(re.sub(r"\s", "", head)),
            "开头": re.sub(r"\s+", " ", head[:160]),
        }
        os.makedirs(os.path.join(OUT, lang), exist_ok=True)
        os.makedirs(os.path.join(OUT, "_整页"), exist_ok=True)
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
                md5 = hashlib.md5(data).hexdigest()
                name = "%s_p%03d_%s.png" % (key, pno + 1, label)
                fp = os.path.join(OUT, lang, name)
                with open(fp, "wb") as f:
                    f.write(data)
                if mode == "fallback":
                    p2 = page.get_pixmap(dpi=110)
                    with open(os.path.join(OUT, "_整页", "%s_p%03d.png" % (key, pno + 1)), "wb") as f:
                        f.write(p2.tobytes("png"))
                fills, strokes, widths, sizes, chars, n_draw, n_img, n_hline, n_vline, ovh, ov_img = analyse(page, clip)
                rid = "%s_p%03d_%s" % (key, pno + 1, label)
                rows.append({
                    "id": rid,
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
                    "是否可用": "yes",
                    "剔除原因": "",
                })
                manifest.append({
                    "id": rid, "pdf": os.path.relpath(path, LIB), "page": pno + 1,
                    "kind": kind, "label": label, "mode": mode, "md5": md5,
                    "w": pix.width, "h": pix.height, "chars": chars,
                    "n_draw": n_draw, "n_img": n_img, "n_hline": n_hline, "n_vline": n_vline,
                    "ovh": ovh, "ov_img": ov_img,
                    "area_ratio": round(area_ratio, 4),
                    "page_w": round(page.rect.width, 1), "page_h": round(page.rect.height, 1),
                    "clip_ratio": round((clip.width * clip.height) / (page.rect.width * page.rect.height), 4),
                    "题注": re.sub(r"\s+", " ", ctext),
                    "file": os.path.relpath(fp, ROOT),
                })
                n_found += 1
        print("[%d/%d] %s  语种=%s  图%d" % (idx, len(pdfs), os.path.basename(path)[:40], lang, n_found), flush=True)
        doc.close()

    csv_path = os.path.join(OUT, "中文补充图目.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        fields = ["id", "语种", "PDF", "页码", "类型", "编号", "题注", "宽", "高", "裁切方式",
                  "主填充", "主描边", "线宽", "字号", "字数", "文件", "是否可用", "剔除原因"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(WORK, "manifest_v3.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(os.path.join(WORK, "pdf_lang_v3.json"), "w", encoding="utf-8") as f:
        json.dump(langbook, f, ensure_ascii=False, indent=1)
    print("PDF %d 份，共 %d 件，写入 %s" % (len(pdfs), len(rows), csv_path))


if __name__ == "__main__":
    main()
