# Runbook

## Rodar

```bash
python -m experimento relatorio      # gráficos em imagens/ e docs/resultados.md (cerca de 1 min)
pytest -q                            # 13 testes
python experimentos/valor_da_demo.py 42 1 2 3 4   # efeito da demo contra a verdade (cerca de 5 min)
```

## Num teste de verdade

1. Preencha o [plano](plano-do-experimento.md) **antes** do envio: métrica, amostra, prazo, regra de parada e de decisão.
2. Sorteie os grupos (não por ordem de cadastro nem por canal).
3. Se for olhar no meio, use a fronteira de O'Brien-Fleming do plano, nunca p < 0,05 a cada dia.
4. Decida pela ponta de baixo do intervalo. Se o intervalo cruza o zero, o resultado é "não deu para saber", e não "empate".

## Algo mudou

| Sintoma | O que fazer |
| --- | --- |
| `test_resultados_md_atual` falhou | o código mudou e o relatório não: `python -m experimento relatorio` e confira o diff |
| O LTV do projeto 12 mudou | troque `LTV_CLIENTE` em `experimento/base.py` e regenere o relatório |
| O valor da demo parece alto demais | confira o efeito ajustado contra a diferença crua no relatório; se forem parecidos, o ajuste não está pegando a confusão |

## Antes de usar um número para decidir

- **O valor da demo é causal só no gerador.** Em dado real, interesse que não aparece em nenhum sinal gravado continua
  inflando o valor. Trate como teto.
- **A fronteira de O'Brien-Fleming foi calibrada para 28 dias de envio igual.** Com outro ritmo, recalibre.
