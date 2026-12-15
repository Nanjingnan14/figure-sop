# -*- coding: utf-8 -*-
"""三关自检：几何 / 渲染 / 灰度 —— 覆盖 23 页结构图（pptx）与 4 类表 × 2 语种（docx）
用法：python verify.py                # 两套都跑
      python verify.py --struct       # 只跑结构图
      python verify.py --table        # 只跑表
输出：renders/_自检.json ＋ 人读结论（stdout）
"""
import os
import re
import sys
import json
import glob
import subprocess
import zipfile
from collections import defaultdict

import numpy as np
from pptx import Presentation
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RENDERS = os.environ.get("FIG_OUT") or os.path.join(ROOT, "renders")
PPTX = os.environ.get("FIG_PPTX") or os.path.join(RENDERS, "struct", "struct_all.pptx")
TDIR = os.path.join(RENDERS, "table")
OUTJSON = os.path.join(RENDERS, "_自检.json")

W, H, M = 33.87, 19.05, 1.5
FS = {24, 20, 16, 11, 14}
TOL_EDGE = 0.02          # 端点贴边误差 cm
TOL_SIZE = 0.01          # 同层等宽等高容差 cm
GRAY_MIN = 8             # 灰度可分阈值
CM = 360000              # EMU per cm
SOFFICE = r"F:\Tools\LibreOffice\program\soffice.exe"


# ══════════════════════════════════════════════════════════ 结构图三关
def emu2cm(v):
    return v / CM


def shapes_of(slide):
    boxes, labels, lines = [], [], []
    for sh in slide.shapes:
        x, y = emu2cm(sh.left), emu2cm(sh.top)
        w, h = emu2cm(sh.width), emu2cm(sh.height)
        if sh.shape_type == 9:                       # connector
            ln = sh.line._get_or_add_ln()
            lines.append({"x1": emu2cm(sh.begin_x), "y1": emu2cm(sh.begin_y),
                          "x2": emu2cm(sh.end_x), "y2": emu2cm(sh.end_y),
                          "arrow": ln.find(qn("a:tailEnd")) is not None,
                          "dash": ln.find(qn("a:prstDash")) is not None,
                          "deco": sh.name == "D"})
            continue
        txt = sh.text_frame.text if sh.has_text_frame else ""
        fill = None
        try:
            if sh.fill.type == 1:                    # solid
                fill = str(sh.fill.fore_color.rgb)
        except Exception:
            pass
        dash = False
        try:
            dash = sh.line._get_or_add_ln().find(qn("a:prstDash")) is not None
        except Exception:
            pass
        lv = None
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if r.font.size:
                        lv = r.font.size.pt
                        break
                if lv:
                    break
        item = {"name": sh.name, "x": x, "y": y, "w": w, "h": h, "text": txt,
                "fill": fill, "size": lv, "dash": dash}
        (labels if sh.shape_type == 17 else boxes).append(item)
    return boxes, labels, lines


def rect_contains(a, b):
    return (a["x"] <= b["x"] + 1e-6 and a["y"] <= b["y"] + 1e-6 and
            a["x"] + a["w"] >= b["x"] + b["w"] - 1e-6 and a["y"] + a["h"] >= b["y"] + b["h"] - 1e-6)


def inter_area(a, b):
    dx = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    dy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return dx * dy if dx > 0 and dy > 0 else 0.0


def on_edge(px, py, b, tol=TOL_EDGE):
    x0, y0, x1, y1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
    if x0 - tol <= px <= x1 + tol and (abs(py - y0) <= tol or abs(py - y1) <= tol):
        return True
    if y0 - tol <= py <= y1 + tol and (abs(px - x0) <= tol or abs(px - x1) <= tol):
        return True
    return False


