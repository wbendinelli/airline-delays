# airline-delays

[English](README.md) · [Português](README.pt-BR.md)

Esta é a única página em português do repositório: um resumo para o leitor
brasileiro. Todo o resto está em inglês, a começar pela página principal,
`README.md`. A decisão está em `DECISIONS.md`, ADR-0024.

## O que é

O repositório abre os dados, o código e a teoria de um artigo: Bendinelli,
Bettini & Oliveira (2016), "Airline delays, congestion internalization and
non-price spillover effects of low cost carrier entry", *Transportation
Research Part A* 85, 39-52, doi 10.1016/j.tra.2016.01.001. Quem publica é o
primeiro autor.

O artigo junta duas literaturas. Uma olha o aeroporto e pergunta se a empresa
dominante internaliza o congestionamento que impõe aos próprios voos. A outra
olha a rota e pergunta se a concorrência melhora a pontualidade. Com um painel
rota x mês dos voos domésticos brasileiros e variáveis instrumentais, o artigo
testa as duas de uma vez: a concentração nas cidades de origem e destino
acompanha atrasos menores das empresas de serviço completo, a concentração na
rota acompanha atrasos maiores, e a presença de uma empresa de baixo custo
numa cidade transborda para a pontualidade das incumbentes.

## O que há aqui

| Produto | Onde |
|---|---|
| O estudo: a economia do congestionamento, a teoria dos jogos, o artigo e a sua replicação | `docs/study/` |
| O painel de estimação do artigo | `data/analysis/article_panel_route_month.parquet` |
| A replicação das Tabelas 2-7, publicado contra reestimado | `reports/replication/tables.md` |
| O painel reconstruído a partir dos registros da ANAC | `data/analysis/panel_route_month.parquet` |
| O modelo, com as identidades verificadas e as figuras | `reports/theory/results.md` |
| O preditor de atraso por voo | `reports/prediction/results.md` |
| As decisões e as notas de pesquisa por trás delas | `DECISIONS.md`, `docs/notes/` |

## Como rodar

```bash
git clone https://github.com/wbendinelli/airline-delays.git
cd airline-delays && uv sync
just demo       # sem rede, sobre a amostra versionada
just estimate   # as Tabelas 2-7 reestimadas no painel de estimação do artigo
```

## Licença e citação

Código sob MIT. Texto e dados curados sob CC BY 4.0. Os registros brutos são
da ANAC: "ANAC, Voo Regular Ativo (VRA), via dados.gov.br". Para citar, use o
bloco BibTeX de `README.md` ou o arquivo `CITATION.cff`.
