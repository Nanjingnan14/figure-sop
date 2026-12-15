# 可安装 skill 与插件

分三部分：本会话已具备的能力（按各 skill 的 SKILL.md 与实际工具清单写，不按名字猜）、市场里与本工程相关的候选、自建建议。装与不装由用户定，本文件只列能力与用途。

## 一、本机已具备（本会话可直接调用）

| 名称 | 它实际能做什么（据 SKILL.md／工具清单） | 对本工程哪一步有用 | 实测 |
|---|---|---|---|
| workbuddy-pptx | 按主题、大纲、文档、数据生成完整 .pptx；读懂已有 pptx 并回答「这一页讲什么」；改标题、改某页、增删页。内部走 `edsdk.py` 编辑器 SDK，另带 `doc_image_extractor.py` | 框架图／机制图的成稿与改稿；与 `f9_framework_pptx.py` 互补（一个走模板，一个走代码） | 本会话只用了 python-pptx 直写，未调该 skill |
| workbuddy-docx | 本地 Word 的创作、读取、原位修改、润色、批注、表格与局部样式编辑、整篇美化，按学校／期刊规范或 Word 模板套版；入口文件分 brief-compose（短文）、general-writer、doc-formatter、doc-converter 等路由 | 三线表落到 docx、图注与表注的排版、按目标刊模板套版 | 未调；`f1` 用 OOXML 直写替代，因为该 skill 面向成篇文档 |
| workbuddy-sheetagent | 所有表格任务的统一入口：读取、查询、编辑、分析、清洗、透视、排序、筛选、格式化、公式、图表、增删行列，以及从零建工作簿；支持 xlsx/xls/xlsm/xlt/csv | 从原始数据到 `coef.csv`／`event.csv` 一类绘图输入；表格转图前的清洗 | 未调；本工程的 CSV 由脚本按固定种子生成，便于复现 |
| workbuddy-pdf | 本地 `workbuddy-pdf` CLI：读、摘要、检索、抽文字／表格／图片，可用页图核对扫描件与图表；**仅读取，不能生成或编辑 PDF** | 读目标刊的 figure guidelines PDF、核已发表论文里的图表参数 | 未调；本次用 pymupdf 直接读 PDF |
| ppt-master | AI 驱动的演示文稿工作流：生成可编辑 PPTX、建可复用的 Brand／Layout／Deck 工作区、填原生 PPTX 模板、增强成品 | 若框架图要进答辩稿，用它的模板复用比手写版式快 | 未调 |
| skill-creator | 创建与更新 skill 的方法论（skill 是什么、结构、写作规范、渐进披露） | 第三部分的自建方案按它的框架写 | 未调 |
| workbuddy-xmind | 读取、创建、编辑 .xmind 脑图（创建与修改走 editor_sdk 的 mind_*） | 把「方法—图类」矩阵画成脑图，给选题会看 | 未调 |
| workbuddy-html | 数据驱动 HTML：接 DataStore、CSV/Excel、看板、收集表、工作台 | 图库的线上浏览页（图目 + 缩略图 + 筛选） | 未调 |
| library | 资料库：创建、编辑、检索、上传、下载、分享、发布文档／表格／HTML／网页链接 | 把 `01-文献图库` 的图目与成品图挂到一个可检索入口 | 未调 |
| workbuddy-local-office-edit | 通过 editor_sdk 实时读写本机 doc/docx/wps、xls/xlsx/csv、ppt/pptx、xmind，编辑所见即所得；et/ett/dps/dpt 不支持 | 用户在 Word 里手改三线表时，可让 agent 同步改 | 未调 |
| buddy-image-processing | 只处理已有图片：去文字／水印、增强（锐化、去噪、去模糊、低光）、人像美化、修复、抠图 | 清理截来的文献图（仅内部图库用，不用于投稿） | 未调 |
| playwright-cli／workbuddy-browser-use | 浏览器自动化：开页、点击、填表、滚动、截图、抽 DOM | 抓公众号正文、取只在浏览器里渲染的 figure guidelines | 未用；本次抓取走 WebFetch |
| marketplace-skill-installer／find-skills | 在对话里搜装 skill、发现未安装的 skill | 后续补装绘图类 skill 的入口 | 未调 |

