import glob, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from base_dur import V

def curvas():
    C = {'PRE': {}, 'DIC': {}}
    for f in sorted(glob.glob('b3/*.txt')):
        d = pd.Timestamp(f[-12:-4])
        for code in C:
            du, tx = [], []
            for l in open(f):
                if l[21:26].strip() == code:
                    du.append(int(l[46:51])); s = -1 if l[51] == '-' else 1
                    tx.append(s * int(l[52:66]) / 1e7)
            if du:
                o = np.argsort(du); C[code][d] = (np.array(du)[o], np.array(tx)[o])
    return C

if __name__ == '__main__':
    C = curvas(); pd.to_pickle(C, 'curvas_b3.pkl')
    t = pd.read_pickle('selic_taxas_dur.pkl')
    # Selic data pela liquidação: data do negócio = dia útil anterior
    idx = pd.read_pickle('base_dur.pkl').index
    prev = pd.Series(idx[:-1], index=idx[1:])
    t['data_neg'] = t.data.map(prev)
    t = t.dropna(subset=['data_neg', 'dur'])
    def di(row):
        c = C['PRE' if row.fam == 'pre' else 'DIC'].get(row.data_neg)
        if c is None: return np.nan
        du = row.dur * 252
        return np.interp(du, c[0], c[1]) if c[0][0] <= du <= c[0][-1] else np.nan
    t['di'] = [di(r) for r in t[['fam', 'data_neg', 'dur']].itertuples()]
    t['spread_bp'] = (t.taxa - t.di) * 100
    t = t[t.spread_bp.abs() < 300]
    out = {}
    for (d, fam), g in t.groupby(['data_neg', 'fam']):
        g = g.groupby('dur', as_index=False).spread_bp.mean().sort_values('dur')
        x = g.dur.values
        for n, D in V[fam].items():
            out.setdefault(d, {})[f'spread_{fam}_{n}_bp'] = np.interp(D, x, g.spread_bp.values) if len(x) >= 2 and x.min() <= D <= x.max() else np.nan
    sp = pd.DataFrame.from_dict(out, orient='index').sort_index(); sp.index.name = 'data'
    # curva DI pura nos mesmos vértices (fechamento do dia)
    dd = {}
    for code, fam in (('PRE', 'pre'), ('DIC', 'real')):
        for d, (du, tx) in C[code].items():
            for n, D in V[fam].items():
                dd.setdefault(d, {})[f'di_{fam}_{n}'] = np.interp(D * 252, du, tx)
    dip = pd.DataFrame.from_dict(dd, orient='index').sort_index(); dip.index.name = 'data'
    b = pd.read_pickle('base_dur.pkl').join(dip).join(sp)
    b.to_pickle('base_dur_di.pkl')
    print(b.filter(regex='^(di|spread)_').describe().T[['count', 'mean', 'std', 'min', 'max']].round(2))
