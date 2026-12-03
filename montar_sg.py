"""Singapura: taxas de referência (MAS, 2/5/10 anos, média de compra dos dealers) e leilões de SGS."""
import glob, io, pandas as pd
partes = []
for a in sorted(glob.glob('dados/sg/sgs_20*.csv')):
    L = open(a).read().splitlines(); i = [k for k, l in enumerate(L) if l.startswith(',,,')][0]
    d = pd.read_csv(io.StringIO('\n'.join(L[i + 1:])), header=None)
    d = d[pd.to_numeric(d[2], errors='coerce').notna()].copy(); d[0] = pd.to_numeric(d[0], errors='coerce').ffill(); d[1] = d[1].ffill()
    d['data'] = pd.to_datetime(d[0].astype(int).astype(str) + '-' + d[1] + '-' + d[2].astype(int).astype(str), format='%Y-%b-%d', errors='coerce')
    partes.append(d.dropna(subset=['data']).set_index('data')[[3, 4, 5]])
y = pd.concat(partes).apply(pd.to_numeric, errors='coerce'); y = y[~y.index.duplicated()].sort_index()
sg = pd.DataFrame({'nom_curto': y[3], 'nom_medio': y[4], 'nom_longo': y[5]}).dropna(how='all')
sg = sg[sg.index >= '2010-01-01']
L = open('dados/sg/leiloes.csv').read().splitlines(); i = [k for k, l in enumerate(L) if l.startswith('Issue Code')][0]
l = pd.read_csv(io.StringIO('\n'.join(L[i:])))
datas = set(pd.to_datetime(l['Auction Date'], dayfirst=True))
sg['leilao_nom'] = sg.index.isin(datas).astype(int)
# o MAS troca o título de referência no dia do leilão do mesmo prazo, o que cria um salto artificial na série;
# por isso, em cada vértice, só entram leilões de outros prazos
l['d'] = pd.to_datetime(l['Auction Date'], dayfirst=True)
for col, prazo in (('nom_curto', 2), ('nom_medio', 5), ('nom_longo', 10)):
    sg[f'leilao_nom_{col}'] = sg.index.isin(set(l.d[l['Term to Maturity at Auction'] != prazo])).astype(int)
sg.to_pickle('base_sg.pkl')
print(sg.index.min().date(), sg.index.max().date(), len(sg), 'leilões', sg.leilao_nom.sum(), 'de', len(datas))
