"""Os quatro gráficos do README. Vermelho só para o erro; percentual com vírgula."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sem janela: roda no CI
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np

from . import desenho as D
from . import simulacao as S
from .base import Base

AZUL, CINZA, VERMELHO, VERDE = "#2A6FDB", "#9AA5B1", "#C8372D", "#2E8B57"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3,
                     "font.size": 10})
PCT = mtick.FuncFormatter(lambda v, _: f"{v * 100:.0f}%")


def _br(v: float, casas: int = 1) -> str:
    return f"{v:.{casas}f}".replace(".", ",")


def _salvar(fig, caminho: Path):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)


def tamanho(b: Base, caminho: Path):
    p0, base = b.taxa_demo, len(b.leads)
    aumentos = np.linspace(0.10, 0.50, 81)
    total = [2 * D.amostra_por_grupo(p0, a) for a in aumentos]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(aumentos, total, color=AZUL, lw=2.4)
    ax.axhline(base, color=VERMELHO, lw=1.2, ls="--")
    ax.text(0.47, base * 1.12, f"base disponível: {base:,} leads".replace(",", "."), color=VERMELHO, ha="right")
    mde = D.menor_efeito(p0, base // 2)
    ax.axvline(mde, color="#555", lw=0.8, ls=":")
    ax.text(mde + 0.005, 25_000, f"menor efeito que a base\ninteira detecta: +{_br(mde * 100)}%", fontsize=9)
    ax.set_yscale("log")
    ax.set_yticks([2_000, 4_000, 6_000, 10_000, 20_000, 30_000])
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".")))
    ax.yaxis.set_minor_formatter(mtick.NullFormatter())
    ax.xaxis.set_major_formatter(PCT)
    ax.set_xlabel(f"aumento relativo que se quer detectar (partindo de {_br(p0 * 100)}% de pedido de demo)")
    ax.set_ylabel("leads no teste (A + B)")
    ax.set_title("Tamanho de amostra para 80% de poder e 5% de significância", loc="left", fontweight="bold")
    _salvar(fig, caminho)


def espiar(b: Base, caminho: Path, repeticoes: int = 20_000):
    p0, n = b.taxa_demo, len(b.leads)
    rng = np.random.default_rng(S.SEMENTE)
    z = np.abs(S._z(*S._caminhos(p0, n, 0.0, repeticoes, rng)))
    c = S.fronteira_obf(p0, n)
    escala = np.sqrt(S.DIAS / np.arange(1, S.DIAS + 1))
    dias = np.arange(1, S.DIAS + 1)
    todo_dia = np.maximum.accumulate(z > S.Z, axis=1).mean(axis=0)
    obf = np.maximum.accumulate(z > c * escala, axis=1).mean(axis=0)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(dias, todo_dia, color=VERMELHO, lw=2.4, label="olhar todo dia e parar no primeiro p < 0,05")
    ax.plot(dias, obf, color=VERDE, lw=2.4, label="olhar todo dia com a fronteira de O'Brien-Fleming")
    ax.axhline(0.05, color="#333", lw=1, ls="--")
    ax.text(1, 0.058, "5%: o erro combinado no plano", fontsize=9)
    ax.annotate(f"{_br(todo_dia[-1] * 100)}%", (dias[-1], todo_dia[-1]), xytext=(5, 0), textcoords="offset points",
                va="center", color=VERMELHO, fontweight="bold")
    ax.yaxis.set_major_formatter(PCT)
    ax.set_xlabel("dia da campanha")
    ax.set_ylabel("testes A/A já declarados vencedores")
    ax.set_title(f"Espiar o resultado: {repeticoes:,} testes sem efeito nenhum".replace(",", "."),
                 loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.92))
    _salvar(fig, caminho)


def amostra_pequena(b: Base, caminho: Path):
    t = S.amostra_pequena(b.taxa_demo)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.4))
    x = [str(n) for n in t.index]
    a1.bar(x, t["poder"], color=[VERMELHO if p < 0.8 else AZUL for p in t["poder"]])
    a1.axhline(0.8, color="#333", lw=1, ls="--")
    a1.yaxis.set_major_formatter(PCT)
    a1.set_title("Poder: chance de detectar o efeito de +25%", loc="left", fontweight="bold")
    a1.set_xlabel("leads por grupo")
    a2.bar(x, t["aumento_medido_quando_venceu"], color=[VERMELHO if e > 1.2 else AZUL for e in t["exagero"]])
    a2.axhline(S.EFEITO_VERDADEIRO, color="#333", lw=1, ls="--", label="efeito verdadeiro: +25%")
    a2.legend(frameon=False, loc="upper right")
    a2.yaxis.set_major_formatter(PCT)
    a2.set_title("Aumento medido quando o teste \"deu certo\"", loc="left", fontweight="bold")
    a2.set_xlabel("leads por grupo")
    for ax, col in ((a1, "poder"), (a2, "aumento_medido_quando_venceu")):
        for i, v in enumerate(t[col]):
            ax.text(i, v, f"{_br(v * 100, 0)}%", ha="center", va="bottom", fontsize=9)
    _salvar(fig, caminho)


def resultado(b: Base, caminho: Path):
    _, r = S.experimento(b)
    verdadeiro = b.taxa_demo * S.EFEITO_VERDADEIRO
    fig, ax = plt.subplots(figsize=(10, 2.8))
    ax.errorbar([r.diferenca], [0], xerr=[[r.diferenca - r.ic_baixo], [r.ic_alto - r.diferenca]], fmt="o", color=AZUL,
                capsize=8, lw=2.4, ms=9)
    ax.axvline(0, color="#333", lw=1)
    ax.axvline(verdadeiro, color=VERDE, lw=1.2, ls="--")
    ax.text(verdadeiro, 0.32, f" efeito verdadeiro: +{_br(verdadeiro * 100, 2)} p.p.", color=VERDE, fontsize=9)
    ax.text(r.diferenca, -0.32, f"medido: +{_br(r.diferenca * 100, 2)} p.p., IC 95% de {_br(r.ic_baixo * 100, 2)} "
            f"a {_br(r.ic_alto * 100, 2)}", ha="center", fontsize=9)
    ax.set_ylim(-0.5, 0.5)
    ax.set_yticks([])
    ax.set_xlim(-0.01, 0.07)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{_br(v * 100, 0)} p.p."))
    ax.set_title("Pedido de demo, B menos A, no experimento simulado", loc="left", fontweight="bold")
    _salvar(fig, caminho)


def todos(b: Base, pasta: Path) -> list[Path]:
    saidas = {"1-tamanho-de-amostra.png": tamanho, "2-resultado.png": resultado, "3-espiar.png": espiar,
              "4-amostra-pequena.png": amostra_pequena}
    for nome, f in saidas.items():
        f(b, pasta / nome)
    return [pasta / n for n in saidas]
