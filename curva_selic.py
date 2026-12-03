"""Taxas de mercado por título a partir das negociações definitivas no Selic (Banco Central).
LTN: taxa já vem no arquivo. NTN-F e NTN-B: taxa calculada a partir do PU (convenção ANBIMA, base 252).
VNA da NTN-B: inferido diariamente do Tesouro Direto (PU / cotação na taxa do próprio TD)."""
import numpy as np, pandas as pd
from scipy.optimize import brentq
from bizdays import Calendar

CAL = Calendar.load(name='ANBIMA')
CUPOM_F = 1000 * (1.10 ** 0.5 - 1)
CUPOM_B = 100 * (1.06 ** 0.5 - 1)


def datas_cupom(venc, inicio, meses):
    d = []
    x = pd.Timestamp(venc)
    while x > inicio:
        d.append(x)
        x = x - pd.DateOffset(months=6)
    return sorted(d)


def fluxo(venc, data, tipo):
    ds = datas_cupom(venc, data, 6)
    du = np.array(CAL.bizdays([data] * len(ds), [CAL.following(x) for x in ds]), float)
    if tipo == 'F':
        cf = np.full(len(ds), CUPOM_F); cf[-1] += 1000
    else:
        cf = np.full(len(ds), CUPOM_B); cf[-1] += 100
    return du, cf


def pv(y, du, cf):
    return float(np.sum(cf / (1 + y) ** (du / 252)))


def taxa(pu, du, cf):
    try:
        return brentq(lambda y: pv(y, du, cf) - pu, -0.5, 3.0) * 100
    except ValueError:
        return np.nan


def vna_td(td_path):
    td = pd.read_csv(td_path, sep=';', decimal=',', encoding='latin-1')
    td.columns = ['tipo', 'venc', 'data', 'tc', 'tv', 'puc', 'puv', 'pub']
    td = td[td.tipo.str.startswith('Tesouro IPCA+ com Juros')].copy()
    td['data'] = pd.to_datetime(td.data, dayfirst=True); td['venc'] = pd.to_datetime(td.venc, dayfirst=True)
    td = td[(td.puv > 0) & (td.tv > 0)]
    # uma estimativa por dia: título mais curto (menor sensibilidade a erro de taxa)
    td = td.sort_values(['data', 'venc']).groupby('data').head(2)
    out = []
    for r in td.itertuples():
        du, cf = fluxo(r.venc, r.data, 'B')
        cot = pv(r.tv / 100, du, cf)  # PU de venda do TD corresponde à taxa de venda
        out.append((r.data, r.puv / cot * 100))
    v = pd.DataFrame(out, columns=['data', 'vna']).groupby('data').vna.median()
    return v


def montar(selic_pkl, td_path):
    s = pd.read_pickle(selic_pkl)
    s = s[s.SIGLA.isin(['LTN', 'NTN-F', 'NTN-B'])].copy()
    s = s.rename(columns={'DATA MOV': 'data', 'VENCIMENTO': 'venc', 'NUM DE OPER': 'n_oper'})
    s = s[(s.n_oper >= 3) & (s.venc > s.data)]
    vna = vna_td(td_path)
    rows = []
    for r in s.itertuples():
        sig = r.SIGLA
        if sig == 'LTN':
            du = CAL.bizdays(r.data, r.venc)
            f = lambda pu: (1000 / pu) ** (252 / du) * 100 - 100 if pu and pu > 0 else np.nan
            tmed = r._16 if not np.isnan(r._16) else f(r._11)
            tmin, tmax = f(r._12), f(r._10)   # PU máximo -> taxa mínima
        else:
            tp = 'F' if sig == 'NTN-F' else 'B'
            du, cf = fluxo(r.venc, r.data, tp)
            if tp == 'B':
                v = vna.get(r.data, np.nan)
                if np.isnan(v):
                    continue
                conv = lambda pu: pu / v * 100
            else:
                conv = lambda pu: pu
            tmed = taxa(conv(r._11), du, cf)
            tmin, tmax = taxa(conv(r._12), du, cf), taxa(conv(r._10), du, cf)
        rows.append((r.data, sig, r.venc, r.n_oper, tmed, tmin, tmax))
    t = pd.DataFrame(rows, columns=['data', 'titulo', 'venc', 'n_oper', 'taxa', 'taxa_min', 'taxa_max'])
    t['anos'] = (t.venc - t.data).dt.days / 365.25
    return t, vna


if __name__ == '__main__':
    t, vna = montar('selic_neg.pkl', 'td.csv')
    t.to_pickle('selic_taxas.pkl'); vna.to_pickle('vna.pkl')
    print(t.groupby('titulo')[['taxa', 'taxa_min', 'taxa_max']].describe().T.round(2))
