---
name: importar-dominio-reforma
description: "Importa Balancete, D.R.E., Movimentação de Entrada e Saída, SPED Fiscal/EFD-Contribuições e PGDAS-D exportados do Domínio Sistemas (Excel, texto ou PDF) e monta automaticamente os dados de entrada das skills laudo-reforma-pj e relatorio-reforma-cliente — a 'porta única' da ferramenta de Planejamento Tributário da Reforma. Use sempre que o usuário anexar qualquer um desses arquivos brutos, mesmo sem escrever nada além de anexar — não espere um pedido explícito de laudo/relatório para acionar. Prefira esta skill a laudo-reforma-pj ou relatorio-reforma-cliente sempre que os arquivos anexados forem brutos do Domínio/PGDAS-D: ela decide sozinha se o cliente é PJ (Real/Presumido) ou Simples e já continua para a skill certa."
---

# Importação Domínio -> Reforma Tributária

Esta skill é a porta de entrada da ferramenta "Planejamento Tributário para a
Reforma" do escritório: em vez de o contador ler o Balancete, a D.R.E. e a
Movimentação de Entrada e Saída na mão e digitar cada número no
`params.json`, os scripts abaixo leem os arquivos exportados do Domínio
diretamente e devolvem os blocos já prontos.

Validado em 31/08/2026 contra o `exemplo_params.json` da skill
`laudo-reforma-pj` (que é o params.json real já usado no laudo entregue à
BLK): **0 divergências** em 13 campos do bloco `dre`, 16 despesas
creditáveis (R$ 857.100,97) e 13 NCMs (R$ 8.754.584,40) -- tudo batendo até
o centavo. E contra o PGDAS-D real da Samar (RPA, RBT12, composição do DAS).

## Gatilho

O usuário anexa (em qualquer combinação) arquivos do Domínio -- nomes típicos:
`Balancete ... .xls`, `D. R. E. ... .xls`, `Movimentação de Entrada e Saída
... .xls`, `Entradas ... .xls`, `Saídas ... .xls`, um `.txt` de SPED Fiscal
(EFD ICMS/IPI) ou EFD-Contribuições (PIS/COFINS), ou um PDF de `PGDAS-D`.
**Isso já é gatilho suficiente por si só** -- não é preciso pedir nada em
texto junto; anexar já significa "processa isso". Também dispara com pedido
explícito: "roda o simulador", "analisa esse cliente", "refaz o laudo desse
mês", "gera/atualiza o laudo ou relatório da Reforma para o cliente X".

## Passo 1 -- Descobrir o regime e escolher a rota

- Tem Balancete + D.R.E. (sem PGDAS-D)? -> PJ fora do Simples. Pergunte (ou
  confirme pelo cadastro) se é Lucro Real ou Lucro Presumido -- isso muda a
  classificação de crédito no Passo 2.
- Tem PGDAS-D? -> Simples Nacional. Vá direto para `parse_pgdasd.py` e depois
  para a skill `relatorio-reforma-cliente`.
- Os dois juntos (matriz/filial em regimes diferentes, ou migração de
  regime em análise) -> trate cada CNPJ/regime separadamente, um
  `params.json` ou `dados.json` por caso.

Se faltar Balancete+D.R.E. (para PJ) ou PGDAS-D (para Simples), **peça o que
falta antes de simular** -- nunca invente número.

## Passo 2 -- Rodar os parsers

Os três scripts abaixo ficam em `scripts/` desta skill. Se a pasta não
existir ainda (primeira vez que a skill roda numa sessão nova), grave cada
bloco de código no caminho indicado antes de executar -- depois disso eles
ficam disponíveis como qualquer outro script da skill.

Arquivos `.xls` antigos do Domínio (formato OLE2/BIFF) são convertidos
sozinhos para `.xlsx` via LibreOffice (`soffice --headless --convert-to
xlsx`) na primeira leitura -- confirme que `soffice` está disponível no
PATH; se não estiver, converta manualmente antes.

### PJ fora do Simples (Lucro Real ou Presumido)