def check_geometry(slide):
    boxes, labels, lines = shapes_of(slide)
    res = {"margin": [], "overlap": [], "edge": [], "uniform": [], "font": [], "fill": []}
    for b in boxes + labels:
        if (b["x"] < M - 1e-6 or b["y"] < M - 1e-6 or
                b["x"] + b["w"] > W - M + 1e-6 or b["y"] + b["h"] > H - M + 1e-6):
            res["margin"].append(f'{b["name"]}@({b["x"]:.2f},{b["y"]:.2f},{b["w"]:.2f},{b["h"]:.2f})')
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if inter_area(a, b) <= 0.005:
                continue
            if rect_contains(a, b) or rect_contains(b, a):
                continue                             # 容器包住子框，允许
            res["overlap"].append(f'{a["name"]}×{b["name"]} 交叠 {inter_area(a, b):.2f}cm²')
    arrows = [l for l in lines if l["arrow"] and not l["deco"]]
    occ = defaultdict(int)
    for l in lines:                                   # 折线内部拐点不算端点
        occ[(round(l["x1"], 2), round(l["y1"], 2))] += 1
        occ[(round(l["x2"], 2), round(l["y2"], 2))] += 1
    for l in arrows:
        if not any(on_edge(l["x2"], l["y2"], b) for b in boxes):
            res["edge"].append(f'箭头端 ({l["x2"]:.2f},{l["y2"]:.2f}) 不在框边')
        k = (round(l["x1"], 2), round(l["y1"], 2))
        if occ[k] == 1 and not any(on_edge(l["x1"], l["y1"], b) for b in boxes):
            res["edge"].append(f'箭尾 ({k[0]:.2f},{k[1]:.2f}) 不在框边')
    groups = defaultdict(list)
    for b in boxes:
        groups[b["name"]].append(b)
    for gid, arr in groups.items():
        if len(arr) < 2:
            continue
        ws = [a["w"] for a in arr]
        hs = [a["h"] for a in arr]
        if max(ws) - min(ws) > TOL_SIZE or max(hs) - min(hs) > TOL_SIZE:
            res["uniform"].append(f'{gid}: w {min(ws):.2f}–{max(ws):.2f} h {min(hs):.2f}–{max(hs):.2f}')
    for b in boxes + labels:
        if b["size"] is not None and b["size"] not in FS:
            res["font"].append(f'{b["name"]} {b["size"]}pt')
    fills = sorted({b["fill"] for b in boxes if b["fill"]})
    if len(fills) > 2:
        res["fill"].append(f"{len(fills)} 色 {fills}")
    ok = all(len(v) == 0 for v in res.values())
    return ok, res, {"boxes": len(boxes), "labels": len(labels), "lines": len(lines), "fills": fills}


def check_render_struct(pptx_path, texts):
    out = {"pages": None, "p_style": None, "outer_shdw": None, "trunc": []}
    with zipfile.ZipFile(pptx_path) as z:
        xml = [z.read(n).decode("utf-8") for n in z.namelist()
               if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
    blob = "\n".join(xml)
    out["p_style"] = blob.count("<p:style>")
    out["outer_shdw"] = blob.count("outerShdw")
    pdf = os.path.splitext(pptx_path)[0] + ".pdf"
    if not os.path.exists(pdf):
        import shutil
        outdir = os.path.dirname(pptx_path)
        profile = "file:///" + os.path.join(outdir, "_lo_verify").replace("\\", "/")
        subprocess.run([SOFFICE, "--headless", "-env:UserInstallation=" + profile,
                        "--convert-to", "pdf", "--outdir", outdir, pptx_path],
                       check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
        shutil.rmtree(os.path.join(outdir, "_lo_verify"), ignore_errors=True)
    import pymupdf
    doc = pymupdf.open(pdf)
    out["pages"] = doc.page_count
    norm = lambda s: re.sub(r"[\s\u3000]", "", s)
    for i, page in enumerate(doc):
        src = norm(texts[i]) if i < len(texts) else ""
        got = norm(page.get_text())
        if src and len(got) < len(src) * 0.97:
            out["trunc"].append({"page": i + 1, "pptx_chars": len(src), "pdf_chars": len(got)})
    doc.close()
    out["ok"] = (out["pages"] == len(texts) and out["p_style"] == 0
                 and out["outer_shdw"] == 0 and not out["trunc"])
    return out


def check_gray_struct(pdf, geos, dpi=150):
    import pymupdf
    doc = pymupdf.open(pdf)
    rows = []
    ppc = dpi / 2.54
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=dpi)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        g = (0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]).astype(np.float32)
        boxes = geos[i]["boxes"]
        fa_box = [b for b in boxes if b["fill"]]
        fb_box = [b for b in boxes if not b["fill"]]
        as_fill = bool(fa_box and fb_box)
        mode = "填充 vs 无填充" if as_fill else "实线框 vs 虚线框"
        fa = fa_box if as_fill else [b for b in boxes if not b["dash"]]
        fb = fb_box if as_fill else [b for b in boxes if b["dash"]]

        def mean_of(arr):
            vals = []
            for b in arr:
                if as_fill:
                    x0 = int((b["x"] + 0.25) * ppc); x1 = int((b["x"] + b["w"] - 0.25) * ppc)
                    y0 = int((b["y"] + 0.25) * ppc); y1 = int((b["y"] + b["h"] - 0.25) * ppc)
                else:                                  # 上边框 3 px 带，两端各缩 0.4 cm 避开竖边
                    x0 = int((b["x"] + 0.4) * ppc); x1 = int((b["x"] + b["w"] - 0.4) * ppc)
                    y0 = max(0, int((b["y"] - 0.06) * ppc)); y1 = y0 + 3
                if x1 <= x0 or y1 <= y0:
                    continue
                sub = g[y0:y1, x0:x1]
                if sub.size:
                    vals.append(float(np.median(sub)) if as_fill else float(sub.mean()))
            return (float(np.mean(vals)) if vals else None), len(vals)

        ma, na = mean_of(fa)
        mb, nb = mean_of(fb)
        if ma is None or mb is None:
            rows.append({"page": i + 1, "mode": mode, "mean_a": ma, "mean_b": mb,
                         "diff": None, "ok": None, "note": "单组为空"})
        else:
            d = abs(ma - mb)
            rows.append({"page": i + 1, "mode": mode, "mean_a": round(ma, 1), "mean_b": round(mb, 1),
                         "diff": round(d, 1), "ok": bool(d >= GRAY_MIN), "n_a": na, "n_b": nb})
    doc.close()
    return rows


