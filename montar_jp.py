"""Japão: taxas de referência do Ministério das Finanças (2, 5, 10 anos) e leilões de títulos prefixados."""
import pandas as pd
y = pd.read_csv('dados/jp/jgbcm_all.csv', skiprows=1, na_values=['-'])
y['Date'] = pd.to_datetime(y.Date, format='%Y/%m/%d', errors='coerce'); y = y.dropna(subset=['Date']).set_index('Date')
jp = pd.DataFrame({'nom_curto': y['2Y'], 'nom_medio': y['5Y'], 'nom_longo': y['10Y']}).apply(pd.to_numeric, errors='coerce')
jp = jp[jp.index >= '2010-01-01'].dropna(how='all')
x = pd.ExcelFile('dados/jp/jgb_auc.xls'); datas = set()
for s in ['40年債', '30年債', '20年債', '10年債', 'GX10年債', '5年債', 'GX5年債', '2年債']:
    d = pd.read_excel(x, s, header=None, skiprows=5)
    datas |= set(pd.to_datetime(d[1], errors='coerce').dropna())
jp['leilao_nom'] = jp.index.isin(datas).astype(int)
jp.to_pickle('base_jp.pkl')
print(jp.index.min().date(), jp.index.max().date(), 'leilões', jp.leilao_nom.sum())
