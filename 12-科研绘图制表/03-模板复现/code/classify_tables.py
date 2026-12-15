# -*- coding: utf-8 -*-
"""342 件实测表的版式分类：三线表 / 全线表 / 横线表 / 带底纹卡片表 / 无框
判据（去字后看线）：横线 = 行内墨色占比 ≥0.7 的行带；竖线 = 列内墨色占比 ≥0.6 的列；
底纹 = 内容区内 200<gray<250 像素占比 ≥0.12
输出：code/tables_layout.json ＋ stdout 交叉表
"""
import os
import json
import glob
from collections import Counter, defaultdict

import numpy as np
from PIL import Image
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIB = os.path.join(ROOT, "01-文献图库")


def classify(path):
    im = Image.open(path).convert("L")
    w, h = im.size
    s = min(1.0, 640 / max(w, h))
    if s < 1:
        im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape
    dark = a < 150
    # 内容区：去掉四周各 2% 空白
    m = max(2, int(H * 0.02))
    ys, xs = np.where(dark)
    if len(ys) < 50:
        return "无框", {"h": 0, "v": 0, "fill": 0.0}
    y0, y1 = ys.min(), ys.max()
    x0, x1 = xs.min(), xs.max()
    sub = dark[y0:y1 + 1, x0:x1 + 1]
    g = a[y0:y1 + 1, x0:x1 + 1]
    frac_r = sub.mean(axis=1)
    frac_c = sub.mean(axis=0)
    hr = (frac_r > 0.7).sum()
    vr = (frac_c > 0.6).sum()
    fill = float(((g > 195) & (g <= 250)).mean())
    kind = ("卡片表" if fill > 0.12 else
            "全线表" if vr >= 2 else
            "三线表" if hr <= 4 else
            "横线表" if hr >= 5 else "无框")
    edges = {"h": int(hr), "v": int(vr), "fill": round(fill, 3), "x0": int(x0), "y0": int(y0),
             "x1": int(x1), "y1": int(y1), "img": [w, h]}
    return kind, edges


def main():
    cat = pd.read_csv(os.path.join(ROOT, "02-模板解析", "01-图表分类明细.csv"))
    dirs = {l: os.path.join(LIB, l) for l in ("中文", "英文", "中文补充")}
    t = cat[(cat["类型"] == "表")]
    out, rows = {}, []
    for _, r in t.iterrows():
        p = next((os.path.join(d, r["id"] + ".png") for d in dirs.values()
                  if os.path.exists(os.path.join(d, r["id"] + ".png"))), None)
        kind, edges = (classify(p) if p else ("缺图", {}))
        out[r["id"]] = {"kind": kind, **edges}
        rows.append({"id": r["id"], "语种": r["语种"], "B": r["主类码"], "kind": kind})
    df = pd.DataFrame(rows)
    ct = pd.crosstab(df["B"], [df["语种"], df["kind"]])
    print(ct.to_string())
    print()
    print(pd.crosstab(df["语种"], df["kind"]).to_string())
    print()
    print("缺图", int((df["kind"] == "缺图").sum()), "/", len(df))
    json.dump(out, open(os.path.join(HERE, "tables_layout.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    df.drop(columns=[]).to_csv(os.path.join(HERE, "tables_layout.csv"), index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
