# -*- coding: utf-8 -*-
"""结构图代表件量测：框数 / 层数 / 填充比 / 主色 / 框尺寸（按 30.87×16.05 cm 版心换算）
用法：python measure_figs.py            # 量 P1–P9 的 18 件代表件
      python measure_figs.py <id> ...   # 量指定 id
输出：stdout TSV + renders/_measure.json
"""
import os, sys, json
from collections import deque, Counter
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, "01-文献图库")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure.json")
CANVAS_W, CANVAS_H = 33.87, 19.05
BOX_W, BOX_H = 30.87, 16.05          # 去掉 1.5 cm 安全边后的版心

REPS = {
    "P1": ["NE-01_多源流视角下我国长期护理保险制度的构建逻辑_p002_图1",
           "CN-22_家庭现代化背景下失能老人家庭养老困境与支持政策研究_基于C市的调查_p045_图2-2"],
    "P2": ["PT-37_国际比较视角下老年社会服务体制的多样性_兼论中国老年社会服务体制的新结构化_林闽钢_王锴_2020__p006_图2",
           "CN-22_家庭现代化背景下失能老人家庭养老困境与支持政策研究_基于C市的调查_p170_图7-2"],
    "P3": ["HK-E-04_JC_Stand-by-U_in-home_respite_service_model_-_study__p005_图1",
           "EN-02_Meers-Stojanovic-Tomlinson_Of_Burdens_and_Bots_How_Ben_p004_图1"],
    "P4": ["家庭照护为何错位_长护险政策学习的多源流分析_p012_图1",
           "NE-12_地方政府的政策调适_组织适应与策略组合_一项质性元分析_p014_图2"],
    "P5": ["CN-22_家庭现代化背景下失能老人家庭养老困境与支持政策研究_基于C市的调查_p034_图2-1",
           "NE-03_Issue_uncertainty_and_selections_of_policy_instruments_p021_图3"],
    "P6": ["HK-E-05_Experience_of_a_demand-side_subsidy_scheme_for_resid_p003_图1",
           "EN-03_Whitworth_2026_Activating-relational-welfare_p015_图2"],
    "P7": ["CN-01_胡晓东-涂英琪_数字偏好_技能失衡与制度性摩擦_数字政务服务中行政负担年龄群体差异的解释性研究_p004_图1"],
    "P8": ["PT-37_国际比较视角下老年社会服务体制的多样性_兼论中国老年社会服务体制的新结构化_林闽钢_王锴_2020__p004_图1",
           "EN-02_Meers-Stojanovic-Tomlinson_Of_Burdens_and_Bots_How_Ben_p006_图2"],
    "P9": ["CN-22_家庭现代化背景下失能老人家庭养老困境与支持政策研究_基于C市的调查_p159_图6-1",
           "HK-R-32_Hui_et_al_2025_Development_and_Validation_of_Child_O_p008_图2"],
}


def find_png(i):
    for lang in ("中文", "英文", "中文补充"):
        p = os.path.join(LIB, lang, i + ".png")
        if os.path.exists(p):
            return p
    return None


def load_gray(path, maxdim=520):
    im = Image.open(path).convert("L")
    w, h = im.size
    s = min(1.0, maxdim / max(w, h))
    if s < 1.0:
        im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    return np.asarray(im), (w, h)


