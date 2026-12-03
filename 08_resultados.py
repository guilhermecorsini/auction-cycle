"""Brasil: ciclo das NTN-B e dos prefixados (dois dias antes e dois depois) e custo por ponto-base.
A Tabela 3 do artigo, com os dez países, sai de ../paises/ciclo.py, que usa a base montada aqui."""
import numpy as np, pandas as pd
from duration import dur
b = pd.read_pickle('base_dur_di.pkl'); b = b[b.index >= '2010-01-01']
pos = {d: i for i, d in enumerate(b.index)}
f = lambda a: (np.nanmean(a), np.nanmean(a) / (np.nanstd(a) / np.sqrt(np.sum(~np.isnan(a)))))

def janelas(s, ev, drift):
    """Variação acumulada nos dias -1 e 0 e nos dias +1 e +2, descontada a variação diária média."""
    pre, dep = [], []
    for d in ev:
        i = pos[d]
        if i - 2 < 1 or i + 2 >= len(b): continue
        v = [s.iloc[i + j] - drift for j in (-1, 0)]; w = [s.iloc[i + j] - drift for j in (1, 2)]
        pre.append(np.sum(v) if not np.any(np.isnan(v)) else np.nan); dep.append(np.sum(w) if not np.any(np.isnan(w)) else np.nan)
    return np.array(pre, float), np.array(dep, float)

def todos(col, flag):
    s = b[col].diff() * 100; ev = b.index[b[flag] == 1]
    return janelas(s, ev, s.mean())

def subindo(col, flag):
    x = b[col] * 100; s = x.diff()
    tend = x.shift(3) - x.shift(23)                     # 4 semanas terminando 3 dias antes
    reg = tend > tend.quantile(2 / 3)
    ev = [d for d in b.index[b[flag] == 1] if reg.get(d, False)]
    return janelas(s, ev, s[reg].mean())

linhas = []
for fonte, nome in (('selic', 'NTN-B (Selic)'), ('di', 'DI x IPCA')):
    for v, rot in (('curto', 'short'), ('medio', 'medium'), ('longo', 'long')):
        col = f'{fonte}_real_{v}'
        a, c = todos(col, 'leilao_ntnb'); r1, r2 = subindo(col, 'leilao_ntnb')
        linhas.append([f'{nome}, {rot}', *f(a), *f(c), *f(r1), *f(r2)])
t = pd.DataFrame(linhas, columns=['serie', 'todos_antes', 't', 'todos_depois', 't ', 'subindo_antes', 't  ', 'subindo_depois', 't   '])
print('Tabela: ciclo em torno dos leilões regulares de NTN-B, 2010-2026 (pb; t ao lado)')
print(t.round(1).to_string(index=False))
print('Leilões de NTN-B:', int(b.leilao_ntnb.sum()))

print('\nPrefixados (LTN/NTN-F): todos os leilões')
for fonte in ('selic', 'di'):
    for v in ('curto', 'medio', 'longo'):
        a, c = todos(f'{fonte}_pre_{v}', 'leilao_prefixado')
        print(f'  {fonte:5s} {v:5s} antes {f(a)[0]:5.1f} (t={f(a)[1]:4.1f})  depois {f(c)[0]:5.1f} (t={f(c)[1]:4.1f})')

h = pd.read_pickle('raw_leiloes_tesouro.pkl')
h = h[(h.tipo == 'Venda') & (h.titulo == 'NTN-B') & ~h.volta.astype(str).str.startswith('2')].copy()
for c in ['fin', 'tx_media']: h[c] = pd.to_numeric(h[c], errors='coerce')
h['venc'] = pd.to_datetime(h.venc); h = h[(h.fin > 0) & (h.data >= '2023-01-01') & (h.data < '2026-01-01')]
h['tx'] = np.where(h.tx_media < 1, h.tx_media * 100, h.tx_media)
h['D'] = [dur('NTN-B', v, d, x) for v, d, x in zip(h.venc, h.data, h.tx)]
g = h.groupby(h.data.dt.year).apply(lambda x: pd.Series({'fin': x.fin.sum() / 1e9, 'D': np.average(x.D, weights=x.fin), 'dv01': (x.fin * x.D).sum() * 1e-4 / 1e6}))
m = g.mean()
print(f'\nVendas regulares de NTN-B 2023-2025: R$ {m.fin:.0f} bi/ano, duration média {m.D:.1f}; custo por pb R$ {m.dv01:.0f} mi/ano; 2 a 4 pb = R$ {2*m.dv01/1e3:.1f} a {4*m.dv01/1e3:.1f} bi/ano')
