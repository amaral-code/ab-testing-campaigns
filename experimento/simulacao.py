"""O experimento simulado sobre a base real e os dois erros comuns, medidos em milhares de repetições.

- espiar: olhar o resultado todo dia e parar no primeiro p < 0,05
- amostra pequena: pouco poder e, quando dá significativo, um efeito inflado
"""
import numpy as np
import pandas as pd

from .analise import analisar
from .base import Base

SEMENTE = 13
# o efeito que a versão B tem de verdade na simulação: +25% sobre a taxa de pedido de demo
EFEITO_VERDADEIRO = 0.25
DIAS = 28  # a campanha sai em ondas diárias durante 4 semanas
Z = 1.959963984540054  # bicaudal, 5%


def sortear_grupos(b: Base, semente: int = SEMENTE) -> pd.DataFrame:
    """Divide os leads reais ao meio, por sorteio, e simula quem pediu demo em cada versão."""
    rng = np.random.default_rng(semente)
    leads = b.leads.sample(frac=1, random_state=semente).reset_index(drop=True)
    leads["grupo"] = np.where(np.arange(len(leads)) < len(leads) // 2, "A", "B")
    leads["dia"] = rng.integers(1, DIAS + 1, len(leads))
    taxa = np.where(leads["grupo"] == "A", b.taxa_demo, b.taxa_demo * (1 + EFEITO_VERDADEIRO))
    leads["pediu_demo"] = rng.random(len(leads)) < taxa
    return leads[["lead_id", "grupo", "dia", "pediu_demo"]]


def experimento(b: Base, semente: int = SEMENTE):
    g = sortear_grupos(b, semente)
    s = g.groupby("grupo")["pediu_demo"].agg(["sum", "size"])
    return g, analisar(int(s.loc["A", "sum"]), int(s.loc["A", "size"]), int(s.loc["B", "sum"]), int(s.loc["B", "size"]),
                       b.valor_por_demo)


def _z(xa, na, xb, nb):
    """Teste z de duas proporções com variância combinada, vetorizado (o mesmo do proportions_ztest)."""
    p = (xa + xb) / (na + nb)
    erro = np.sqrt(p * (1 - p) * (1 / na + 1 / nb))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(erro > 0, (xb / nb - xa / na) / erro, 0.0)


def poder_empirico(p0: float, n_por_grupo: int, efeito: float, repeticoes: int = 20_000, semente: int = SEMENTE) -> float:
    rng = np.random.default_rng(semente)
    xa = rng.binomial(n_por_grupo, p0, repeticoes)
    xb = rng.binomial(n_por_grupo, p0 * (1 + efeito), repeticoes)
    return float((np.abs(_z(xa, n_por_grupo, xb, n_por_grupo)) > Z).mean())


def _caminhos(p0: float, n_total: int, efeito: float, repeticoes: int, rng) -> tuple:
    """Contagens acumuladas dia a dia: (sucessos A, n A, sucessos B, n B), cada uma repetições × DIAS."""
    por_dia = np.full(DIAS, n_total // 2 // DIAS)
    por_dia[: (n_total // 2) % DIAS] += 1
    na = np.cumsum(por_dia)
    xa = np.cumsum(rng.binomial(por_dia, p0, (repeticoes, DIAS)), axis=1)
    xb = np.cumsum(rng.binomial(por_dia, p0 * (1 + efeito), (repeticoes, DIAS)), axis=1)
    return xa, na, xb, na


def fronteira_obf(p0: float, n_total: int, repeticoes: int = 40_000, semente: int = SEMENTE + 1) -> float:
    """Constante c da fronteira de O'Brien-Fleming (|z| > c·√(K/k) no dia k) que segura 5% de falso positivo
    olhando todo dia. Calibrada por simulação de testes A/A, com uma semente própria."""
    rng = np.random.default_rng(semente)
    z = _z(*_caminhos(p0, n_total, 0.0, repeticoes, rng))
    escala = np.sqrt(DIAS / np.arange(1, DIAS + 1))
    # o pior |z|/escala de cada caminho: c é o quantil de 95%
    return float(np.quantile(np.max(np.abs(z) / escala, axis=1), 0.95))


def espiar(p0: float, n_total: int, repeticoes: int = 20_000, semente: int = SEMENTE) -> pd.DataFrame:
    """Falso positivo (testes A/A, sem efeito) e poder (efeito verdadeiro) de três formas de olhar."""
    c = fronteira_obf(p0, n_total)
    escala = np.sqrt(DIAS / np.arange(1, DIAS + 1))
    linhas = []
    for nome, efeito in (("falso positivo (A/A)", 0.0), ("poder (efeito de +25%)", EFEITO_VERDADEIRO)):
        rng = np.random.default_rng(semente)
        z = np.abs(_z(*_caminhos(p0, n_total, efeito, repeticoes, rng)))
        linhas.append({"medida": nome,
                       "só no fim": (z[:, -1] > Z).mean(),
                       "todo dia, para no 1º p < 0,05": (z > Z).any(axis=1).mean(),
                       "todo dia, com O'Brien-Fleming": (z > c * escala).any(axis=1).mean()})
    out = pd.DataFrame(linhas).set_index("medida")
    out.attrs["c"] = c
    return out


def amostra_pequena(p0: float, efeito: float = EFEITO_VERDADEIRO, tamanhos=(150, 300, 600, 1500, 3173),
                    repeticoes: int = 20_000, semente: int = SEMENTE) -> pd.DataFrame:
    """Poder e o exagero: quando dá significativo a favor de B, quanto o aumento medido passa do verdadeiro."""
    rng = np.random.default_rng(semente)
    linhas = []
    for n in tamanhos:
        xa = rng.binomial(n, p0, repeticoes)
        xb = rng.binomial(n, p0 * (1 + efeito), repeticoes)
        z = _z(xa, n, xb, n)
        venceu = z > Z
        medido = (xb / n) / np.where(xa > 0, xa / n, np.nan) - 1
        linhas.append({"por_grupo": n, "poder": (np.abs(z) > Z).mean(),
                       "aumento_medido_quando_venceu": np.nanmean(medido[venceu]),
                       "exagero": np.nanmean(medido[venceu]) / efeito})
    return pd.DataFrame(linhas).set_index("por_grupo")