```bash
python3 scripts/parse_dominio_pj.py \
  --dre "D. R. E. <CLIENTE> <PERIODO>.xls" \
  --balancete "Balancete <CLIENTE> <PERIODO>.xls" \
  --movimentacao "Movimentação de Entrada e Saída <CLIENTE> <PERIODO>.xls" \
  --regime lucro_real \
  --out params_<cliente>_importado.json
```

Isso gera o bloco `dre` (receita bruta, deduções, CMV, LAIR, crédito
presumido de ICMS, ICMS destacado nas vendas), a lista `despesas_creditaveis`
classificada (já credita hoje / passa a creditar / excluída) e
`produtos_ncm` (vendas, ICMS, PIS, COFINS e IPI por NCM, só CFOPs de venda).
Use `--regime lucro_presumido` para clientes do PIS/COFINS cumulativo -- a
regra do script já marca tudo como `credita_piscofins_hoje: false`.

**Leia o campo `_conferencia`** do JSON gerado antes de seguir: ele traz a
soma de vendas/compras e tributos apurados na Movimentação, para bater com a
receita bruta da D.R.E. -- é a mesma conciliação exigida no Passo 1 de
`laudo-reforma-pj/SKILL.md`. Se a diferença for maior que frete/IPI
destacado, pare e investigue antes de montar o laudo.

O que o script **não** preenche (continua vindo do cadastro/ranking já
montado pelo escritório, planilha "Análise_<Cliente>"): `empresa`,
`periodo`, `escritorio`, `clientes`, `compras`, `estabelecimentos`,
`rotulos`, `premissas`, `textos`. Copie os blocos gerados (`dre`,
`despesas_creditaveis`, `produtos_ncm`) para dentro do `params.json` completo
de `laudo-reforma-pj` e complete o resto manualmente, seguindo
`laudo-reforma-pj/references/metodologia-calculo.md` e `estrutura-do-laudo.md`.

### Simples Nacional

```bash
python3 scripts/parse_pgdasd.py "PGDAS-D <CLIENTE> <PERIODO>.pdf" --out pgdasd_<cliente>.json
```

Extrai CNPJ, razão social, período, RPA (receita do PA), RBT12, composição
do DAS por tributo (IRPJ/CSLL/COFINS/PIS/INSS-CPP/ICMS/IPI/ISS) e o total
declarado. Alimenta o "situação real" que `relatorio-reforma-cliente/SKILL.md`
pede no Passo 1 ("Declarações PGDAS-D: é a situação real da empresa").

### Conferência cruzada opcional (SPED)

```bash
python3 scripts/parse_sped.py --fiscal "<SPED FISCAL EFD ICMS-IPI>.txt" \
  --contribuicoes "<EFD-CONTRIBUIÇÕES PIS-COFINS>.txt" --out sped_<cliente>.json
```

Lê os registros de apuração (E110 do SPED Fiscal; M200/M210/M600/M610 do
EFD-Contribuições) e devolve os totais para bater com o que saiu do
Balancete/D.R.E. **Isto é conferência, não apuração oficial** -- nunca
apresente esses números ao cliente como o tributo efetivamente devido; use
só para validar se o `params.json` está coerente.

## Passo 3 -- Acionar a skill certa

Com os dados extraídos e conferidos, siga normalmente:

- PJ fora do Simples -> skill `laudo-reforma-pj`, a partir do Passo 2 dela
  (montar o `params.json` completo) -- os blocos `dre`/`despesas_creditaveis`/
  `produtos_ncm` já vêm prontos deste passo.
- Simples Nacional -> skill `relatorio-reforma-cliente`, a partir do Passo 1
  dela, usando o JSON do PGDAS-D como a "situação real" e (se houver) o PDF
  do simulador/e-auditoria e o ranking de clientes/fornecedores como hoje.

## O que esta skill nunca faz

- Não inventa situação tributária de cliente/fornecedor (Simples/não
  optante/exterior) -- isso continua vindo da consulta cadastral já feita
  pelo escritório (planilha "Análise_<Cliente>", aba "Cadastro Tributário").
- Não decide sozinha se uma despesa gera crédito -- aplica a regra de
  `laudo-reforma-pj/references/metodologia-calculo.md` por palavra-chave e
  sinaliza o resultado; o consultor confere antes de publicar.
