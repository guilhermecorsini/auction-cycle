"""Baixa das fontes oficiais os dados de nove países (todos gratuitos e sem cadastro).

Os arquivos que não podem ser baixados por script (formulários do Banco de México e da
Autoridade Monetária de Singapura, planilhas do Tesouro sul-africano, do Ministério das
Finanças do Japão e da agência alemã de dívida) já estão na pasta dados/, com a origem
descrita em dados/FONTES.md.
"""
import io, json, os, zipfile, time
import requests, pandas as pd

UA = {'User-Agent': 'Mozilla/5.0'}
os.makedirs('dados', exist_ok=True)

def baixar(url, destino, ua=True, tentativas=3):
    os.makedirs(os.path.dirname(destino) or '.', exist_ok=True)
    for k in range(tentativas):
        try:
            r = requests.get(url, headers=UA if ua else None, timeout=120)
            r.raise_for_status()
            open(destino, 'wb').write(r.content)
            print(f'ok  {destino} ({len(r.content)/1e6:.1f} MB)')
            return r.content
        except Exception as e:
            print(f'erro {destino}: {e}'); time.sleep(3)
    raise SystemExit(f'falhou: {url}')

# Estados Unidos: curvas do Federal Reserve (Gürkaynak, Sack e Wright) e leilões (Fiscal Data)
baixar('https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv', 'dados/gsw_nom.csv')
baixar('https://www.federalreserve.gov/data/yield-curve-tables/feds200805.csv', 'dados/gsw_real.csv')
api = 'https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query'
linhas, pag = [], 1
while True:
    j = requests.get(api, params={'page[size]': 10000, 'page[number]': pag, 'filter': 'auction_date:gte:2009-01-01'}, timeout=120).json()
    linhas += j['data']
    if pag >= j['meta']['total-pages']: break
    pag += 1
pd.DataFrame(linhas).to_pickle('dados/us_leiloes.pkl'); print('ok  dados/us_leiloes.pkl', len(linhas), 'leilões')

# Reino Unido: curvas do Banco da Inglaterra e leilões do Debt Management Office
for z in ('glcnominalddata', 'glcrealddata', 'latest-yield-curve-data'):
    c = baixar(f'https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/{z}.zip', f'dados/boe/{z}.zip')
    zipfile.ZipFile(io.BytesIO(c)).extractall(f'dados/boe/{z}')
baixar('https://www.dmo.gov.uk/umbraco/surface/DataExport/GetDataExport?reportCode=D2.1A&exportFormatValue=xls', 'dados/dmo_leiloes.xls')

# Alemanha: curva de cupom zero do Bundesbank (2, 5 e 10 anos)
for m in ('02', '05', '10'):
    baixar(f'https://api.statistiken.bundesbank.de/rest/download/BBSIS/D.I.ZAR.ZI.EUR.S1311.B.A604.R{m}XX.R.A.A._Z._Z.A?format=csv&lang=en', f'dados/de/zar_{m}.csv')

# Canadá: taxas de referência e resultados de leilões (Banco do Canadá, Valet)
s = 'BD.CDN.2YR.DQ.YLD,BD.CDN.5YR.DQ.YLD,BD.CDN.10YR.DQ.YLD,BD.CDN.LONG.DQ.YLD,BD.CDN.RRB.DQ.YLD'
baixar(f'https://www.bankofcanada.ca/valet/observations/{s}/csv?start_date=2009-01-01', 'dados/ca/yld.csv', ua=False)
for g in ('AUC_BOND_RESULTS', 'AUC_BOND_RR_RESULTS', 'AUC_BOND_U_RESULTS'):
    baixar(f'https://www.bankofcanada.ca/valet/observations/group/{g}/json', f'dados/ca/{g}.json', ua=False)

# Japão: taxas de referência do Ministério das Finanças
baixar('https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv', 'dados/jp/jgbcm_all.csv')

# Espanha: taxas do Banco de Espanha e histórico de leilões do Tesoro Público
baixar('https://www.bde.es/webbe/es/estadisticas/compartido/datos/csv/si_1_2.csv', 'dados/es/si_1_2.csv')
baixar('https://www.tesoro.es/documents/d/tesoro/historico_subastas-xlsx', 'dados/es/subastas.xlsx')

# África do Sul: taxas do Banco Central (SARB)
for c in ('CMJD002A', 'CMJD003A', 'CMJD004A'):
    baixar(f'https://custom.resbank.co.za/SarbWebApi/WebIndicators/Shared/GetTimeseriesObservations/{c}/2009-01-01/{pd.Timestamp.today():%Y-%m-%d}', f'dados/za/{c}.json')
