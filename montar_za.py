"""África do Sul: taxas médias diárias por faixa de prazo (Banco Central, a partir de negócios na JSE) e leilões semanais de prefixados (Tesouro)."""
import glob, json, pandas as pd
def serie(c):
    d = pd.DataFrame(json.load(open(f'dados/za/{c}.json')))
    return pd.Series(d.Value.values, index=pd.to_datetime(d.Period)).sort_index()
za = pd.DataFrame({'nom_curto': serie('CMJD002A'), 'nom_medio': serie('CMJD003A'), 'nom_longo': serie('CMJD004A')})
za = za[za.index >= '2010-01-01'].dropna(how='all')
datas = set()
for f in glob.glob('dados/za/Fixed-rate*'):
    x = pd.ExcelFile(f)
    for s in x.sheet_names:
        d = pd.read_excel(x, s, header=None)
        for i in range(d.shape[0]):
            for j in range(d.shape[1]):
                if str(d.iat[i, j]).strip().lower().startswith('auction date'):
                    viz = list(d.iloc[i + 1:, j]) + list(d.iloc[i, j + 1:])   # coluna abaixo (formato antigo) ou linha à direita (formato novo)
                    for v in viz:
                        t = pd.to_datetime(v, errors='coerce') if not isinstance(v, (int, float)) else pd.NaT
                        if pd.notna(t) and 2009 <= t.year <= 2027: datas.add(t.normalize())
za['leilao_nom'] = za.index.isin(datas).astype(int)
za.to_pickle('base_za.pkl')
print(za.index.min().date(), za.index.max().date(), len(za), 'leilões', za.leilao_nom.sum(), 'datas', len(datas))
print(pd.Series([d.dayofweek for d in datas]).value_counts().to_dict()); print(za.notna().sum().to_dict())
