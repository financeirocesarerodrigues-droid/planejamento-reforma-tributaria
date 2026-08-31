#!/usr/bin/env python3
"""
Gera os 5 graficos do relatorio da Reforma Tributaria na paleta
Cesar & Rodrigues Consultoria Contabil.

Uso:
    python3 gerar_graficos.py dados.json ./saida

Saidas: d_beneficio.png, d_clientes.png, d_fornec.png, d_media.png, d_linha.png
Requer: matplotlib, numpy.
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# ---- paleta do escritorio ----
GOLD, GOLD_L, GOLD_D = "#C9A227", "#E8C55C", "#8C7318"
GRAY, TXT = "#58595B", "#4F4F4E"
GRID = "#E3DCC7"
EIXO = "#D9D2BE"

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": TXT,
                     "axes.labelcolor": TXT, "xtick.color": TXT, "ytick.color": TXT})


def brl(v):
    return ("R$ %s" % format(v, ",.2f")).replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v):
    return ("%.2f" % v).replace(".", ",") + "%"


def limpar(ax):
    ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(EIXO)


def donut(caminho, titulo, valores, rotulos, cores):
    fig, ax = plt.subplots(figsize=(7.4, 3.3), dpi=200)
    valores = [v if v > 0 else 0.0001 for v in valores]
    cunhas, _ = ax.pie(valores, colors=cores, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
    for cunha, v in zip(cunhas, valores):
        if v < 3:
            continue
        ang = np.deg2rad((cunha.theta1 + cunha.theta2) / 2)
        ax.text(0.79 * np.cos(ang), 0.79 * np.sin(ang), pct(v),
                ha="center", va="center", fontsize=8, fontweight="bold", color="white")
    ax.set_title(titulo, fontsize=8.5, fontweight="bold", pad=6, color=TXT)
    ax.legend(cunhas, rotulos, loc="upper center", bbox_to_anchor=(0.5, 1.0),
              ncol=len(rotulos), frameon=False, fontsize=6.5,
              handlelength=1.1, handleheight=0.8)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(caminho, transparent=True)
    plt.close(fig)


def grafico_media(caminho, media_a, media_b):
    fig, ax = plt.subplots(figsize=(7.4, 2.6), dpi=200)
    vals = [media_a, media_b]
    labs = ["Continuar no DAS\n(Opção A)", "Sair do DAS\n(Opção B)"]
    barras = ax.bar(labs, vals, color=[GOLD, GRAY], width=0.42, edgecolor="white")
    topo = max(vals) * 1.25
    for b, v in zip(barras, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + topo * 0.025, brl(v),
                ha="center", fontsize=8.5, fontweight="bold", color=TXT)
    ax.set_ylim(0, topo)
    ax.set_title("Custo médio por ano com os novos impostos (CBS + IBS)",
                 fontsize=8.5, fontweight="bold", pad=10, color=TXT)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: brl(v)))
    limpar(ax)
    ax.tick_params(axis="x", labelsize=7.2, length=0)
    ax.tick_params(axis="y", labelsize=6.4, length=0)
    fig.tight_layout()
    fig.savefig(caminho, transparent=True)
    plt.close(fig)


def grafico_linha(caminho, anos, unif, hib):
    fig, ax = plt.subplots(figsize=(7.4, 3.2), dpi=200)
    ax.plot(anos, unif, color=GOLD, marker="o", markersize=3.8, linewidth=2,
            label="Continuar no DAS (Opção A)")
    ax.plot(anos, hib, color=GRAY, marker="o", markersize=3.8, linewidth=2,
            label="Sair do DAS (Opção B)")
    ax.set_title("Quanto a empresa pagaria em cada ano da transição",
                 fontsize=8.5, fontweight="bold", pad=26, color=TXT)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.075), ncol=2,
              frameon=False, fontsize=7)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: brl(v)))
    topo = max(max(unif), max(hib))
    passo = 10000
    ax.set_yticks(range(0, int(topo * 1.12) + passo, passo))
    ax.set_ylim(-topo * 0.02, topo * 1.10)
    ax.set_xlim(anos[0] - 0.3, anos[-1] + 0.3)
    limpar(ax)
    ax.tick_params(labelsize=6.4, length=0)
    fig.tight_layout()
    fig.savefig(caminho, transparent=True)
    plt.close(fig)


def main():
    if len(sys.argv) < 3:
        sys.exit("Uso: python3 gerar_graficos.py dados.json ./saida")
    with open(sys.argv[1], encoding="utf-8") as f:
        d = json.load(f)
    saida = sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    p = lambda n: os.path.join(saida, n)

    donut(p("d_beneficio.png"), "Como está dividido o seu faturamento",
          [d["pct_sem_beneficio"], d["pct_com_beneficio"]],
          ["Receita SEM benefício fiscal (alíquota cheia)",
           "Receita COM benefício fiscal"],
          [GOLD, GRAY])

    donut(p("d_clientes.png"), "Para quem a empresa vende",
          [d["vendas_pf"], d["vendas_simples"], d["vendas_lucro"]],
          ["Pessoas físicas (consumidor final)",
           "Empresas do Simples/MEI",
           "Empresas do Lucro Real/Presumido"],
          [GOLD, GRAY, GOLD_L])

    donut(p("d_fornec.png"), "De quem a empresa compra",
          [d["compras_simples"], d["compras_lucro"]],
          ["Fornecedores do Simples Nacional",
           "Fornecedores do Lucro Real/Presumido"],
          [GRAY, GOLD])

    grafico_media(p("d_media.png"), d["media_unificado"], d["media_hibrido"])

    anos = d.get("anos", list(range(2026, 2034)))
    grafico_linha(p("d_linha.png"), anos, d["serie_unificado"], d["serie_hibrido"])

    print("Graficos gerados em %s" % saida)


if __name__ == "__main__":
    main()
