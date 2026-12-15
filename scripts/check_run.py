# -*- coding: utf-8 -*-
"""交稿前自检十二项，只读，不改文件。

用法：
    python check_run.py --paper "<paper_dir>" [--width 90] [--limit 5]

--width 是制度卡里的目标图幅宽（mm），单栏 90/80、通栏 180/170，缺省 90。
每项输出 PASS／FAIL／SKIP，有一条 FAIL 就返回码 1。
"""
import argparse
import csv
import json
import os
import re
import struct
import sys

CODES = re.compile(r"^(T(0[1-9]|1[0-4])|P[1-9]|D([1-9]|1[01])|B([1-9]|1[0-4])|x(0[1-9]|10))$")
STATES = {"命中", "改造", "不命中", "待补"}
FIELDS = ["单栏宽", "通栏宽", "字体", "字号阶梯", "表线", "图注位置", "输出"]


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", head[16:24])
    dpi = None
    with open(path, "rb") as f:
        data = f.read()
    i = data.find(b"pHYs")
    if i > 0:
        px, py, unit = struct.unpack(">IIB", data[i + 4:i + 13])
        if unit == 1:
            dpi = round(px * 0.0254, 1)
    return w, h, dpi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", required=True)
    ap.add_argument("--width", type=float, default=90.0)
    ap.add_argument("--limit", type=int, default=5)
    a = ap.parse_args()

    paper = os.path.abspath(a.paper)
    fig = os.path.join(paper, "图表")
    rows = []
    checklist = os.path.join(paper, "00-图表清单.csv")
    if os.path.exists(checklist):
        rows = [r for r in csv.DictReader(open(checklist, encoding="utf-8-sig"))
                if any((v or "").strip() for v in r.values())]

    out = []

    def rec(no, name, ok, detail=""):
        out.append((no, name, "PASS" if ok is True else ("SKIP" if ok is None else "FAIL"), detail))

    # 1 目录骨架
    need = [os.path.join(fig, d) for d in ("struct", "data", "table")] + [os.path.join(paper, "参数卡")]
    miss = [p for p in need if not os.path.isdir(p)]
    rec(1, "目录骨架", not miss, "缺 " + "、".join(os.path.basename(m) for m in miss) if miss else "四目录齐")

    # 2 清单非空且列齐
    cols = list(rows[0].keys()) if rows else []
    base = ["编号", "论证点", "码", "数据或材料", "模板或参数卡", "工具", "状态", "备注"]
    rec(2, "清单列与行数", bool(rows) and all(c in cols for c in base),
        "行 %d，列 %s" % (len(rows), "/".join(cols)))

    # 3 编号唯一
    ids = [r.get("编号", "").strip() for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    rec(3, "编号唯一", not dup, "重复：" + "、".join(dup) if dup else "%d 个编号" % len(ids))

    # 4 图与表各自连续
    def seq(prefix):
        n = sorted(int(re.sub(r"\D", "", i) or 0) for i in ids if i.startswith(prefix))
        return n == list(range(1, len(n) + 1)), n

    f_ok, f_n = seq("图")
    t_ok, t_n = seq("表")
    rec(4, "图／表编号连续", f_ok and t_ok,
        "图 %s；表 %s" % (f_n or "无", t_n or "无"))

    # 5 码合法
    bad = [r.get("编号", "") for r in rows if not CODES.match((r.get("码") or "").strip().split("|")[0])]
    rec(5, "码在允许集合", not bad, "越界：" + "、".join(bad) if bad else "T/P/D/B/x 四族")

    # 6 状态合法
    bad2 = [r.get("编号", "") for r in rows if (r.get("状态") or "").strip() not in STATES]
    rec(6, "状态取值", not bad2, "越界：" + "、".join(bad2) if bad2 else "命中／改造／不命中／待补")

    # 7 件数上限
    rec(7, "件数不超上限", len(rows) <= a.limit, "共 %d 件，上限 %d" % (len(rows), a.limit))

    # 8 制度卡七字段
    card = os.path.join(paper, "制度卡.md")
    if os.path.exists(card):
        txt = open(card, encoding="utf-8").read()
        lack = [k for k in FIELDS if k not in txt]
        filled = sum(1 for line in txt.splitlines()
                     if line.startswith("|") and line.count("|") >= 3 and line.split("|")[2].strip())
        rec(8, "制度卡七字段", not lack, "缺 " + "、".join(lack) if lack else "有值行 %d" % (filled - 2))
    else:
        rec(8, "制度卡七字段", False, "缺 制度卡.md")

    # 9 数据图宽度
    ddir = os.path.join(fig, "data")
    pngs = sorted(f for f in os.listdir(ddir)) if os.path.isdir(ddir) else []
    pngs = [f for f in pngs if f.lower().endswith(".png")]
    if not pngs:
        rec(9, "数据图图幅宽", None, "data 目录无 PNG，跳过")
    else:
        bad3, worst = [], 0
        for f in pngs:
            got = png_size(os.path.join(ddir, f))
            if not got or not got[2]:
                continue
            mm = got[0] / got[2] * 25.4
            d = abs(mm - a.width)
            worst = max(worst, d)
            if d > 2:
                bad3.append("%s %.1fmm" % (f, mm))
        rec(9, "数据图图幅宽", not bad3,
            "目标 %.0f mm，最大偏差 %.1f mm" % (a.width, worst) + ("；超差 " + "、".join(bad3[:3]) if bad3 else ""))

    # 10 结构图产物
    sdir = os.path.join(fig, "struct")
    pptx = [f for f in (os.listdir(sdir) if os.path.isdir(sdir) else []) if f.endswith(".pptx")]
    rec(10, "结构图产物", bool(pptx), "、".join(pptx) if pptx else "struct 目录无 pptx")

    # 11 表产物
    tdir = os.path.join(fig, "table")
    docx = [f for f in (os.listdir(tdir) if os.path.isdir(tdir) else []) if f.endswith(".docx")]
    rec(11, "表产物", bool(docx), "、".join(docx) if docx else "table 目录无 docx")

    # 12 索引有行
    idx = os.path.join(paper, "00-索引.md")
    n = len([l for l in open(idx, encoding="utf-8").read().splitlines() if l.startswith("|")]) if os.path.exists(idx) else 0
    rec(12, "索引已登记", n >= 3, "表格行 %d" % n)

    width = max(len(r[1]) for r in out) + 2
    for no, name, st, detail in out:
        print("%2d  %-*s %-4s  %s" % (no, width, name, st, detail))
    fail = [r for r in out if r[2] == "FAIL"]
    print("\n%d 项：PASS %d／FAIL %d／SKIP %d" % (
        len(out), sum(1 for r in out if r[2] == "PASS"), len(fail), sum(1 for r in out if r[2] == "SKIP")))
    json.dump([{"no": r[0], "check": r[1], "status": r[2], "detail": r[3]} for r in out],
              open(os.path.join(paper, "_自检.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
