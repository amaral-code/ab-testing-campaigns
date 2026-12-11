"""Desenho, análise e simulações: os números do README e as contas conferidas por outro caminho."""
import math

import numpy as np
import pytest
from scipy import stats

from experimento import desenho as D
from experimento import simulacao as S
from experimento.__main__ import RAIZ, resultados_md
from experimento.analise import analisar
from experimento.base import base


@pytest.fixture(scope="module")
def b():
    return base()


# ---------- base ----------

def test_base_real_do_gerador(b):
    assert len(b.leads) == 6347 and b.leads["lead_id"].is_unique
    assert round(b.taxa_demo, 4) == 0.0945
    assert round(b.conversao_com_demo, 3) == 0.464 and round(b.conversao_sem_demo, 3) == 0.165
    assert round(b.valor_por_demo) == 12_906


# ---------- desenho ----------

def test_tamanho_de_amostra_bate_com_a_formula_classica(b):
    # 2·asin(√p) tem variância 1/n em cada grupo, então a diferença tem 2/n: n = 2·(z_a/2 + z_b)² / h²
    p0, p1 = b.taxa_demo, b.taxa_demo * 1.25
    h = 2 * math.asin(math.sqrt(p1)) - 2 * math.asin(math.sqrt(p0))
    n = 2 * (stats.norm.ppf(0.975) + stats.norm.ppf(0.80)) ** 2 / h**2
    assert D.amostra_por_grupo(p0, 0.25) == math.ceil(n) == 2664


def test_base_nao_comporta_menos_de_mais_23_por_cento(b):
    c = D.cenarios(b.taxa_demo, len(b.leads)).set_index("aumento")
    assert c.loc[0.20, "total"] == 8168 and not c.loc[0.20, "cabe_na_base"]
    assert c.loc[0.25, "cabe_na_base"]
    mde = D.menor_efeito(b.taxa_demo, len(b.leads) // 2)
    assert round(mde, 3) == 0.228
    # ida e volta: o menor efeito precisa exatamente da base
    assert abs(D.amostra_por_grupo(b.taxa_demo, mde) - len(b.leads) // 2) <= 1


# ---------- análise ----------

def test_teste_z_igual_ao_do_scipy():
    r = analisar(273, 3173, 393, 3174, valor_por_demo=1)
    # o mesmo z pela tabela 2x2 sem correção: z² = qui-quadrado
    qui, p, *_ = stats.chi2_contingency([[393, 3174 - 393], [273, 3173 - 273]], correction=False)
    assert r.z**2 == pytest.approx(qui) and r.p_valor == pytest.approx(p)


def test_decisao_pelo_intervalo():
    assert analisar(100, 1000, 150, 1000, 1).decisao == "adotar a versão B"
    assert analisar(100, 1000, 110, 1000, 1).decisao.startswith("manter a versão A: a diferença")
    assert analisar(150, 1000, 100, 1000, 1).decisao == "manter a versão A: B é pior"


def test_resultado_do_experimento_simulado(b):
    grupos, r = S.experimento(b)
    assert grupos["lead_id"].is_unique and set(grupos["lead_id"]) == set(b.leads["lead_id"])
    assert (r.n_a, r.sucessos_a, r.n_b, r.sucessos_b) == (3173, 273, 3174, 393)
    assert round(r.ic_baixo, 4) == 0.0227 and round(r.ic_alto, 4) == 0.0529
    # o intervalo cobre o efeito verdadeiro; o ponto central, não
    verdadeiro = b.taxa_demo * S.EFEITO_VERDADEIRO
    assert r.ic_baixo < verdadeiro < r.ic_alto and r.diferenca > verdadeiro * 1.5
    assert r.decisao == "adotar a versão B"


# ---------- os dois erros ----------

def test_poder_simulado_confirma_o_calculado(b):
    n = D.amostra_por_grupo(b.taxa_demo, 0.25)
    assert S.poder_empirico(b.taxa_demo, n, 0.25) == pytest.approx(0.80, abs=0.015)


def test_espiar_multiplica_o_falso_positivo(b):
    e = S.espiar(b.taxa_demo, len(b.leads))
    fp = e.loc["falso positivo (A/A)"]
    assert fp["só no fim"] == pytest.approx(0.05, abs=0.006)
    assert round(fp["todo dia, para no 1º p < 0,05"], 3) == 0.278
    assert fp["todo dia, com O'Brien-Fleming"] == pytest.approx(0.05, abs=0.006)
    # a fronteira custa pouco poder
    poder = e.loc["poder (efeito de +25%)"]
    assert poder["só no fim"] - poder["todo dia, com O'Brien-Fleming"] < 0.03


def test_amostra_pequena_exagera_o_efeito(b):
    t = S.amostra_pequena(b.taxa_demo)
    assert round(t.loc[300, "poder"], 3) == 0.157 and round(t.loc[300, "exagero"], 1) == 3.4
    assert t["exagero"].is_monotonic_decreasing and t.loc[3173, "exagero"] < 1.15


def test_z_vetorizado_igual_ao_do_statsmodels():
    from statsmodels.stats.proportion import proportions_ztest
    z = S._z(np.array([273]), 3173, np.array([393]), 3174)[0]
    assert z == pytest.approx(proportions_ztest([393, 273], [3174, 3173])[0])


# ---------- o que está versionado ----------

def test_resultados_md_atual():
    sem_data = lambda t: t.split("\n", 3)[3]
    assert sem_data((RAIZ / "docs/resultados.md").read_text(encoding="utf-8")) == sem_data(resultados_md())


def test_plano_tem_a_regra_de_parada_calculada(b):
    plano = (RAIZ / "docs/plano-do-experimento.md").read_text(encoding="utf-8")
    c = S.fronteira_obf(b.taxa_demo, len(b.leads))
    assert f"{c:.3f}".replace(".", ",") in plano and "6.347" in plano and "2.664" in plano


@pytest.mark.xfail(strict=True, reason="achado: valor da demo pela diferença crua e com o LTV antigo do projeto 12")
def test_valor_da_demo_e_causal_e_usa_o_ltv_atual(b):
    # a diferença crua (29,9 pontos) mistura a demo com o interesse do lead; ajustada pelos sinais gravados, 24,7
    # (a verdade do gerador é 23,7). O LTV do projeto 12 v1.2.0 é R$ 109.634, com horizonte de 10 anos
    assert round(b.efeito_da_demo, 3) == 0.247
    assert round(b.valor_por_demo) == round(b.efeito_da_demo * b.conta_vira_cliente * 109_634)
