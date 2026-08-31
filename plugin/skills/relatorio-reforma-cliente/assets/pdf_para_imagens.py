# -*- coding: utf-8 -*-
"""Rasteriza as páginas de um PDF em PNG, para conferência visual — substitui
`pdftoppm -png` (poppler-utils) por pymupdf, sem depender de binário externo.

Uso:  python pdf_para_imagens.py arquivo.pdf ./saida [dpi]
"""
import os
import sys

import fitz


def main():
    if len(sys.argv) < 3:
        sys.exit("Uso: python pdf_para_imagens.py arquivo.pdf ./saida [dpi]")
    pdf, pasta = sys.argv[1], sys.argv[2]
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 70
    os.makedirs(pasta, exist_ok=True)
    doc = fitz.open(pdf)
    zoom = dpi / 72.0
    matriz = fitz.Matrix(zoom, zoom)
    for i, pagina in enumerate(doc, start=1):
        caminho = os.path.join(pasta, f"pg-{i:02d}.png")
        pagina.get_pixmap(matrix=matriz).save(caminho)
        print(caminho)


if __name__ == "__main__":
    main()
