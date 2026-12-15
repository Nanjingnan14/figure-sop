# -*- coding: utf-8 -*-
"""给每个图码配一个模板，重写 CSV 的模板列与 MD 主矩阵块。"""
import csv, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = os.path.join(BASE, '02-方法图表对应.csv')
MP = os.path.join(BASE, '02-模板解析', '02-方法对应矩阵.md')

T = {
    '横断面调查': '无|无', '面板数据设计': '无', '队列研究': '无|无',
    '单案例与多案例研究': 'T01|无', '比较研究（最相似／最不同体系）': 'T07|无',
    '过程追踪': 'T01|T11', 'QCA（csQCA 与 fsQCA）': '—',
    '实验室实验': '无|无', '田野实验': '无|无', '调查实验与情境实验（vignette）': '无|无',
    '自然实验与准实验': '无|无', '混合方法（解释性／探索性序列）': '无|无',
    '德尔菲法': '无', '行动研究': 'T10', '多源流框架与间断平衡理论': 'T11',
    '倡议联盟框架（ACF）': 'T01', '制度分析与发展框架（IAD）': 'T02',
    '社会建构与政策设计框架': 'T13',
    '描述统计与交叉表': '无|无', 'OLS 回归': '无|无', 'Logit／Probit 回归': '无',
    '多层线性模型与混合效应模型': '无', '固定效应与随机效应': '无',
    '工具变量（IV／2SLS）': '—', '双重差分与合成控制': '无|无', '断点回归（RDD）': '无',
    '倾向值匹配（PSM）': '无', '生存分析': '无',
    '结构方程模型与因子分析、LCA／LPA': 'T01|无', '社会网络分析': '无', 'Meta 分析': '无|无',
    '内容分析': '无', '政策文本量化（主题模型与词嵌入、词典法）': '无|无',
    '话语分析、框架分析与叙事分析': '无|T07', '扎根理论与主题分析（三级编码）': 'T01|无',
    'QCA 布尔最小化': '—',
}

rows = list(csv.DictReader(open(CP, encoding='utf-8-sig')))
for r in rows:
    r['必出图模板'] = T[r['方法']]
    assert len(r['必出图模板'].split('|')) == len(r['必出图码'].split('|')), r['方法']

with open(CP, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['方法', '方法组', '必出图码', '必出图模板', '必出表码', '必出表模板', '工具', '判定', '本批实例数', '依据'])
    w.writeheader()
    w.writerows(rows)

def esc(s):
    return s.replace('|', '｜')

lines = []
for r in rows:
    codes = r['必出图码'].split('|')
    tpls = r['必出图模板'].split('|')
    if codes == ['无']:
        fig = '无'
    else:
        fig = '｜'.join(f'{c}（{t}）' for c, t in zip(codes, tpls))
    lines.append('| ' + ' | '.join([
        r['方法'], esc(fig), esc(r['必出表码'] + '（' + r['必出表模板'] + '）'),
        esc(r['工具']), r['判定'], r['本批实例数'], esc(r['依据'])]) + ' |')
block = '\n'.join(lines)

md = open(MP, encoding='utf-8').read()
head = md.split('| 方法 | 必出图（码＋模板）')[0]
tail = md.split('## 三、通用件清单')[1]
new = head + '| 方法 | 必出图（码＋模板） | 必出表（码＋模板） | 工具 | 专用或通用 | 本批实例数 | 依据 |\n|---|---|---|---|---|---|---|\n' + block + '\n\n## 三、通用件清单' + tail
open(MP, 'w', encoding='utf-8').write(new)
print('rows', len(lines), 'md chars', len(new))
