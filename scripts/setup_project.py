# -*- coding: utf-8 -*-
"""建一份论文图表工程的目录骨架。

用法：
    python setup_project.py                      # 桌面/科研绘图/<今天日期>/
    python setup_project.py --name 长护险论文     # 桌面/科研绘图/长护险论文/
    python setup_project.py --root "D:/研究/绘图" --name 长护险论文
    python setup_project.py --dry-run            # 只打印将建的路径

输出：一行 JSON，字段 paper_dir、fig_out、checklist、index、card。
只依赖标准库。
"""
import argparse
import datetime as dt
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.abspath(os.path.join(HERE, "..", "assets"))

LIST_HEAD = "编号,论证点,码,数据或材料,模板或参数卡,工具,状态,备注\n"

INDEX_HEAD = """# 图表索引

| 日期 | 图表件数 | 语种 | 目标刊 | 状态 | 备注 |
|---|---|---|---|---|---|
"""

CARD = """# 制度卡

目标刊：
指南网址：
卡片类型：指南值／默认值

| 字段 | 取值 | 出处 |
|---|---|---|
| 单栏宽 |  |  |
| 通栏宽 |  |  |
| 字体 |  |  |
| 字号阶梯 |  |  |
| 表线 |  |  |
| 图注位置 |  |  |
| 输出 |  |  |
"""


def desktop():
    home = os.path.expanduser("~")
    for name in ("Desktop", "桌面", "OneDrive/Desktop", "OneDrive/桌面"):
        p = os.path.join(home, *name.split("/"))
        if os.path.isdir(p):
            return p
    return home


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    root = a.root or os.path.join(desktop(), "科研绘图")
    name = a.name or dt.date.today().isoformat()
    paper = os.path.abspath(os.path.join(root, name))
    fig = os.path.join(paper, "图表")

    dirs = [paper, os.path.join(paper, "参数卡"), fig,
            os.path.join(fig, "struct"), os.path.join(fig, "data"),
            os.path.join(fig, "table"), os.path.join(paper, "代码"),
            os.path.join(paper, "素材")]
    out = {"paper_dir": paper, "fig_out": fig,
           "checklist": os.path.join(paper, "00-图表清单.csv"),
           "index": os.path.join(paper, "00-索引.md"),
           "card": os.path.join(paper, "制度卡.md")}

    if a.dry_run:
        print(json.dumps({"dry_run": True, "dirs": dirs, **out}, ensure_ascii=False, indent=1))
        return

    for d in dirs:
        os.makedirs(d, exist_ok=True)

    if not os.path.exists(out["checklist"]):
        open(out["checklist"], "w", encoding="utf-8-sig", newline="").write(LIST_HEAD)
    if not os.path.exists(out["index"]):
        open(out["index"], "w", encoding="utf-8").write(INDEX_HEAD)
    if not os.path.exists(out["card"]):
        open(out["card"], "w", encoding="utf-8").write(CARD)

    tpl = os.path.join(ASSETS, "参数卡模板.md")
    if os.path.exists(tpl):
        dst = os.path.join(paper, "参数卡", "参数卡模板.md")
        if not os.path.exists(dst):
            shutil.copy2(tpl, dst)

    print(json.dumps({"dry_run": False, **out}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
