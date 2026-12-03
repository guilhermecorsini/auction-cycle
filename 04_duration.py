"""Limpa as taxas do Selic e calcula a duration de Macaulay de cada título-dia."""
import pandas as pd
from montar_base import limpar
from duration import add_dur
t = add_dur(limpar(pd.read_pickle('selic_taxas.pkl')))
t.to_pickle('selic_taxas_dur.pkl'); print(t.shape)
