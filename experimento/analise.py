"""Análise no fim do prazo: teste de hipótese, intervalo de confiança e a decisão em reais."""
from dataclasses import dataclass

from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest

ALFA = 0.05


@dataclass(frozen=True)
class Resultado:
    n_a: int
    sucessos_a: int
    n_b: int
    sucessos_b: int
    taxa_a: float
    taxa_b: float
    diferenca: float            # pontos percentuais, B menos A
    ic_baixo: float
    ic_alto: float
    aumento_relativo: float
    z: float
    p_valor: float
    significativo: bool
    demos_a_mais_por_1000: float
    valor_por_1000: tuple[float, float, float]   # (pessimista, central, otimista), pelo intervalo
    decisao: str


def analisar(sucessos_a: int, n_a: int, sucessos_b: int, n_b: int, valor_por_demo: float,
             alfa: float = ALFA) -> Resultado:
    """Teste z de duas proporções (bicaudal) e intervalo de Newcombe para a diferença B − A.

    Decisão: só troca a campanha se o intervalo inteiro está acima de zero; o valor por 1.000 leads
    usa as pontas do intervalo, não só o ponto central.
    """
    z, p = proportions_ztest([sucessos_b, sucessos_a], [n_b, n_a], alternative="two-sided")
    baixo, alto = confint_proportions_2indep(sucessos_b, n_b, sucessos_a, n_a, method="newcomb",
                                             compare="diff", alpha=alfa)
    ta, tb = sucessos_a / n_a, sucessos_b / n_b
    dif = tb - ta
    valores = tuple(x * 1000 * valor_por_demo for x in (baixo, dif, alto))
    if baixo > 0:
        decisao = "adotar a versão B"
    elif alto < 0:
        decisao = "manter a versão A: B é pior"
    else:
        decisao = "manter a versão A: a diferença não se separa do acaso"
    return Resultado(n_a, sucessos_a, n_b, sucessos_b, ta, tb, dif, baixo, alto, dif / ta, float(z), float(p),
                     bool(p < alfa), dif * 1000, valores, decisao)
