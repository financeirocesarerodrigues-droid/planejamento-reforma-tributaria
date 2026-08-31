# -*- coding: utf-8 -*-
"""Gera a planilha de memória de cálculo, com fórmulas vivas, a partir do params.json.

Uso:  python gerar_xlsx.py params.json

Sete abas. Tudo o que é dado de entrada fica em azul ou amarelo na aba "1. Premissas";
as demais abas são fórmulas que apontam para ela. Alterar uma premissa recalcula o
estudo inteiro no Excel.

Depois de gerar, recalcule para preencher os valores em cache:
    python <skills>/xlsx/scripts/recalc.py Memoria_Calculo_*.xlsx 90
"""
import argparse
import json
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import ANOS, calcular, g, tabela_aliquotas  # noqa: E402

GOLD, TOTC = "B39229", "F3EDDC"
BLUE = Font(name="Arial", size=10, color="0000FF")
PLAIN = Font(name="Arial", size=10)
BOLD = Font(name="Arial", size=10, bold=True)
GREEN = Font(name="Arial", size=10, color="008000")
HDR = Font(name="Arial", size=10, bold=True, color="FFFFFF")
TIT = Font(name="Arial", size=13, bold=True, color="6D5A17")
SUB = Font(name="Arial", size=9, italic=True, color="666666")
YFILL = PatternFill("solid", fgColor="FFFFCC")
HFILL = PatternFill("solid", fgColor=GOLD)
TFILL = PatternFill("solid", fgColor=TOTC)
THIN = Border(bottom=Side(style="thin", color="D9D2BE"))
CUR = 'R$ #,##0.00;[Red]-R$ #,##0.00;"-"'
PCT = "0.00%"


