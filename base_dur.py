import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from duration import add_dur
from montar_base import eventos_tesouro

V = {'pre': {'curto': 1, 'medio': 2.5, 'longo': 5}, 'real': {'curto': 3, 'medio': 6, 'longo': 11}}

def interp_dur(t, prefixo, extra=True):
    out = {}
    for (d, fam), g in t.groupby(['data', 'fam']):
        g = g.dropna(subset=['dur', 'taxa']).sort_values('dur')
        g = g.groupby('dur', as_index=False).agg(taxa=('taxa', 'mean'), **({'disp': ('disp_bp', 'mean'), 'n': ('n_oper', 'sum')} if extra else {}))
        x = g.dur.values
        for nome, D in V[fam].items():
            ok = len(x) >= 2 and x.min() <= D <= x.max()
            k = f'{prefixo}_{fam}_{nome}'
            out.setdefault(d, {})[k] = np.interp(D, x, g.taxa.values) if ok else np.nan
            if extra:
                viz = g[(g.dur - D).abs() <= max(0.5, 0.25 * D)]
                out[d][k + '_disp_bp'] = viz.disp.median() if len(viz) else np.nan
                out[d][k + '_n_oper'] = viz.n.sum() if len(viz) else np.nan
    df = pd.DataFrame.from_dict(out, orient='index').sort_index(); df.index.name = 'data'
    return df

def td_taxas():
    td = pd.read_csv('td.csv', sep=';', decimal=',', encoding='latin-1')
    td.columns = ['tipo', 'venc', 'data', 'tc', 'tv', 'puc', 'puv', 'pub']
    mp = {'Tesouro Prefixado': 'LTN', 'Tesouro Prefixado com Juros Semestrais': 'NTN-F',
          'Tesouro IPCA+': 'IPCA+P', 'Tesouro IPCA+ com Juros Semestrais': 'NTN-B'}
    td['titulo'] = td.tipo.map(mp); td = td.dropna(subset=['titulo'])
    td['data'] = pd.to_datetime(td.data, dayfirst=True); td['venc'] = pd.to_datetime(td.venc, dayfirst=True)
    td = td[(td.venc > td.data) & (td.data >= '2005-01-01')]
    td['taxa'] = td[['tc', 'tv']].replace(0, np.nan).mean(axis=1)
    td['fam'] = np.where(td.titulo.isin(['LTN', 'NTN-F']), 'pre', 'real')
    return add_dur(td[['data', 'venc', 'titulo', 'taxa', 'fam']])

if __name__ == '__main__':
    sel = pd.read_pickle('selic_taxas_dur.pkl')
    s = interp_dur(sel, 'selic')
    s = s.shift(-1)          # Selic data pela liquidação (D+1): volta para a data do negócio
    td = interp_dur(td_taxas(), 'td', extra=False)
    ev = eventos_tesouro()
    b = s.join(td, how='outer').join(ev, how='left')
    for c in ev:
        if c != 'fracao_vendida':
            b[c] = b[c].fillna(0)
    b = b[b.index >= '2005-01-01']
    b.to_pickle('base_dur.pkl')
    print(b.shape)
    print(b.filter(regex='^(selic|td)_(pre|real)_(curto|medio|longo)$').notna().groupby(b.index.year >= 2010).mean().round(2).T.to_string())
