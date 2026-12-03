"""Monta as bases diárias de EUA e Reino Unido: curvas em 3 vértices e marcadores de leilão."""
import glob, re
import numpy as np, pandas as pd

INI = '2010-01-01'

# ---------- EUA ----------
nom = pd.read_csv('dados/gsw_nom.csv', skiprows=9, parse_dates=['Date']).set_index('Date')
rea = pd.read_csv('dados/gsw_real.csv', skiprows=18, parse_dates=['Date']).set_index('Date')
us = pd.DataFrame({'nom_curto': nom.SVENY02, 'nom_medio': nom.SVENY05, 'nom_longo': nom.SVENY10,
                   'real_curto': rea.TIPSY05, 'real_medio': rea.TIPSY10, 'real_longo': rea.TIPSY20})
us = us.dropna(how='all')
us = us[us.index >= INI]

L = pd.read_pickle('dados/us_leiloes.pkl')
L = L[L.security_type.isin(['Note', 'Bond'])].copy()
L['auction_date'] = pd.to_datetime(L.auction_date)
L['offering_amt'] = pd.to_numeric(L.offering_amt, errors='coerce')
frn = L.floating_rate.eq('Yes')
tips = L.inflation_index_security.eq('Yes')
dias_nom = set(L[~frn & ~tips].auction_date)
dias_tips = set(L[tips].auction_date)
us['leilao_nom'] = us.index.isin(dias_nom).astype(int)
us['leilao_real'] = us.index.isin(dias_tips).astype(int)
us['vol_real'] = L[tips].groupby('auction_date').offering_amt.sum().reindex(us.index).fillna(0) / 1e9
us.to_pickle('base_eua.pkl')

# ---------- Reino Unido ----------
def boe(tipo):
    arqs = [a for a in sorted(glob.glob(f'dados/boe/glc{tipo}ddata/*.xlsx')) if int(re.search(r'_(\d{4})', a).group(1)) >= 2005] + \
           glob.glob(f'dados/boe/latest-yield-curve-data/GLC {tipo.capitalize()} daily data current month.xlsx')
    partes = []
    for a in arqs:
        d = pd.read_excel(a, '4. spot curve', header=None)
        mat = d.iloc[3, 1:].astype(float).values
        corpo = d.iloc[5:].copy()
        corpo = corpo[pd.to_datetime(corpo[0], errors='coerce').notna()]
        idx = pd.to_datetime(corpo[0])
        partes.append(pd.DataFrame(corpo.iloc[:, 1:].astype(float).values, index=idx, columns=mat))
    x = pd.concat(partes)
    return x[~x.index.duplicated(keep='last')].sort_index()

n, r = boe('nominal'), boe('real')
uk = pd.DataFrame({'nom_curto': n[2.0], 'nom_medio': n[5.0], 'nom_longo': n[10.0],
                   'real_curto': r[5.0], 'real_medio': r[10.0], 'real_longo': r[20.0]}).dropna(how='all')
uk = uk[uk.index >= INI]

g = pd.read_excel('dados/dmo_leiloes.xls', header=None, skiprows=5)
g = g[pd.to_datetime(g[0], errors='coerce').notna()].copy()
g['data'] = pd.to_datetime(g[0]); g['nome'] = g[1].astype(str)
g['ligado'] = g.nome.str.contains('Index', case=False)
dias_nom_uk = set(g[~g.ligado].data); dias_real_uk = set(g[g.ligado].data)
uk['leilao_nom'] = uk.index.isin(dias_nom_uk).astype(int)
uk['leilao_real'] = uk.index.isin(dias_real_uk).astype(int)
uk.to_pickle('base_uk.pkl')

for nome, b in (('EUA', us), ('Reino Unido', uk)):
    print(nome, b.index.min().date(), b.index.max().date(), len(b), 'dias;',
          'leilões nominais', b.leilao_nom.sum(), '| reais', b.leilao_real.sum())
    print(b[[c for c in b.columns if c.startswith(('nom', 'real'))]].describe().loc[['count', 'mean', 'min', 'max']].round(2).to_string())
