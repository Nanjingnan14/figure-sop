# project-067 科研绘图技能包

把 `project-060-SOP总库/12-科研绘图制表` 里的判定流程、模板库与自检脚本，连同完整 SOP 与全部附属文件，做成一枚可分发技能。

## 交付物

`科研绘图-skill.zip`（188 MB，1712 个文件），内含 `sci-figure-sop/` 技能文件夹与 `部署说明.md`。解压后把 `部署说明.md` 整份发给 Agent 即完成部署，Agent 会先问产出目录放哪。

`sci-figure-sop/` 是不打包的同一份内容，改技能时改这里，改完重新压一次。旧版 v1（只含技能层 18 个文件）在 `_bak-20261215/sci-figure-sop-v1/` 与 `_bak-20261215/科研绘图-skill-v1.zip`。

## 技能结构

`SKILL.md` 是主流程，八步：定四件事、起目录、抽论证点、查必出件、筛模板、生成、五关自检、写图注表注，另有三节收尾、话术与卡点；第十二节是包内全文件索引（含工程镜像七个目录的用途与开启时机）。

`12-科研绘图制表/` 是原工程全量镜像，1693 个文件：完整 SOP（`06-SOP/科研绘图与制表SOP（v1）.md`，10,531 字符）、`01-文献图库/` 457 件已核图表 PNG 与 `图目.csv` 979 行、`02-模板解析/` 四份解析与 457 行分类明细、`03-模板复现/` 23 页 `struct_all.pptx` 与 legacy 14 模板、`04-渠道与工具/` 30 条渠道 27 个工具 10 条流程、`05-跨学科/` x01–x10 十个学科模板的代码与渲染件、`00-工程索引/`、`07-工具筛选实验/`（四类图×工具复现的 token／质量实验与矢量图样调研）与 `_work/` 过程留档。

`references/` 五份。`01-判定与流程.md` 给制度卡七字段、论证点三分类、43 篇期刊论文的数量基线、四层筛型、参数卡七行。`02-方法与必出图表.md` 是 36 条方法的必出图与必出表，含 13 条专用件与 14 条无实例必出。`03-模板与工具索引.md` 列 34 类图与 14 类表，含跨学科 x01–x10 的码与包内脚本路径。`04-图注与表注.md` 管三句图注与四件表注。`05-参数与坑.md` 集中中英参数、五关判据、七个坑与默认工具／图样渠道。

`assets/` 四份。参数卡模板七行，清单样例八列，两张成品样例图用来对照字号与留白。

`scripts/` 七个。`setup_project.py`、`gen_table.py`、`check_run.py` 只用标准库。`gen_structure.py` 由工程里 23 页结构图的生成器改造，输出目录改由 `FIG_OUT` 决定，LibreOffice 改成五处探测，缺了只出 pptx。`gen_data.py` 由 D1–D11 数据图生成器改造，同样吃 `FIG_OUT`。`verify.py`、`verify_data.py` 是五关自检。

## 与原始流程的差别

工程版把路径写死在自己的 `renders/` 下，包里改成 `FIG_OUT` 环境变量，由 `setup_project.py` 输出的 `fig_out` 传入。

工程版的字体、LibreOffice 路径按本机写死，包里改成探测加回退，缺字体与缺 soffice 都只提示不中断。

工程版的表规范写 0.75 pt 栏目线，包里统一成 1.0 pt，与 342 件实测和 `verify.py` 的判据一致。

`SKILL.md` 把工程里散的判定收成八步，交付话术与常见卡点照 `project-065` 的写法收在最后两节。

## 实测记录

2026-12-15 在本机跑通六条。`setup_project.py` 建目录并出三份台账；`gen_structure.py` 出 23 页 pptx、PDF 与 23 张 PNG，`verify.py --struct` 六项全过、0 页不过；`gen_data.py --all --journal` 出 24 组图，`verify_data.py` 四项 24/24 过，宽度最大偏差 0.08 mm、最小字号英 6.0 pt 中 7.0 pt、灰度最小差 29.8；`gen_table.py` 出三线表并转 PDF，`verify.py --table` 三关全过（1.5／1.0／1.5 pt，无竖线，灰度差 77.7）；`check_run.py` 十二项全 PASS。

2026-12-15 重制 v2：并入 `12-科研绘图制表/` 全量镜像（1693 个文件，与源工程逐文件 md5 一致），`quick_validate.py` 通过；已装到 `C:\Users\HP\.workbuddy\skills\sci-figure-sop\`（1711 个文件、209 MB，与源逐文件一致），`setup_project.py --dry-run` 与 `gen_structure.py --list` 正常，包内 py 全部语法通过；v1 备份在 `_bak-20261215/` 与 `sci-figure-sop.bak-20261215-v1`。

## 维护

改完 `sci-figure-sop/` 里的文件，重新打包：

```bash
cd "F:/APPF/workbuddy工作空间/project-067-科研绘图skill"
python -c "import zipfile,pathlib;r=pathlib.Path('.');z=zipfile.ZipFile('科研绘图-skill.zip','w',zipfile.ZIP_DEFLATED);[z.write(p,p.as_posix()) for p in list((r/'sci-figure-sop').rglob('*'))+[r/'部署说明.md'] if p.is_file()];z.close()"
```

打包前跑一次 `python <skill-creator>/scripts/quick_validate.py sci-figure-sop`，通过再压。

## 部署方式

需要 GitHub CLI/网页以外的 Git 客户端时，先安装 Git，并确认 Python 3.8 或更高版本可用。本仓库根目录就是技能目录，克隆时直接指定安装路径。

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.workbuddy\skills" | Out-Null
git clone https://github.com/Nanjingnan14/figure-sop.git "$env:USERPROFILE\.workbuddy\skills\sci-figure-sop"
```

macOS/Linux：

```bash
mkdir -p ~/.workbuddy/skills
git clone https://github.com/Nanjingnan14/figure-sop.git ~/.workbuddy/skills/sci-figure-sop
```

如果 `sci-figure-sop` 目录已存在，先备份或改名，再克隆；不要直接覆盖。

安装绘图与验证依赖：

```bash
python -m pip install python-pptx lxml pymupdf matplotlib numpy pandas networkx python-docx
```

只做三线表时可只安装 `python-docx`。按需要编辑技能目录中的 `config.json`：`output_root` 留空时，产出写入桌面的「科研绘图」文件夹；也可以填入自选路径。最后空跑检查安装与产出路径：

```bash
python "$env:USERPROFILE\.workbuddy\skills\sci-figure-sop\scripts\setup_project.py" --dry-run --name 验证
```

macOS/Linux 使用以下命令空跑：

```bash
python3 "$HOME/.workbuddy/skills/sci-figure-sop/scripts/setup_project.py" --dry-run --name 验证
```

完整步骤、依赖降级与卸载见 [`部署说明.md`](部署说明.md)。
