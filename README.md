# The Breakable Cycle / O ciclo evitável

Replication code for *The Breakable Cycle: One-Sided Offerings and Double Auctions* (Guilherme Corsini, 2026).
Código de replicação de *O ciclo evitável: ofertas de lado único e leilões duplos* (Guilherme Corsini, 2026).

[English](#english) · [Português](#português)

---

## English

The code measures the offering cycle around government bond auctions in ten countries (Brazil, the United States, the United Kingdom, Germany, Canada, Mexico, Japan, Spain, Singapore and South Africa), from 2010 to 2026, using only data that are free and require no registration.

### Structure

| Folder | Content |
|---|---|
| `brasil/` | Brazil: Selic trades (Central Bank), B3 reference curves, Treasury auction history. Builds `base_dur_di.pkl` and the cost per basis point. |
| `paises/` | The other nine countries: `baixar.py` downloads the data, `montar_*.py` build one daily base per country, `ciclo.py` runs the event study for all sixteen segments. |
| `paises/dados/` | Files that cannot be downloaded by script, with their origin in `FONTES.md`. |
| `resultados/` | `tabela3.csv` (Table 3 of the paper) and `resultados_ciclo.csv` (all segments, three maturities, windows of one to three days, all auctions, auctions after rising yields and a placebo). |

### How to run

```
pip install -r requirements.txt
cd brasil && ./rodar_tudo.sh && cd ..      # 10 to 30 minutes
cd paises && ./rodar_tudo.sh               # about 5 minutes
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

### Estrutura

| Pasta | Conteúdo |
|---|---|
| `brasil/` | Brasil: negócios no Selic (Banco Central), curvas referenciais da B3, histórico de leilões do Tesouro. Monta `base_dur_di.pkl` e o custo por ponto-base. |
| `paises/` | Os outros nove países: `baixar.py` baixa os dados, os `montar_*.py` montam uma base diária por país e `ciclo.py` roda o estudo de evento nos dezesseis segmentos. |
| `paises/dados/` | Arquivos que não podem ser baixados por script, com a origem em `FONTES.md`. |
| `resultados/` | `tabela3.csv` (Tabela 3 do artigo) e `resultados_ciclo.csv` (todos os segmentos, três vencimentos, janelas de um a três dias, todos os leilões, leilões depois de alta das taxas e placebo). |

### Como rodar

```
pip install -r requirements.txt
cd brasil && ./rodar_tudo.sh && cd ..      # de 10 a 30 minutos
cd paises && ./rodar_tudo.sh               # cerca de 5 minutos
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
