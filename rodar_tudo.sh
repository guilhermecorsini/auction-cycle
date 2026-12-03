#!/bin/bash
# Reproduz todos os resultados do artigo a partir das fontes públicas.
# Reproduces every result in the paper from the public sources.
set -e
pip install -q -r requirements.txt 2>/dev/null || true

# Brasil (10 a 30 minutos): Selic, leilões do Tesouro, Tesouro Direto e curvas da B3
python3 01_baixar_dados.py
python3 02_ler_dados.py
python3 curva_selic.py
python3 04_duration.py
python3 base_dur.py
python3 06_baixar_b3.py
python3 spread_di.py        # gera base_dur_di.pkl
python3 08_resultados.py    # ciclo do Brasil e custo por ponto-base

# Outros nove países (cerca de 5 minutos)
python3 baixar.py
python3 montar_eua_uk.py
for p in de ca mx jp es sg za; do python3 montar_$p.py; done
python3 ciclo.py            # resultados_ciclo.csv e tabela3.csv
