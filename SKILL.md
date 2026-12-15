---
name: sci-figure-sop
description: 社会科学论文的科研绘图与制表。给定选题、大纲与对标文献，判定投中文刊还是英文刊，按研究方法取必出图表，从 34 类结构图与数据图模板、14 类表模板里筛型，装不下就解析对标文献出参数卡，最后定全文图表件数、生成图与表、过五关自检并写图注表注。当用户要做论文图表方案、画框架图或机制图、画系数图／平行趋势图／断点图／QCA 组态图、排三线表、问投稿图表规格、问某张图该不该有时使用。
agent_created: true
---

# 科研绘图与制表

一篇社会科学论文的图与表，从判定到交稿。八步，每步有退出条件，不过就停在原地补。

完整规范在包内 `12-科研绘图制表/06-SOP/科研绘图与制表SOP（v1）.md`，判定细则在 `12-科研绘图制表/02-模板解析/`，底图库、模板源件、渠道与跨学科脚本见第十二节；本文件是执行入口，`references/` 是速查。

## 一、定四件事

产出根目录。读技能目录下 `config.json` 的 `output_root`，为空时用当前用户桌面下的 `科研绘图` 文件夹。部署时已问过一次，运行中不再问。

语种与目标刊。一个结果，中文刊或英文刊。两处都投就各做一次。

对标文献 3–5 篇。同刊、同方法、能打开到图与表所在页。

数据现状一句。没有数据时写「无」，清单按二手数据或文本材料排。

退出条件：四样齐，对标文献每篇都能翻到图表页。

## 二、起目录

```bash
python "<技能目录>/scripts/setup_project.py" --name 长护险论文
```

脚本建 `图表/struct`、`图表/data`、`图表/table`、`参数卡/`、`代码/`、`素材/`，写 `00-图表清单.csv`、`00-索引.md`、`制度卡.md`。输出一行 JSON，记下 `paper_dir` 与 `fig_out`，后面全用这两个路径。加 `--dry-run` 只看不建。

产出不写进技能目录。

## 三、抽论证点

按 `references/01-判定与流程.md` 第一节，逐个三级标题写一句「这一节要让读者相信什么」，一句对一个论证点。论证点归三类，交代、展示、证明，类别决定表族与图族。

写不出那句的标题，回去改大纲，不在那里硬塞图。

退出条件：每个三级标题下有一句，每句都归了类。

## 四、查必出件

按 `references/02-方法与必出图表.md` 查论文实际用的方法，一行给必出图、必出表、工具与三档判定。专用件 13 条，缺一条就会被审稿人问。

方法不在表里，按定性挂 P2／P8／B7／B11，定量挂 B2／B10 加对应 D 族。

退出条件：候选清单每行都有方法名、码、档位、依据一行，必出件无遗漏。

## 五、筛模板

按 `references/03-模板与工具索引.md` 四层顺序找，前一层命中就不往下走：专用模板、通用模板、跨学科模板、无匹配。

命中判三件事，元素数不超槽位、拓扑不改、只换文字。要加分叉、并层、改列的记「改造」，写清加几个元素。要换拓扑的记「不命中」，走第六步。

退出条件：每件标了命中、改造或不命中，改造件写了改造点。

## 六、生成

默认工具按题型固定，依据包内 `12-科研绘图制表/07-工具筛选实验/02-工具筛选结论.md` 的 4 类模板 × 10 组实跑（源 token 按 `tiktoken cl100k_base`，质量六项满分 6）。

