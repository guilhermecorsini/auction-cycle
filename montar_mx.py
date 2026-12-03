"""México: rendimentos dos Bonos M e Udibonos de referência (vetor de preços do Banxico) e leilões semanais."""
import csv, io, numpy as np, pandas as pd
from scipy.optimize import brentq

def ler(arq):
    L = open(arq, encoding='latin-1').read().splitlines()
    i = [k for k, l in enumerate(L) if l.startswith('"Fecha"')][0]
    tit = next(csv.reader([[l for l in L if l.startswith('"T')][0]]))[1:]
    d = pd.read_csv(io.StringIO('\n'.join(L[i:])), na_values=['N/E'])
    d['Fecha'] = pd.to_datetime(d.Fecha, dayfirst=True); d = d.set_index('Fecha').apply(pd.to_numeric, errors='coerce')
    return d, dict(zip(d.columns, tit))

def taxa(preco_limpo, cupom, dias):
    """Rendimento anual (base 360, períodos de 182 dias) a partir do preço limpo por 100 de face."""
    if np.isnan(preco_limpo) or np.isnan(cupom) or np.isnan(dias) or dias <= 0: return np.nan
    N = int(np.ceil(dias / 182)); d = dias - (N - 1) * 182
    C = 100 * cupom / 100 * 182 / 360
    sujo = preco_limpo + C * (182 - d) / 182
    f = lambda r: sum(C / (1 + r * 182 / 36000) ** (d / 182 + k) for k in range(N)) + 100 / (1 + r * 182 / 36000) ** (d / 182 + N - 1) - sujo
    try: return brentq(f, -5, 60)
    except ValueError: return np.nan

v, _ = ler('dados/mx/vetor.csv')
udi, _ = ler('dados/mx/udi.csv'); udi = udi['SP68257']
series = {  # nome: (plazo, preço limpo, cupom, é udibono)
    'nom_curto': ('SF45428', 'SF45450', 'SF45476', False),   # Bonos 3 a 5 anos
    'nom_medio': ('SF45430', 'SF45454', 'SF45478', False),   # Bonos 7 a 10 anos
    'nom_longo': ('SF60720', 'SF60721', 'SF60723', False),   # Bonos 20 a 30 anos
    'real_curto': ('SF61784', 'SF61785', 'SF61787', True),   # Udibonos 3 anos
    'real_medio': ('SF45432', 'SF45458', 'SF45480', True),   # Udibonos 10 anos
    'real_longo': ('SF50762', 'SF50767', 'SF50764', True),   # Udibonos 30 anos
}
mx = pd.DataFrame(index=v.index)
for nome, (p, pl, c, ud) in series.items():
    preco = v[pl] / udi.reindex(v.index) if ud else v[pl]
    y = pd.Series([taxa(a, b, x) for a, b, x in zip(preco, v[c], v[p])], index=v.index)
    troca = v[p].diff() > 5                      # mudança do título de referência: a variação desse dia é descartada
    dy = y.diff().where(~troca)
    mx[nome] = dy.fillna(0).cumsum().where(y.notna())
mx = mx[mx.index >= '2010-01-01'].dropna(how='all')

s, tit = ler('dados/mx/subastas.csv')
mont = {c: t for c, t in tit.items() if 'onto asig' in t}
nom = [c for c, t in mont.items() if 'asa fija' in t]
rea = [c for c, t in mont.items() if 'Udibono' in t]
dn = s.index[(s[nom].fillna(0) > 0).any(axis=1)]; dr = s.index[(s[rea].fillna(0) > 0).any(axis=1)]
# o Banxico data os resultados pela liquidação (quinta-feira); o leilão é 2 dias úteis antes (terça-feira)
idx = mx.index
def leilao(datas):
    pos = idx.searchsorted(datas)
    return set(idx[[p - 2 for p in pos if 2 <= p < len(idx) and idx[p] == d] if False else [p - 2 for p, d in zip(pos, datas) if 2 <= p < len(idx) and idx[p] == d]])
mx['leilao_nom'] = idx.isin(leilao(dn)).astype(int); mx['leilao_real'] = idx.isin(leilao(dr)).astype(int)
mx.to_pickle('base_mx.pkl')
print(mx.index.min().date(), mx.index.max().date(), 'nominais', mx.leilao_nom.sum(), 'reais', mx.leilao_real.sum())
print(mx.notna().sum())
print(mx.diff().abs().describe().round(3))
