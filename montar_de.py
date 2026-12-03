"""Alemanha: curva nominal (Bundesbank, cupom zero 2/5/10) e títulos de inflação por prazo residual."""
import re, numpy as np, pandas as pd
INI='2010-01-01'
def zar(m):
    d=pd.read_csv(f'dados/de/zar_{m}.csv',skiprows=8,header=None,names=['data','y','f'],encoding='utf-8-sig')
    d['data']=pd.to_datetime(d.data,errors='coerce'); d['y']=pd.to_numeric(d.y,errors='coerce')
    return d.dropna(subset=['data']).set_index('data').y
de=pd.DataFrame({'nom_curto':zar('02'),'nom_medio':zar('05'),'nom_longo':zar('10')}).dropna(how='all')
de=de[de.index>=INI]
# títulos de inflação: variação diária média por faixa de prazo residual, acumulada em nível
L=pd.read_csv('dados/de/linkers_yield.csv',index_col=0,parse_dates=True).reindex(de.index)
venc={c:pd.Timestamp(int('20'+re.search(r'\((\d\d)\)',c).group(1)),4,15) for c in L.columns}
dL=L.diff()
faixas={'real_curto':(0,6),'real_medio':(6,15),'real_longo':(15,99)}
for nome,(a,b) in faixas.items():
    m=pd.DataFrame({c:dL[c].where(((venc[c]-de.index).days/365.25>=a)&((venc[c]-de.index).days/365.25<b)) for c in L.columns},index=de.index)
    de[nome]=m.mean(axis=1).fillna(0).cumsum().where(m.notna().any(axis=1))
g=pd.read_excel('dados/de/emissoes.xlsx',header=None,skiprows=11)
g=g[pd.to_datetime(g[1],errors='coerce').notna()].copy(); g['data']=pd.to_datetime(g[1])
g=g[g[9].isin(['Auc','M-A'])]
de['leilao_nom']=de.index.isin(set(g[g[3].isin(['Bund','Bobl','Schatz','Green'])].data)).astype(int)
de['leilao_real']=de.index.isin(set(g[g[3]=='ILB'].data)).astype(int)
de.to_pickle('base_de.pkl')
print(de.index.min().date(),de.index.max().date(),len(de),'leilões nominais',de.leilao_nom.sum(),'reais',de.leilao_real.sum())
print(de.notna().sum())
