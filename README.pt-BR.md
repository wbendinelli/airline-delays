# airline-delays

[English](README.md) · [Português](README.pt-BR.md)

Esta é a única página em português do repositório: um resumo para o leitor
brasileiro. Todo o resto está em inglês, a começar pela página principal,
`README.md`. A decisão está em `DECISIONS.md`, ADR-0024.

A página do estudo, em inglês e pensada para quem chega pela primeira vez,
está em [studies.sapians.com.br/airline-delays](https://studies.sapians.com.br/airline-delays/).

## O que é

Duas literaturas estudavam o atraso aéreo em separado. Uma olha o aeroporto: a
empresa dominante arca com boa parte do atraso que os próprios voos causam, e
por isso tem motivo para conter o congestionamento. A outra olha a rota:
pontualidade é parte da qualidade, e quem enfrenta pouca concorrência tem
menos motivo para entregá-la. A mesma palavra, concentração, deveria então
reduzir o atraso num lugar e aumentá-lo no outro.

O artigo põe as duas numa equação só e as estima juntas: Bendinelli, Bettini &
Oliveira (2016), "Airline delays, congestion internalization and non-price
spillover effects of low cost carrier entry", *Transportation Research Part A*
85, 39-52, doi 10.1016/j.tra.2016.01.001. Com um painel rota x mês dos voos
domésticos regulares brasileiros e variáveis instrumentais, os dois efeitos
aparecem ao mesmo tempo, com sinais opostos: a concentração nas cidades de
origem e destino acompanha atrasos menores das empresas de serviço completo, e
a concentração na rota acompanha atrasos maiores. A presença de uma empresa de
baixo custo numa cidade transborda para a pontualidade das incumbentes, com a
cautela que o próprio artigo tem.

O repositório reúne o que existe em torno desse artigo: o painel de estimação,
as tabelas reestimadas, o jogo que o argumento descreve e o que foi construído
além dele. O que vai além do artigo vem marcado como extensão na própria
página. Quem publica é o primeiro autor.

O trabalho corre em duas trilhas. O modelo do artigo, estimado por rota e mês,
explica como o atraso acompanha a concentração, e nunca recebe nota de previsão.
Um segundo modelo, voo a voo, prevê quem vai atrasar, e foi montado em degraus:
uma regra simples, um modelo linear, uma árvore e muitas árvores combinadas
(XGBoost). O modelo linear já cobre a maior parte do caminho entre a regra e as
árvores combinadas. Os parâmetros das árvores foram depois escolhidos por uma busca
nos anos de 2002 a 2005 e passaram por duas checagens antes de serem adotados, só
para o atraso de chegada acima de quinze minutos (ADR-0035). O ganho é pequeno, e a
página principal mostra os números e os limites.

## O que há aqui

| Produto | Onde |
|---|---|
| O estudo: a economia do congestionamento, a teoria dos jogos, o artigo e a sua replicação | `docs/study/` |
| O argumento do artigo escrito como um jogo só, com duas escolhas | `docs/study/09-one-game-for-two-literatures.md` |
| As extensões do jogo e as implicações para a política pública | `docs/extensions/` |
| Cinco discussões do que o jogo deixa de fora, escritas primeiro por modelos de linguagem e mantidas como verificações, e uma simulação de companhias que aprendem, encerrada por protocolo no segundo piloto (extensão) | `docs/study/appendix-g-discussions-of-the-game.md` |
| O arquivo das sessões com modelos de linguagem por trás dessas discussões, reexecutável com `just discussions` | `discussions/README.md` |
| O painel de estimação do artigo | `data/analysis/article_panel_route_month.parquet` |
| A replicação das Tabelas 2-7, publicado contra reestimado | `reports/replication/tables.md` |
| As estimativas sob outras escolhas de inferência e de especificação, e um piloto com controles flexíveis que parou no primeiro estágio, sem estimar coeficiente | `docs/study/appendix-e-other-inference-choices.md` |
| O painel reconstruído a partir dos registros da ANAC | `data/analysis/panel_route_month.parquet` |
| O modelo, com as identidades verificadas e as figuras | `reports/theory/results.md` |
| O preditor de atraso por voo (XGBoost) | `reports/prediction/results.md` |
| Os degraus do preditor, e por que o modelo linear chega perto | `docs/study/appendix-a-delay-prediction.md` |
| A arquitetura do código | `docs/architecture.md` |
| As decisões e as notas de pesquisa por trás delas | `DECISIONS.md`, `docs/notes/` |

## Como rodar

```bash
git clone https://github.com/wbendinelli/airline-delays.git
cd airline-delays && uv sync
just demo       # sem rede, sobre a amostra versionada
just estimate   # as Tabelas 2-7 reestimadas no painel de estimação do artigo
just theory     # o modelo, o jogo e as extensões, derivados e verificados
```

## Licença e citação

Código sob MIT. Texto e dados curados sob CC BY 4.0. Os registros brutos são
da ANAC: "ANAC, Voo Regular Ativo (VRA), via dados.gov.br". Para citar, use o
bloco BibTeX de `README.md` ou o arquivo `CITATION.cff`.
