"""Quanto da diferença de conversão entre quem pede demo e quem não pede é causada pela demo?

O valor de uma demo a mais usava a diferença crua (46,4% contra 16,5%). Mas quem tem mais interesse pede mais demo e
também converte mais por outros caminhos (visitas, e-mails abertos, webinar). O gerador (projeto 01) sabe a verdade:
a demo soma 1,35 ao logit da conversão. Para cada seed, compara nos leads que não pediram demo:
- crua: conversão com demo − sem demo;
- ajustada: regressão logística com os sinais gravados do lead, efeito médio de ligar a demo (o que se faria com dado real);
- verdade: a fórmula do gerador com e sem a demo.

    python experimentos/valor_da_demo.py 42 1 2 3 4     # grava resultados/valor_da_demo.csv
"""
import csv
import sys
from pathlib import Path

import novatech.leads as NL
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from novatech.config import Config
from novatech.generate import generate

RAIZ = Path(__file__).resolve().parents[1]
SINAIS = ("C(industry) + C(company_size) + C(seniority) + C(channel) + np.minimum(page_views, 20)"
          " + np.minimum(email_opens, 10) + attended_webinar")


def efeito_ajustado(leads: pd.DataFrame) -> float:
    """Efeito médio de ligar a demo nos leads que não pediram, por regressão logística com os sinais gravados."""
    df = leads.assign(convertido=(leads["status"] == "convertido").astype(int))
    m = smf.logit(f"convertido ~ requested_demo + {SINAIS}", data=df).fit(disp=0)
    sem = df[df["requested_demo"] == 0]
    return float((m.predict(sem.assign(requested_demo=1)) - m.predict(sem)).mean())


def verdade(leads: pd.DataFrame) -> pd.Series:
    """Efeito da demo em cada lead pela fórmula do gerador (o interesse só age pelos sinais gravados)."""
    idx = {n: i for i, n in enumerate(NL.INDUSTRIES)}
    logit = (-2.45 + NL.INDUSTRY_EFFECT[leads["industry"].map(idx)]
             + NL.SIZE_EFFECT[leads["company_size"].map({s: i for i, s in enumerate(NL.SIZES)})]
             + NL.SENIORITY_EFFECT[leads["seniority"].map({s: i for i, s in enumerate(NL.SENIORITY)})]
             + leads["channel"].map(NL.CHANNEL_EFFECT)
             + 0.07 * np.minimum(leads["page_views"], 20) + 0.08 * np.minimum(leads["email_opens"], 10)
             + 0.45 * leads["attended_webinar"])
    return 1 / (1 + np.exp(-(logit + 1.35))) - 1 / (1 + np.exp(-logit))


def medir(seed: int) -> dict:
    leads = generate(Config(seed=seed))["leads"]
    conv = leads["status"] == "convertido"
    sem = leads["requested_demo"] == 0
    return {"seed": seed,
            "crua": round(float(conv[~sem].mean() - conv[sem].mean()), 4),
            "ajustada": round(efeito_ajustado(leads), 4),
            "verdade": round(float(verdade(leads[sem]).mean()), 4)}


def main(seeds: list[int]) -> None:
    linhas = []
    for s in seeds:
        linhas.append(medir(s))
        print(linhas[-1], flush=True)
    (RAIZ / "resultados").mkdir(exist_ok=True)
    with open(RAIZ / "resultados" / "valor_da_demo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)
    df = pd.DataFrame(linhas)
    for c in ("crua", "ajustada"):
        erro = df[c] / df["verdade"] - 1
        print(f"{c}: erro contra a verdade de {erro.min():+.0%} a {erro.max():+.0%}")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or [42])