def enclosed_regions(g, min_area=0.0008, max_area=0.30):
    """白区漫水：不连边界的白连通块＝框内腔；返回 bbox 列表"""
    H, W = g.shape
    light = g > 200
    seen = np.zeros((H, W), bool)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if light[y, x] and not seen[y, x]:
                seen[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if light[y, x] and not seen[y, x]:
                seen[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and light[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True; q.append((ny, nx))
    boxes = []
    lab = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if light[y, x] and not seen[y, x] and not lab[y, x]:
                comp = []
                q = deque([(y, x)]); lab[y, x] = True
                while q:
                    cy, cx = q.popleft(); comp.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and light[ny, nx] and not seen[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = True; q.append((ny, nx))
                ys = [p[0] for p in comp]; xs = [p[1] for p in comp]
                h = max(ys) - min(ys) + 1; w = max(xs) - min(xs) + 1
                area = len(comp) / (H * W)
                if min_area <= area <= max_area and w > 8 and h > 6 and len(comp) / (w * h) > 0.45:
                    boxes.append((min(xs), min(ys), w, h))
    return boxes


def palette(im, top=8, floor=0.015):
    """非白主色：精确 RGB 计数，占比 ≥0.4%，白(#FFFFFF 及 ≥245 的三通道) 不计"""
    a = np.asarray(im.convert("RGB")).reshape(-1, 3).astype(np.int16)
    nz = a[a.min(axis=1) < 245]
    if not len(nz):
        return []
    q = (nz // 8 * 8 + 4)                       # 8 级量化，压掉抗锯齿噪点
    c = Counter(map(tuple, q))
    tot = len(nz)
    out = []
    for k, n in c.most_common(top):
        s = n / tot
        if s < floor:
            break
        out.append({"hex": "#%02X%02X%02X" % tuple(int(v) for v in k), "share": round(s, 4)})
    return out


def box_fills(rgb, boxes, g):
    """框内腔填充色：取框内 3px 内缩区域的中位色，按 8 级量化去重"""
    a = np.asarray(rgb).astype(np.int16)
    out = Counter()
    for (x, y, w, h) in boxes:
        sub = a[y + 3:y + h - 3, x + 3:x + w - 3]
        if sub.size == 0:
            continue
        med = tuple(int(np.median(sub[:, :, k])) for k in range(3))
        q = tuple(min(255, v // 8 * 8 + 4) for v in med)
        out["#%02X%02X%02X" % q] += 1
    tot = sum(out.values()) or 1
    return [{"hex": k, "n": v, "share": round(v / tot, 3)} for k, v in out.most_common(6)]


def glyph_heights(g, boxes):
    """框内文字的中位字高（px）：框内墨色行run高度，取 4–40 px 段"""
    hs = []
    for (x, y, w, h) in boxes:
        sub = g[y + 2:y + h - 2, x + 2:x + w - 2] < 140
        if sub.size == 0:
            continue
        runs, cnt = [], 0
        for row in sub:
            if row.any():
                cnt += 1
            elif cnt:
                runs.append(cnt); cnt = 0
        if cnt:
            runs.append(cnt)
        runs = [r for r in runs if 4 <= r <= 40]
        if runs:
            hs.append(float(np.median(runs)))
    if not hs:
        return None, None
    hs.sort()
    n = len(hs)
    return round(hs[n // 2], 1), round(hs[-1] / max(1.0, hs[0]), 2)


def measure(i):
    p = find_png(i)
    if not p:
        return {"id": i, "error": "png not found"}
    g, orig = load_gray(p)
    rgb = Image.open(p).convert("RGB")
    boxes = enclosed_regions(g)
    H, W = g.shape
    ink = float((g < 128).mean())
    light_fill = float(((g > 190) & (g <= 250)).mean())
    # 层：按框中心 y 聚类
    if boxes:
        cys = sorted((b[1] + b[3] / 2) / H for b in boxes)
        layers, cur, last = 1, [cys[0]], cys[0]
        for c in cys[1:]:
            if c - last > 0.035:
                layers += 1; cur = [c]
            last = c
        mw = float(np.median([b[2] for b in boxes])) / W * BOX_W
        mh = float(np.median([b[3] for b in boxes])) / H * BOX_H
        maxw = float(max(b[2] for b in boxes)) / W * BOX_W
    else:
        layers, mw, mh, maxw = 0, 0, 0, 0
    return {"id": i, "file": os.path.relpath(p, ROOT), "px": orig, "p": "png",
            "boxes": len(boxes), "layers": layers,
            "box_w_cm": round(mw, 2), "box_h_cm": round(mh, 2), "box_maxw_cm": round(maxw, 2),
            "ink_ratio": round(ink, 4), "fill_ratio": round(light_fill, 4),
            "palette": palette(rgb),
            "fills": box_fills(rgb, boxes, g),
            "glyph_px": glyph_heights(g, boxes)[0],
            "glyph_ratio": glyph_heights(g, boxes)[1]}


def main():
    ids = sys.argv[1:] or [x for v in REPS.values() for x in v]
    rows = []
    for i in ids:
        r = measure(i)
        rows.append(r)
        if "error" in r:
            print("ERR", i); continue
        print(f"{r['id'][:60]:62s} 框{r['boxes']:3d} 层{r['layers']:2d} 框{r['box_w_cm']}×{r['box_h_cm']}cm "
              f"墨{r['ink_ratio']:.3f} 浅底{r['fill_ratio']:.3f} 填:" + " ".join(f"{c['hex']}×{c['n']}" for c in r['fills'][:4]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