| 题型（码） | 默认工具 | 入口 | 实测（token／质量） | 换工具的情形 |
|---|---|---|---|---|
| 框架图与结构图（P1–P9、T01–T14） | Graphviz dot（自动分层，对称排布） | 样例 `12-科研绘图制表/07-工具筛选实验/01-框架图/graphviz/框架图.dot`，`dot -Tpdf -Tpng -Tsvg` 出件；现成 23 页模板代码为 python-pptx 的 `scripts/gen_structure.py` | 401／6/6 | 逐框照原图框位 → LaTeX/TikZ（593／5/6，纵跨箭杆须画竖直）；交 `.pptx` → python-pptx（1135／5/6）；要图形界面或 `.svg` → draw.io（1361／5/6） |
| 数据图（D1–D11，D9 除外） | matplotlib，`--lang en|zh|zh_journal` 切三套参数 | `scripts/gen_data.py` | 886／6/6 | seaborn 同模板 977／6/6（多 91 token）；R+ggplot2 未跑 |
| 网络图（D9、x05 语义网络） | networkx + matplotlib | D9 走 `scripts/gen_data.py D9`；x05 走 `12-科研绘图制表/05-跨学科/code/x05_semantic_network.py --lang zh` | 847／6/6 | 单面板可用 Graphviz circo；多面板 2680／2/6；Gephi 未跑 |
| 三线表（B1–B14） | LaTeX booktabs（Tectonic 编译） | `12-科研绘图制表/04-渠道与工具/code/f2_three_line_latex.py`；要 `.docx` 用 `scripts/gen_table.py` | 566／6/6 | 要 `.docx` → `scripts/gen_table.py`／python-docx，1396／6/6 |
| x01–x10 学科专用 | 按图型随上述默认；现成脚本为 matplotlib／python-pptx 实现 | `12-科研绘图制表/05-跨学科/code/x01_sem_path.py` 起，`--lang zh|en` | — | — |
| 多子图拼版 | GridSpec，导出后回算 mm | `12-科研绘图制表/04-渠道与工具/code/f10_panel_export.py` | — | — |

结构图按单栏或通栏宽出，不用 16:9 投影画布：

```bash
FIG_OUT="<fig_out>" python "<技能目录>/scripts/gen_structure.py" --lang zh P2
FIG_OUT="<fig_out>" python "<技能目录>/scripts/gen_structure.py"          # 23 页全出
python "<技能目录>/scripts/gen_structure.py" --list                      # 看码表
```

数据图：

```bash
FIG_OUT="<fig_out>" python "<技能目录>/scripts/gen_data.py" D8 --lang zh
FIG_OUT="<fig_out>" python "<技能目录>/scripts/gen_data.py" --all --journal
```

三线表，把数据写成 CSV（首行表头）再转：

```bash
python "<技能目录>/scripts/gen_table.py" --data 表2.csv --title "表 2  回归结果" \
  --note "注：括号内为稳健标准误；* p < 0.05，** p < 0.01，*** p < 0.001。" \
  --out "<fig_out>/table" --name 表2 --lang zh
```

### 图样（图标与矢量插画）

框内或框旁要人形、房屋、器官、设备一类具象图样、几何框与文字表达不了时才搜集。本机五个生成库（python-pptx、draw.io、Graphviz、TikZ、matplotlib）都不带成品图样库；渠道、许可与实测在包内 `12-科研绘图制表/07-工具筛选实验/03-矢量图样与素材来源调研.md`。

| 渠道 | 网址 | 许可与要求 | 核验 |
|---|---|---|---|
| Reactome Icon Library | https://reactome.org/icon-lib | 2,571 个图标、SVG／PNG 整包，页面写 Cite Us! | 已核 |
| Bioicons | https://bioicons.com/ | 逐图标 CC0 或 CC BY，逐图标看 | 已核（首页） |
| Tabler Icons | https://github.com/tabler/tabler-icons | MIT License，保留许可声明 | 已核 |
| BioRender | https://www.biorender.com/pricing | 50,000+ 图标；Free 版禁止发表，Individual $35/月（年付）含出版权、无水印、可导 PPT | 已核 |
| Mind the Graph | 原厂条款页未核（LabCanvas 对比页转述） | 75,000+ 插画；免费版带水印需引用 | 摘要级 |
| Microsoft 365 PowerPoint | 内置 Insert > Icons／Illustrations | 付费订阅可用 | 摘要级 |

