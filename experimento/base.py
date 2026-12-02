"""A base real do experimento: os leads do gerador (projeto 01, v1.1.1, semente 42) e o valor de uma demo.

O gerador não tem experimento nenhum: a população, a taxa de partida e o valor vêm dele; o resultado do
teste é simulado sobre essa base, com o efeito verdadeiro declarado em EFEITO_VERDADEIRO.
"""
from dataclasses import dataclass
from functools import lru_cache

import pandas as pd
from novatech.config import Config
from novatech.generate import generate

# LTV de receita de um cliente novo pela curva de retenção (projeto 12, customer-cohorts-rfm)
LTV_CLIENTE = 126_950.0


@dataclass(frozen=True)
class Base:
    leads: pd.DataFrame          # os leads que recebem a campanha (ainda não convertidos)
    taxa_demo: float             # pedido de demo hoje: a taxa do grupo de controle
    conversao_com_demo: float    # lead que pediu demo e virou conta
    conversao_sem_demo: float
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
    # uma demo a mais muda a conversão de "sem demo" para "com demo"; a conta assina na taxa média
    valor = (com - sem) * vira_cliente * LTV_CLIENTE
    return Base(alvo.reset_index(drop=True), alvo["requested_demo"].mean(), com, sem, vira_cliente, valor)
