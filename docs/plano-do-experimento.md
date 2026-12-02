# Plano do experimento (modelo)

**Este documento não é um pré-registro.** Foi escrito depois das simulações: a constante da regra de
parada e o exemplo do fim vêm delas. Ele é o modelo do que precisa estar fixado antes de um envio de
verdade. Mudar a métrica, o prazo ou a regra de parada depois de ver o resultado é o erro que o
projeto mede.

| Item | Decisão |
| --- | --- |
| Pergunta | O e-mail novo (B) faz mais leads pedirem demo que o atual (A)? |
| População | os 6.347 leads ainda não convertidos da base da NovaTech |
| Sorteio | metade para A, metade para B, por sorteio simples de cada lead |
| Métrica principal | pedido de demo em até 14 dias do envio (sim ou não) |
| Hipótese | H0: as taxas de A e B são iguais. H1: são diferentes (bicaudal) |
| Significância | 5% |
| Poder | 80% |
| Taxa de partida | 9,45% (o pedido de demo hoje, nos dados) |
| Menor efeito que importa | +25% relativo (9,45% para 11,82%): a base inteira só detecta a partir de +22,8% |
| Amostra | 2.664 por grupo pelo cálculo; usamos a base inteira, 3.173 por grupo (86% de poder) |
| Duração | 28 dias de envio em ondas diárias, mais 14 dias para a resposta |
| Teste | z de duas proporções; intervalo de confiança de Newcombe para a diferença |
| Regra de parada | olhar todo dia só com a fronteira de O'Brien-Fleming: \|z\| > 2,135 × √(28/dia). Sem fronteira, a decisão é só no fim |
| Decisão | adotar B só se o intervalo de 95% da diferença estiver inteiro acima de zero |
| Métrica de proteção | descadastro do e-mail: se B passar de A, não adota mesmo com mais demos |

## Por que não testar +10%

Detectar +10% pediria 31.394 leads, cinco vezes a base. Com o volume da NovaTech, ou o efeito
procurado é grande (+25% ou mais), ou o teste fica no topo do funil (abertura e clique, com taxas
maiores e mais eventos), aceitando que a métrica é um passo antes da demo.

## O que conta como resultado

O número que vai para a decisão é o intervalo, e não o ponto central: o ponto central de um único
experimento pode passar longe do efeito verdadeiro (no simulado, mediu +44% para um efeito de +25%),
e o intervalo é que diz o quanto dá para confiar.