## 二、市场里与本工程相关的能力（按本地市场缓存目录列，状态如实）

缓存根目录：`C:\Users\HP\.workbuddy\plugins\cache\`。目录存在只说明「拉取过」，不等于本会话已加载。

| 名称 | 来源 | 用途 | 状态 |
|---|---|---|---|
| document-skills → `pdf` | `cb_teams_marketplace/document-skills` | PDF 读取、提取、转换、合并拆分一类操作（与内置 workbuddy-pdf 的只读定位不同） | 已装，本会话可用 |
| document-skills → `pdfkit-py` | 同上 | 纯 Python PDF 工具箱，50 条命令，含编辑、转换、表单、加密 | 已装，本会话可用 |
| `deep-research` | `cb_teams_marketplace/deep-research` | 多源深度调研与综述式汇总 | 已拉取，本会话未加载；与绘图无直接关系，做「图表规范跨国比较」时可用（待装／待启用） |
| `find-skills` | `codebuddy-plugins-official/find-skills` | 发现并安装未装的 skill | 已装，本会话可用 |
| `playwright-cli` | `codebuddy-plugins-official/playwright-cli` | 浏览器自动化与截图，用于取只在浏览器渲染的规范页 | 已装，本会话可用 |
| `browser-use` | `workbuddy-browser-use/browser-use` | 控制应用内浏览器／本机 Chrome、Edge、QQ 浏览器 | 已装，本会话可用 |
| `canva`（连接器） | `workbuddy-connector-plugins-official/canva` | 海报、图形摘要、版式模板 | 已拉取未连接（待装／待授权） |
| `kdocs`／`tencent-docs`（连接器） | `workbuddy-connector-plugins-official/` | 云端文档与表格协作，把图目与定稿表放线上共享 | kdocs 已拉取未连接；tencent-docs 本会话可用 |

## 三、自建建议：把一个「社科图表定稿检查」skill 封起来

按 skill-creator 的结构写：一个 SKILL.md 讲清触发条件与判据，脚本与模板放 `scripts/`、`references/`，正文只留路由与硬规则。不写代码，只定输入输出与步骤。

**名称（暂定）**：`social-science-figure-qc`
**触发条件**：用户给出图／表文件或绘图脚本，问「能不能投」「格式对不对」「中文刊要不要改」；或给出选题与大纲，要求先定图表方案。

**输入**：
1. 图或表的成品文件（png／pdf／docx／pptx），或生成它的脚本；
2. 目标刊（中文刊名，或英文刊名 + 出版社）；
3. 图类标签（框架图／系数图／事件研究图／断点图／QCA／网络图／三线表）。

**步骤（六步，对应本工程已跑通的流程）**：
1. **认图类**：按图类标签查 `02-方法图表对应.csv` 的必出图码，判断这张图该不该出现。
2. **查硬指标**：dpi（≥300）、物理宽（单栏 85—90 mm／双栏 180 mm）、最小字号（≥5 pt，中文刊 ≥7 pt）、线宽（≥0.5 pt）、格式（pdf／eps 矢量优先）。
3. **查灰度**：把图转 L 模式，算各序列色的相对亮度差，< 0.08 判不合格，给出「换色 / 改线型 / 改标记」三选一的具体改法（判据同 `code/common.py` 的 `gray_report`）。
4. **查表**：三线表三线齐全、无竖线、表题在上表注在下、有效位数一致、星号与 p 值口径一致（中文刊用 a/b/c 还是 `*` 要按刊）。
5. **查自明性**：遮住图注能否读懂；分图标签 (a)(b)(c) 位置是否统一；坐标轴单位是否齐全。
6. **出检查单**：一张表，逐条给「通过／不通过／待核」+ 依据条文（APA 7、Nature、Science 或中文刊稿约页码）。

**输出**：一份 Markdown 检查单 + 需要改的具体位置（第几子图、第几条线），必要时附一张「改前／改后」对照图。

**不做的事**：不重画用户的图，不改数据，不判断统计方法对错，不替用户选刊。

**可直接封进去的现成件**：`code/f1`—`f10` 十个脚本（作为 `scripts/` 的参考实现）、`out/灰度检查.txt` 的判据、`02-工具清单.md` 的费用与替代表、`01-线上渠道清单.md` 的规范页链接。
