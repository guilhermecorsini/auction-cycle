# The Breakable Cycle / O ciclo evitável

Replication code for *The Breakable Cycle: One-Sided Offerings and Double Auctions* (Guilherme Corsini, 2026).

Código de replicação de *O ciclo evitável: ofertas de lado único e leilões duplos* (Guilherme Corsini, 2026).

[English](#english) · [Português](#português)

---

## English

The code measures the offering cycle around government bond auctions in ten countries (Brazil, the United States, the United Kingdom, Germany, Canada, Mexico, Japan, Spain, Singapore and South Africa), from 2010 to 2026, using only data that are free and require no registration.

### Files

All files sit in the root folder, so the repository can be downloaded and run as is.

| Files | Content |
|---|---|
| `01_baixar_dados.py` to `08_resultados.py`, `curva_selic.py`, `duration.py`, `base_dur.py`, `montar_base.py`, `spread_di.py` | Brazil: Selic trades (Central Bank), B3 reference curves and Treasury auction history; build `base_dur_di.pkl` and the cost per basis point. |
| `baixar.py` | Downloads the data of the other nine countries from the official sources into `dados/`. |
| `montar_*.py` | Build one daily base per country. |
| `ciclo.py` | Runs the event study for all sixteen segments. |
| `tabela3.csv`, `resultados_ciclo.csv` | Table 3 of the paper, and all segments at three maturities, with windows of one to three days, all auctions, auctions after rising yields and a placebo. |
| `vetor.csv`, `udi.csv`, `subastas.csv`, `sgs_20*.csv`, `leiloes.csv`, `Fixed-rate bond auctions - *.xls(x)`, `jgb_auc.xls`, `emissoes.xlsx`, `linkers_yield.csv` | Files that cannot be downloaded by script; their origin is in `FONTES.md`. |

### How to run

```
pip install -r requirements.txt
./rodar_tudo.sh          # 15 to 35 minutes
```

### Method

- **Event window:** yield change over the auction day and the day before (before) and over the two following days (after), net of the period's average daily change. `ciclo.py` also reports windows of one and three days.
- **Maturities:** short, intermediate and long; the paper uses the intermediate one (notes to Table 3).
- **Mexico:** the Banco de México reports settlement dates; auctions are moved back two business days to the trade date.
- **Singapore:** the benchmark issue changes on the day of an auction of the same maturity, so each maturity uses only auctions of other maturities.
- **Brazil:** Selic dates moved back one business day (settlement to trade date); NTN-B and NTN-F yields computed from prices; maturities set by Macaulay duration.

Data are downloaded on the day the code runs, so results may differ slightly from the paper as sources add new days or revise old ones. The files in `resultados/` were produced on 3 December 2026.

### Disclaimer

The data were collected, cleaned and processed, and the yield curves interpolated, with the assistance of an AI model (Claude, by Anthropic), following specifications set by the author. The author defined the empirical model but did not independently audit these steps. The results are preliminary; corrections are welcome through issues or pull requests.

The author is a co-founder of Exe Auctions; see the conflict-of-interest note in the paper.

---

## Português

O código mede o ciclo de emissão em torno dos leilões de títulos públicos em dez países (Brasil, Estados Unidos, Reino Unido, Alemanha, Canadá, México, Japão, Espanha, Singapura e África do Sul), de 2010 a 2026, usando apenas dados gratuitos e sem cadastro.

### Arquivos

Todos os arquivos ficam na pasta principal, de modo que o repositório pode ser baixado e rodado como está.

| Arquivos | Conteúdo |
|---|---|
| `01_baixar_dados.py` a `08_resultados.py`, `curva_selic.py`, `duration.py`, `base_dur.py`, `montar_base.py`, `spread_di.py` | Brasil: negócios no Selic (Banco Central), curvas referenciais da B3 e histórico de leilões do Tesouro; montam `base_dur_di.pkl` e o custo por ponto-base. |
| `baixar.py` | Baixa os dados dos outros nove países das fontes oficiais para `dados/`. |
| `montar_*.py` | Montam uma base diária por país. |
| `ciclo.py` | Roda o estudo de evento nos dezesseis segmentos. |
| `tabela3.csv`, `resultados_ciclo.csv` | Tabela 3 do artigo e todos os segmentos em três vencimentos, com janelas de um a três dias, todos os leilões, leilões depois de alta das taxas e placebo. |
| `vetor.csv`, `udi.csv`, `subastas.csv`, `sgs_20*.csv`, `leiloes.csv`, `Fixed-rate bond auctions - *.xls(x)`, `jgb_auc.xls`, `emissoes.xlsx`, `linkers_yield.csv` | Arquivos que não podem ser baixados por script; a origem está em `FONTES.md`. |

### Como rodar

```
pip install -r requirements.txt
./rodar_tudo.sh          # de 15 a 35 minutos
```

### Método

- **Janela:** variação da taxa no dia do leilão e na véspera (antes) e nos dois dias seguintes (depois), descontada a variação diária média do período. O `ciclo.py` também mostra janelas de um e de três dias.
- **Vencimentos:** curto, intermediário e longo; o artigo usa o intermediário (notas da Tabela 3).
- **México:** o Banco de México informa a data de liquidação; os leilões são levados dois dias úteis para trás, para a data do leilão.
- **Singapura:** o título de referência muda no dia do leilão do mesmo vencimento, por isso cada vencimento usa apenas leilões de outros vencimentos.
- **Brasil:** datas do Selic levadas um dia útil para trás (da liquidação para o negócio); taxas de NTN-B e NTN-F calculadas a partir dos preços; vencimentos definidos pela duração de Macaulay.

Os dados são baixados no dia em que o código roda, de modo que os resultados podem diferir um pouco dos do artigo, à medida que as fontes acrescentam dias ou revisam dados antigos. Os arquivos em `resultados/` foram gerados em 3 de dezembro de 2026.

### Aviso

A coleta, a limpeza e o processamento dos dados, e a interpolação das curvas, foram feitos com o auxílio de um modelo de IA (Claude, da Anthropic), segundo especificações do autor, que definiu o modelo empírico mas não auditou essas etapas de forma independente. Os resultados são preliminares; correções são bem-vindas por meio de *issues* ou *pull requests*.

O autor é cofundador da Exe Auctions; veja a declaração de conflito de interesse no artigo.
