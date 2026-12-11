# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Base real do gerador e envio simulado com efeito declarado (+25%) | o gerador não tem experimento; com o efeito conhecido, dá para medir quando a análise acerta |
| Tamanho de amostra pelo statsmodels, conferido pela fórmula clássica | dois caminhos para o mesmo número |
| Teste z de duas proporções e intervalo de Newcombe | o z é o que o marketing entende; o Newcombe se comporta bem com taxas perto de 10% |
| Decisão pela ponta de baixo do intervalo | o ponto central exagerou o efeito (+44% contra +25% verdadeiros) |
| Fronteira de O'Brien-Fleming para quem precisa olhar todo dia | o erro volta a 5% e o poder cai só 1,4 ponto |
| **Valor da demo pelo efeito causal** (desvio 1) | a diferença crua exagerava 21% a 31% |
| **LTV do projeto 12 v1.2.0** (desvio 2) | a cauda até o infinito superestimava 17% |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Análise | frequentista, teste z | bayesiana (beta-binomial, "chance de B ser melhor") | A pergunta "B é melhor?" fica indireta. Em troca, poder e erro tipo I se calculam e se simulam, e o plano fixa tudo antes |
| Olhar no meio | O'Brien-Fleming calibrada por simulação | Pocock; teste sequencial (mSPRT); não olhar | Pocock gasta mais erro no começo; o mSPRT pede outra matemática para explicar ao marketing. A calibração por simulação vale só para o desenho simulado |
| Métrica | pedido de demo | abertura e clique (mais eventos); conversão em cliente (o que importa) | A demo está no meio: tem eventos suficientes para a base e liga ao valor em reais. Clique detectaria efeito menor, mas não diz quanto vale |
| Valor de uma demo | efeito ajustado por regressão logística com os sinais gravados | diferença crua (como era); pareamento por escore de propensão; experimento na própria demo | Depende de o interesse agir só pelos sinais gravados: no gerador age, e o ajuste erra de -5% a +10%. Em dado real pode haver confusão não gravada, e o valor continua um teto |

## Desvios

1. **O valor da demo contava o interesse do lead como efeito da demo.** Quem pede demo converte 46,4%, quem não pede,
   16,5%. Mas o interesse do lead aumenta tanto o pedido de demo quanto as visitas, os e-mails abertos e o webinar, que
   também convertem. No gerador, a demo soma 1,35 ao logit da conversão; pela fórmula, o efeito nos leads sem demo é
   de 23,7 pontos, e não 29,9. Em 5 seeds, a diferença crua exagerou de 21% a 31%. A regressão logística com os sinais
   gravados recupera o efeito (24,7 pontos na seed 42; erro de -5% a +10% nas 5 seeds), porque o interesse só age por
   esses sinais.
2. **O LTV era o antigo.** O projeto 12 trocou a cauda até o infinito por um horizonte de 10 anos (v1.2.0): o LTV caiu de
   R$ 126.950 para R$ 109.634. Com os dois desvios, a demo vale R$ 9.200 (era R$ 12.906), e a versão B vale de R$ 209
   mil a R$ 486 mil por 1.000 leads (era de R$ 293 mil a R$ 682 mil). A decisão de adotar a B não muda: ela depende do
   intervalo acima de zero, e não do valor.