- Não escreve os textos interpretativos do laudo.
- Não trata os totais do SPED como apuração definitiva.

## scripts/parse_dominio_pj.py

```python
#!/usr/bin/env python3
"""
Parser de importacao Dominio -> params.json (skill laudo-reforma-pj)

Le os exports padrao do Dominio Sistemas (Balancete, D.R.E. e Movimentacao de
Entrada e Saida, em .xls/.xlsx) e monta os blocos "dre", "despesas_creditaveis"
e "produtos_ncm" do params.json usado pela skill laudo-reforma-pj, seguindo as
regras de references/metodologia-calculo.md.

Uso:
    python3 parse_dominio_pj.py \\
        --dre "D. R. E. BLK 012026 A 062026.xlsx" \\
        --balancete "Balancete BLK 012026 A 062026.xlsx" \\
        --movimentacao "Movimentacao de Entrada e Saida BLK 012026 A 062026.xlsx" \\
        --regime lucro_real \\
        --out params_importado.json

Arquivos .xls antigos (OLE2/BIFF) do Dominio devem ser convertidos para .xlsx
antes (o proprio script tenta converter com o LibreOffice se encontrar `soffice`
no PATH e o arquivo de entrada terminar em .xls).
"""
import argparse
import json
import subprocess
import sys
import unicodedata
from pathlib import Path

import openpyxl

# ---------------------------------------------------------------------------
# Utilitarios gerais
# ---------------------------------------------------------------------------

def norm(s):
    """Maiusculas, sem acento, sem espaco duplicado -- para comparar rotulos."""
    if s is None:
        return ""
    s = str(s).strip().upper()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return " ".join(s.split())


def to_xlsx(path: Path) -> Path:
    """Converte .xls legado do Dominio (OLE2/BIFF) para .xlsx via LibreOffice."""
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        return path
    out_dir = path.parent / "_convertido"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / (path.stem + ".xlsx")
    if out_path.exists():
        return out_path
    r = subprocess.run(
        ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(out_dir), str(path)],
        capture_output=True, text=True, timeout=120,
    )
    if not out_path.exists():
        raise RuntimeError(f"Falha ao converter {path.name} para xlsx:\n{r.stdout}\n{r.stderr}")
    return out_path


def load_sheet(path: Path):
    path = to_xlsx(Path(path))
    wb = openpyxl.load_workbook(path, data_only=True)
    return wb.active, wb


# ---------------------------------------------------------------------------
# DRE do Dominio -> bloco "dre" + "despesas_creditaveis"
# ---------------------------------------------------------------------------

DRE_DEDUCOES = {
    "(-) DEVOLUCAO DE VENDA DE MERCADORIAS": "devolucoes",
    "(-) DEVOLUCAO DE VENDAS": "devolucoes",
    "(-) IPI": "ipi",
    "(-) ICMS": "icms",
    "(-) ISS": "iss",
    "(-) COFINS": "cofins",
    "(-) PIS": "pis",
}

CMV_HEADERS = {"(-) CMV", "(-) CMV/CSV", "(-) CUSTO DOS SERVICOS PRESTADOS", "(-) CPV"}

LAIR_HEADERS = {
    "= RESULTADO DO EXERCICIO ANTES DO IR E CSLL",
    "= LUCRO OU PREJUIZO ANTES DO IR E CSLL",
    "= RESULTADO ANTES DO IR E CSLL",
}

SECOES_DESPESA = {
    "DESPESAS COM VENDAS",
    "DESPESAS ADMINISTRATIVAS",
    "(+/-) RECEITAS E DESPESAS FINANCEIRAS",
    "(-) DESPESAS COM VENDAS",
    "(-) DESPESAS ADMINISTRATIVAS",
}
FIM_SECAO_DESPESA = {
    "(-) OUTRAS RECEITAS OPERACIONAIS", "OUTRAS RECEITAS OPERACIONAIS",
    "= LUCRO OU PREJUIZO OPERACIONAL", "(-) DESPESAS NAO OPERACIONAIS",
}

EXCLUIR_KEYWORDS = [
    "SALARIO", "ORDENADO", "13", "FERIAS", "INSS", "FGTS", "PROVISAO",
    "DEPRECIA", "AMORTIZA",
    "TAXA", "TRIBUTARIA", "IPTU", "IPVA",
    "JUROS", "TARIFA", "DESCONTO CONCEDIDO", "VARIACAO CAMBIAL",
    "AMOSTRA", "BRINDE",
    "FUNDO SOCIAL", "FUNDO EDUCA", "FUNDO",
    "PRO LABORE", "PRO-LABORE",
]
CREDITA_HOJE_KEYWORDS = ["FRETE", "CARRETO", "ENERGIA", "ALUGUEL", "ALUGUEIS", "ALUGUÉIS"]

CREDITO_PRESUMIDO_KEYWORDS = ["CREDITO PRESUMIDO"]


def classificar_despesa(desc_norm: str):
    for kw in EXCLUIR_KEYWORDS:
        if kw in desc_norm:
            return "excluir"
    for kw in CREDITA_HOJE_KEYWORDS:
        if kw in desc_norm:
            return "ja_credita"
    return "passa_a_creditar"


def parse_dre(path, regime: str):
    ws, _ = load_sheet(path)
    rows = list(ws.iter_rows(values_only=True))

    dre = {}
    despesas = []
    despesas_excluidas = []
    secao_atual = None
    credito_presumido_total = 0.0
    contrapartidas_total = 0.0

    for row in rows:
        header = row[0] if row and row[0] not in (None, "") else None
        detalhe = row[2] if len(row) > 2 and row[2] not in (None, "", "\xa0") else None
        valor = row[12] if len(row) > 12 else None

        label_bruto = header if header is not None else detalhe
        if label_bruto is None:
            continue
        if not norm(label_bruto):
            continue

        if header is not None:
            hn = norm(header)
            if hn == "RECEITA BRUTA" and isinstance(valor, (int, float)):
                dre["receita_bruta"] = round(float(valor), 2)
            elif hn in CMV_HEADERS and isinstance(valor, (int, float)):
                dre["cmv"] = round(abs(float(valor)), 2)
            elif hn in LAIR_HEADERS and isinstance(valor, (int, float)):
                dre["lair"] = round(float(valor), 2)
            elif hn in SECOES_DESPESA:
                secao_atual = hn
                continue
            elif hn in FIM_SECAO_DESPESA:
                secao_atual = None

        if detalhe is not None and isinstance(valor, (int, float)):
            dn = norm(detalhe)
            for chave, campo in DRE_DEDUCOES.items():
                if dn == chave:
                    dre[campo] = round(abs(float(valor)), 2)
                    break

            if any(kw in dn for kw in CREDITO_PRESUMIDO_KEYWORDS):
                credito_presumido_total += float(valor)

            if secao_atual is not None:
                classe = classificar_despesa(dn)
                item = {"nome": str(detalhe).strip().title(), "valor": round(abs(float(valor)), 2)}
                if classe == "excluir":
                    if "FUNDO" in dn:
                        contrapartidas_total += abs(float(valor))
                    despesas_excluidas.append(item)
                elif classe == "ja_credita":
                    item["credita_piscofins_hoje"] = True
                    item["obs"] = "Ja creditavel"
                    despesas.append(item)
                else:
                    item["credita_piscofins_hoje"] = False
                    item["obs"] = ("PIS/COFINS cumulativo -- nada credita hoje"
                                    if regime == "lucro_presumido" else "Passa a gerar credito integral")
                    despesas.append(item)

    dre["credito_presumido_icms"] = round(credito_presumido_total, 2)
    dre["contrapartidas_beneficio"] = round(contrapartidas_total, 2)
    dre.setdefault("iss", 0.0)

    fundidas = {}
    ordem = []
    for it in despesas:
        chave = it["nome"]
        if chave not in fundidas:
            fundidas[chave] = dict(it)
            ordem.append(chave)
        else:
            fundidas[chave]["valor"] = round(fundidas[chave]["valor"] + it["valor"], 2)
    despesas = [fundidas[k] for k in ordem]

    if regime == "lucro_presumido":
        for it in despesas:
            it["credita_piscofins_hoje"] = False
            if "obs" not in it or it["obs"] == "Ja creditavel":
                it["obs"] = "PIS/COFINS cumulativo -- nada credita hoje"

    return dre, despesas, despesas_excluidas


# ---------------------------------------------------------------------------
# Movimentacao de Entrada e Saida -> produtos_ncm (por NCM, so vendas)
# ---------------------------------------------------------------------------

CFOPS_VENDA_PADRAO = {5101, 5102, 5103, 5104, 5105, 5109, 6101, 6102, 6103, 6104, 6105, 6106,
                      6108, 6109, 6110, 6117, 6119}
CFOPS_COMPRA_PADRAO = {1101, 1102, 1111, 1113, 1120, 1122, 1124, 1125, 1126, 1128, 1131, 1132,
                       1135, 1151, 1152, 1153, 1154, 1301, 1303, 1353, 1407, 1551, 1556, 1933,
                       2101, 2102, 2111, 2113, 2120, 2122, 2124, 2125, 2126, 2128, 2131, 2132,
                       2135, 2151, 2152, 2153, 2154, 2301, 2303, 2353, 2407, 2551, 2556, 2933,
                       3101, 3102, 3126, 3127, 3128, 3129, 3949}


def formatar_ncm(ncm_raw: str) -> str:
    digitos = "".join(c for c in ncm_raw if c.isdigit())
    if len(digitos) == 8:
        return f"{digitos[0:4]}.{digitos[4:6]}.{digitos[6:8]}"
    return ncm_raw


def _find_header_row(ws):
    for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        vals = [norm(c) for c in row if c is not None]
        if "NCM" in vals and "CFOP" in vals:
            return i, row
    raise RuntimeError("Nao encontrei a linha de cabecalho (NCM/CFOP) na Movimentacao.")


def _fix_merged_header_offset(ws, header_row_idx, col_index, sample=25):
    """Alguns relatorios do Dominio mesclam a celula de cabecalho sobre duas
    colunas fisicas; o rotulo fica na coluna da esquerda mas os VALORES das
    linhas de dado caem na coluna da direita. Detecta isso amostrando linhas
    de dado e desloca +1 quando necessario."""
    if col_index is None:
        return col_index
    vistos_aqui = 0
    vistos_prox = 0
    for row in ws.iter_rows(min_row=header_row_idx + 1, max_row=header_row_idx + 1 + sample * 3, values_only=True):
        if col_index >= len(row):
            continue
        if row[col_index] not in (None, ""):
            vistos_aqui += 1
        if col_index + 1 < len(row) and row[col_index + 1] not in (None, ""):
            vistos_prox += 1
        if vistos_aqui + vistos_prox >= sample:
            break
    if vistos_aqui == 0 and vistos_prox > 0:
        return col_index + 1
    return col_index


def parse_movimentacao(path, cfops_venda=None, cfops_compra=None):
    cfops_venda = cfops_venda or CFOPS_VENDA_PADRAO
    cfops_compra = cfops_compra or CFOPS_COMPRA_PADRAO

    ws, _ = load_sheet(path)
    header_row_idx, header_row = _find_header_row(ws)
    cols = {norm(c): i for i, c in enumerate(header_row) if c is not None}

    def col(*names):
        for n in names:
            if n in cols:
                return _fix_merged_header_offset(ws, header_row_idx, cols[n])
        return None

    i_cfop = col("CFOP")
    i_ncm = col("NCM")
    i_prod = col("PRODUTO")
    i_valprod = col("R$ PRODUTO", "VALOR PRODUTO")
    i_icms = col("R$ ICMS")
    i_pis = col("R$ PIS")
    i_cofins = col("R$ COFINS")
    i_ipi = col("R$ IPI")

    vendas = {}
    compras_por_cfop = {}
    tot_venda = {"valor": 0.0, "icms": 0.0, "pis": 0.0, "cofins": 0.0, "ipi": 0.0, "linhas": 0}
    tot_compra = {"valor": 0.0, "linhas": 0}

    for row in ws.iter_rows(min_row=header_row_idx + 1, values_only=True):
        if row is None or i_cfop is None or i_cfop >= len(row):
            continue
        cfop_raw = row[i_cfop]
        if cfop_raw in (None, ""):
            continue
        try:
            cfop = int(cfop_raw)
        except (ValueError, TypeError):
            continue

        def g(i):
            if i is None or i >= len(row) or row[i] is None:
                return 0.0
            try:
                return float(row[i])
            except (ValueError, TypeError):
                return 0.0

        valor = g(i_valprod)
        icms = g(i_icms)
        pis = g(i_pis)
        cofins = g(i_cofins)
        ipi = g(i_ipi)

        if cfop in cfops_venda:
            ncm_raw = str(row[i_ncm]).strip() if i_ncm is not None and row[i_ncm] else "SEM NCM"
            ncm = formatar_ncm(ncm_raw)
            prod = str(row[i_prod]).strip() if i_prod is not None and row[i_prod] else ncm
            desc = prod.split(" - ", 1)[-1] if " - " in prod else prod
            d = vendas.setdefault(ncm, {"desc": desc, "valor": 0.0, "icms": 0.0, "pis": 0.0, "cofins": 0.0, "ipi": 0.0})
            d["valor"] += valor
            d["icms"] += icms
            d["pis"] += pis
            d["cofins"] += cofins
            d["ipi"] += ipi
            tot_venda["valor"] += valor
            tot_venda["icms"] += icms
            tot_venda["pis"] += pis
            tot_venda["cofins"] += cofins
            tot_venda["ipi"] += ipi
            tot_venda["linhas"] += 1
        elif cfop in cfops_compra:
            d = compras_por_cfop.setdefault(cfop, {"valor": 0.0, "linhas": 0})
            d["valor"] += valor
            d["linhas"] += 1
            tot_compra["valor"] += valor
            tot_compra["linhas"] += 1

    produtos_ncm = sorted(
        (
            [ncm, d["desc"], round(d["valor"], 2), round(d["icms"], 2), round(d["pis"], 2),
             round(d["cofins"], 2), round(d["ipi"], 2)]
            for ncm, d in vendas.items()
        ),
        key=lambda x: -x[2],
    )
    return produtos_ncm, tot_venda, compras_por_cfop, tot_compra


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dre", required=True)
    ap.add_argument("--balancete")
    ap.add_argument("--movimentacao")
    ap.add_argument("--regime", choices=["lucro_real", "lucro_presumido"], default="lucro_real")
    ap.add_argument("--out", default="params_importado.json")
    args = ap.parse_args()

    dre, despesas, excluidas = parse_dre(args.dre, args.regime)
    saida = {"regime": args.regime, "dre": dre, "despesas_creditaveis": despesas}

    if args.movimentacao:
        produtos_ncm, tot_venda, compras_por_cfop, tot_compra = parse_movimentacao(args.movimentacao)
        saida["produtos_ncm"] = produtos_ncm
        dre["icms_destacado_vendas"] = round(tot_venda["icms"], 2)
        dre["iss_destacado_vendas"] = 0.0
        saida["_conferencia"] = {
            "receita_bruta_dre": dre.get("receita_bruta"),
            "soma_vendas_movimentacao": round(tot_venda["valor"], 2),
            "icms_destacado_vendas_movimentacao": round(tot_venda["icms"], 2),
            "pis_movimentacao": round(tot_venda["pis"], 2),
            "cofins_movimentacao": round(tot_venda["cofins"], 2),
            "ipi_movimentacao": round(tot_venda["ipi"], 2),
            "linhas_venda": tot_venda["linhas"],
            "soma_compras_movimentacao": round(tot_compra["valor"], 2),
            "linhas_compra": tot_compra["linhas"],
            "compras_por_cfop": {str(k): round(v["valor"], 2) for k, v in sorted(compras_por_cfop.items())},
        }

    saida["_despesas_excluidas_da_lista"] = excluidas

    Path(args.out).write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Gravado: {args.out}")
    print(json.dumps({"dre": dre}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
```