def run_struct():
    prs = Presentation(PPTX)
    keys_path = os.path.join(RENDERS, "struct", "keys.json")
    keys = json.load(open(keys_path, encoding="utf-8")) if os.path.exists(keys_path) else \
        [f"p{i+1}" for i in range(len(prs.slides))]
    pages, texts, geos = [], [], []
    for i, slide in enumerate(prs.slides):
        ok, res, stat = check_geometry(slide)
        boxes, labels, lines = shapes_of(slide)
        geos.append({"boxes": boxes})
        texts.append("".join(sh.text_frame.text for sh in slide.shapes if sh.has_text_frame))
        pages.append({"id": keys[i] if i < len(keys) else str(i + 1), "geometry_ok": ok,
                      "geometry": res, "stat": stat})
    rnd = check_render_struct(PPTX, texts)
    gray = check_gray_struct(os.path.splitext(PPTX)[0] + ".pdf", geos)
    for i, r in enumerate(pages):
        r["gray"] = gray[i] if i < len(gray) else None
    return {"pptx": PPTX, "pages": pages, "render": rnd,
            "geometry_fail": [r["id"] for r in pages if not r["geometry_ok"]],
            "gray_fail": [r["id"] for r in pages if r["gray"] and r["gray"]["ok"] is False],
            "gray_na": [r["id"] for r in pages if r["gray"] and r["gray"]["ok"] is None]}


# ══════════════════════════════════════════════════════════ 三线表三关
def docx_geometry(path):
    from docx import Document
    doc = Document(path)
    tbl = doc.tables[0]
    tblPr = tbl._tbl.tblPr
    got = {}
    el = tblPr.find(qn("w:tblBorders"))
    for edge in ("top", "bottom", "insideH", "insideV", "left", "right"):
        v = None
        if el is not None:
            e = el.find(qn("w:" + edge))
            if e is not None:
                sz, val = e.get(qn("w:sz")), e.get(qn("w:val"))
                v = 0.0 if val == "none" else (int(sz) / 8 if sz else None)
        got[edge] = v
    hd = tbl.rows[0].cells[0]._tc.get_or_add_tcPr().find(qn("w:tcBorders"))
    mid = None
    if hd is not None:
        e = hd.find(qn("w:bottom"))
        if e is not None and e.get(qn("w:sz")):
            mid = int(e.get(qn("w:sz"))) / 8
    sizes, fonts = set(), set()
    for row in tbl.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    if r.font.size:
                        sizes.add(round(r.font.size.pt, 1))
                    if r.font.name:
                        fonts.add(r.font.name)
    return {"top": got["top"], "bottom": got["bottom"], "mid": mid,
            "no_side": got["left"] == 0 and got["right"] == 0 and got["insideV"] == 0,
            "no_inside_h": got["insideH"] == 0, "sizes": sorted(sizes), "fonts": sorted(fonts),
            "rows": len(tbl.rows), "cols": len(tbl.columns),
            "caption_before": doc.paragraphs[0].text.startswith(("表", "Table")),
            "note_after": doc.paragraphs[-1].text.startswith(("注：", "Note")),
            "wide": round(sum(c.width.cm for c in tbl.rows[0].cells), 2)}


