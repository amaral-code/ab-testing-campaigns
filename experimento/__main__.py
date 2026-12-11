"""python -m experimento relatorio   desenho, resultado, os dois erros, gráficos e docs/resultados.md"""
import argparse
from datetime import date
from pathlib import Path

from . import desenho as D
from . import graficos
from . import simulacao as S
from .base import LTV_CLIENTE, base

RAIZ = Path(__file__).resolve().parents[1]


def br(v: float, casas: int = 0) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float, casas: int = 1) -> str:
    return br(v * 100, casas) + "%"


def resultados_md() -> str:
    b = base()
    p0, n = b.taxa_demo, len(b.leads)
    _, r = S.experimento(b)
    e = S.espiar(p0, n)
    pq = S.amostra_pequena(p0)
    linhas = ["# Resultados", "",
              f"Gerado por `python -m experimento relatorio` em {date.today():%d/%m/%Y}, com os leads do gerador v1.1.1.", "",
              "## Base", "",
              f"- {br(n)} leads ainda não convertidos recebem a campanha; hoje {pct(p0, 2)} pedem demo.",
              f"- Quem pede demo converte {pct(b.conversao_com_demo)}; quem não pede, {pct(b.conversao_sem_demo)}. "
              f"{pct(b.conta_vira_cliente)} das contas assinam, e o LTV de um cliente novo é R$ {br(LTV_CLIENTE)} "
              "(projeto 12 v1.2.0, horizonte de 10 anos).",
              f"- A diferença crua ({br(100 * (b.conversao_com_demo - b.conversao_sem_demo), 1)} pontos) mistura a demo com o interesse do "
              f"lead. Descontado o interesse pelos sinais gravados (regressão logística), a demo muda a conversão em "
              f"{br(100 * b.efeito_da_demo, 1)} pontos.",
              f"- Valor de uma demo a mais: {pct(b.efeito_da_demo)} × {pct(b.conta_vira_cliente)} × LTV = "
              f"R$ {br(b.valor_por_demo)}.", "",
              "## Desenho (80% de poder, 5% de significância, bicaudal)", "",
              "| Aumento | Taxa de B | Por grupo | Total | Cabe na base |", "| ---: | ---: | ---: | ---: | :---: |"]
    for _, c in D.cenarios(p0, n).iterrows():
        linhas.append(f"| +{pct(c.aumento, 0)} | {pct(c.taxa_b, 2)} | {br(c.por_grupo)} | {br(c.total)} | "
                      f"{'sim' if c.cabe_na_base else 'não'} |")
    linhas += ["", f"Com a base inteira ({br(n // 2)} por grupo), o menor aumento detectável é "
               f"+{pct(D.menor_efeito(p0, n // 2))}.", "",
               "## Resultado do experimento simulado", "",
               f"Efeito verdadeiro na simulação: +{pct(S.EFEITO_VERDADEIRO, 0)} "
               f"(de {pct(p0, 2)} para {pct(p0 * (1 + S.EFEITO_VERDADEIRO), 2)}). Semente {S.SEMENTE}.", "",
               "| | A (atual) | B (nova) |", "| --- | ---: | ---: |",
               f"| Leads | {br(r.n_a)} | {br(r.n_b)} |",
               f"| Pediram demo | {br(r.sucessos_a)} | {br(r.sucessos_b)} |",
               f"| Taxa | {pct(r.taxa_a, 2)} | {pct(r.taxa_b, 2)} |", "",
               f"- Diferença: +{br(r.diferenca * 100, 2)} p.p. (+{pct(r.aumento_relativo)}), IC 95% de "
               f"{br(r.ic_baixo * 100, 2)} a {br(r.ic_alto * 100, 2)} p.p.",
               f"- z = {br(r.z, 2)}, p-valor = {r.p_valor:.1e}".replace(".", ",") + ".",
               f"- Por 1.000 leads: {br(r.demos_a_mais_por_1000, 1)} demos a mais, de R$ {br(r.valor_por_1000[0])} "
               f"a R$ {br(r.valor_por_1000[2])} (central R$ {br(r.valor_por_1000[1])}).",
               f"- Decisão: **{r.decisao}**.", "",
               "## Erro 1: espiar o resultado", "",
               f"{br(20_000)} repetições, campanha em {S.DIAS} dias, base inteira. Fronteira de O'Brien-Fleming "
               f"calibrada por simulação: |z| > {br(e.attrs['c'], 3)} × √({S.DIAS}/dia).", "",
               "| | " + " | ".join(e.columns) + " |", "| --- |" + " ---: |" * len(e.columns)]
    linhas += [f"| {m} | " + " | ".join(pct(v) for v in row) + " |" for m, row in e.iterrows()]
    linhas += ["", "## Erro 2: amostra pequena", "",
               "| Por grupo | Poder | Aumento medido quando deu significativo | Exagero |", "| ---: | ---: | ---: | ---: |"]
    linhas += [f"| {br(i)} | {pct(r2.poder)} | +{pct(r2.aumento_medido_quando_venceu)} | {br(r2.exagero, 1)}x |"
               for i, r2 in pq.iterrows()]
    return "\n".join(linhas) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m experimento", description=__doc__)
    p.add_argument("comando", choices=["relatorio"])
    p.parse_args(argv)
    for g in graficos.todos(base(), RAIZ / "imagens"):
        print(g.relative_to(RAIZ).as_posix())
    (RAIZ / "docs").mkdir(exist_ok=True)
    (RAIZ / "docs/resultados.md").write_text(resultados_md(), encoding="utf-8", newline="\n")
    print("docs/resultados.md")


if __name__ == "__main__":
    main()