## scripts/parse_pgdasd.py

```python
#!/usr/bin/env python3
"""
Parser de PGDAS-D (Simples Nacional) -> JSON normalizado para a skill
relatorio-reforma-cliente.

Uso:
    python3 parse_pgdasd.py "PGDAS-D DECLARACAO ....pdf" --out pgdasd_extraido.json
"""
import argparse
import json
import re
import subprocess


def pdf_to_text(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout


def _num(s):
    s = s.strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def parse_pgdasd(path):
    txt = pdf_to_text(path)
    d = {}

    m = re.search(r"CNPJ Matriz:\s*([\d./-]+)", txt)
    if m:
        d["cnpj"] = m.group(1).strip()
    m = re.search(r"Nome empresarial:\s*(.+)", txt)
    if m:
        d["razao_social"] = m.group(1).strip()
    m = re.search(r"Per[íi]odo de Apura[cç][ãa]o:\s*([\d/]+)\s*a\s*([\d/]+)", txt)
    if m:
        d["periodo_apuracao"] = {"de": m.group(1), "ate": m.group(2)}

    m = re.search(r"Receita Bruta do PA \(RPA\) - Compet[êe]ncia\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)", txt)
    if m:
        d["rpa_mercado_interno"] = _num(m.group(1))
        d["rpa_mercado_externo"] = _num(m.group(2))
        d["rpa_total"] = _num(m.group(3))

    m = re.search(r"Receita bruta acumulada nos doze meses anteriores\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)", txt)
    if m:
        d["rbt12_interno"] = _num(m.group(1))
        d["rbt12_externo"] = _num(m.group(2))
        d["rbt12_total"] = _num(m.group(3))

    m = re.search(r"Fator r\s*=\s*(.+)", txt)
    if m:
        d["fator_r"] = m.group(1).strip()

    m = re.search(
        r"IRPJ\s+CSLL\s+COFINS\s+PIS/Pasep\s+INSS/CPP\s+ICMS\s+IPI\s+ISS\s+Total\s*\n"
        r"\s*([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)",
        txt,
    )
    if m:
        campos = ["irpj", "csll", "cofins", "pis", "inss_cpp", "icms", "ipi", "iss", "total"]
        d["composicao_das"] = {c: _num(v) for c, v in zip(campos, m.groups())}

    m = re.search(r"Receita Bruta Auferida \(regime compet[êe]ncia\)\s+Valor Total do D[ée]bito Declarado \(R\$\)\s*\n?\s*([\d.,]+)\s+([\d.,]+)", txt)
    if m:
        d["resumo_receita_bruta"] = _num(m.group(1))
        d["resumo_das_total"] = _num(m.group(2))

    m = re.search(r"Munic[íi]pio:\s*(\S+)\s+UF:\s*(\S+)", txt)
    if m:
        d["municipio"] = m.group(1)
        d["uf"] = m.group(2)

    m = re.search(r"Data de abertura no CNPJ:\s*([\d/]+)", txt)
    if m:
        d["data_abertura"] = m.group(1)

    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default="pgdasd_extraido.json")
    args = ap.parse_args()
    d = parse_pgdasd(args.pdf)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(json.dumps(d, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
```

