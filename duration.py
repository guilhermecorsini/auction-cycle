import numpy as np, pandas as pd
from curva_selic import fluxo, CAL

def dur(titulo, venc, data, taxa):
    """Duration de Macaulay em anos (base 252), convenção ANBIMA."""
    y = taxa / 100
    if titulo in ('LTN', 'IPCA+P'):   # zero cupom
        return CAL.bizdays(data, venc) / 252
    du, cf = fluxo(venc, data, 'F' if titulo == 'NTN-F' else 'B')
    pvs = cf / (1 + y) ** (du / 252)
    return float(np.sum(pvs * du / 252) / np.sum(pvs))

def add_dur(t, col_titulo='titulo', col_taxa='taxa'):
    cache = {}
    out = np.empty(len(t))
    for i, r in enumerate(t[[col_titulo, 'venc', 'data', col_taxa]].itertuples(index=False)):
        if np.isnan(r[3]):
            out[i] = np.nan; continue
        k = (r[0], r[1], r[2], round(r[3], 2))
        if k not in cache:
            cache[k] = dur(*r)
        out[i] = cache[k]
    t = t.copy(); t['dur'] = out
    return t
