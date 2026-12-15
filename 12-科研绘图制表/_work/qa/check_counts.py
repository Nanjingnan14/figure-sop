# -*- coding: utf-8 -*-
"""按文件重算工程计数，供 00-工程索引/04-口径核对.md 使用。只读，不改任何明细。
输出每行：项 | 复算值"""
import csv, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def txt(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


fig = rows("01-文献图库/图目.csv")
det = rows("02-模板解析/01-图表分类明细.csv")
mth = rows("02-方法图表对应.csv")


def c(rs, **kw):
    return sum(1 for r in rs if all(r[k] == v for k, v in kw.items()))


def n(rs, **kw):
    return c(rs, **kw)


out = []
p = lambda s: out.append(s)

p("图目.csv 数据行 | %d" % len(fig))
p("图目.csv 列数 | %d" % len(fig[0]))
p("图目 是否可用=yes | %d" % n(fig, 是否可用="yes"))
p("图目 是否可用=no | %d" % n(fig, 是否可用="no"))
p("图目 类型=表 | %d" % n(fig, 类型="表"))
p("图目 类型=图 | %d" % n(fig, 类型="图"))
p("图目 可用∩中文 | %d" % n(fig, 是否可用="yes", 语种="中文"))
p("图目 可用∩英文 | %d" % n(fig, 是否可用="yes", 语种="英文"))
p("图目 可用∩表 | %d" % n(fig, 是否可用="yes", 类型="表"))
p("图目 可用∩图 | %d" % n(fig, 是否可用="yes", 类型="图"))
p("图目 中文表 | %d" % n(fig, 是否可用="yes", 语种="中文", 类型="表"))
p("图目 中文图 | %d" % n(fig, 是否可用="yes", 语种="中文", 类型="图"))
p("图目 英文表 | %d" % n(fig, 是否可用="yes", 语种="英文", 类型="表"))
p("图目 英文图 | %d" % n(fig, 是否可用="yes", 语种="英文", 类型="图"))
p("图目 可用件 PDF 去重 | %d" % len({r["PDF"] for r in fig if r["是否可用"] == "yes"}))
p("中文/ 目录 PNG 数 | %d" % len([f for f in os.listdir("01-文献图库/中文") if f.endswith(".png")]))
p("英文/ 目录 PNG 数 | %d" % len([f for f in os.listdir("01-文献图库/英文") if f.endswith(".png")]))
p("_剔除/中文 PNG 数 | %d" % len(os.listdir("01-文献图库/_剔除/中文")))
p("_剔除/英文 PNG 数 | %d" % len(os.listdir("01-文献图库/_剔除/英文")))
p("_整页 PNG 数 | %d" % len(os.listdir("01-文献图库/_整页")))

p("分类明细 CSV 行数 | %d" % len(det))
fam = {}
for r in det:
    fam[r["主类码"][0]] = fam.get(r["主类码"][0], 0) + 1
p("明细 主类码 L 族 | %d" % fam.get("L", 0))
p("明细 功能码 P 族 | %d" % sum(1 for r in det if r["功能码"].startswith("P")))
p("明细 主类码 D 族 | %d" % fam.get("D", 0))
p("明细 主类码 B 族 | %d" % fam.get("B", 0))
p("明细 功能码=待核 | %d" % sum(1 for r in det if r["功能码"] == "待核"))
p("明细 可参数化=yes | %d" % sum(1 for r in det if r["可参数化"] == "yes"))
p("明细 可参数化=yes∩表 | %d" % sum(1 for r in det if r["可参数化"] == "yes" and r["类型"] == "表"))
p("明细 对应模板≠无 | %d" % sum(1 for r in det if r["对应模板"] != "无"))

# 分类 md 表内数字
cls = txt("02-模板解析/01-中英文图表分类.md")
blocks = {
    "§1.2 样本数（表内 图115／表342／合计457）": r"\| 合计 \| 121 \| 336 \| 457 \|",
    "§2.1 L 码合计行": r"\| 合计 \| 14 \| 32 \| 46（含待核 7） \|",
    "§2.2 P 码合计行": r"\| 合计 \| 14 \| 25 \| 39 \| \|",
    "§2.3 D 码合计行": r"\| 合计 \| 15 \| 54 \| 69 \| \|",
    "§三 B 码合计行": r"\| 合计 \| 92 \| 250 \| 342 \| \| 307 \|",
}
for k, pat in blocks.items():
    p("%s 存在 | %s" % (k, "是" if re.search(pat, cls) else "否"))

# L/P/D/B 各码求和
def sum_tbl(header_pat):
    return 0
Lsum = sum(int(re.search(r"\| L%d [^|]+ \| (\d+) \| (\d+) \| (\d+)" % i, cls).group(3)) for i in range(1, 11))
Psum = sum(int(re.search(r"\| P%d [^|]+ \| (\d+) \| (\d+) \| (\d+)" % i, cls).group(3)) for i in range(1, 10))
Dsum = sum(int(re.search(r"\| D%d [^|]+ \| (\d+) \| (\d+) \| (\d+)" % i, cls).group(3)) for i in range(1, 12))
Bsum = sum(int(re.search(r"\| B%d [^|]+ \| (\d+) \| (\d+) \| (\d+) \|" % i, cls).group(3)) for i in range(1, 15))
p("分类 md §2.1 L 码 10 行合计 | %d" % Lsum)
p("分类 md §2.2 P 码 9 行合计 | %d" % Psum)
p("分类 md §2.3 D 码 11 行合计 | %d" % Dsum)
p("分类 md §三 B 码 14 行合计 | %d" % Bsum)

p("方法 CSV 行数 | %d" % len(mth))
p("方法 本批实例数 合计 | %d" % sum(int(r["本批实例数"] or 0) for r in mth))
p("方法 本批实例数=0 条 | %d" % sum(1 for r in mth if int(r["本批实例数"] or 0) == 0))
for key in ["通用", "半专用", "专用"]:
    p("方法 判定含「%s」| %d" % (key, sum(1 for r in mth if r["判定"].startswith(key))))
mat = txt("02-模板解析/02-方法对应矩阵.md")
mrow = re.findall(r"^\| [^|]+ \| [^|]*（[^|]*）?[^|]* \| [^|]*\|", mat, flags=re.M)
p("方法矩阵 §二 主矩阵行（判定列含 Q1）| %d" % len([l for l in mat.splitlines() if l.startswith("| ") and "（Q1" in l]))
grp = re.findall(r"^\| (研究设计|定量分析方法|文本与定性分析方法) \| (\d+) \|", mat, flags=re.M)
p("方法矩阵 §1.1 三组条数 %s | %d" % ("+".join(g[1] for g in grp), sum(int(g[1]) for g in grp)))

proc = txt("04-渠道与工具/03-可复现流程.md")
p("流程表编号行 | %d" % len(re.findall(r"^\| \d+ \| ", proc, flags=re.M)))
p("out/ 文件总数（含 _latex）| %d" % sum(len(fs) for _, _, fs in os.walk("04-渠道与工具/out")))
p("code/ .py 数 | %d" % len([f for f in os.listdir("04-渠道与工具/code") if f.endswith(".py")]))
p("code/data CSV 数 | %d" % len(os.listdir("04-渠道与工具/code/data")))

# 流程表列出的输出件是否都在 out/
named = set(re.findall(r"`out/([^`]+?)(?:\.png|\.pdf|\.docx|\.pptx|\.tex)`", proc))
missing = []
for f in sorted(named):
    for ext in (".png", ".pdf", ".docx", ".pptx", ".tex"):
        pass

ch = txt("04-渠道与工具/01-线上渠道清单.md")
chrows = [l for l in ch.splitlines() if l.lstrip().startswith("|") and not re.match(r"^\|\s*-+", l.lstrip())]
p("渠道清单 数据行（两张表合计）| %d" % (len(chrows) - 2))
p("渠道 状态以「已核」起首 | %d" % len(re.findall(r"\| 已核", ch)))
p("渠道 状态以「部分核」起首 | %d" % len(re.findall(r"\| 部分核", ch)))
p("渠道 状态以「待核」起首 | %d" % len(re.findall(r"\| 待核", ch)))
use = txt("00-工程索引/03-线上渠道（使用版）.md")
p("使用版 数据行 | %d" % len([l for l in use.splitlines() if l.startswith("| ") and "网址" not in l and "---" not in l]))

tool = txt("04-渠道与工具/02-工具清单.md")
sec = tool.split("## ")
cnt = 0
per = []
for s in sec[1:]:
    head = s.splitlines()[0]
    if head.startswith(("一、代码类", "二、图形界面类", "三、专用类", "四、规范类")):
        k = 0
        for l in s.splitlines():
            if l.startswith("| ") and "---" not in l:
                first = l.strip("|").split("|")[0].strip()
                if first != "工具":
                    k += 1
        per.append("%s=%d" % (head.split("（")[0], k))
        cnt += k
p("工具清单 四节表行合计（%s）| %d" % ("＋".join(per), cnt))

idx = txt("00-工程索引/02-模板与工具索引.md")
irows = [l for l in idx.splitlines() if l.startswith("| ") and re.match(r"^\| (T\d\d|P\d|D\d+|B\d+) \|", l)]
p("索引主表 行数 | %d" % len(irows))
col = lambda l, i: [x.strip() for x in l.strip("|").split("|")][i]
p("索引 代码入口非无 行 | %d" % len([l for l in irows if col(l, 4) != "无"]))
p("索引 函数调用处数 | %d" % sum(len(re.findall(r"`[A-Za-z0-9_]+\(\)`", col(l, 4))) for l in irows))
p("索引 验证状态=跑过 | %d" % len([l for l in irows if col(l, 6).startswith("跑过")]))
p("索引 验证状态=待补 | %d" % len([l for l in irows if col(l, 6).startswith("待补")]))

p("模板库 §二 T 小节数 | %d" % len(re.findall(r"^### T\d\d ", txt("03-模板复现/legacy/绘图模板库（v2）.md"), flags=re.M)))
tpl = txt("03-模板复现/legacy/templates_legacy.py")
p("templates_legacy.py TEMPLATES 键数 | %d" % len(re.findall(r'"T\d\d": ', tpl)))
p("templates_legacy.py def T 函数数 | %d" % len(re.findall(r"^def T\d\d\(", tpl, flags=re.M)))

print("\n".join(out))

# 流程表点名的输出件是否都在 out/
raw = sorted(set(re.findall(r"`out/([^`]+?\.(?:png|pdf|docx|pptx|tex))`", proc)))
named = []
for f in raw:
    if "/." in f:                       # 形如 「系数图_彩色.png/.pdf」的合并写法
        base = f.split(".png")[0]
        named += [base + ".png", base + ".pdf"]
    else:
        named.append(f)
miss = [f for f in named if not os.path.exists(os.path.join("04-渠道与工具/out", f))]
print("流程表点名输出件（拆分合并写法后）| %d" % len(named))
print("流程表点名输出件缺失 | %d" % len(miss))
