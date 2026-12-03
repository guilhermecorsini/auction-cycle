#!/bin/bash
# Reproduz os resultados do Brasil do artigo a partir das fontes públicas.
set -e
pip install -q pandas numpy scipy openpyxl xlrd bizdays 2>/dev/null || true
python3 01_baixar_dados.py      # Selic (BCB), leilões (Tesouro), Tesouro Direto
python3 02_ler_dados.py         # tabelas brutas
python3 curva_selic.py          # taxas por título-dia (NTN-F e NTN-B a partir do PU)
python3 04_duration.py          # limpeza e duration
python3 base_dur.py             # vértices por duration e eventos de leilão
python3 06_baixar_b3.py         # curvas DI x pré e DI x IPCA (B3)
python3 spread_di.py            # vértices da curva DI
python3 08_resultados.py        # ciclo do Brasil e custo por ponto-base
