# -*- coding: utf-8 -*-
"""Extrai o texto de um PDF, preservando o layout — substitui `pdftotext -layout`
(poppler-utils) por pymupdf, para não depender de nenhum binário externo.

Uso:  python pdf_para_texto.py arquivo.pdf
"""
import sys

import fitz


def main():
    if len(sys.argv) != 2:
        sys.exit("Uso: python pdf_para_texto.py arquivo.pdf")
    doc = fitz.open(sys.argv[1])
    for pagina in doc:
        sys.stdout.write(pagina.get_text("text", sort=True))


if __name__ == "__main__":
    main()