使用要求。许可逐图标核，CC0 免署名，CC BY 在图注或致谢写一句（SciFig 口径 `Figure created with icons from [Library Name] (license).`），Reactome 写 Cite Us!，BioRender Free 版不得用于发表；来源句写 `Adapted from` 或 `From` 并把许可放末句，截图与公众号图片不入正文。参数卡「元素」行写图样数与来源库，`00-图表清单.csv` 备注列写许可与署名句位置。矢量嵌入：draw.io 用 URL-encoded `data:image/svg+xml,...`（base64 导出为空），PDF 9 drawings／0 images；TikZ 用 PyMuPDF `convert_to_pdf()` 转 PDF 后 `\includegraphics`（5 drawings／0 images），直接引 `.svg` 编译失败；python-pptx 与 matplotlib 只收位图，先转 1200 dpi PNG（PDF 中为位图）；Graphviz `image=` 只认 PNG 且用 ASCII 路径。下载后把 `stroke="currentColor"` 改图内色，线宽、字号、灰阶与图内其他要素一致；图样不改变框数、箭头、文字。

五条硬约束。字号只走阶梯，装不下换短词或拆框，不许降字号。填充色最多 2 种，颜色要承担一个含义。生成后核 `p:style` 与 `outerShdw` 为 0。图注不烧进 PNG。文件名与清单编号对得上。

退出条件：五条逐条答是。

## 七、五关自检

```bash
FIG_OUT="<fig_out>" python "<技能目录>/scripts/verify.py" --struct
FIG_OUT="<fig_out>" python "<技能目录>/scripts/verify.py" --table
FIG_OUT="<fig_out>" python "<技能目录>/scripts/verify_data.py"
```

结构图自检读的是整套 `struct_all.pptx`，先跑 `gen_structure.py`（不带码）再验；只做单页时跳过这一项。表自检要 python-docx 与 pymupdf，缺了就只跑 `check_run.py`。

五关是几何、尺寸、字号、灰度、文字。判据与返工点写在 `references/05-参数与坑.md` 第四节。几何不过回重排，尺寸不过改 figsize 或 dpi，字号不过换模板，灰度不过换色或加线型，文字不过换字体。

退出条件：五关都有结果且为过。

## 八、写图注表注

图注三句，来源、对位、边界；表注四件，来源、样本量与加权、显著性、单位。APA 与中文刊的落位差别、`Adapted from` 与 `From` 的用法见 `references/04-图注与表注.md`。

退出条件：图注 ≤3 句，表注四件齐，DOI 能打开。

## 九、收尾

```bash
python "<技能目录>/scripts/check_run.py" --paper "<paper_dir>" --width 90 --limit 5
```

十二项全 PASS 才算完。FAIL 的逐条补，不跳。SKIP 的写明为什么跳。

补 `00-图表清单.csv` 每行的状态与备注，在 `00-索引.md` 表格末尾追加一行，写日期、件数、语种、目标刊、状态。

退出条件：十二项无 FAIL，清单与索引各有一行。

## 十、交付话术

回复给三样，产出路径、全文图表件数与语种判定、哪几件是改造或待补。不复述清单全文，不列全部文件名，不写「希望对你有帮助」这类过场。

不用建议式表述，不用「修改之前的说法」，不用限制说明充数，不对别人的内容下判断性评语。

## 十一、常见卡点

中文刊没有统一图表规范入口。制度卡七字段填默认值并标「默认值」，投稿前按目标刊最新指南改。

LibreOffice 不在默认路径。设 `FIG_SOFFICE` 指向 soffice，或只出 pptx 不出 PDF。

中文显示成方框。系统缺 `msyh.ttc` 或 `simsun.ttc`，装字体或把图内文字改英文。

灰度打印两条线分不清。换色或给一条加虚线、空心标记，别靠色相区分。

同一组数既画图又做表。留能看出形状的那个，另一个删。

面板图导出后宽度不对。关掉 `savefig.bbox="tight"`，出图后按 px ÷ dpi × 25.4 回算 mm。

## 十二、包内文件

完整 SOP、全部实测数据、模板源件与底图库在包内 `12-科研绘图制表/`（原工程全量镜像，含 `_work/` 过程留档）：

