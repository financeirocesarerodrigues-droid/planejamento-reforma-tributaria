# Instala, na primeira vez em que uma skill deste plugin precisar, um Python
# portátil (a distribuição "embeddable" oficial da Python Software Foundation)
# com as bibliotecas necessárias — para as skills funcionarem sem exigir
# Python instalado no sistema. Precisa de internet só nesta primeira vez.
#
# Uso: powershell -ExecutionPolicy Bypass -File _runtime/instalar.ps1

$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$pyDir = Join-Path $raiz "python"

if (Test-Path (Join-Path $pyDir "python.exe")) {
    Write-Host "Runtime já instalado em $pyDir"
    exit 0
}

Write-Host "Baixando Python portátil (python.org, ~11 MB)..."
$zip = Join-Path $raiz "python-embed.zip"
Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip" -OutFile $zip
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $pyDir)
Remove-Item $zip

# habilita import de site-packages no Python embutido (vem desabilitado por padrão)
$pth = Join-Path $pyDir "python312._pth"
@"
python312.zip
.
Lib\site-packages

import site
"@ | Set-Content -Path $pth -Encoding ascii

Write-Host "Instalando pip..."
$getpip = Join-Path $raiz "get-pip.py"
Invoke-WebRequest -Uri "https://bootstrap.pypa.io/get-pip.py" -OutFile $getpip
& "$pyDir\python.exe" $getpip --no-warn-script-location
Remove-Item $getpip

Write-Host "Instalando bibliotecas (openpyxl, numpy, pillow, matplotlib, pymupdf, websocket-client)..."
& "$pyDir\python.exe" -m pip install --no-warn-script-location `
    openpyxl numpy pillow matplotlib pymupdf websocket-client

Write-Host "Runtime pronto em $pyDir"
