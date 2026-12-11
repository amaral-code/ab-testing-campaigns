"""A base real do experimento: os leads do gerador (projeto 01, v1.1.1, semente 42) e o valor de uma demo.

O gerador não tem experimento nenhum: a população, a taxa de partida e o valor vêm dele; o resultado do
teste é simulado sobre essa base, com o efeito verdadeiro declarado em EFEITO_VERDADEIRO.
"""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np  # noqa: F401  (usado dentro da fórmula da regressão)
import pandas as pd
import statsmodels.formula.api as smf
from novatech.config import Config
from novatech.generate import generate

# LTV de receita de um cliente novo pela curva de retenção, com horizonte de 10 anos (projeto 12 v1.2.0,
# customer-cohorts-rfm). Era R$ 126.950 com a cauda até o infinito, que superestimava 17%.
LTV_CLIENTE = 109_634.0
# sinais gravados do lead: o interesse, que não é gravado, só age na conversão por eles
SINAIS = ("C(industry) + C(company_size) + C(seniority) + C(channel) + np.minimum(page_views, 20)"
          " + np.minimum(email_opens, 10) + attended_webinar")


def efeito_ajustado(leads: pd.DataFrame) -> float:
    """Quanto a demo muda a conversão de quem não pediu, descontado o interesse do lead.

    Regressão logística da conversão na demo e nos sinais gravados; média, nos leads sem demo, da conversão
    prevista com demo menos a prevista sem. A diferença crua (com demo − sem demo) exagerava de 21% a 31%
    em 5 seeds; esta erra de -5% a +10% contra a verdade do gerador (experimentos/valor_da_demo.py).
    """
    df = leads.assign(convertido=(leads["status"] == "convertido").astype(int))
    m = smf.logit(f"convertido ~ requested_demo + {SINAIS}", data=df).fit(disp=0)
    sem = df[df["requested_demo"] == 0]
    return float((m.predict(sem.assign(requested_demo=1)) - m.predict(sem)).mean())


@dataclass(frozen=True)
class Base:
    leads: pd.DataFrame          # os leads que recebem a campanha (ainda não convertidos)
    taxa_demo: float             # pedido de demo hoje: a taxa do grupo de controle
    conversao_com_demo: float    # lead que pediu demo e virou conta
    conversao_sem_demo: float
    efeito_da_demo: float        # quanto a demo muda a conversão, descontado o interesse do lead
    conta_vira_cliente: float    # conta que chegou a assinar
    valor_por_demo: float        # receita esperada de uma demo a mais, em R$


@lru_cache(maxsize=1)
def base() -> Base:
    d = generate(Config())
    leads = d["leads"]
    alvo = leads[leads["status"] != "convertido"][["lead_id", "channel", "created_date", "requested_demo"]].copy()
    com = (leads.loc[leads["requested_demo"] == 1, "status"] == "convertido").mean()
    sem = (leads.loc[leads["requested_demo"] == 0, "status"] == "convertido").mean()
    contas = d["accounts"]["account_id"]
    assinaram = d["subscriptions"]["account_id"].unique()
    vira_cliente = contas.isin(assinaram).mean()
    # uma demo a mais muda a conversão pelo efeito causal, e não pela diferença crua; a conta assina na taxa média
    efeito = efeito_ajustado(leads)
    valor = efeito * vira_cliente * LTV_CLIENTE
    return Base(alvo.reset_index(drop=True), alvo["requested_demo"].mean(), com, sem, efeito, vira_cliente, valor)
