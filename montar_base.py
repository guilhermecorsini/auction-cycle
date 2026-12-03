"""Funções auxiliares: limpeza das taxas do Selic e eventos oficiais do Tesouro."""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')

VERT = {'pre': [2, 7], 'real': [2, 3, 7, 15]}


def limpar(t):
    t = t[(t.anos >= 0.25) & t.taxa.between(-5, 60)].copy()
    t['fam'] = np.where(t.titulo == 'NTN-B', 'real', 'pre')
    t['disp_bp'] = (t.taxa_max - t.taxa_min) * 100
    t.loc[~t.disp_bp.between(0, 300), 'disp_bp'] = np.nan
    keep = []
    for (_, _), g in t.groupby(['data', 'fam']):
        g = g.sort_values('anos')
        med = g.taxa.rolling(5, center=True, min_periods=1).median()
        keep.append(g[(g.taxa - med).abs() <= 0.5])
    return pd.concat(keep)


def vertices(t):
    out = {}
    for (d, fam), g in t.groupby(['data', 'fam']):
        g = g.groupby('anos', as_index=False).agg(taxa=('taxa', 'mean'), disp=('disp_bp', 'mean'), n=('n_oper', 'sum')).sort_values('anos')
        x = g.anos.values
        for p in VERT[fam]:
            ok = len(x) >= 2 and x.min() <= p <= x.max()
            out.setdefault(d, {})[f'selic_{fam}_{p}a'] = np.interp(p, x, g.taxa.values) if ok else np.nan
            viz = g[(g.anos - p).abs() <= 1.5]
            out[d][f'selic_{fam}_{p}a_disp_bp'] = viz.disp.median() if len(viz) else np.nan
            out[d][f'selic_{fam}_{p}a_n_oper'] = viz.n.sum() if len(viz) else np.nan
    df = pd.DataFrame.from_dict(out, orient='index').sort_index(); df.index.name = 'data'
    return df


def eventos_tesouro():
    h = pd.read_pickle('raw_leiloes_tesouro.pkl')
    h['volta'] = h.volta.astype(str)
    h = h[~h.volta.str.startswith('2')]          # só 1ª rodada
    for c in ['oferta', 'venda', 'fin']:
        h[c] = pd.to_numeric(h[c], errors='coerce').fillna(0)
    h['data'] = h.data.dt.normalize()
    pre = h.titulo.isin(['LTN', 'NTN-F']); tipo = h.tipo
    regras = {
        'leilao_prefixado': (tipo == 'Venda') & pre,
        'leilao_ntnb': (tipo == 'Venda') & (h.titulo == 'NTN-B'),
        'leilao_lft': (tipo == 'Venda') & (h.titulo == 'LFT'),
        'leilao_outros': (tipo == 'Venda') & ~h.titulo.isin(['LTN', 'NTN-F', 'NTN-B', 'LFT']),
        'leilao_extra_venda': tipo == 'Extra Venda',
        'leilao_extra_compra': tipo == 'Extra Compra',
        'leilao_compra': tipo == 'Compra',
        'leilao_troca': tipo == 'Troca',
    }
    idx = pd.DatetimeIndex(sorted(h.data.unique()), name='data')
    ev = pd.DataFrame(index=idx)
    for n, m in regras.items():
        ev[n] = idx.isin(h.loc[m, 'data']).astype(int)
        ev['vol_' + n[7:] + '_rs_bi'] = h[m].groupby('data').fin.sum().reindex(idx).fillna(0) / 1e9
    v = h[tipo == 'Venda'].groupby('data')[['oferta', 'venda']].sum()
    ev['fracao_vendida'] = (v.venda / v.oferta).reindex(idx)
    ev['leilao_venda_sem_aceite'] = idx.isin(v[(v.oferta > 0) & (v.venda == 0)].index).astype(int)
    flags = list(regras)
    ev['leilao_qualquer'] = (ev[flags].sum(axis=1) > 0).astype(int)
    return ev


