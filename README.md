# Teste A/B de campanha de e-mail · NovaTech

[![CI](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/ab-testing-campaigns/actions/workflows/release.yml) [![Versão](https://img.shields.io/github/v/release/amaral-code/ab-testing-campaigns)](https://github.com/amaral-code/ab-testing-campaigns/releases)

[English below](#english)

Desenho e análise de um experimento de e-mail da NovaTech, uma SaaS B2B fictícia: **tamanho de amostra, teste de hipótese, intervalo de confiança e a decisão em reais**, mais os dois erros que mais estragam teste A/B, medidos em 20.000 repetições: **olhar o resultado antes da hora** e **amostra pequena**. É o projeto 13 da série e usa os leads do [gerador](https://github.com/amaral-code/novatech-data-generator) (01) e o LTV do [projeto 12](https://github.com/amaral-code/customer-cohorts-rfm).

## Problema

O marketing quer trocar o e-mail que convida o lead para uma demo. O jeito comum de testar é mandar as duas versões para algumas centenas de leads, olhar o painel todo dia e ficar com a que estiver na frente quando der "significativo". Ninguém sabia quantos leads o teste precisa, quando pode parar nem quanto vale ganhar.

## Solução

| Etapa | O que foi feito | Onde |
| --- | --- | --- |
| Base | 6.347 leads não convertidos; 9,45% pedem demo hoje. Demo vale R$ 12.906 (quem pede converte 46,4% contra 16,5%, e o LTV de um cliente novo é R$ 126.950) | `experimento/base.py` |
| Desenho | tamanho de amostra e menor efeito detectável (statsmodels), conferidos pela fórmula clássica | `experimento/desenho.py` |
| Plano | modelo com métrica, amostra, prazo, regra de parada e de decisão, para fixar antes de um envio real (não é pré-registro: foi escrito depois das simulações) | [`docs/plano-do-experimento.md`](docs/plano-do-experimento.md) |
| Análise | teste z de duas proporções, intervalo de Newcombe e decisão pela ponta do intervalo | `experimento/analise.py` |
| Erros comuns | testes A/A olhados todo dia; o mesmo efeito com amostras de 150 a 3.173 por grupo | `experimento/simulacao.py` |

O gerador não tem experimento: a população, a taxa de partida e o valor vêm dele, e o resultado do envio é simulado sobre os leads reais, com o efeito verdadeiro declarado (+25%). É o que permite medir quando a análise acerta e quando engana.

## Resultado

**1. A base só detecta efeito grande.** Com 80% de poder e 5% de significância, detectar +20% pede 8.168 leads, mais que a base inteira. A base toda (3.173 por grupo) detecta a partir de **+22,8%**. Detectar +10% pediria 31.394 leads, cinco vezes a base.

![Tamanho de amostra](imagens/1-tamanho-de-amostra.png)

**2. O experimento.** A versão B, com efeito verdadeiro de +25%, teve 12,38% de pedidos de demo contra 8,60% da A: **+3,78 pontos, intervalo de 95% de 2,27 a 5,29**, p-valor 9,1 × 10⁻⁷. Decisão: **adotar a B**, porque o intervalo inteiro está acima de zero. Por 1.000 leads, de R$ 293 mil a R$ 682 mil a mais pelo intervalo.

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

**Limite:** o valor de uma demo supõe que a demo causa a diferença de conversão (46,4% contra 16,5%). Parte dela é seleção (quem pede demo já estava mais perto de comprar), então o valor em reais é um teto.

Todos os números estão em [`docs/resultados.md`](docs/resultados.md), gerado pelo código.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI (`ci.yml`) | push e pull request | lint com ruff; 12 testes; relatório completo com os gráficos |
| Release (`release.yml`) | tag `v*` | roda os testes de novo, refaz relatório e gráficos e publica a release sozinho |
| Dependabot | todo mês | pull request para atualizar actions e dependências; o CI decide se entra |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m experimento relatorio      # gráficos em imagens/ e docs/resultados.md
pytest -q                            # 12 testes
```

## Estrutura

```
experimento/        base real, desenho, análise, simulações e gráficos (scipy, statsmodels, matplotlib)
docs/               plano do experimento e resultados
imagens/            os 4 gráficos
tests/              statsmodels contra a fórmula clássica e o scipy; números do README
```

---

## English

Design and analysis of an email A/B test for NovaTech, a fictional B2B SaaS: **sample size, hypothesis test, confidence interval and the business decision**, plus the two most damaging mistakes, measured over 20,000 runs: **peeking** and **small samples**. Project 13 of a series.

**Problem.** Marketing wants to change the demo-invitation email. The usual approach is a few hundred leads per arm, a daily look at the dashboard, and keeping whichever version is ahead once it turns "significant". Nobody knew how many leads a test needs, when it may stop, or what a win is worth.

**Solution.** Real base from the data generator: 6,347 unconverted leads, 9.45% demo-request rate, R$ 12,906 per extra demo. Sample size with statsmodels, checked against the textbook formula; a plan template (not a pre-registration: it was written after the simulations); two-proportion z-test with a Newcombe interval; decision on the interval's lower bound. The send itself is simulated on the real leads with a declared true effect (+25%), so the analysis can be checked against the truth.

**Result.** The whole base only detects effects of **+22.8% or more** (+10% would need five times the base). The experiment: B 12.38% vs A 8.60%, **+3.78 points, 95% CI 2.27 to 5.29**, adopt B. **Peeking daily turns a 5% error into 27.8%**; an O'Brien-Fleming boundary brings it back to 5.1% at almost no power cost. **With 300 leads per arm, power is 15.7%**, and significant results overstate the effect 3.4 times. Limit: the value per demo assumes the demo causes the conversion gap, so it is an upper bound.

## Licença · License

MIT
