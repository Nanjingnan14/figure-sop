# -*- coding: utf-8 -*-
"""合并图码与表码，输出 457 行明细 CSV，并打印统计。"""
import pandas as pd

df = pd.read_csv('01-文献图库/图目.csv', encoding='utf-8-sig')
use = df[df['是否可用'] == 'yes'].copy().reset_index(drop=True)

figs = use[use['类型'] == '图'].reset_index(drop=True)
rows = []
for k, line in enumerate(open('_work/fig_codes.txt', encoding='utf-8')):
    p = line.rstrip('\n').split('|')
    assert len(p) == 7, (k, p)
    i = int(p[0])
    rows.append({'id': figs.iloc[i]['id'], '语种': figs.iloc[i]['语种'], '类型': '图',
                 '主类码': p[1], '功能码': p[2], '用途': p[3], '可参数化': p[4],
                 '对应模板': p[5], '备注': p[6]})
figdf = pd.DataFrame(rows)
print('figs', len(figdf))

t = pd.read_csv('_work/table_codes.csv', encoding='utf-8-sig')
t['主类码'] = t['B']
t['功能码'] = t['B']
t['对应模板'] = '无'
t['类型'] = '表'
tadf = t[['id', '语种', '类型', '主类码', '功能码', '用途', '可参数化', '对应模板', '备注']]

out = pd.concat([figdf, tadf], ignore_index=True)
# 备注列清理：NA
out['备注'] = out['备注'].fillna('').astype(str).str.replace('nan', '')
out.to_csv('02-模板解析/01-图表分类明细.csv', index=False, encoding='utf-8-sig')
print('total', len(out))
print(out.groupby(['类型', '语种']).size())
print('\nL 码:')
print(out[out['类型'] == '图'].groupby(['主类码', '语种']).size().unstack(fill_value=0))
print('\nP 码:')
print(out[(out['类型'] == '图') & out['功能码'].str.startswith('P')].groupby(['功能码', '语种']).size().unstack(fill_value=0))
print('\nB 码:')
print(out[out['类型'] == '表'].groupby(['主类码', '语种']).size().unstack(fill_value=0))
print('\n待核:', (out['功能码'] == '待核').sum())
print(out[out['功能码'] == '待核'][['id', '语种']].to_string())
