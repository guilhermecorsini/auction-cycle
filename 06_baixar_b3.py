"""Baixa as curvas referenciais de fechamento da B3 (TaxaSwap): DI x pré (PRE) e DI x IPCA (DIC)."""
import io, os, zipfile, urllib.request, concurrent.futures as cf, pandas as pd
os.makedirs('b3', exist_ok=True)
dias = [d for d in pd.read_pickle('base_dur.pkl').index if d >= pd.Timestamp('2010-01-01')]
def get(d):
    f = f'b3/{d:%Y%m%d}.txt'
    if os.path.exists(f): return 'ok'
    url = f'https://www.b3.com.br/pesquisapregao/download?filelist=TS{d:%y%m%d}.ex_,'
    for _ in range(3):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=60).read()))
            inner = zipfile.ZipFile(io.BytesIO(z.read(z.namelist()[0])))
            txt = inner.read('TaxaSwap.txt').decode('latin-1').splitlines()
            open(f, 'w').write('\n'.join(l for l in txt if l[21:26].strip() in ('PRE', 'DIC'))); return 'ok'
        except Exception:
            pass
    return 'erro'
with cf.ThreadPoolExecutor(12) as ex:
    r = list(ex.map(get, dias))
print(len(dias), r.count('ok'))
