# Teste A/B de campanha de e-mail · NovaTech

[![CI](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/release.yml) [![Versão](https://img.shields.io/github/v/release/amaral-code/ab-testing-campaigns)](https://github.com/amaral-code/ab-testing-campaigns/releases)

[English](README.en.md)

Desenho e análise de um experimento de e-mail da NovaTech, uma SaaS B2B fictícia: **tamanho de amostra, teste de hipótese, intervalo de confiança e a decisão em reais**, mais os dois erros que mais estragam teste A/B, medidos em 20.000 repetições: **olhar o resultado antes da hora** e **amostra pequena**. É o projeto 13 da série e usa os leads do [gerador](https://github.com/amaral-code/novatech-data-generator) (01) e o LTV do [projeto 12](https://github.com/amaral-code/customer-cohorts-rfm).

## Como explicar em 1 minuto

1. **Problema:** o marketing quer trocar o e-mail que convida para demo. O jeito comum (algumas centenas de leads, olhar o painel todo dia, parar no primeiro "significativo") não diz quantos leads precisa, quando parar nem quanto vale ganhar.
2. **Decisão:** tamanho de amostra antes, teste z com intervalo, decisão pela ponta de baixo do intervalo e fronteira de O'Brien-Fleming para quem precisa olhar no meio. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** base real do gerador; envio simulado com efeito verdadeiro declarado; 20.000 repetições para medir os erros; statsmodels conferido contra a fórmula clássica e o scipy.
4. **Prova:** espiar todo dia leva o falso positivo de 5% a 27,8%; com a fronteira, volta a 5,1%. Com 300 leads por grupo, o "vencedor" exagera o efeito 3,4 vezes.
5. **O que deu errado:** o valor da demo contava o interesse do lead como efeito da demo (a diferença crua exagerava 26%) e usava o LTV antigo do projeto 12. Com o efeito ajustado por regressão, conferido contra a verdade do gerador, a demo vale R$ 9.200, e não R$ 12.906.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>6.347 leads"] --> B["base: taxa de demo<br/>e efeito da demo"]
    L["12 coortes<br/>LTV de R$ 109.634"] --> B
    B --> D["desenho: amostra<br/>e plano"]
    D --> S["envio simulado<br/>efeito de +25%"]
    S --> A["análise: z, intervalo<br/>e decisão em R$"]
    S --> E["20.000 repetições<br/>espiar e amostra pequena"]
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Base | gerador do projeto 01 e LTV do projeto 12 | memória | população e valor reais da série |
| Efeito da demo | regressão logística (statsmodels) | local e CI | desconta o interesse do lead |
| Desenho | statsmodels, conferido pela fórmula clássica | local e CI | amostra e menor efeito detectável |
| Análise | teste z e intervalo de Newcombe (scipy, statsmodels) | local e CI | decisão pela ponta do intervalo |
| Simulações | numpy vetorizado, 20.000 testes | local e CI, cerca de 1 min | os dois erros medidos |
| Verdade da demo | `experimentos/valor_da_demo.py` | local, cerca de 5 min | efeito cru e ajustado contra o gerador, 5 seeds |

## Problema

O marketing quer trocar o e-mail que convida o lead para uma demo. O jeito comum de testar é mandar as duas versões para algumas centenas de leads, olhar o painel todo dia e ficar com a que estiver na frente quando der "significativo". Ninguém sabia quantos leads o teste precisa, quando pode parar nem quanto vale ganhar.

## Solução

| Etapa | O que foi feito | Onde |
| --- | --- | --- |
| Base | 6.347 leads não convertidos; 9,45% pedem demo hoje. Demo vale R$ 9.200: muda a conversão em 24,7 pontos (descontado o interesse do lead), 34% das contas assinam, e o LTV de um cliente novo é R$ 109.634 | `experimento/base.py` |
| Desenho | tamanho de amostra e menor efeito detectável (statsmodels), conferidos pela fórmula clássica | `experimento/desenho.py` |
| Plano | modelo com métrica, amostra, prazo, regra de parada e de decisão, para fixar antes de um envio real (não é pré-registro: foi escrito depois das simulações) | [`docs/plano-do-experimento.md`](docs/plano-do-experimento.md) |
| Análise | teste z de duas proporções, intervalo de Newcombe e decisão pela ponta do intervalo | `experimento/analise.py` |
| Erros comuns | testes A/A olhados todo dia; o mesmo efeito com amostras de 150 a 3.173 por grupo | `experimento/simulacao.py` |

O gerador não tem experimento: a população, a taxa de partida e o valor vêm dele, e o resultado do envio é simulado sobre os leads reais, com o efeito verdadeiro declarado (+25%). É o que permite medir quando a análise acerta e quando engana.

## Resultado

**1. A base só detecta efeito grande.** Com 80% de poder e 5% de significância, detectar +20% pede 8.168 leads, mais que a base inteira. A base toda (3.173 por grupo) detecta a partir de **+22,8%**. Detectar +10% pediria 31.394 leads, cinco vezes a base.

![Tamanho de amostra](imagens/1-tamanho-de-amostra.png)

**2. O experimento.** A versão B, com efeito verdadeiro de +25%, teve 12,38% de pedidos de demo contra 8,60% da A: **+3,78 pontos, intervalo de 95% de 2,27 a 5,29**, p-valor 9,1 × 10⁻⁷. Decisão: **adotar a B**, porque o intervalo inteiro está acima de zero. Por 1.000 leads, de R$ 209 mil a R$ 486 mil a mais pelo intervalo.

O ponto central (+44%) passou longe do efeito verdadeiro (+25%); o intervalo, não. Por isso a decisão e o valor usam o intervalo.

![Resultado](imagens/2-resultado.png)

**3. Espiar o resultado transforma 5% de erro em 27,8%.** Em 20.000 testes A/A (as duas versões iguais), olhar todo dia e parar no primeiro p < 0,05 declarou um vencedor falso em **27,8%** das vezes. Olhar só no fim: 5,1%. Quem precisa olhar todo dia pode, com a **fronteira de O'Brien-Fleming** (\|z\| > 2,135 × √(28/dia), calibrada por simulação): o erro volta a 5,1% e o poder cai só de 86,2% para 84,8%.

![Espiar](imagens/3-espiar.png)

**4. Amostra pequena erra duas vezes.** Com 300 leads por grupo, o teste tem **15,7%** de poder: quase sempre perde um efeito real de +25%. E quando "dá certo", mede em média **+85%**, 3,4 vezes o efeito verdadeiro. É o vencedor que não se repete quando a versão vai para a base inteira.

![Amostra pequena](imagens/4-amostra-pequena.png)

**Decisões de negócio:**

1. **Testar só mudança grande, ou no topo do funil.** Com 6.347 leads, só aparece efeito de +23% ou mais. Mudança pequena de texto vai para abertura e clique, com mais eventos.
2. **Fixar o plano e a regra de parada antes do envio.** Olhando todo dia sem regra, mais de um em cada quatro testes **sem efeito nenhum** ganha um vencedor falso.
3. **Decidir pelo intervalo, não pelo ponto central.** Adotar só com o intervalo inteiro acima de zero, e estimar o ganho pela ponta de baixo.

**O valor da demo contra a verdade.** Quem pede demo converte 46,4%, quem não pede, 16,5%: 29,9 pontos. Mas quem tem mais interesse pede mais demo e também visita mais, abre mais e-mail e vai a webinar, e tudo isso converte. O gerador sabe o efeito da demo sozinha ([experimento](experimentos/valor_da_demo.py), [5 seeds](resultados/valor_da_demo.csv)):

| Efeito da demo na conversão, seed 42 | Pontos | Erro contra a verdade, 5 seeds |
| --- | ---: | ---: |
| diferença crua (como era) | 29,9 | +21% a +31% |
| regressão logística com os sinais gravados (como ficou) | 24,7 | −5% a +10% |
| verdade do gerador | 23,7 | — |

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| O valor da demo contava o interesse do lead como efeito da demo | experimento contra a verdade do gerador, 10/12; teste xfail antes do conserto | efeito ajustado por regressão; demo de R$ 12.906 para R$ 9.200 |
| O LTV era o antigo do projeto 12 (cauda até o infinito, 17% alto) | revisão do projeto 12 | LTV de R$ 109.634 |
| O plano foi escrito depois das simulações | v1.0.1 | o plano é um modelo para o próximo envio, e não um pré-registro |

## Limites

- **O envio é simulado.** A base, a taxa de partida e o valor são do gerador; o efeito de +25% foi declarado.
- **O valor da demo só é causal no gerador.** Lá, o interesse do lead age apenas pelos sinais gravados. Em dado real, interesse que não aparece em nenhum sinal continua inflando o valor: trate como teto.
- **A fronteira de O'Brien-Fleming foi calibrada para 28 dias de envio igual.** Com outro ritmo, recalibre.

Todos os números estão em [`docs/resultados.md`](docs/resultados.md), gerado pelo código.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI (`ci.yml`) | push e pull request | lint com ruff; 13 testes; relatório completo com os gráficos |
| Release (`release.yml`) | tag `v*` | roda os testes de novo, refaz relatório e gráficos e publica a release sozinho |
| Dependabot | todo mês | pull request para atualizar actions e dependências; o CI decide se entra |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m experimento relatorio      # gráficos em imagens/ e docs/resultados.md
pytest -q                            # 13 testes
python experimentos/valor_da_demo.py 42 1 2 3 4   # efeito da demo contra a verdade (cerca de 5 min)
```

## Estrutura

```
experimento/        base real, desenho, análise, simulações e gráficos (scipy, statsmodels, matplotlib)
docs/               plano do experimento, resultados, decisões e runbook
experimentos/       efeito da demo contra a verdade do gerador; resultados/ com os números
imagens/            os 4 gráficos
tests/              13 testes: statsmodels contra a fórmula clássica e o scipy; números do README
```

## Licença

MIT