| 位置 | 装什么 | 何时开 |
|---|---|---|
| `12-科研绘图制表/06-SOP/科研绘图与制表SOP（v1）.md` | 完整 SOP 全文（八步流程、五关自检、十三条判据） | 判定规则对照全文 |
| `12-科研绘图制表/02-模板解析/` | 中英文图表分类（457 件）与 `01-图表分类明细.csv`、`02-方法对应矩阵.md` 与 `02-方法图表对应.csv`（36 条方法）、`03-结构图与表要素解析.md`（T01–T14／P1–P9 六项、可落地参数、B1–B14）、`04-数据图要素解析.md`（D1–D11 七项） | 查某类图的要素、参数、中英差异 |
| `12-科研绘图制表/01-文献图库/` | 457 件可用 PNG（中文 121、英文 336；结构图 39、数据图 69、表 342）＋`图目.csv` 979 行（题注、PDF 与页码、宽高、主填充、主描边、线宽、字号、字数）＋`中文补充/`；`_剔除/` 522 件、`_整页/` 整页渲染 | 找同码对标底图，按题注挑件 |
| `12-科研绘图制表/03-模板复现/` | `renders/struct/struct_all.pptx` 23 页逐模板可编辑、`renders/struct/*.png`、`renders/data/` 22 组数据图、`renders/table/` 8 份 docx、`legacy/` 14 模板与 `绘图模板库（v2）.md`／`解析SOP.md`／`绘图SOP.md`／`模板示意图.pptx`／`templates_legacy.py`、`code/` 生成与校验脚本、`01-复现总表.md`、`02-数据图复现.md` | 照成品改版、读逐字占位、量旧模板参数 |
| `12-科研绘图制表/04-渠道与工具/` | 线上渠道 30 条、工具 27 个、可复现流程 10 条及 `code/` 脚本、`out/` 样例 | 查期刊图表指南、工具来源、现成流程 |
| `12-科研绘图制表/05-跨学科/` | 九学科需求、顶刊与渠道、多学科综合分析、`code/x01–x10` 十个学科专用模板（`--lang zh|en`，数据在 `code/data/`，渲染件在 `renders/`） | 心理学至人口学的专用图（SEM、森林、调节、效应量、语义网络、编码树、政策热力、人口金字塔、RD、QCA） |
| `12-科研绘图制表/00-工程索引/` | 任务书、图表截取清单、模板与工具索引、线上渠道使用版、口径核对 | 查口径与计数出处 |
| `12-科研绘图制表/07-工具筛选实验/` | 四类真实模板×工具复现的 token／质量实验、工具筛选结论、矢量图样来源调研、部署记录 | 选工具、比 token、查图标来源 |

技能层文件：

`references/01-判定与流程.md` 制度卡七字段与中英参数、论证点三分类、数量基线、四层筛型、参数卡七行。

`references/02-方法与必出图表.md` 36 条方法的必出图、必出表、工具、三档判定，13 条专用件，14 条无实例但必出。

`references/03-模板与工具索引.md` 34 类图与 14 类表的码、用途、代码入口、产物示例，10 个学科专用模板。

`references/04-图注与表注.md` 三句图注、四件表注、APA 与中文刊落位、许可写法。

`references/05-参数与坑.md` 中英参数表、五关判据、实测差异数、七个卡点。

`assets/参数卡模板.md` 七行参数卡骨架，复制到 `参数卡/` 填。

`assets/图表清单样例.csv` 一份填好的清单，照着写。

`assets/样例-结构图.png`、`assets/样例-数据图.png` 两张成品，对照字号与留白。

`scripts/setup_project.py` 建目录与三份台账。

`scripts/gen_structure.py` T01–T14、P1–P9 共 23 页结构图，python-pptx。

`scripts/gen_data.py` D1–D11 数据图，matplotlib，中英与中文期刊三套样式。

`scripts/gen_table.py` 三线表转 docx，只写 OOXML，不依赖 python-docx。

`scripts/verify.py`、`scripts/verify_data.py` 五关自检前四关。

`scripts/check_run.py` 交稿前十二项。
