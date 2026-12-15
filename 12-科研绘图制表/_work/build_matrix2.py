# -*- coding: utf-8 -*-
"""生成 02-方法图表对应.csv 与主矩阵片段。计数全部由 01-图表分类明细.csv 实数得出。"""
import csv, re, collections, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DET = os.path.join(BASE, '02-模板解析', '01-图表分类明细.csv')
rows = list(csv.DictReader(open(DET, encoding='utf-8-sig')))

def key(i):
    return re.sub(r'_p\d+_.*$', '', i)

by_doc = collections.defaultdict(list)
for r in rows:
    by_doc[key(r['id'])].append(r)

DOCN = {k: len(v) for k, v in by_doc.items()}
alls = list(by_doc)

def g(short):
    hit = [d for d in alls if d.startswith(short)]
    assert len(hit) == 1, (short, hit)
    return hit[0]

def count(doclist, code=None):
    """code 精确匹配主类码或功能码。"""
    n = 0
    for d in doclist:
        for r in by_doc[d]:
            if code and not (r['主类码'] == code or r['功能码'] == code):
                continue
            n += 1
    return n

SURVEY = [g('CN-22_家庭现'), g('EN-16_Burcha'), g('EN-21_Courti'), g('HK-C-01_Cons'),
          g('HK-E-01_Barr'), g('HK-E-02_Fact'), g('HK-E-03_Capa'), g('HK-E-05_Expe'),
          g('HK-R-08_Tam_'), g('HK-R-10_Woo_'), g('HK-R-18_Lee_'), g('HK-R-19_Fong'),
          g('HK-R-30_Chen'), g('HK-R-32_Hui_'), g('HK-R-37_香港青年'), g('PT-38_Do_No')]
PANEL = [g('CN-04_杨雨萱'), g('CN-18_长期护理')]
CASE = [g('CN-16_打造_'), g('EN-02_Meers'), g('HK-R-22_博士论'), g('HK-R-24_Ho_C')]
COMP = [g('CN-01_社会照'), g('EN-12_Simil'), g('EN-15_Build'), g('EN-18_The_P'),
        g('EN-30_ILO_2'), g('EN-32_学术研究'), g('HK-R-26_Das_'), g('NE-03_Issue'),
        g('PT-37_国际比较'), g('PT-50_欧盟儿童'), g('多元主体共担何以重')]
PROC = [g('NE-09_中国政')]
QCA = [g('NE-11_从地方'), g('NE-12_地方政')]
LAB = [g('EN-03_Simon')]
FIELD = [g('HK-E-04_JC_S')]
SURVEXP = [g('雪中送炭__信息')]
QUASI = [g('HK-C-04_到校')]
MIXED = [g('CN-01_胡晓东')]
MSF = [g('NE-01_多源流'), g('家庭照护为何错位')]
NET = [g('EN-01_Kocak')]
CONTENT = [g('EN-15_Build'), g('NE-01_多源流'), g('muu009'), g('多元主体共担何以重')]
DISC = [g('CN-16_打造_')]
GT = [g('EN-02_Meers')]
SEMD = [g('HK-R-18_Lee_'), g('HK-R-19_Fong'), g('HK-R-32_Hui_')]
OLS = [g('CN-04_杨雨萱'), g('EN-16_Burcha'), g('EN-03_Simon')]
LOGIT = [g('HK-E-02_Fact'), g('HK-E-03_Capa'), g('NE-10_政策试')]
FE = [g('CN-18_长期护理')]

def J(name, q1, q2, q3):
    band = {'是/否': '通用', '否/是': '专用'}.get(q1 + '/' + q2, '半专用')
    return f'{band}（Q1{q1}／Q2{q2}／Q3{q3}）'

M = []
def add(name, grp, fig, figT, tab, tabT, tool, judge, n, basis):
    M.append([name, grp, fig, figT, tab, tabT, tool, judge, n, basis])

# ---- 研究设计 18 ----
add('横断面调查', '研究设计', 'L2/P3|D2', '无', 'B1|B5', '无', 'Excel|SPSS|Stata|R（survey）',
    J('横断面', '是', '否', '是'), sum(DOCN[d] for d in SURVEY),
    '方法 §二「横断面调查」；本批 16 篇调查类共 155 件，HK-C-01 73 件、HK-R-18 12 件、HK-R-37 11 件')
add('面板数据设计', '研究设计', 'L2/P3', '无', 'B5|B4', '无', 'Stata（xtset）|R（plm／fixest）',
    J('面板', '是', '否', '是'), sum(DOCN[d] for d in PANEL),
    '方法 §二「面板数据设计」；本批 CN-04 8 件、CN-18 2 件')
