"""Estudo de evento em torno dos leilões, nos dezesseis segmentos e três vencimentos.

Antes: soma das variações diárias dos dias -(k-1) a 0; depois: dos dias +1 a +k; ambas
descontada a variação diária média do período. O artigo usa k = 2 no vencimento intermediário.
Saídas: resultados/resultados_ciclo.csv (tudo) e resultados/tabela3.csv (tabela do artigo).
"""
import os
import numpy as np, pandas as pd

def estat(a):
    a = a[~np.isnan(a)]
    if len(a) < 5: return np.nan, np.nan, len(a)
    return a.mean(), a.mean() / (a.std(ddof=1) / np.sqrt(len(a))), len(a)

def janelas(b, s, ev, drift, k):
    pos = {d: i for i, d in enumerate(b.index)}
    pre, dep = [], []
    for d in ev:
        i = pos[d]
        if i - k < 1 or i + k >= len(b): continue
        v = s.iloc[i - k + 1:i + 1].values - drift
        w = s.iloc[i + 1:i + k + 1].values - drift
        pre.append(v.sum() if not np.isnan(v).any() else np.nan)
        dep.append(w.sum() if not np.isnan(w).any() else np.nan)
    return np.array(pre, float), np.array(dep, float)

def rodar(b, col, flag, k, regime=False, placebo=False):
    if f'{flag}_{col}' in b: flag = f'{flag}_{col}'   # Singapura: leilões de outros vencimentos
    x = b[col] * 100; s = x.diff()
    ev = list(b.index[b[flag] == 1])
    if placebo:   # dias sem leilão a 3 dias úteis ou menos, nos dias da semana dos leilões
        marc = b[flag].rolling(7, center=True, min_periods=1).max()
        dows = pd.Series([d.dayofweek for d in ev]).value_counts(normalize=True)
        ev = list(b.index[(marc == 0) & b.index.dayofweek.isin(dows.index[dows > 0.1])])
    if regime:    # taxas subindo: terço superior da variação nas 4 semanas até 3 dias antes
        tend = x.shift(3) - x.shift(23); reg = tend > tend.quantile(2 / 3)
        ev = [d for d in ev if reg.get(d, False)]; drift = s[reg].mean()
    else:
        drift = s.mean()
    return janelas(b, s, ev, drift, k)

bases = []
br = '../brasil/base_dur_di.pkl'
if os.path.exists(br):
    b = pd.read_pickle(br); b = b[b.index >= '2010-01-01']
    m = {f'di_{t}_{v}': f'{"nom" if t == "pre" else "real"}_{v}' for t in ('pre', 'real') for v in ('curto', 'medio', 'longo')}
    b = b.rename(columns=m).rename(columns={'leilao_prefixado': 'leilao_nom', 'leilao_ntnb': 'leilao_real'})
    bases.append(('Brasil', b))
else:
    print('Aviso: rode antes ../brasil/rodar_tudo.sh para incluir o Brasil.')
for pais, arq in (('EUA', 'base_eua.pkl'), ('Reino Unido', 'base_uk.pkl'), ('Alemanha', 'base_de.pkl'), ('Canadá', 'base_ca.pkl'),
                  ('México', 'base_mx.pkl'), ('Japão', 'base_jp.pkl'), ('Espanha', 'base_es.pkl'), ('Singapura', 'base_sg.pkl'), ('África do Sul', 'base_za.pkl')):
    bases.append((pais, pd.read_pickle(arq)))

linhas = []
for pais, b in bases:
    for tipo, flag in (('prefixado', 'leilao_nom'), ('inflação', 'leilao_real')):
        if flag not in b: continue
        pref = 'nom' if tipo == 'prefixado' else 'real'
        for v in ('curto', 'medio', 'longo'):
            col = f'{pref}_{v}'
            if col not in b: continue
            for k in (1, 2, 3):
                for corte, kw in (('todos', {}), ('taxas subindo', {'regime': True}), ('placebo', {'placebo': True})):
                    a, c = rodar(b, col, flag, k, **kw)
                    ma, ta, na = estat(a); mc, tc, _ = estat(c)
                    linhas.append(dict(pais=pais, tipo=tipo, vencimento=v, k=k, corte=corte, n=na,
                                       antes=ma, t_antes=ta, depois=mc, t_depois=tc))
r = pd.DataFrame(linhas)
os.makedirs('../resultados', exist_ok=True)
r.round(4).to_csv('../resultados/resultados_ciclo.csv', index=False)

# Tabela 3 do artigo: vencimento intermediário, dois dias antes e dois depois, todos os leilões
t = r[(r.vencimento == 'medio') & (r.k == 2) & (r.corte == 'todos')].drop(columns=['vencimento', 'k', 'corte'])
t.round(2).to_csv('../resultados/tabela3.csv', index=False)
pd.set_option('display.width', 200)
print(t.round(1).to_string(index=False))
