"""Espanha: taxas negociadas no secundário (Banco da Espanha, 3/5/10 anos) e leilões de bonos e obligaciones (Tesoro)."""
import csv, io, pandas as pd
L = open('dados/es/si_1_2.csv', encoding='latin-1').read().splitlines()
codes = next(csv.reader([L[0]]))[1:]
corpo = [l for l in L if l[:3].startswith('"') and l[1:3].strip().isdigit()]
d = pd.read_csv(io.StringIO('\n'.join(corpo)), header=None, na_values=['_'])
meses = {'ENE':'01','FEB':'02','MAR':'03','ABR':'04','MAY':'05','JUN':'06','JUL':'07','AGO':'08','SEP':'09','OCT':'10','NOV':'11','DIC':'12'}
d[0] = pd.to_datetime([f"{x[7:11]}-{meses[x[3:6]]}-{x[0:2]}" for x in d[0]])
d = d.set_index(0); d.columns = codes
es = pd.DataFrame({'nom_curto': d.DPUG0B1F0ZN, 'nom_medio': d.DPUG0B1F0ZO, 'nom_longo': d.DPUG0B1F0ZP}).apply(pd.to_numeric, errors='coerce')
es = es[es.index >= '2010-01-01'].dropna(how='all')
x = pd.ExcelFile('dados/es/subastas.xlsx'); datas = []
for s in x.sheet_names:
    ano = int(s.strip()); t = pd.read_excel(x, s, header=None, skiprows=8)
    t[0] = t[0].ffill()
    t = t[t[7].notna()]
    t = t[~t[7].astype(str).str.contains(r'\(s\)|€i|i-', regex=True)]     # sem sindicações e sem títulos de inflação
    for v in pd.to_datetime(t[0], errors='coerce').dropna().unique():
        v = pd.Timestamp(v)
        try: datas.append(pd.Timestamp(ano, v.month, v.day))
        except ValueError: pass
datas = set(datas)
es['leilao_nom'] = es.index.isin(datas).astype(int)
es.to_pickle('base_es.pkl')
print(es.index.min().date(), es.index.max().date(), 'leilões', es.leilao_nom.sum(), 'datas', len(datas))
print(pd.Series([d.dayofweek for d in datas]).value_counts().to_dict())