add('队列研究', '研究设计', 'L2/P3|D1', '无', 'B1|B11', '无', 'Stata（stset／sts）|R（survival）',
    J('队列', '部分', '否', '是'), 0,
    '方法 §二「队列研究」；本批 0 件，52 篇无随访设计，缺随访流程与截尾交代')
add('单案例与多案例研究', '研究设计', 'P2|P8', 'T01', 'B6|B11', '无', 'NVivo|ATLAS.ti|MAXQDA',
    J('单案例', '部分', '是', '是'), sum(DOCN[d] for d in CASE),
    '方法 §二「单案例与多案例研究」；本批 HK-R-22 126 件、EN-02 10 件、CN-16 1 件、HK-R-24 1 件')
add('比较研究（最相似／最不同体系）', '研究设计', 'P5|P8', 'T07', 'B8', '无',
    'Excel|NVivo（编码）|fsQCA（组态旁证）',
    J('比较研究', '部分', '是', '是'), sum(DOCN[d] for d in COMP),
    '方法 §二「比较研究（最相似体系／最不同体系）」；本批 EN-30 21 件、EN-32 12 件、PT-50 6 件，B8 共 20 件')
add('过程追踪', '研究设计', 'P2|P4', 'T11', 'B12|B11', '无', 'NVivo|ATLAS.ti（证据链编码）',
    J('过程追踪', '否', '是', '是'), sum(DOCN[d] for d in PROC),
    '方法 §二「过程追踪」；本批 NE-09 2 件（B14 问题与措施对应、案例表），证据链时点表 0 件')
add('QCA（csQCA 与 fsQCA）', '研究设计', '无', '—', 'B9|B7', '无', 'fsQCA|R（QCA）',
    J('QCA设计', '否', '是', '是'), sum(DOCN[d] for d in QCA),
    '方法 §二「QCA（csQCA 与 fsQCA）」；本批 NE-11 2 件、NE-12 5 件，B9 共 5 件')
add('实验室实验', '研究设计', 'L2/P3|D2', '无', 'B2|B13', '无', 'Stata|R|Python（statsmodels）',
    J('实验室实验', '部分', '是', '是'), sum(DOCN[d] for d in LAB),
    '方法 §二「实验室实验」；本批 EN-03 六步实验流程 1 件（L2/P3）＋B2 5 件')
add('田野实验', '研究设计', 'L2/P3|D2', '无', 'B1（基线平衡）|B2', '无', 'Stata|R（fixest）',
    J('田野实验', '否', '是', '是'), sum(DOCN[d] for d in FIELD),
    '方法 §二「田野实验」；本批 HK-E-04 4 件（L2/P3 2、L1/P3 1、B13 1），基线平衡表 0 件')
add('调查实验与情境实验（vignette）', '研究设计', 'D2|D10', '无', 'B2|B13', '无',
    'Stata|R|Python（statsmodels）',
    J('调查实验', '否', '是', '是'), sum(DOCN[d] for d in SURVEXP),
    '方法 §二「调查实验与情境实验（vignette）」；本批 雪中送炭 9 件（B2 4、B1 2、D10 2、D2 1）')
add('自然实验与准实验', '研究设计', 'D8|D1', '无', 'B2|B10', '无', 'Stata（didregress）|R（did）',
    J('准实验', '否', '是', '是'), sum(DOCN[d] for d in QUASI),
    '方法 §二「自然实验与准实验」；本批 HK-C-04 37 件（B1 24、B2 9、B11 1、B14 2），平行趋势图 0 件')
add('混合方法（解释性／探索性序列）', '研究设计', 'P7|L9', '无', 'B1|B7', '无', 'MAXQDA|NVivo|Stata',
    J('混合方法', '否', '是', '是'), sum(DOCN[d] for d in MIXED),
    '方法 §二「混合方法（解释性序列与探索性序列）」；本批 CN-01 胡晓东 3 件（L9/P7 三阶段设计＋B13＋B1）')
add('德尔菲法', '研究设计', 'D1', '无', 'B1|B11', '无', 'Excel|SPSS',
    J('德尔菲', '否', '是', '是'), 0,
    '方法 §二「德尔菲法」；本批 0 件，无轮次间共识收敛曲线与专家名单表')
add('行动研究', '研究设计', 'P2（迭代回路）', 'T10', 'B12', '无', 'NVivo|MAXQDA',
    J('行动研究', '否', '是', '是'), 0,
    '方法 §二「行动研究」；本批 0 件')
add('多源流框架与间断平衡理论', '研究设计', 'P4', 'T11', 'B12|B7', '无', 'NVivo|Excel（时间线）',
    J('多源流', '否', '是', '是'), sum(DOCN[d] for d in MSF),
    '方法 §二「多源流框架与间断平衡理论」；本批 家庭照护为何错位 3 件（L9/P4、B8、B12）、NE-01 1 件（L3/P1）')
