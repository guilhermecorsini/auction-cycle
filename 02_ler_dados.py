"""Converte os arquivos brutos em tabelas: selic_neg.pkl e raw_leiloes_tesouro.pkl."""
import glob, io, zipfile, warnings, pandas as pd
warnings.filterwarnings('ignore')
fr = []
for f in sorted(glob.glob('raw/neg/*.ZIP')):
    z = zipfile.ZipFile(f)
    for n in z.namelist():
        fr.append(pd.read_csv(io.BytesIO(z.read(n)), sep=';', decimal=',', encoding='latin-1', dtype={'CODIGO': str}))
s = pd.concat(fr, ignore_index=True); s.columns = [c.strip() for c in s.columns]
s['DATA MOV'] = pd.to_datetime(s['DATA MOV'], dayfirst=True); s['VENCIMENTO'] = pd.to_datetime(s['VENCIMENTO'], dayfirst=True)
s.to_pickle('selic_neg.pkl')
xs = pd.read_excel('raw/historico-leiloes-todos.xls', header=None, sheet_name=None)
fr = []
for x in xs.values():
    x = x.dropna(axis=1, how='all').reset_index(drop=True)
    d = pd.to_datetime(x.iloc[:, 0], errors='coerce')
    y = x[d.notna() & x.iloc[:, 1].astype(str).str.match(r'^(LTN|NTN|LFT|BTN)')].iloc[:, :13].copy()
    y.columns = range(y.shape[1]); fr.append(y)
h = pd.concat(fr, ignore_index=True)
h.columns = ['data', 'titulo', 'tipo', 'volta', 'liq', 'venc', 'oferta', 'tx_media', 'tx_corte', 'venda', 'fin', 'qbc', 'finbc'][:h.shape[1]]
h['data'] = pd.to_datetime(h.data); h['tipo'] = h.tipo.astype(str).str.strip(); h['titulo'] = h.titulo.astype(str).str.strip()
h.to_pickle('raw_leiloes_tesouro.pkl')
print(s.shape, h.shape)