def check_gray_table(pdf, dpi=300):
    """顶线(1.5 pt) 与栏目线(1.0 pt) 的 7 px 窗口均值差：线粗在灰度上是否可分"""
    import pymupdf
    doc = pymupdf.open(pdf)
    page = doc[0]
    pix = page.get_pixmap(dpi=dpi)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    g = (0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]).astype(np.float32)
    ppc = dpi / 2.54
    x0, x1 = int(3.2 * ppc), int(18.0 * ppc)
    dark = (g[:, x0:x1] < 128)
    frac = dark.mean(axis=1)
    rows = np.where(frac > 0.85)[0]
    bands, cur = [], []
    for y in rows:
        if cur and y - cur[-1] <= 1:
            cur.append(y)
        else:
            if cur:
                bands.append((cur[0], cur[-1]))
            cur = [int(y)]
    if cur:
        bands.append((cur[0], cur[-1]))
    doc.close()
    if len(bands) < 3:
        return {"ok": None, "note": f"只找到 {len(bands)} 条横线"}

    def win(b):
        c = (b[0] + b[1]) // 2
        return float(g[max(0, c - 3):c + 4, x0:x1].mean())

    thick = bands[0]
    thin = min(bands[1:-1], key=lambda b: b[1] - b[0])
    a, b_ = win(thick), win(thin)
    return {"bands": len(bands), "top_px": thick[1] - thick[0] + 1, "mid_px": thin[1] - thin[0] + 1,
            "mean_top": round(a, 1), "mean_mid": round(b_, 1), "diff": round(abs(a - b_), 1),
            "ok": bool(abs(a - b_) >= GRAY_MIN)}


def run_table():
    from docx import Document
    import pymupdf
    files = sorted(glob.glob(os.path.join(TDIR, "*.docx")))
    rows = []
    for f in files:
        geo = docx_geometry(f)
        pdf = os.path.splitext(f)[0] + ".pdf"
        pages, trunc = None, None
        if os.path.exists(pdf):
            d = pymupdf.open(pdf)
            pages = d.page_count
            pdf_chars = len(re.sub(r"\s", "", "".join(p.get_text() for p in d)))
            d.close()
            doc = Document(f)
            src = len(re.sub(r"\s", "", "".join(p.text for p in doc.paragraphs) +
                             "".join(c.text for t in doc.tables for r in t.rows for c in r.cells)))
            trunc = {"docx_chars": src, "pdf_chars": pdf_chars, "ok": pdf_chars >= src * 0.97}
        gray = check_gray_table(pdf) if os.path.exists(pdf) else {"ok": None}
        geo_ok = (geo["top"] == 1.5 and geo["bottom"] == 1.5 and geo["mid"] == 1.0
                  and geo["no_side"] and geo["no_inside_h"] and geo["caption_before"]
                  and geo["note_after"])
        rows.append({"file": os.path.basename(f), "geometry": geo, "geometry_ok": bool(geo_ok),
                     "pages": pages, "trunc": trunc, "render_ok": bool(pages == 1 and trunc and trunc["ok"]),
                     "gray": gray})
    return {"dir": TDIR, "tables": rows,
            "geometry_fail": [r["file"] for r in rows if not r["geometry_ok"]],
            "render_fail": [r["file"] for r in rows if not r["render_ok"]],
            "gray_fail": [r["file"] for r in rows if r["gray"].get("ok") is False]}


