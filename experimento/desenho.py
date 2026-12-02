"""Desenho antes do envio: tamanho de amostra, menor efeito detectável e o que cabe na base."""
import math

import pandas as pd
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

ALFA, PODER = 0.05, 0.80


def amostra_por_grupo(p0: float, aumento_relativo: float, alfa: float = ALFA, poder: float = PODER) -> int:
    """Leads por grupo para detectar p0 → p0 × (1 + aumento) num teste bicaudal."""
    h = proportion_effectsize(p0 * (1 + aumento_relativo), p0)
    return int(-(-NormalIndPower().solve_power(h, alpha=alfa, power=poder, ratio=1) // 1))


def menor_efeito(p0: float, n_por_grupo: int, alfa: float = ALFA, poder: float = PODER) -> float:
    """O menor aumento relativo que n leads por grupo detectam com o poder pedido."""
    h = NormalIndPower().solve_power(None, nobs1=n_por_grupo, alpha=alfa, power=poder, ratio=1)
    # inverte o arcseno de Cohen: h = 2·asin(√p1) − 2·asin(√p0)
    p1 = math.sin(h / 2 + math.asin(math.sqrt(p0))) ** 2
    return p1 / p0 - 1


def cenarios(p0: float, base_disponivel: int) -> pd.DataFrame:
    linhas = []
    for aumento in (0.10, 0.15, 0.20, 0.25, 0.30, 0.50):
        n = amostra_por_grupo(p0, aumento)
        linhas.append({"aumento": aumento, "taxa_b": p0 * (1 + aumento), "por_grupo": n, "total": 2 * n,
                       "cabe_na_base": 2 * n <= base_disponivel})
    return pd.DataFrame(linhas)