add('倡议联盟框架（ACF）', '研究设计', 'P2', 'T01', 'B7', '无', 'NVivo|ATLAS.ti',
    J('ACF', '否', '是', '是'), 0,
    '方法 §二「倡议联盟框架（ACF）」；本批 0 件')
add('制度分析与发展框架（IAD）', '研究设计', 'P1', 'T02', 'B4', '无', 'NVivo|Excel',
    J('IAD', '否', '是', '是'), 0,
    '方法 §二「制度分析与发展框架（IAD）」；本批 0 件')
add('社会建构与政策设计框架', '研究设计', 'P5', 'T13', 'B7', '无', 'NVivo|Excel',
    J('社会建构', '否', '是', '是'), 0,
    '方法 §二「社会建构与政策设计框架」；本批 0 件')

# ---- 定量 13 ----
add('描述统计与交叉表', '定量分析方法', 'D2|D1', '无', 'B1', '无',
    'Stata（tabulate／sum）|SPSS|R|Excel',
    J('描述统计', '是', '否', '否'), count(alls, 'B1'),
    '方法 §三「描述统计与交叉表」；本批 B1 181 件，分布在 37 篇')
add('OLS 回归', '定量分析方法', 'D3|D7', '无', 'B2|B4', '无',
    'Stata（regress）|R（lm）|Python（statsmodels）',
    J('OLS', '是', '否', '是'), count(OLS, 'B2') + count(OLS, 'B3'),
    '方法 §三「OLS 回归」；本批 CN-04 B2 6 件、EN-03 Simonse B2 5 件、EN-16 B2 1 件')
add('Logit／Probit 回归', '定量分析方法', 'D1（预测概率）', '无', 'B2', '无',
    'Stata（logit／margins）|R（glm）',
    J('Logit', '部分', '是', '是'), count(LOGIT, 'B2'),
    '方法 §三「Logit／Probit 回归」；本批 HK-E-02 1 件、HK-E-03 2 件、NE-10 3 件')
add('多层线性模型与混合效应模型', '定量分析方法', 'D4（组间差异）', '无', 'B2', '无',
    'R（lme4）|Stata（mixed）|Mplus',
    J('多层', '否', '是', '是'), 0,
    '方法 §三「多层线性模型与混合效应模型」；本批 0 件，无 ICC 与组间方差表')
add('固定效应与随机效应', '定量分析方法', 'D7', '无', 'B2', '无',
    'Stata（xtreg,fe／re）|R（fixest）',
    J('固定效应', '部分', '部分', '是'), count(FE, 'B2'),
    '方法 §三「固定效应与随机效应」；本批 CN-18 1 件，Hausman 检验表 0 件')
add('工具变量（IV／2SLS）', '定量分析方法', '无', '—', 'B2|B10', '无',
    'Stata（ivregress／ivreg2）|R（AER）|Python（linearmodels）',
    J('IV', '否', '是', '是'), 0,
    '方法 §三「工具变量（IV／2SLS）」；本批 0 件，无第一阶段与弱工具检验')
add('双重差分与合成控制', '定量分析方法', 'D8|D1', '无', 'B2|B10', '无',
    'Stata（didregress／synth）|R（did／Synth）',
    J('DID', '否', '是', '是'), 0,
    '方法 §三「双重差分与合成控制」；本批 D8 计 0 件，平行趋势图 0 件')
add('断点回归（RDD）', '定量分析方法', 'D3', '无', 'B2|B10', '无',
    'Stata（rdrobust）|R（rdrobust）',
    J('RDD', '否', '是', '是'), 0,
    '方法 §三「断点回归（RDD）」；本批 0 件')
add('倾向值匹配（PSM）', '定量分析方法', 'D4', '无', 'B1（匹配前后平衡）|B2', '无',
    'Stata（psmatch2／teffects）|R（MatchIt）',
    J('PSM', '否', '是', '是'), 0,
    '方法 §三「倾向值匹配（PSM）」；本批 0 件，无匹配前后平衡表')
add('生存分析', '定量分析方法', 'D1（KM 曲线）', '无', 'B2', '无',
    'Stata（stcox／stcurve）|R（survival）',
    J('生存分析', '否', '是', '是'), 0,
    '方法 §三「生存分析」；本批 0 件')
add('结构方程模型与因子分析、LCA／LPA', '定量分析方法', 'P2（路径）|D4', '无',
    'B4（信效度）|B3|B2', '无', 'Mplus|AMOS|R（lavaan）|Stata（sem）',
    J('SEM', '否', '是', '是'), count(SEMD, 'B2') + count(SEMD, 'B3') + count(SEMD, 'B4'),
    '方法 §三「结构方程模型与因子分析、LCA／LPA」；本批 HK-R-18 6 件（B2 3、B3 3）＋SEM 路径图 1 件、HK-R-19 3 件、HK-R-32 4 件（B2 3、B4 1）')
