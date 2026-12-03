"""Baixa as fontes públicas: negociações no Selic (BCB), histórico de leilões (Tesouro) e taxas do Tesouro Direto."""
import os, urllib.request, pandas as pd
os.makedirs('raw/neg', exist_ok=True)
def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return
    try:
        urllib.request.urlretrieve(url, dest)
    except Exception as e:
        print('falhou', url, e)
# 1. Negociações definitivas no Selic, arquivos mensais (Banco Central do Brasil)
for d in pd.period_range('2004-01', pd.Timestamp.today().strftime('%Y-%m'), freq='M'):
    get(f'https://www4.bcb.gov.br/pom/demab/negociacoes/download/NegE{d:%Y%m}.ZIP', f'raw/neg/NegE{d:%Y%m}.ZIP')
# 2. Histórico oficial de leilões (Tesouro Nacional)
get('https://sisweb.tesouro.gov.br/apex/cosis/rleiloes/arquivos/todos/desc/historico-leiloes-todos.xls', 'raw/historico-leiloes-todos.xls')
# 3. Preços e taxas do Tesouro Direto (Tesouro Transparente), usados para o VNA da NTN-B
get('https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/796d2059-14e9-44e3-80c9-2d9e30b405c1/download/PrecoTaxaTesouroDireto.csv', 'td.csv')
print('ok')