def head(ws, titulo, sub, larguras):
    ws.sheet_view.showGridLines = False
    ws["A1"], ws["A2"] = titulo, sub
    ws["A1"].font, ws["A2"].font = TIT, SUB
    for i, w in enumerate(larguras, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def hrow(ws, r, celulas):
    for i, c in enumerate(celulas, 1):
        cell = ws.cell(r, i, c)
        cell.font, cell.fill = HDR, HFILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 28


def put(ws, r, vals, fmts=None, font=None, fill=None):
    for i, v in enumerate(vals, 1):
        cell = ws.cell(r, i, v)
        cell.font = font or PLAIN
        cell.border = THIN
        if fill:
            cell.fill = fill
        if fmts and i - 1 < len(fmts) and fmts[i - 1]:
            cell.number_format = fmts[i - 1]


def montar(p, r, destino):
    d = p["dre"]
    rot = p.get("rotulos", {})
    emp = p.get("empresa", {})
    per = p.get("periodo", {})
    wb = openpyxl.Workbook()
    P = "'1. Premissas'"

    # ------------------------------------------------------- 1. Premissas
    ws = wb.active
    ws.title = "1. Premissas"
    head(ws, "Premissas e parâmetros do estudo",
         f"{emp.get('nome','')} · período-base {per.get('inicio','')} a {per.get('fim','')} · "
         "células AZUIS e AMARELAS são dados de entrada; as demais são fórmulas",
         [50, 18, 16, 26, 12, 12, 12, 12, 62])

    ws["A4"] = "A. Dados da escrituração do período"
    ws["A4"].font = BOLD
    hrow(ws, 5, ["Conta", "Valor no período", "Média mensal", "% receita bruta",
                 "", "", "", "", "Origem"])
    contas = [
        ("Receita bruta de vendas", g(d, "receita_bruta")),
        ("(-) Devoluções de venda", g(d, "devolucoes")),
        ("(-) IPI", g(d, "ipi")),
        ("(-) ICMS destacado", g(d, "icms")),
        ("(-) ISS", g(d, "iss")),
        ("(-) COFINS", g(d, "cofins")),
        ("(-) PIS", g(d, "pis")),
        (f"(+) {rot.get('beneficio','Crédito presumido de ICMS')}",
         g(d, "credito_presumido_icms")),
        (f"(-) {rot.get('contrapartidas','Contrapartidas do benefício')}",
         g(d, "contrapartidas_beneficio")),
        ("Custo das mercadorias ou serviços vendidos", g(d, "cmv")),
        ("Resultado antes do IRPJ e da CSLL", g(d, "lair")),
        ("ICMS destacado nas notas de venda", g(d, "icms_destacado_vendas", padrao=g(d, "icms"))),
        ("ISS destacado nas notas de venda", g(d, "iss_destacado_vendas", padrao=g(d, "iss"))),
    ]
    LIN = {}
    r_ = 6
    for nome, val in contas:
        LIN[nome] = r_
        put(ws, r_, [nome, val, None, None, None, None, None, None,
                     "Escrituração do cliente — ver aba 7"], [None, CUR, CUR, PCT])
        ws.cell(r_, 2).font = BLUE
        r_ += 1
    REC, DEV, IPI, ICMS, ISS = 6, 7, 8, 9, 10
    COF, PIS, BEN, CON, CMV, LAIR, ICMSD, ISSD = 11, 12, 13, 14, 15, 16, 17, 18

    r_ += 1
    ws.cell(r_, 1, "B. Aquisições que geram crédito de IBS/CBS (LC 214/2025, arts. 47 a 57)").font = BOLD
    r_ += 1
    hrow(ws, r_, ["Aquisição", "Valor no período", "Média mensal",
                  "Gera crédito de PIS/COFINS hoje?", "", "", "", "", "Observação"])
    r_ += 1
    DESP0 = r_
    for x in p.get("despesas_creditaveis", []):
        put(ws, r_, [x["nome"], x["valor"], None,
                     "Sim" if x.get("credita_piscofins_hoje") else "Não",
                     None, None, None, None, x.get("obs", "")], [None, CUR, CUR])
        ws.cell(r_, 2).font = BLUE
        r_ += 1
    DESP1 = r_ - 1
    put(ws, r_, ["Total das aquisições creditáveis", f"=SUM(B{DESP0}:B{DESP1})"],
        [None, CUR, CUR], BOLD, TFILL)
    TOTDESP = r_
    r_ += 1
    put(ws, r_, ["Base de crédito total (custo + aquisições)", f"=B{CMV}+B{TOTDESP}"],
        [None, CUR, CUR], BOLD, TFILL)
    BASECRED = r_
    r_ += 1
    cmv_novo = "" if r["cmv_credita_hoje"] else f"+B{CMV}"
    put(ws, r_, ["Base de crédito NOVA (hoje vedada no PIS/COFINS)",
                 f'=SUMIF($D${DESP0}:$D${DESP1},"Não",$B${DESP0}:$B${DESP1}){cmv_novo}'],
        [None, CUR, CUR], BOLD, TFILL)
    BASENOVA = r_
    ws.cell(r_, 9, "No regime cumulativo (Lucro Presumido) o custo também entra, "
                   "porque hoje não gera crédito algum.").font = SUB

    r_ += 2
    ws.cell(r_, 1, "C. Parâmetros gerais").font = BOLD
    r_ += 1
    hrow(ws, r_, ["Parâmetro", "Valor", "", "", "", "", "", "", "Fonte / observação"])
    r_ += 1
    PAR0 = r_
    params = [
        ("Meses do período-base", g(p, "periodo", "meses", padrao=6), "#,##0",
         per.get("rotulo", "")),
        ("Custo do capital (a.a.)", g(p, "premissas", "custo_capital", padrao=0.15), PCT,
         "Premissa do escritório — ajustável"),
        ("Prazo de ressarcimento de crédito (meses)",
         g(p, "premissas", "prazo_ressarcimento_meses", padrao=2), "#,##0",
         "LC 214/2025, arts. 39 a 41"),
        ("Alíquota de referência total em 2033",
         g(p, "premissas", "aliquota_2033", padrao=0.2650), PCT,
         "Teto legal — LC 214/2025, art. 348"),
        ("Cenário alternativo de alíquota",
         g(p, "premissas", "aliquota_alternativa", padrao=0.0), PCT,
         g(p, "premissas", "aliquota_alternativa_fonte", padrao="—")),
    ]
    for nome, val, fmt, obs in params:
        put(ws, r_, [nome, val, None, None, None, None, None, None, obs], [None, fmt])
        ws.cell(r_, 2).font = BLUE
        ws.cell(r_, 2).fill = YFILL
        r_ += 1
    MES, CAP, PRZ, AL33, ALALT = PAR0, PAR0 + 1, PAR0 + 2, PAR0 + 3, PAR0 + 4

    # média mensal e % da receita (agora que a linha de meses existe)
    for rr in list(range(REC, ISSD + 1)) + list(range(DESP0, BASENOVA + 1)):
        ws.cell(rr, 3).value = f"=B{rr}/$B${MES}"
        ws.cell(rr, 3).number_format = CUR
        if rr <= ISSD:
            ws.cell(rr, 4).value = f"=B{rr}/$B${REC}"
            ws.cell(rr, 4).number_format = PCT

    r_ += 2
    ws.cell(r_, 1, "D. Alíquotas e cronograma de transição").font = BOLD
    r_ += 1
    hrow(ws, r_, ["Ano", "CBS", "IBS estadual", "IBS municipal", "Total IBS+CBS",
                  "% do ICMS/ISS vigente", "IPI vigente?", "PIS/COFINS vigentes?", "Base legal"])
    r_ += 1
    ALIQ0 = r_
    al = tabela_aliquotas(g(p, "premissas", "aliquota_2033", padrao=0.2650))
    bases = {
        2026: "LC 214/2025, art. 348 — alíquotas-teste compensáveis",
        2027: "ADCT art. 125 — CBS plena; PIS/COFINS extintos; IPI zerado",
        2028: "ADCT art. 125",
        2029: "ADCT art. 128, § 1º — ICMS/ISS e benefícios a 90%",
        2030: "ADCT art. 128, § 1º — 80%",
        2031: "ADCT art. 128, § 1º — 70%",
        2032: "ADCT art. 128, § 1º — 60%",
        2033: "ADCT art. 129 — ICMS e ISS extintos",
    }
    for ano in ANOS:
        a = al[ano]
        put(ws, r_, [ano, a["cbs"], a["ibs_estadual"], a["ibs_municipal"],
                     f"=B{r_}+C{r_}+D{r_}", a["fator_icms"], a["ipi_vigente"],
                     a["piscofins_vigentes"], bases[ano]],
            ["0", PCT, "0.000%", "0.000%", PCT, PCT, "0", "0"])
        for col in (2, 3, 4, 6, 7, 8):
            ws.cell(r_, col).font = BLUE
        r_ += 1

    # -------------------------------------------------------- 2. Carga atual
    w2 = wb.create_sheet("2. Carga atual")
    head(w2, f"Carga tributária atual sobre o consumo — {per.get('rotulo','')}",
         "Todos os valores vêm da aba 1. Links entre abas em verde.",
         [56, 18, 16, 14, 62])
    hrow(w2, 4, ["Tributo", "Período", "Média mensal", "% receita bruta",
                 "O que acontece na Reforma"])
    itens = [("COFINS", COF, "Extinta em 2027 — substituída pela CBS"),
             ("PIS", PIS, "Extinto em 2027 — substituído pela CBS"),
             ("IPI", IPI, "Alíquota zerada em 2027 (exceto Zona Franca de Manaus)"),
             ("ISS", ISS, "Reduzido de 2029 a 2032; extinto em 2033"),
             ("ICMS destacado", ICMS, "Reduzido de 2029 a 2032; extinto em 2033"),
             (f"(-) {rot.get('beneficio','Crédito presumido de ICMS')}", -BEN,
              "Reduzido na mesma proporção; extinto em 2033"),
             (rot.get("contrapartidas", "Contrapartidas do benefício"), CON,
              "Deixam de ser devidas com o fim do benefício")]
    r_ = 5
    usados = []
    for nome, ref, obs in itens:
        val = g(d, {COF: "cofins", PIS: "pis", IPI: "ipi", ISS: "iss", ICMS: "icms",
                    -BEN: "credito_presumido_icms",
                    CON: "contrapartidas_beneficio"}[ref])
        if not val:
            continue
        sinal = "-" if ref < 0 else ""
        put(w2, r_, [nome, f"={sinal}{P}!B{abs(ref)}", None, None, obs], [None, CUR, CUR, PCT])
        w2.cell(r_, 2).font = GREEN
        usados.append(r_)
        r_ += 1
    put(w2, r_, ["TOTAL — imposto sobre consumo suportado", f"=SUM(B5:B{r_-1})", None, None, ""],
        [None, CUR, CUR, PCT], BOLD, TFILL)
    CARGA = r_
    r_ += 1
    put(w2, r_, ["Receita bruta de vendas", f"={P}!B{REC}", None, 1.0, ""],
        [None, CUR, CUR, PCT], BOLD)
    RECROW = r_
    for rr in usados + [CARGA]:
        w2.cell(rr, 3).value = f"=B{rr}/{P}!$B${MES}"
        w2.cell(rr, 3).number_format = CUR
        w2.cell(rr, 4).value = f"=B{rr}/$B${RECROW}"
        w2.cell(rr, 4).number_format = PCT
    w2.cell(RECROW, 3).value = f"=B{RECROW}/{P}!$B${MES}"
    w2.cell(RECROW, 3).number_format = CUR

    # --------------------------------------------------- 3. Projeção IBS/CBS
    w3 = wb.create_sheet("3. Projeção IBS-CBS")
    head(w3, "Projeção do imposto sobre consumo declarado — 2026 a 2033",
         "Valores mensais, a volumes do período-base. Base de débito = receita - IPI - "
         "(ICMS+ISS destacados x fator do ano), conforme LC 214/2025, art. 12, § 2º.",
         [8, 16, 16, 16, 16, 15, 15, 14, 14, 13, 16])
    hrow(w3, 4, ["Ano", "Base de débito", "Base de crédito", "Débito IBS/CBS",
                 "(-) Crédito IBS/CBS", "IBS/CBS líquido", "ICMS/ISS líquido",
                 "PIS/COFINS", "IPI", "Contrapartidas", "TOTAL por mês"])
    r_ = 5
    PROJ0 = r_
    for i, ano in enumerate(ANOS):
        ar = ALIQ0 + i
        put(w3, r_, [
            ano,
            f"=({P}!$B${REC}-{P}!$B${IPI}-({P}!$B${ICMSD}+{P}!$B${ISSD})*{P}!$F${ar})/{P}!$B${MES}",
            f"={P}!$B${BASECRED}/{P}!$B${MES}",
            f"=B{r_}*{P}!$E${ar}",
            f"=C{r_}*{P}!$E${ar}",
            "=0" if ano == 2026 else f"=D{r_}-E{r_}",
            f"=({P}!$B${ICMS}-{P}!$B${BEN}+{P}!$B${ISS})*{P}!$F${ar}/{P}!$B${MES}",
            f"=({P}!$B${COF}+{P}!$B${PIS})*{P}!$H${ar}/{P}!$B${MES}",
            f"={P}!$B${IPI}*{P}!$G${ar}/{P}!$B${MES}",
            f"={P}!$B${CON}*{P}!$F${ar}/{P}!$B${MES}",
            f"=F{r_}+G{r_}+H{r_}+I{r_}+J{r_}",
        ], ["0"] + [CUR] * 10)
        w3.cell(r_, 11).font = BOLD
        r_ += 1
    PROJ1 = r_ - 1

    r_ += 1
    w3.cell(r_, 1, "Comparação com a carga atual (R$ por mês)").font = BOLD
    r_ += 1
    hrow(w3, r_, ["Ano", "Total por mês", "% da receita bruta", "Diferença vs. hoje",
                  "Diferença por ano", "", "", "", "", "", ""])
    r_ += 1
    CMP0 = r_
    for i, ano in enumerate(ANOS):
        pr = PROJ0 + i
        put(w3, r_, [ano, f"=K{pr}",
                     f"=K{pr}/({P}!$B${REC}/{P}!$B${MES})",
                     f"=K{pr}-'2. Carga atual'!$C${CARGA}", f"=D{r_}*12"],
            ["0", CUR, PCT, CUR, CUR])
        r_ += 1
    put(w3, r_, ["Impacto acumulado 2027-2033", None, None, None,
                 f"=SUM(E{CMP0+1}:E{r_-1})"], ["", "", "", "", CUR], BOLD, TFILL)

    r_ += 2
    w3.cell(r_, 1, "Sensibilidade — alíquota de referência em 2033").font = BOLD
    r_ += 1
    hrow(w3, r_, ["Cenário", "Alíquota", "IBS/CBS líquido por mês", "% da receita",
                  "", "", "", "", "", "", ""])
    r_ += 1
    for nome, cel in [("Teto legal (LC 214/2025, art. 348)", f"{P}!$B${AL33}")]:
        put(w3, r_, [nome, f"={cel}", f"=(B{PROJ1}-C{PROJ1})*B{r_}",
                     f"=C{r_}/({P}!$B${REC}/{P}!$B${MES})"], [None, PCT, CUR, PCT])
        r_ += 1
    if g(p, "premissas", "aliquota_alternativa", padrao=0.0):
        put(w3, r_, [g(p, "premissas", "aliquota_alternativa_fonte", padrao="Cenário alternativo"),
                     f"={P}!$B${ALALT}", f"=(B{PROJ1}-C{PROJ1})*B{r_}",
                     f"=C{r_}/({P}!$B${REC}/{P}!$B${MES})"], [None, PCT, CUR, PCT])

    # ------------------------------------------------------ 4. Efeito margem
    w4 = wb.create_sheet("4. Efeito na margem")
    head(w4, "Efeito real no resultado — premissa de repasse pleno ao cliente",
         "Aplicável quando o comprador é pessoa jurídica contribuinte e credita integralmente o "
         "IBS/CBS. Se o cliente é consumidor final, o número que vale é o da aba 3.",
         [8, 20, 18, 18, 20, 18, 18, 60])
    hrow(w4, 4, ["Ano", "+ Créditos novos", "- Perda do benefício", "+ Fim das contrapartidas",
                 "- Custo do split payment", "Efeito por mês", "Efeito por ano", "Observação"])
    r_ = 5
    for i, ano in enumerate(ANOS):
        if ano == 2026:
            continue
        ar, pr = ALIQ0 + i, PROJ0 + i
        put(w4, r_, [ano,
                     f"={P}!$B${BASENOVA}/{P}!$B${MES}*{P}!$E${ar}",
                     f"=-{P}!$B${BEN}*(1-{P}!$F${ar})/{P}!$B${MES}",
                     f"={P}!$B${CON}*(1-{P}!$F${ar})/{P}!$B${MES}",
                     f"=-'3. Projeção IBS-CBS'!E{pr}*{P}!$B${PRZ}*{P}!$B${CAP}/12",
                     f"=B{r_}+C{r_}+D{r_}+E{r_}", f"=F{r_}*12", ""],
            ["0", CUR, CUR, CUR, CUR, CUR, CUR])
        w4.cell(r_, 6).font = BOLD
        r_ += 1
    put(w4, r_, ["Efeito acumulado 2027-2033", None, None, None, None, None,
                 f"=SUM(G5:G{r_-1})"], ["", "", "", "", "", "", CUR], BOLD, TFILL)

    # --------------------------------------------------------- 5. Produtos
    prods = p.get("produtos_ncm", [])
    if prods:
        w5 = wb.create_sheet("5. Produtos por NCM")
        head(w5, f"Vendas por NCM e verificação de alíquota reduzida — {per.get('rotulo','')}",
             "Apuração item a item das saídas do período (somente CFOPs de venda).",
             [14, 48, 18, 12, 16, 14, 14, 14, 24, 46])
        hrow(w5, 4, ["NCM", "Produto", "Vendas no período", "% do mix", "ICMS destacado",
                     "PIS", "COFINS", "IPI", "Alíquota na Reforma", "Verificação"])
        r_ = 5
        VER = ("Não consta de anexo de redução da LC 214/2025 nem do rol do Imposto Seletivo "
               "(art. 409 e seguintes) — alíquota padrão")
        for x in prods:
            put(w5, r_, [x[0], x[1], x[2], f"=C{r_}/$C${5+len(prods)}",
                         x[3] if len(x) > 3 else 0, x[4] if len(x) > 4 else 0,
                         x[5] if len(x) > 5 else 0, x[6] if len(x) > 6 else 0,
                         x[7] if len(x) > 7 else "Padrão — sem redução",
                         x[8] if len(x) > 8 else VER],
                [None, None, CUR, PCT, CUR, CUR, CUR, CUR])
            r_ += 1
        put(w5, r_, ["", "TOTAL"] + [f"=SUM({c}5:{c}{r_-1})" for c in "CDEFGH"] + ["", ""],
            [None, None, CUR, PCT, CUR, CUR, CUR, CUR], BOLD, TFILL)

    # ------------------------------------------- 6. Clientes e fornecedores
    cli, comp_ = p.get("clientes"), p.get("compras")
    if cli or comp_:
        w6 = wb.create_sheet("6. Clientes e fornecedores")
        head(w6, f"Perfil de clientes e fornecedores — {per.get('rotulo','')}",
             "Base: relatórios de entradas e saídas, com exclusão de remessas, transferências e "
             "devoluções.", [58, 20, 16, 30, 48])
        r_ = 4
        if cli:
            hrow(w6, r_, [cli.get("titulo", "Principais clientes"), "Valor", "% do total",
                          "Situação tributária", "Observação"])
            r_ += 1
            for c in cli.get("linhas", []):
                put(w6, r_, [c[0], c[1], None, c[2], c[3]])
                r_ += 1
            if cli.get("total"):
                put(w6, r_, [x.replace("<b>", "").replace("</b>", "") for x in cli["total"]] + [""],
                    None, BOLD, TFILL)
                r_ += 1
            r_ += 1
        if comp_:
            hrow(w6, r_, ["Origem das compras e serviços", "Valor", "% do total",
                          "Gera crédito de IBS/CBS?", "Observação"])
            r_ += 1
            for c in comp_.get("linhas", []):
                put(w6, r_, [c[0], c[1], c[2], c[3], ""])
                r_ += 1
            if comp_.get("total"):
                put(w6, r_, [x.replace("<b>", "").replace("</b>", "") for x in comp_["total"]] + [""],
                    None, BOLD, TFILL)

    # --------------------------------------------------------- 7. Fontes
    w7 = wb.create_sheet("7. Fontes e critérios")
    head(w7, "Fontes, critérios e base legal",
         "Rastreabilidade das informações e premissas do estudo", [30, 62, 74])
    hrow(w7, 4, ["Tema", "Informação", "Observação"])
    r_ = 5
    for f in p.get("arquivos_origem", []):
        put(w7, r_, list(f))
        for c in (2, 3):
            w7.cell(r_, c).alignment = Alignment(wrap_text=True, vertical="top")
        r_ += 1
    r_ += 1
    w7.cell(r_, 1, "Aviso").font = BOLD
    w7.cell(r_ + 1, 1,
            "Estudo projetivo de caráter orientativo, limitado ao impacto da Reforma Tributária do "
            "consumo (CBS, IBS e Imposto Seletivo) sobre o regime atual da empresa. Não constitui "
            "apuração definitiva de tributos nem garantia de resultado, e não avalia mudança de "
            "regime de IRPJ/CSLL.").font = SUB

    for s in wb.worksheets:
        s.freeze_panes = "A5"
    wb.save(destino)
    return destino


def main():
    ap = argparse.ArgumentParser(description="Gera a planilha de memória de cálculo.")
    ap.add_argument("params")
    ap.add_argument("-o", "--saida", default=None)
    a = ap.parse_args()
    p = json.load(open(a.params, encoding="utf-8"))
    r = calcular(p)
    nome = a.saida or os.path.join(
        g(p, "saida", "pasta", padrao="."),
        f"Memoria_Calculo_Reforma_{g(p,'empresa','arquivo',padrao='CLIENTE')}"
        f"_{g(p,'periodo','arquivo',padrao='periodo')}.xlsx")
    montar(p, r, nome)
    print(f"XLSX gerado: {nome}")
    print("Agora recalcule para preencher os valores em cache:")
    print(f"  python <skills>/xlsx/scripts/recalc.py {nome} 90")


if __name__ == "__main__":
    main()
