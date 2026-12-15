# -*- coding: utf-8 -*-
"""按题注正则 + 量测字段给 342 件表分 B 类，输出待复核清单。"""
import re, pandas as pd

df = pd.read_csv('01-文献图库/图目.csv', encoding='utf-8-sig')
d = df[(df['是否可用'] == 'yes') & (df['类型'] == '表')].copy().reset_index(drop=True)

RULES = [
    ('B9',  r'qca|定性比较|真值表|组态|必要条件|充分条件|一致性|覆盖度|truth table'),
    ('B10', r'稳健|异质|robust|heterogen|subsample|分样本|安慰剂|placebo'),
    ('B3',  r'相关|correlat|spearman|pearson'),
    ('B13', r'量表|题项|scale|questionnaire|survey question|items|instrument|问卷|訪問問題'),
    ('B7',  r'编码|coding|政策文本|文本分析|framework for analysing|内容分析|codebook|编码表'),
    ('B11', r'访谈|焦点小组|interview|focus group|資料清單|受訪者名'),
    ('B5',  r'样本|抽样|数据来源|sample|data source|招募|问卷发放|抽样框'),
    ('B6',  r'清单|list of|试点城市|jurisdiction|facilities|institutions|案例|城市|country of origin'),
    ('B8',  r'比较|comparison|制度要素|policy mix|国别|七地|六国|国家|regime|政策模式'),
    ('B4',  r'变量|variable|定义|definition|测量|measurement|操作化|指标'),
    ('B12', r'阶段|timeline|schedule|演进|时间|年表|年份'),
    ('B2',  r'回归|regress|logit|probit|模型|model|系数|coefficient|odd ratio|odds ratio|anova|方差分析|t 检验|t-test|检验|估计|did|ddd|断点|roc|spline|association|difference|effect|影響'),
    ('B1',  r'描述|descriptive|characteristics|demographic|sociodemographic|baseline|分布|统计|mean|基本情况|背景|状况|概況|收支|收入|支出|socio'),
]

def cls(cap):
    t = str(cap).lower()
    for code, pat in RULES:
        if re.search(pat, t):
            return code
    return 'B14'

d['码'] = d['题注'].apply(cls)
d['句'] = d['题注'].astype(str).str.slice(0, 60).str.replace('\n', ' ')
out = d[['id', '语种', '码', '字数', '句']]
out.to_csv('_work/table_review.csv', index=False, encoding='utf-8-sig')
print(d['码'].value_counts().sort_index())
print(len(d))
