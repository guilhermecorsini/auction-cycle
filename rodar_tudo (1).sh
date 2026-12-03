#!/bin/bash
# Reproduz os resultados dos nove países (e do Brasil, se ../brasil/base_dur_di.pkl existir).
set -e
python3 baixar.py       # fontes oficiais
python3 montar_eua_uk.py
for p in de ca mx jp es sg za; do python3 montar_$p.py; done
python3 ciclo.py        # resultados/resultados_ciclo.csv e resultados/tabela3.csv
