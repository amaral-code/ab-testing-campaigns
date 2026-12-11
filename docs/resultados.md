# Resultados

Gerado por `python -m experimento relatorio` em 10/12/2026, com os leads do gerador v1.1.1.

## Base

- 6.347 leads ainda não convertidos recebem a campanha; hoje 9,45% pedem demo.
- Quem pede demo converte 46,4%; quem não pede, 16,5%. 34,0% das contas assinam, e o LTV de um cliente novo é R$ 109.634 (projeto 12 v1.2.0, horizonte de 10 anos).
- A diferença crua (29,9 pontos) mistura a demo com o interesse do lead. Descontado o interesse pelos sinais gravados (regressão logística), a demo muda a conversão em 24,7 pontos.
- Valor de uma demo a mais: 24,7% × 34,0% × LTV = R$ 9.200.

## Desenho (80% de poder, 5% de significância, bicaudal)

| Aumento | Taxa de B | Por grupo | Total | Cabe na base |
| ---: | ---: | ---: | ---: | :---: |
| +10% | 10,40% | 15.697 | 31.394 | não |
| +15% | 10,87% | 7.120 | 14.240 | não |
| +20% | 11,34% | 4.084 | 8.168 | não |
| +25% | 11,82% | 2.664 | 5.328 | sim |
| +30% | 12,29% | 1.884 | 3.768 | sim |
| +50% | 14,18% | 726 | 1.452 | sim |

Com a base inteira (3.173 por grupo), o menor aumento detectável é +22,8%.

## Resultado do experimento simulado

Efeito verdadeiro na simulação: +25% (de 9,45% para 11,82%). Semente 13.

| | A (atual) | B (nova) |
| --- | ---: | ---: |
| Leads | 3.173 | 3.174 |
| Pediram demo | 273 | 393 |
| Taxa | 8,60% | 12,38% |

- Diferença: +3,78 p.p. (+43,9%), IC 95% de 2,27 a 5,29 p.p.
- z = 4,91, p-valor = 9,1e-07.
- Por 1.000 leads: 37,8 demos a mais, de R$ 209.117 a R$ 486.427 (central R$ 347.574).
- Decisão: **adotar a versão B**.

## Erro 1: espiar o resultado

20.000 repetições, campanha em 28 dias, base inteira. Fronteira de O'Brien-Fleming calibrada por simulação: |z| > 2,135 × √(28/dia).

| | só no fim | todo dia, para no 1º p < 0,05 | todo dia, com O'Brien-Fleming |
| --- | ---: | ---: | ---: |
| falso positivo (A/A) | 5,1% | 27,8% | 5,1% |
| poder (efeito de +25%) | 86,2% | 92,7% | 84,8% |

## Erro 2: amostra pequena

| Por grupo | Poder | Aumento medido quando deu significativo | Exagero |
| ---: | ---: | ---: | ---: |
| 150 | 10,4% | +142,7% | 5,7x |
| 300 | 15,7% | +85,5% | 3,4x |
| 600 | 26,8% | +55,3% | 2,2x |
| 1.500 | 55,3% | +35,2% | 1,4x |
| 3.173 | 86,4% | +27,6% | 1,1x |
