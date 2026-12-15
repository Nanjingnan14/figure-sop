# -*- coding: utf-8 -*-
"""工程内所有 .md 的相对链接存在性检查。只读。
输出：每个链接一行；末尾汇总。"""
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)

LINK = re.compile(r"(?<!\!)\[([^\]]*)\]\(([^)\s]+)\)")
total = bad = 0
lines = []
for dirpath, dirnames, filenames in os.walk("."):
    dirnames[:] = [d for d in dirnames if d not in (".git",)]
    for fn in sorted(filenames):
        if not fn.endswith(".md"):
            continue
        md = os.path.join(dirpath, fn)
        for i, line in enumerate(open(md, encoding="utf-8"), 1):
            for text, target in LINK.findall(line):
                total += 1
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                path = urllib.parse.unquote(target.split("#")[0])
                if not path:
                    continue
                full = os.path.normpath(os.path.join(dirpath, path))
                ok = os.path.exists(full)
                if not ok:
                    bad += 1
                    lines.append("缺失｜%s:%d｜%s" % (md.replace("\\", "/")[2:], i, target))
                else:
                    lines.append("存在｜%s:%d｜%s" % (md.replace("\\", "/")[2:], i, target))

print("\n".join(lines))
print("相对链接总数 %d，缺失 %d" % (total, bad))
print("扫描 md 文件 %d 个" % sum(1 for dp, dn, fns in os.walk(".") for f in fns if f.endswith(".md")))