add('社会网络分析', '定量分析方法', 'D9', '无', 'B1（中心性）', '无',
    'UCINET|Gephi|Python（networkx）',
    J('SNA', '否', '是', '是'), count(NET, 'D9') + count(NET, 'B1'),
    '方法 §三「社会网络分析」；本批 EN-01 Kocak 4 件（D9 词共现网络 1、B1 2、B4 1）')
add('Meta 分析', '定量分析方法', 'D7（森林）|D3（漏斗）', '无', 'B1（纳入研究特征）|B2', '无',
    'R（metafor）|Stata（meta）|CMA',
    J('Meta', '否', '是', '是'), 0,
    '方法 §三「Meta 分析」；本批 D7 计 0 件，森林图 0 件')

# ---- 文本与定性 5 ----
add('内容分析', '文本与定性分析方法', 'D2', '无', 'B7|B13', '无',
    'NVivo|MAXQDA|Python（jieba）',
    J('内容分析', '部分', '部分', '是'), count(CONTENT, 'B7') + count(CONTENT, 'B4'),
    '方法 §四「内容分析」；本批 muu009 3 件（B7 2、B4 1）、中芬比较 2 件（B7 2）、EN-15 1 件（B4）')
add('政策文本量化（主题模型与词嵌入、词典法）', '文本与定性分析方法', 'D1|D5', '无', 'B7', '无',
    'R（stm／quanteda）|Python（gensim）',
    J('文本量化', '否', '是', '是'), 0,
    '方法 §四「政策文本量化」；本批 0 件，无主题强度时序与主题—词热力')
add('话语分析、框架分析与叙事分析', '文本与定性分析方法', 'P8|P5', '无', 'B7', '无',
    'NVivo|ATLAS.ti|MAXQDA',
    J('话语分析', '部分', '部分', '是'), count(DISC, 'L10') + count(GT, 'P8'),
    '方法 §四「话语分析、框架分析与叙事分析」；本批 CN-16 1 件（L10/P2 改造链）、EN-02 8 件摘录阵列（P8）')
add('扎根理论与主题分析（三级编码）', '文本与定性分析方法', 'P2|P8', '无', 'B7|B11', '无',
    'NVivo|MAXQDA|ATLAS.ti',
    J('扎根', '否', '是', '是'), count(GT),
    '方法 §四「扎根理论与主题分析（三级编码）」；本批 EN-02 10 件（P8 摘录 8、L2/P3 1、B1 1）')
add('QCA 布尔最小化', '文本与定性分析方法', '无', '—', 'B9|B7', '无',
    'fsQCA|R（QCA／SetMethods）',
    J('QCA布尔', '否', '是', '是'), count(QCA, 'B9'),
    '方法 §四「QCA 布尔最小化」；本批 B9 共 5 件（NE-11 2、NE-12 3）')

out = os.path.join(BASE, '02-方法图表对应.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['方法', '方法组', '必出图码', '必出图模板', '必出表码', '必出表模板', '工具', '判定', '本批实例数', '依据'])
    for r in M:
        w.writerow(r)

def esc(s):
    return s.replace('|', '｜')

lines = []
for r in M:
    lines.append('| ' + ' | '.join([r[0], esc(r[2] + '（' + r[3] + '）'), esc(r[4] + '（' + r[5] + '）'),
                                    esc(r[6]), r[7], str(r[8]), esc(r[9])]) + ' |')
open(os.path.join(BASE, '_work', 'matrix_rows.md'), 'w', encoding='utf-8').write('\n'.join(lines))

jud = collections.Counter(r[7].split('（')[0] for r in M)
print('judge', dict(jud), 'rows', len(M))
print('zero', [r[0] for r in M if r[8] == 0])
cnt = collections.Counter()
for r in M:
    toks = set(re.split(r'[|／]', r[2] + '／' + r[4]))
    for t in toks:
        t = t.split('（')[0]
        if t not in ('无', '—', ''):
            cnt[t] += 1
print('code usage', sorted(cnt.items(), key=lambda x: -x[1]))
allsets = set(SURVEY + PANEL + CASE + COMP + PROC + QCA + LAB + FIELD + SURVEXP + QUASI +
              MIXED + MSF + NET + CONTENT + DISC + GT + SEMD + OLS + LOGIT + FE)
unc = [d for d in alls if d not in allsets]
print('mounted', sum(r[8] for r in M), 'covered', sum(DOCN[d] for d in alls) - sum(DOCN[d] for d in unc),
      'unattributed', [(d[:16], DOCN[d]) for d in unc])