def conclude(report):
    out = []
    s = report.get("struct")
    if s:
        diffs = [r["gray"]["diff"] for r in s["pages"] if r["gray"] and r["gray"]["diff"] is not None]
        out.append(f'结构图 {len(s["pages"])} 页：几何不过 {len(s["geometry_fail"])} 页（安全边／同类框交叠／'
                   f'箭头端点在框边 ≤{TOL_EDGE}cm／同层等宽等高／字号阶梯／填充色数，六项）；'
                   f'渲染 {s["render"]["pages"]} 页、一页一图，p:style {s["render"]["p_style"]}、'
                   f'outerShdw {s["render"]["outer_shdw"]}、文字截断 {len(s["render"]["trunc"])} 页；'
                   f'灰度差 {min(diffs):.1f}–{max(diffs):.1f}（阈值 {GRAY_MIN}），不过 '
                   f'{len(s["gray_fail"])} 页，不可比 {len(s["gray_na"])} 页。')
    t = report.get("table")
    if t:
        out.append(f'三线表 {len(t["tables"])} 份：三线 1.5／1.0／1.5 pt、无竖线、表题在上表注在下，'
                   f'不过 {len(t["geometry_fail"])} 份；渲染一页且不截断，不过 {len(t["render_fail"])} 份；'
                   f'灰度（顶线窗口 vs 栏目线窗口）不过 {len(t["gray_fail"])} 份。')
    return "".join(out)


def main():
    args = sys.argv[1:]
    report = {}
    if "--table" not in args:
        report["struct"] = run_struct()
        s = report["struct"]
        print("=" * 72)
        print(f'结构图 {len(s["pages"])} 页｜几何不过 {len(s["geometry_fail"])}｜'
              f'渲染不过 {0 if s["render"]["ok"] else 1}｜灰度不过 {len(s["gray_fail"])}｜'
              f'灰度不可比 {len(s["gray_na"])}')
        for r in s["pages"]:
            g = r["gray"]
            gs = (f'灰度 {g["mean_a"]}/{g["mean_b"]} 差 {g["diff"]}（{g["mode"]}）'
                  if g and g["diff"] is not None else "灰度 不可比")
            flag = "OK  " if r["geometry_ok"] and (g["ok"] is not False) else "FAIL"
            print(f'{flag} {r["id"]:>4} 框{r["stat"]["boxes"]:2d} 线{r["stat"]["lines"]:2d} '
                  f'字{r["stat"]["labels"]:2d} {gs}')
            for k, v in r["geometry"].items():
                for m in v[:3]:
                    print(f'       · {k}: {m}')
        rd = s["render"]
        print(f'渲染：页 {rd["pages"]}｜p:style {rd["p_style"]}｜outerShdw {rd["outer_shdw"]}｜'
              f'截断页 {[t["page"] for t in rd["trunc"]]}')
    if "--struct" not in args:
        report["table"] = run_table()
        t = report["table"]
        print("-" * 72)
        print(f'三线表 {len(t["tables"])} 份｜几何不过 {len(t["geometry_fail"])}｜'
              f'渲染不过 {len(t["render_fail"])}｜灰度不过 {len(t["gray_fail"])}')
        for r in t["tables"]:
            g = r["gray"]
            ok = r["geometry_ok"] and r["render_ok"] and g.get("ok") is not False
            print(f'{"OK  " if ok else "FAIL"} {r["file"]:>12} {r["geometry"]["cols"]}列{r["geometry"]["rows"]}行 '
                  f'线 {r["geometry"]["top"]}/{r["geometry"]["mid"]}/{r["geometry"]["bottom"]}pt '
                  f'宽{r["geometry"]["wide"]}cm 字{r["geometry"]["sizes"]} 页{r["pages"]} '
                  f'灰度 {g.get("mean_top")}/{g.get("mean_mid")} 差 {g.get("diff")}')
            if not r["geometry_ok"]:
                print("       · 几何:", r["geometry"])
    report["conclusion"] = conclude(report)
    def _plain(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        raise TypeError(type(o))
    json.dump(report, open(OUTJSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=_plain)
    print("=" * 72)
    print(report["conclusion"])
    print("报告：", OUTJSON)


if __name__ == "__main__":
    main()