## scripts/parse_sped.py

```python
#!/usr/bin/env python3
"""
Leitura de conciliacao (nao substitui a apuracao oficial) dos arquivos SPED
gerados pelo Dominio -- EFD ICMS/IPI (Fiscal) e EFD-Contribuicoes (PIS/COFINS).

Extrai os totais dos registros de apuracao (E110 e M200/M210/M600/M610) para
cruzar com os valores que saem do Balancete/DRE e da Movimentacao de Entrada e
Saida, conforme o Passo 1 (conciliacao) da skill laudo-reforma-pj.

Uso:
    python3 parse_sped.py --fiscal "...SPEDEFD.txt" --contribuicoes "...PISCOFINS...txt" --out sped_conciliacao.json
"""
import argparse
import json


def ler_registros(path):
    with open(path, "r", encoding="latin-1", errors="replace") as f:
        linhas = f.readlines()
    registros = {}
    for linha in linhas:
        linha = linha.strip()
        if not linha.startswith("|") or not linha.endswith("|"):
            continue
        campos = linha.split("|")[1:-1]
        if not campos:
            continue
        reg = campos[0]
        registros.setdefault(reg, []).append(campos)
    return registros


def numero(s):
    if s in (None, ""):
        return 0.0
    try:
        return float(s.replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0


def parse_fiscal(path):
    regs = ler_registros(path)
    out = {"arquivo": path}

    if "0000" in regs:
        c = regs["0000"][0]
        out["empresa"] = c[5] if len(c) > 5 else None
        out["cnpj"] = c[6] if len(c) > 6 else None
        out["periodo"] = {"inicio": c[3] if len(c) > 3 else None, "fim": c[4] if len(c) > 4 else None}

    if "E110" in regs:
        c = regs["E110"][0]
        campos = ["vl_tot_debitos", "vl_aj_debitos", "vl_tot_aj_debitos", "vl_estornos_cred",
                  "vl_tot_creditos", "vl_aj_creditos", "vl_tot_aj_creditos", "vl_estornos_deb",
                  "vl_sld_credor_ant", "vl_sld_apurado", "vl_tot_ded", "vl_icms_recolher",
                  "vl_sld_credor_transportar", "deb_esp"]
        out["icms_apuracao_e110"] = {k: numero(v) for k, v in zip(campos, c[1:])}

    if "C190" in regs:
        tot_icms = sum(numero(c[5]) for c in regs["C190"] if len(c) > 5)
        tot_bc = sum(numero(c[4]) for c in regs["C190"] if len(c) > 4)
        out["c190_resumo"] = {"linhas": len(regs["C190"]), "soma_base_icms": round(tot_bc, 2), "soma_icms": round(tot_icms, 2)}

    for reg in ("C100", "0200", "0150"):
        if reg in regs:
            out[f"qtd_{reg}"] = len(regs[reg])

    return out


def parse_contribuicoes(path):
    regs = ler_registros(path)
    out = {"arquivo": path}

    if "0000" in regs:
        c = regs["0000"][0]
        out["empresa"] = c[7] if len(c) > 7 else None
        out["cnpj"] = c[8] if len(c) > 8 else None
        out["periodo"] = {"inicio": c[5] if len(c) > 5 else None, "fim": c[6] if len(c) > 6 else None}

    if "M200" in regs:
        c = regs["M200"][0]
        campos = ["vl_tot_contrib_nc_periodo", "vl_tot_creditos_desc", "vl_tot_contrib_nc_devida",
                  "vl_retencao_nc", "vl_out_ded_nc", "vl_contrib_nc_recolher"]
        out["pis_apuracao_m200"] = {k: numero(v) for k, v in zip(campos, c[1:])}

    if "M600" in regs:
        c = regs["M600"][0]
        campos = ["vl_tot_contrib_nc_periodo", "vl_tot_creditos_desc", "vl_tot_contrib_nc_devida",
                  "vl_retencao_nc", "vl_out_ded_nc", "vl_contrib_nc_recolher"]
        out["cofins_apuracao_m600"] = {k: numero(v) for k, v in zip(campos, c[1:])}

    for reg, nome in (("M105", "pis_creditos_m105"), ("M505", "cofins_creditos_m505")):
        if reg in regs:
            out[nome] = {"linhas": len(regs[reg]),
                         "soma_base_credito": round(sum(numero(c[6]) for c in regs[reg] if len(c) > 6), 2)}

    if "C170" in regs:
        out["qtd_itens_c170"] = len(regs["C170"])

    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fiscal", help="EFD ICMS/IPI (SPED Fiscal)")
    ap.add_argument("--contribuicoes", help="EFD-Contribuicoes (PIS/COFINS)")
    ap.add_argument("--out", default="sped_conciliacao.json")
    args = ap.parse_args()

    out = {}
    if args.fiscal:
        out["fiscal_icms_ipi"] = parse_fiscal(args.fiscal)
    if args.contribuicoes:
        out["contribuicoes_pis_cofins"] = parse_contribuicoes(args.contribuicoes)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
```

## Verificação

- O `_conferencia` do `parse_dominio_pj.py` bate (diferença só de frete/IPI
  destacado, nunca mais que isso) com a receita bruta da D.R.E.
- Nenhuma despesa de folha, depreciação, tributos/taxas, financeiras,
  amostras/brindes ou fundos entrou em `despesas_creditaveis` (confira em
  `_despesas_excluidas_da_lista`).
- Os totais de PIS/COFINS/ICMS agregados por NCM em `produtos_ncm` fecham
  com os totais gerais da Movimentação.
- Para o Simples: RPA e RBT12 do `parse_pgdasd.py` batem com o PDF original.