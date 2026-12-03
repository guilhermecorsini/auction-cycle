"""Canadá: rendimentos de referência (2, 5, 10 anos e título real longo) e leilões do Banco do Canadá."""
import json, pandas as pd
t=open('dados/ca/yld.csv',encoding='utf-8-sig').read().split('"OBSERVATIONS"')[1]
import io; y=pd.read_csv(io.StringIO(t),parse_dates=['date']).set_index('date').apply(pd.to_numeric,errors='coerce')
ca=pd.DataFrame({'nom_curto':y['BD.CDN.2YR.DQ.YLD'],'nom_medio':y['BD.CDN.5YR.DQ.YLD'],'nom_longo':y['BD.CDN.10YR.DQ.YLD'],
                 'real_longo':y['BD.CDN.RRB.DQ.YLD']}).dropna(how='all')
ca=ca[ca.index>='2010-01-01']
def datas(g,campo):
    o=json.load(open(f'dados/ca/{g}.json'))['observations']
    return set(pd.to_datetime([x[campo]['v'] for x in o if campo in x]))
ca['leilao_nom']=ca.index.isin(datas('AUC_BOND_RESULTS','AUC_BOND_AUCTION_DATE')|datas('AUC_BOND_U_RESULTS','AUC_BOND_U_AUCTION_DATE')).astype(int)
ca['leilao_real']=ca.index.isin(datas('AUC_BOND_RR_RESULTS','AUC_BOND_RR_AUCTION_DATE')).astype(int)
ca.to_pickle('base_ca.pkl')
print(ca.index.min().date(),ca.index.max().date(),'nominais',ca.leilao_nom.sum(),'reais',ca.leilao_real.sum()); print(ca.notna().sum())
