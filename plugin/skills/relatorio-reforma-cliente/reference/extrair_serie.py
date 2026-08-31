#!/usr/bin/env python3
"""
Extrai a serie ano a ano (2026-2033) do grafico comparativo do relatorio do
Simulador do Simples Nacional, lendo os pixels das duas linhas.

O simulador nao imprime esses valores em texto, so no grafico. Este script
renderiza a pagina em 300 dpi, calibra a escala pelas linhas de grade e le a
posicao vertical de cada serie.

Uso:
    python3 extrair_serie.py relatorio.pdf
    python3 extrair_serie.py relatorio.pdf --media-unif 9719.84 --media-hib 32237.77

Com as medias informadas, a serie e normalizada para fechar exatamente com os
valores impressos no relatorio.

Requer: pymupdf, pillow, numpy. (Renderiza o PDF com o pymupdf — não depende de
nenhum binário externo como o poppler/pdftoppm.)
"""

import argparse
import os
import sys
import tempfile

import fitz
import numpy as np
from PIL import Image

ANOS = list(range(2026, 2034))


def render_paginas(pdf, pasta, dpi=300):
    doc = fitz.open(pdf)
    zoom = dpi / 72.0
    matriz = fitz.Matrix(zoom, zoom)
    caminhos = []
    for i, pagina in enumerate(doc, start=1):
        caminho = os.path.join(pasta, f"pg-{i:02d}.png")
        pagina.get_pixmap(matrix=matriz).save(caminho)
        caminhos.append(caminho)
    return caminhos


def achar_grade(a):
    """Devolve as linhas horizontais de grade (cinza #D9D9D9) da area do grafico."""
    grid = np.abs(a.astype(int) - 217).max(2) < 12
    largura = a.shape[1]
    rows = grid[:, int(largura * 0.28):int(largura * 0.81)].sum(1)
    limite = int(largura * 0.4)
    return [y for y in range(a.shape[0]) if rows[y] > limite]


def extrair_da_pagina(caminho):
    a = np.array(Image.open(caminho).convert("RGB")).astype(int)
    sat = (a.max(2) - a.min(2)) > 60
    if sat.sum() < 3000:
        return None

    r, b = a[:, :, 0], a[:, :, 2]
    serie1 = sat & (b > r + 30)   # regime unificado (roxo no original)
    serie2 = sat & (r > b + 30)   # regime hibrido (rosa no original)
    if serie1.sum() < 800 or serie2.sum() < 800:
        return None

    linhas = achar_grade(a)
    if len(linhas) < 6:
        return None

    # agrupa linhas de grade coladas (antialiasing gera 2px)
    grupos, atual = [], [linhas[0]]
    for y in linhas[1:]:
        if y - atual[-1] <= 2:
            atual.append(y)
        else:
            grupos.append(sum(atual) / len(atual))
            atual = [y]
    grupos.append(sum(atual) / len(atual))
    if len(grupos) < 6:
        return None

    # a pagina pode ter linhas de tabela junto: fica so com a maior sequencia
    # de linhas regularmente espacadas, que e a grade do grafico
    espacos = [grupos[i + 1] - grupos[i] for i in range(len(grupos) - 1)]
    melhor = (0, 0, 0)   # (tamanho, inicio, fim) em indices de grupos
    i = 0
    while i < len(espacos):
        j = i
        while (j + 1 < len(espacos)
               and abs(espacos[j + 1] - espacos[i]) <= espacos[i] * 0.10):
            j += 1
        if j - i + 2 > melhor[0]:
            melhor = (j - i + 2, i, j + 1)
        i = j + 1
    if melhor[0] < 6:
        return None

    grade = grupos[melhor[1]:melhor[2] + 1]
    base = max(grade)                                    # linha do zero
    passo = float(np.median([grade[k + 1] - grade[k] for k in range(len(grade) - 1)]))
    if passo <= 0:
        return None

    ys, xs = np.nonzero(sat)
    x0, x1 = xs.min(), xs.max()
    # as duas linhas atravessam o grafico: cada serie precisa cobrir a largura
    largura = x1 - x0
    for m in (serie1, serie2):
        mx = np.nonzero(m.any(0))[0]
        if len(mx) == 0 or (mx.max() - mx.min()) < largura * 0.6:
            return None
    topo_legenda = ys.min()
    corte = topo_legenda + int((base - topo_legenda) * 0.12)
    serie1[:corte] = False
    serie2[:corte] = False

    def valor(y):
        return (base - y) / passo * 10000.0

    out = {"unificado": [], "hibrido": []}
    for i in range(len(ANOS)):
        x = int(round(x0 + i * (x1 - x0) / (len(ANOS) - 1)))
        for nome, m in (("unificado", serie1), ("hibrido", serie2)):
            col = np.nonzero(m[:, max(x - 2, 0):x + 3].any(1))[0]
            out[nome].append(round(valor(col.mean())) if len(col) else 0)
    return out


def normalizar(valores, media_alvo):
    """Zera 2026 e escala 2027-2033 para bater com a media informada."""
    corpo = valores[1:]
    soma = sum(corpo)
    if soma <= 0 or not media_alvo:
        return [0] + [int(v) for v in corpo]
    fator = (media_alvo * 7) / soma
    return [0] + [round(v * fator) for v in corpo]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--media-unif", type=float, default=None)
    ap.add_argument("--media-hib", type=float, default=None)
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        dados = None
        for pagina in render_paginas(args.pdf, tmp):
            dados = extrair_da_pagina(pagina)
            if dados:
                print("Grafico encontrado em: %s" % os.path.basename(pagina))
                break
        if not dados:
            sys.exit("Grafico comparativo nao localizado. Informe a serie manualmente.")

    unif = normalizar(dados["unificado"], args.media_unif)
    hib = normalizar(dados["hibrido"], args.media_hib)

    print("\n  Ano   Opcao A (DAS)   Opcao B (fora do DAS)")
    for ano, u, h in zip(ANOS, unif, hib):
        print("  %d   %13s   %21s" % (ano, "%.2f" % u, "%.2f" % h))

    print("\nMedia 2027-2033 — Opcao A: %.2f" % (sum(unif[1:]) / 7))
    print("Media 2027-2033 — Opcao B: %.2f" % (sum(hib[1:]) / 7))
    print("\nJSON:")
    print('  "serie_unificado": %s,' % unif)
    print('  "serie_hibrido": %s' % hib)
    print("\nConfira se as medias batem com as impressas no relatorio de origem.")


if __name__ == "__main__":
    main()
