# -*- coding: utf-8 -*-
"""Converte HTML em PDF usando um navegador Chromium já instalado na máquina
(Microsoft Edge ou Google Chrome), via o protocolo DevTools (CDP).

Substitui o weasyprint: assim o script continua 100% em Python, sem arrastar
as bibliotecas nativas do GTK (Pango/Cairo/GDK-PixBuf) que o weasyprint
exige no Windows e que não vêm com o Python nem se resolvem empacotando um
Python portátil — teriam que ser embutidas à parte.

Não precisa baixar nenhum navegador: usa o Edge que já vem com o Windows
(ou o Chrome, se presente). Só precisa do pacote `websocket-client`
(puro Python, sem dependências nativas).

Cópia idêntica ao chromium_pdf.py de laudo-reforma-pj/scripts — duplicado
aqui de propósito para que cada skill continue autocontida.
"""
import base64
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time

import websocket

CM_PARA_POL = 1 / 2.54

CANDIDATOS_WINDOWS = [
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
CANDIDATOS_MAC = [
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]
CANDIDATOS_LINUX = ["microsoft-edge", "microsoft-edge-stable", "google-chrome",
                     "google-chrome-stable", "chromium", "chromium-browser"]


def localizar_navegador():
    env = os.environ.get("CHROME_PATH") or os.environ.get("EDGE_PATH")
    if env and os.path.exists(env):
        return env
    sistema = platform.system()
    if sistema == "Windows":
        candidatos = CANDIDATOS_WINDOWS
    elif sistema == "Darwin":
        candidatos = CANDIDATOS_MAC
    else:
        candidatos = CANDIDATOS_LINUX
    for c in candidatos:
        if sistema == "Linux":
            achado = shutil.which(c)
            if achado:
                return achado
        elif os.path.exists(c):
            return c
    sys.exit(
        "Nenhum navegador baseado em Chromium (Microsoft Edge ou Google Chrome) foi "
        "encontrado nesta máquina. Instale o Edge (já vem com o Windows) ou defina a "
        "variável de ambiente CHROME_PATH apontando para o executável do navegador.")


def _esperar_porta(arquivo_porta, tempo_limite=15):
    fim = time.time() + tempo_limite
    while time.time() < fim:
        if os.path.exists(arquivo_porta):
            with open(arquivo_porta, encoding="utf-8") as f:
                linhas = f.read().splitlines()
            if linhas and linhas[0].isdigit():
                return int(linhas[0])
        time.sleep(0.1)
    sys.exit("Não foi possível iniciar o navegador em modo headless (timeout).")


def html_para_pdf(html, destino, margens_cm=(1.8, 1.6, 2.0, 1.6),
                   largura_cm=21.0, altura_cm=29.7, cabecalho_html="<span></span>",
                   rodape_html=None):
    """Renderiza `html` e grava o PDF em `destino`.

    margens_cm = (topo, direita, baixo, esquerda). rodape_html pode usar
    <span class="pageNumber"></span> e <span class="totalPages"></span>.
    """
    navegador = localizar_navegador()
    destino = os.path.abspath(destino)
    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)

    tmp = tempfile.mkdtemp(prefix="cr_pdf_")
    try:
        html_path = os.path.join(tmp, "doc.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        perfil = os.path.join(tmp, "perfil")
        arquivo_porta = os.path.join(perfil, "DevToolsActivePort")

        proc = subprocess.Popen([
            navegador, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--hide-scrollbars", "--remote-debugging-port=0",
            "--remote-allow-origins=*",
            f"--user-data-dir={perfil}", "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            porta = _esperar_porta(arquivo_porta)
            import urllib.request
            req = urllib.request.Request(f"http://127.0.0.1:{porta}/json/new",
                                          method="PUT", data=b"")
            with urllib.request.urlopen(req, timeout=10) as resp:
                alvo = json.loads(resp.read())
            ws = websocket.create_connection(alvo["webSocketDebuggerUrl"], timeout=30)
            try:
                def chamar(id_, metodo, params=None):
                    ws.send(json.dumps({"id": id_, "method": metodo, "params": params or {}}))
                    while True:
                        msg = json.loads(ws.recv())
                        if msg.get("id") == id_:
                            return msg

                chamar(1, "Page.enable")
                url_arquivo = "file:///" + html_path.replace("\\", "/")
                ws.send(json.dumps({"id": 2, "method": "Page.navigate",
                                    "params": {"url": url_arquivo}}))
                while True:
                    msg = json.loads(ws.recv())
                    if msg.get("method") == "Page.loadEventFired":
                        break

                topo, direita, baixo, esquerda = margens_cm
                resultado = chamar(3, "Page.printToPDF", {
                    "landscape": False,
                    "printBackground": True,
                    "preferCSSPageSize": False,
                    "paperWidth": largura_cm * CM_PARA_POL,
                    "paperHeight": altura_cm * CM_PARA_POL,
                    "marginTop": topo * CM_PARA_POL,
                    "marginBottom": baixo * CM_PARA_POL,
                    "marginLeft": esquerda * CM_PARA_POL,
                    "marginRight": direita * CM_PARA_POL,
                    "displayHeaderFooter": bool(rodape_html),
                    "headerTemplate": cabecalho_html,
                    "footerTemplate": rodape_html or "<span></span>",
                })
                if "result" not in resultado:
                    sys.exit(f"Falha ao gerar PDF: {resultado}")
                with open(destino, "wb") as f:
                    f.write(base64.b64decode(resultado["result"]["data"]))
            finally:
                ws.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    finally:
        for _ in range(10):
            try:
                shutil.rmtree(tmp, ignore_errors=False)
                break
            except OSError:
                time.sleep(0.3)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    return destino


def main():
    if len(sys.argv) < 3:
        sys.exit("Uso: python gerar_pdf.py entrada.html saida.pdf [rodape]")
    entrada, saida = sys.argv[1], sys.argv[2]
    rodape_nome = sys.argv[3] if len(sys.argv) > 3 else "Cesar & Rodrigues Consultoria Contábil"
    with open(entrada, encoding="utf-8") as f:
        html = f.read()
    footer_html = (
        "<div style=\"font-family:'DejaVu Sans',Arial,sans-serif;font-size:7pt;"
        "color:#9A9384;width:100%;text-align:center;\">"
        f"{rodape_nome} &middot; página <span class='pageNumber'></span> de "
        "<span class='totalPages'></span></div>")
    html_para_pdf(html, saida, rodape_html=footer_html)
    print(f"PDF gerado: {saida}")


if __name__ == "__main__":
    main()
