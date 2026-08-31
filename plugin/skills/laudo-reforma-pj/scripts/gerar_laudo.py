# -*- coding: utf-8 -*-
"""Gera o laudo em PDF no padrão Cesar & Rodrigues a partir do params.json do cliente.

Uso:  python gerar_laudo.py params.json

Renderiza o PDF chamando o Edge/Chrome já instalado na máquina (ver chromium_pdf.py) —
não depende do weasyprint nem de bibliotecas nativas do GTK, então roda em qualquer
máquina Windows sem precisar instalar nada além do próprio Python e do pacote
websocket-client. Blocos que não se aplicam ao cliente (IPI, ISS, benefício estadual,
estabelecimentos, Quadro B) são omitidos automaticamente quando os valores
correspondentes são zero ou os campos estão ausentes.
"""
import argparse
import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import calcular, g  # noqa: E402
from chromium_pdf import html_para_pdf  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def br(v, c=2):
    return f"{v:,.{c}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def rs(v, c=2):
    return ("&minus;R$ " if v < 0 else "R$ ") + br(abs(v), c)


def pc(v, c=2):
    return br(v, c) + "%"


def row(cells, cls=""):
    return f"<tr class='{cls}'>" + "".join(cells) + "</tr>"


def td(v, n=False, b=False):
    txt = f"<b>{v}</b>" if b else v
    return f"<td class='n'>{txt}</td>" if n else f"<td>{txt}</td>"


CSS = """
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 9.1pt; color: #333; line-height: 1.48; }
h1 { font-size: 17pt; color: #2f2f2f; margin: 0 0 2px 0; }
h2 { font-size: 11.6pt; color: #a8862a; margin: 20px 0 8px 0; padding-bottom: 4px; border-bottom: 1px solid #e4dcc4; }
h3 { font-size: 9.8pt; color: #4a4a4a; margin: 14px 0 5px 0; }
p  { margin: 6px 0; text-align: justify; }
.sub { font-size: 9.6pt; color: #666; margin: 0 0 14px 0; }
.contato { text-align: center; font-size: 8pt; color: #666; margin: 6px 0 0 0; }
.rule { border-bottom: 2px solid #c9a227; margin: 8px 0 16px 0; }
.logo { display:block; margin: 0 auto; height: 62px; }
table { width: 100%; border-collapse: collapse; margin: 8px 0 10px 0; font-size: 8.3pt; }
th { background: #b39229; color: #fff; text-align: left; padding: 6px 7px; font-weight: bold; font-size: 8.1pt; }
td { padding: 5px 7px; border-bottom: 1px solid #ece7d8; vertical-align: top; }
tr:nth-child(even) td { background: #fbf9f3; }
td.n, th.n { text-align: right; }
td.n { white-space: nowrap; }
tr.tot td { font-weight: bold; background: #f3eddc !important; border-top: 1.5px solid #c9a227; }
.card { background: #faf7ef; border-left: 4px solid #c9a227; padding: 10px 14px; margin: 12px 0; }
.card p { margin: 4px 0; }
.card .t { font-weight: bold; color: #6d5a17; margin-bottom: 4px; }
.alert { background: #fdf4f1; border-left: 4px solid #c0552f; padding: 10px 14px; margin: 12px 0; }
.alert p { margin: 4px 0; }
.alert .t { font-weight: bold; color: #a2431f; margin-bottom: 4px; }
.ok { background: #f2f7f1; border-left: 4px solid #5b8a4e; padding: 10px 14px; margin: 12px 0; }
.ok p { margin: 4px 0; }
.ok .t { font-weight: bold; color: #3d6633; margin-bottom: 4px; }
ul { margin: 6px 0; padding-left: 17px; } li { margin: 4px 0; text-align: justify; }
.capa td { border: none; padding: 4px 8px; background: transparent !important; }
.capa { background: #faf7ef; border-left: 4px solid #c9a227; }
.capa td.k { font-weight: bold; width: 37%; color: #55492a; }
.neg { color: #a2431f; } .pos { color: #3d6633; }
table.tight { font-size: 7.4pt; } table.tight td, table.tight th { padding: 5px 4px; white-space: nowrap; }
tr { page-break-inside: avoid; }
.card, .alert, .ok { page-break-inside: avoid; }
h2, h3 { page-break-after: avoid; }
small { font-size: 7.7pt; color: #6f6f6f; }
.sig { margin-top: 46px; width: 100%; }
.sig td { text-align: center; border: none; font-size: 8.2pt; padding-top: 4px; }
.line { border-top: 1px solid #666; margin: 0 12px; }
"""


def construir(p, r):
    M = r["meses"]
    d = p["dre"]
    RB = r["receita"]
    RBM = RB / M
    carga = r["carga_atual"]
    cargaM = carga / M
    lin = {l["ano"]: l for l in r["quadro_a"]}
    linB = {l["ano"]: l for l in r["quadro_b"]}
    esc = p.get("escritorio", {})
    emp = p.get("empresa", {})
    per = p.get("periodo", {})
    rot = p.get("rotulos", {})
    txt = p.get("textos", {})

    ipi = g(d, "ipi")
    iss = g(d, "iss")
    icms = g(d, "icms")
    benef = g(d, "credito_presumido_icms")
    contrap = g(d, "contrapartidas_beneficio")
    pis, cofins = g(d, "pis"), g(d, "cofins")
    tem_b = bool(r["quadro_b"]) and p.get("repasse_pleno", True)

    logo_path = os.path.join(BASE, "assets", "logo-cesar-rodrigues.png")
    logo = base64.b64encode(open(logo_path, "rb").read()).decode()
    css = CSS

    H = []
    A = H.append

    # numeração dinâmica: blocos omitidos (produtos, clientes) não deixam buraco.
    # Os textos referenciam as seções por token — [[margem]], [[caixa]] etc. —
    # e a substituição final resolve tudo para o número correto.
    sec, cont = {}, [0]

    def h2(chave, titulo):
        cont[0] += 1
        sec[chave] = cont[0]
        return f"<h2>{cont[0]}. {titulo}</h2>"

    def h3(chave, sufixo, titulo):
        return f"<h3>{sec[chave]}.{sufixo}. {titulo}</h3>"

    # ------------------------------------------------------------------ capa
    capa = [("Empresa:", emp.get("nome", "")),
            ("CNPJ:", emp.get("cnpj_linha", "")),
            ("Regime atual:", emp.get("regime_descricao", "")),
            (f"Faturamento médio mensal ({per.get('rotulo','')}):", rs(RBM)),
            ("Receita bruta do período:", rs(RB)),
            ("Imposto sobre consumo pago:",
             f"{rs(cargaM)}/mês — carga efetiva de {pc(carga/RB*100)} da receita bruta"),
            ("Atividade:", emp.get("atividade", ""))]
    if emp.get("compras_linha"):
        capa.append(("Compras e serviços no período:", emp["compras_linha"]))
    if emp.get("perfil_clientes"):
        capa.append(("Perfil de clientes (medido):", emp["perfil_clientes"]))
    capa += [("Data do estudo:",
              f"{per.get('data_estudo','')} &nbsp;·&nbsp; Período-base: "
              f"{per.get('inicio','')} a {per.get('fim','')}"),
             ("Origem dos números:", emp.get("origem_numeros", ""))]

    A(f"""<html><head><meta charset="utf-8"><style>{css}</style></head><body>
<img class="logo" src="data:image/png;base64,{logo}">
<div class="contato"><b>Contato:</b> {esc.get('contato1','')} &nbsp;|&nbsp; {esc.get('contato2','')}</div>
<div class="rule"></div>
<h1>Reforma Tributária: o que muda para a sua empresa</h1>
<div class="sub">Estudo de impacto e plano de adequação — {emp.get('nome','')}</div>
<table class="capa">
{''.join(f"<tr><td class='k'>{k}</td><td>{v}</td></tr>" for k, v in capa)}
</table>""")

    # ---------------------------------------------------------------- resumo
    resumo = txt.get("resumo")
    if not resumo:
        virada = next((l["ano"] for l in r["quadro_a"] if l["dif_vs_hoje"] > 0), None)
        resumo = [
            "A partir de <b>2027</b> os impostos sobre venda mudam de nome e de forma de cálculo. "
            "PIS e COFINS viram <b>CBS</b>; ICMS e ISS viram <b>IBS</b>"
            + ("; o <b>IPI é zerado</b>" if ipi else "") +
            ". Não há opção a fazer — a mudança é automática.",
            f"Hoje a empresa recolhe {rs(cargaM)}/mês de imposto sobre consumo "
            f"({pc(carga/RB*100)} da receita). Em 2027 esse valor passa a cerca de "
            f"<b>{rs(lin[2027]['total']/M)}/mês</b>.",
            f"Em 2033, com a alíquota cheia, o imposto sobre consumo declarado fica em torno de "
            f"<b>{rs(lin[2033]['total']/M)}/mês</b> ({pc(lin[2033]['pct_receita']*100)} da receita).",
        ]
        if virada:
            resumo.insert(2, f"A conta passa a superar a de hoje a partir de <b>{virada}</b>.")
        if tem_b:
            resumo.append(
                "Como as vendas vão para empresas que tomam crédito integral, o imposto a mais é "
                "<b>repassável na nota</b>. Medido pelo efeito real na margem, o impacto em 2033 é de "
                f"<b>{rs(linB[2033]['efeito']/M)}/mês</b> — ver item [[margem]].")
        resumo.append(
            "<b>Ação mais urgente (prazo curto):</b> revisar a classificação fiscal (NCM) de todo o "
            "cadastro de produtos e parametrizar o sistema emissor para os novos grupos de IBS/CBS na "
            "nota fiscal, aproveitando 2026 — ano em que as alíquotas são apenas de teste e o erro "
            "ainda não custa imposto. Ver item [[plano]].")
        resumo.append(
            f"<b>Caixa:</b> com o <i>split payment</i>, o imposto da venda passa a ser retido no "
            f"momento do recebimento. Em 2033 isso significa cerca de {rs(lin[2033]['debito']/M)}/mês "
            "saindo antes de entrar no caixa. Ver item [[caixa]].")
    A("<h2>Resumo em 1 minuto</h2><ul>"
      + "".join(f"<li>{x}</li>" for x in resumo) + "</ul>")

    # ------------------------------------------------------------- item 1
    linhas1 = [("Receita bruta de vendas", RB)]
    for rotulo, val in [("(&minus;) Devoluções de venda", g(d, "devolucoes")),
                        ("(&minus;) IPI", ipi),
                        ("(&minus;) ICMS destacado", icms),
                        (f"(+) {rot.get('beneficio','Crédito presumido de ICMS')}", benef),
                        ("(&minus;) ISS", iss),
                        ("(&minus;) COFINS", cofins),
                        ("(&minus;) PIS", pis),
                        (f"(&minus;) {rot.get('contrapartidas','Contrapartidas do benefício')}", contrap)]:
        if val:
            linhas1.append((rotulo, val))
    corpo1 = "".join(
        row([td(k), td(rs(v), n=True), td(rs(v / M), n=True), td(pc(v / RB * 100), n=True)])
        for k, v in linhas1)
    corpo1 += row([td("<b>= Imposto sobre consumo efetivamente suportado</b>"),
                   td(rs(carga), n=True), td(rs(cargaM), n=True),
                   td(pc(carga / RB * 100), n=True)], "tot")
    for k, v in [("Custo das mercadorias ou dos serviços vendidos", g(d, "cmv")),
                 ("Resultado antes do IRPJ e da CSLL", g(d, "lair"))]:
        if v:
            corpo1 += row([td(k), td(rs(v), n=True), td(rs(v / M), n=True),
                           td(pc(v / RB * 100), n=True)])

    A(f"""{h2("hoje", "Sua situação hoje — o que a escrituração mostra")}
<p>Antes de olhar para a Reforma, vale registrar a fotografia real da empresa. Os números abaixo vêm
da escrituração de <b>{per.get('inicio','')} a {per.get('fim','')}</b>.</p>
<table>
<tr><th>Conta ({per.get('rotulo','')})</th><th class="n">Período</th><th class="n">Média mensal</th><th class="n">% da receita</th></tr>
{corpo1}
</table>""")
    if txt.get("leitura_item1"):
        A(f"<div class='card'><p class='t'>A leitura em uma frase</p><p>{txt['leitura_item1']}</p></div>")

    # composição do imposto
    comp = [("COFINS", cofins, "Extinta em 2027 — substituída pela CBS"),
            ("PIS", pis, "Extinto em 2027 — substituído pela CBS"),
            ("IPI", ipi, "Alíquota zerada em 2027 (exceto Zona Franca de Manaus)"),
            ("ISS", iss, "Reduzido de 2029 a 2032 e extinto em 2033 — substituído pelo IBS"),
            (f"ICMS líquido (após {rot.get('beneficio_curto','o benefício')})", r["icms_liquido"],
             "Reduzido de 2029 a 2032 e extinto em 2033 — substituído pelo IBS"),
            (rot.get("contrapartidas", "Contrapartidas do benefício"), contrap,
             "Deixam de ser devidas junto com o fim do benefício")]
    corpo2 = "".join(row([td(k), td(rs(v), n=True), td(pc(v / carga * 100), n=True), td(o)])
                     for k, v, o in comp if v)
    corpo2 += row([td("<b>Total</b>"), td(rs(carga), n=True), td("100,00%", n=True), td("")], "tot")
    A(f"""{h3("hoje", 1, "Do que é feito o imposto que você paga hoje")}
<table><tr><th>Tributo</th><th class="n">Valor no período</th><th class="n">Peso no total</th>
<th>O que acontece na Reforma</th></tr>{corpo2}</table>""")

    if p.get("estabelecimentos"):
        corpo = "".join(row([td(c[0])] + [td(x, n=(i > 0)) for i, x in enumerate(c[1:4])]
                            + [td(c[4])], "tot" if "<b>" in c[0] else "")
                        for c in p["estabelecimentos"])
        A(f"""{h3("hoje", 2, "Onde o faturamento acontece")}
<table><tr><th>Estabelecimento</th><th class="n">Vendas do período</th><th class="n">% do grupo</th>
<th class="n">Compras e serviços</th><th>Observação</th></tr>{corpo}</table>""")

    # ------------------------------------------------------------- item 2
    depara = [("PIS e COFINS", "<b>CBS</b> — Contribuição sobre Bens e Serviços", "Governo Federal"),
              ("ICMS e ISS", "<b>IBS</b> — Imposto sobre Bens e Serviços", "Estados e Municípios")]
    if ipi:
        depara.append(("IPI", "<b>IS</b> — Imposto Seletivo (só produtos específicos)",
                       "Governo Federal"))
    mud = txt.get("mudancas_chave", [])
    bloco_mud = ""
    if mud:
        bloco_mud = ("<div class='card'><p class='t'>As mudanças que importam para esta empresa</p>"
                     + "".join(f"<p><b>{i+1}. {t}.</b> {c}</p>" for i, (t, c) in enumerate(mud))
                     + "</div>")
    A(f"""{h2("mudanca", "O que está mudando, em palavras simples")}
<p>A Emenda Constitucional nº 132/2023 e a Lei Complementar nº 214/2025 (alterada pela Lei
Complementar nº 227/2026) mudam a forma como o Brasil cobra imposto sobre vendas. Cinco tributos
atuais são substituídos por dois novos, mais um imposto específico sobre produtos nocivos à saúde e
ao meio ambiente:</p>
<table><tr><th>Como é hoje</th><th>Como vai ficar</th><th>Quem cobra</th></tr>
{''.join(row([td(a), td(b), td(c)]) for a, b, c in depara)}</table>{bloco_mud}""")

    # ------------------------------------------------------------- item 3
    prods = p.get("produtos_ncm", [])
    if prods:
        tot_ncm = sum(x[2] for x in prods)
        corpo = "".join(row([td(x[0]), td(x[1]), td(rs(x[2]), n=True),
                             td(pc(x[2] / tot_ncm * 100), n=True),
                             td(x[7] if len(x) > 7 else "Padrão — sem redução"),
                             td(x[8] if len(x) > 8 else "Não")]) for x in prods)
        corpo += row([td("<b>Total analisado</b>"), td(""), td(rs(tot_ncm), n=True),
                      td("100,00%", n=True), td(""), td("")], "tot")
        A(f"""{h2("produtos", "Os seus produtos — algum terá redução de imposto?")}
<p>Analisamos item a item as saídas do período e agrupamos por NCM. A pergunta é direta: algum
produto entra nas listas de alíquota reduzida da Lei Complementar nº 214/2025 (redução de 60%, de
30% ou alíquota zero) ou está sujeito ao Imposto Seletivo?</p>
<table><tr><th>NCM</th><th>Produto</th><th class="n">Vendas no período</th><th class="n">% do mix</th>
<th>Alíquota IBS/CBS</th><th>Imposto Seletivo?</th></tr>{corpo}</table>
{txt.get('conclusao_produtos', '''<div class="ok"><p class="t">Conclusão</p>
<p><b>Nenhum produto tem redução de alíquota.</b> As reduções da LC 214/2025 alcançam saúde,
educação, medicamentos e dispositivos médicos, transporte coletivo, insumos e produtos agropecuários
in natura, produções culturais e a cesta básica. Os produtos industriais e metalúrgicos vendidos pela
empresa não constam de nenhum anexo de redução — ficam na alíquota padrão.</p>
<p><b>Nenhum produto está sujeito ao Imposto Seletivo.</b> O IS alcança fumo, bebidas alcoólicas e
açucaradas, veículos, embarcações e aeronaves, bens minerais e concursos de prognósticos (LC
214/2025, art. 409 e seguintes).</p>
<p><b>O que isso significa:</b> não há benefício de produto a capturar, mas também não há surpresa de
Imposto Seletivo a temer. Toda a conta se decide pelo <b>crédito</b>.</p></div>''')}
<p><small><b>Ressalva técnica.</b> A classificação fiscal é responsabilidade da empresa. A revisão
acima considera o NCM informado nas notas do período. Recomendamos uma <b>revisão formal de NCM</b>
antes de 2027, porque a partir da CBS o código passa a determinar diretamente a alíquota e o novo
campo <i>cClassTrib</i> da nota fiscal.</small></p>""")

    # ------------------------------------------------------------- item 4
    cli = p.get("clientes")
    comp_ = p.get("compras")
    if cli or comp_:
        A(h2("perfil", "O perfil da sua empresa — o que decide a conta"))
    if cli:
        corpo = "".join(row([td(c[0])] + [td(c[1], n=True), td(c[2]), td(c[3])])
                        for c in cli.get("linhas", []))
        if cli.get("total"):
            t = cli["total"]
            corpo += row([td(t[0]), td(t[1], n=True), td(t[2]), td(t[3])], "tot")
        A(f"""{h3("perfil", 1, "Para quem você vende")}
<p>No período a empresa vendeu <b>{cli.get('vendas_totais','')}</b> a terceiros. O ponto decisivo
para a Reforma é <b>quem compra</b>.</p>
<table><tr><th>{cli.get('titulo','Principais clientes')}</th><th class="n">Valor</th>
<th>Regime</th><th>Usa crédito?</th></tr>{corpo}</table>
{f"<p>{cli['nota']}</p>" if cli.get('nota') else ''}""")
        if txt.get("leitura_clientes"):
            A(f"<div class='ok'><p class='t'>Por que isso importa</p><p>{txt['leitura_clientes']}</p></div>")
    if comp_:
        corpo = "".join(row([td(c[0]), td(c[1], n=True), td(c[2], n=True), td(c[3])])
                        for c in comp_.get("linhas", []))
        if comp_.get("total"):
            t = comp_["total"]
            corpo += row([td(t[0]), td(t[1], n=True), td(t[2], n=True), td(t[3])], "tot")
        A(f"""{h3("perfil", 2, "De quem você compra")}
<table><tr><th>Origem das compras</th><th class="n">Valor</th><th class="n">%</th>
<th>Gera crédito de IBS/CBS?</th></tr>{corpo}</table>
{f"<p>{comp_['nota']}</p>" if comp_.get('nota') else ''}""")

    # ------------------------------------------------------------- item 5
    al = r["aliquotas"]
    corpo = "".join(row([td(str(a)), td(pc(al[a]["cbs"] * 100), n=True),
                         td(pc(al[a]["ibs"] * 100, 3), n=True),
                         td(pc(al[a]["total"] * 100), n=True),
                         td(pc(al[a]["fator_icms"] * 100, 0), n=True),
                         td("Vigente" if al[a]["ipi_vigente"] else "Zerado")])
                    for a in sorted(al))
    sens = r["sensibilidade"]
    bloco_sens = ""
    if len(sens) > 1:
        bloco_sens = (f"<div class='card'><p class='t'>Sobre a alíquota de 2033</p>"
                      f"<p>Usamos o <b>teto legal de {pc(sens[0]['aliquota']*100)}</b> "
                      f"(LC 214/2025, art. 348). {sens[1]['nome']} aponta "
                      f"<b>{pc(sens[1]['aliquota']*100)}</b>; nesse cenário o imposto líquido de 2033 "
                      f"subiria de {rs(sens[0]['liquido']/M)}/mês para "
                      f"<b>{rs(sens[1]['liquido']/M)}/mês</b>. Trabalhamos com o teto por ser o "
                      f"parâmetro legal vigente, e sinalizamos a diferença como risco.</p></div>")
    A(f"""{h2("aliquotas", "As alíquotas usadas no cálculo")}
<p>São as alíquotas de referência e o cronograma de transição da EC nº 132/2023 (arts. 125 a 133 do
ADCT) e da LC 214/2025. <b>São estimativas ainda em regulamentação e podem mudar.</b></p>
<table><tr><th>Ano</th><th class="n">CBS</th><th class="n">IBS</th><th class="n">Total IBS+CBS</th>
<th class="n">ICMS/ISS vigentes</th><th>IPI</th></tr>{corpo}</table>{bloco_sens}""")

    # ------------------------------------------------------------- item 6
    corpo = "".join(row([td(str(l["ano"])), td(rs(l["debito"] / M), n=True),
                         td(rs(l["credito"] / M), n=True), td(rs(l["ibscbs"] / M), n=True),
                         td(rs((l["icms_liquido"] + l["iss"] + l["contrapartidas"]) / M), n=True),
                         td(rs((l["piscofins"] + l["ipi"]) / M), n=True),
                         td(rs(l["total"] / M), n=True, b=True),
                         td(pc(l["pct_receita"] * 100), n=True),
                         f"<td class='n {'neg' if l['dif_vs_hoje'] > 0 else 'pos'}'>"
                         f"{rs(l['dif_vs_hoje'] / M)}</td>"])
                    for l in r["quadro_a"])
    A(f"""{h2("quadroA", "Quanto a empresa vai recolher, ano a ano")}
<p>Projeção do <b>imposto sobre consumo declarado em guia</b>, a volumes do período-base (receita de
{rs(RBM)}/mês e base de crédito de {rs(r['base_credito']/M)}/mês). Os valores são
<b>médias mensais</b>.</p>
<table class="tight">
<tr><th>Ano</th><th class="n">Débito<br>IBS/CBS</th><th class="n">(&minus;)<br>Crédito</th>
<th class="n">IBS/CBS<br>líquido</th><th class="n">ICMS/ISS<br>residual</th>
<th class="n">PIS/COFINS<br>+ IPI</th><th class="n">Total<br>por mês</th>
<th class="n">%<br>receita</th><th class="n">vs.<br>hoje</th></tr>{corpo}</table>
{txt.get('leitura_quadro_a','')}""")

    # ------------------------------------------------------------- item 7
    if tem_b:
        corpo = "".join(row([td(str(l["ano"])), td(rs(l["creditos_novos"] / M), n=True),
                             td(rs(l["perda_beneficio"] / M), n=True),
                             td(rs(l["fim_fundos"] / M), n=True),
                             td(rs(l["custo_split"] / M), n=True),
                             td(rs(l["efeito"] / M), n=True, b=True),
                             td(rs(l["efeito"] * 12 / M), n=True)])
                        for l in r["quadro_b"])
        corpo += row([td("<b>Efeito acumulado 2027–2033</b>"), td(""), td(""), td(""), td(""), td(""),
                      td(rs(r["acumulado_b"]), n=True, b=True)], "tot")
        A(f"""{h2("margem", "O que realmente muda na margem")}
<p>A tabela do item [[quadroA]] mostra o imposto <b>declarado</b>. Mas parte dele não é custo da empresa: como o
cliente é pessoa jurídica contribuinte e desconta 100% do IBS/CBS, o tributo destacado na nota é
<b>repassado na cadeia</b>. Para medir o que sobra ou falta no caixa, isolamos abaixo os efeitos que
<u>de fato</u> mexem no resultado — partindo da premissa de que o <b>preço líquido ao cliente é
mantido</b>.</p>
<table class="tight">
<tr><th>Ano</th><th class="n">+ Créditos<br>novos</th><th class="n">&minus; Perda do<br>benefício</th>
<th class="n">+ Fim das<br>contrapartidas</th><th class="n">&minus; Custo<br>do split</th>
<th class="n">Efeito<br>por mês</th><th class="n">Efeito<br>por ano</th></tr>{corpo}</table>
<p><b>Créditos novos</b>: {rs(r['base_credito_nova']/M)}/mês de aquisições que hoje <u>não</u> geram
crédito de PIS/COFINS e que passam a gerar crédito integral de IBS/CBS.
{f"<b>Perda do benefício</b>: {rs(benef/M)}/mês de crédito presumido que desaparece de forma escalonada (ADCT, art. 128, § 1º). " if benef else ""}
{f"<b>Fim das contrapartidas</b>: {rs(contrap/M)}/mês que deixam de ser devidos. " if contrap else ""}
<b>Custo do split</b>: custo financeiro do capital de giro represado (ver item [[caixa]]).</p>
{txt.get('leitura_quadro_b','')}""")

    # ------------------------------------------------------------- item 8
    anos_ref = [a for a in (2027, 2029, 2033) if a in lin]
    prazo = g(p, "premissas", "prazo_ressarcimento_meses", padrao=2)
    linhas8 = [
        ("Imposto destacado na venda (retido na liquidação)",
         [lin[a]["debito"] / M for a in anos_ref]),
        ("Crédito das compras, a recuperar", [lin[a]["credito"] / M for a in anos_ref]),
        (f"Capital de giro represado (estimativa, {int(prazo*30)} dias)",
         [lin[a]["credito"] / M * prazo for a in anos_ref]),
    ]
    corpo = "".join(row([td(k)] + [td(rs(v), n=True) for v in vals]) for k, vals in linhas8)
    if tem_b:
        corpo += row([td("Custo financeiro estimado")]
                     + [td(rs(abs(linB[a]["custo_split"]) * 12 / M) + "/ano", n=True)
                        for a in anos_ref], "tot")
    A(f"""{h2("caixa", "Caixa: o <i>split payment</i>")}
<p>Hoje a empresa recebe do cliente o valor cheio da nota e recolhe o imposto no mês seguinte — o
dinheiro passa pelo caixa. Com o <i>split payment</i> (LC 214/2025, arts. 31 a 35), o IBS e a CBS da
venda são <b>separados e recolhidos no momento da liquidação financeira</b>: o banco ou a operadora
do meio de pagamento entrega ao Fisco a parcela do imposto e à empresa apenas o líquido.</p>
<table><tr><th>Efeito no caixa</th>{''.join(f'<th class="n">{a}</th>' for a in anos_ref)}</tr>
{corpo}</table>
{f"<div class='alert'><p class='t'>Por que isso pesa nesta empresa</p><p>{txt['leitura_caixa']}</p><p>A LC 214/2025 prevê ressarcimento de saldo credor em até <b>30 dias</b> para contribuinte enquadrado em programa de conformidade e prazos maiores nos demais casos (arts. 39 a 41). <b>Manter a empresa em situação de conformidade fiscal deixa de ser uma questão de imagem e passa a ser uma questão de fluxo de caixa.</b></p></div>" if txt.get('leitura_caixa') else ''}""")

    # ------------------------------------------------------------- item 9
    A(h2("plano", "O que fazer na prática — plano 2026 / 2027"))
    A(txt.get("plano_acao", """
<h3>Até dezembro de 2026</h3>
<ul>
<li><b>Revisar a classificação fiscal (NCM) de todo o cadastro de produtos.</b> A partir de 2027 o
NCM define diretamente a alíquota e alimenta o novo campo <i>cClassTrib</i> da nota fiscal.</li>
<li><b>Parametrizar o sistema emissor</b> para os novos grupos de IBS/CBS na nota fiscal e testar a
emissão ainda em 2026, aproveitando o ano de alíquotas-teste.</li>
<li><b>Conferir mensalmente as alíquotas-teste de 2026</b> — CBS de 0,90% e IBS de 0,10%,
compensáveis com PIS/COFINS (LC 214/2025, art. 348). Erro aqui vira multa por obrigação acessória,
mesmo sem imposto a pagar.</li>
<li><b>Mapear as despesas que passarão a gerar crédito</b> e exigir nota fiscal de todo prestador.
Hoje uma nota mal emitida de serviço custa pouco; a partir de 2027 custa a alíquota cheia.</li>
</ul>
<h3>Durante 2027 e 2028</h3>
<ul>
<li><b>Refazer a formação de preço.</b> Com o imposto por fora e o cliente creditando, o preço de
tabela deixa de ser comparável ao de hoje. Preparar uma tabela de conversão antes que o cliente
peça.</li>
<li><b>Revisar contratos</b> — incluir cláusula de reequilíbrio para a transição tributária.</li>
<li><b>Planejar o caixa para o split payment</b> e negociar antecipadamente limites de capital de
giro.</li>
<li><b>Manter a empresa em conformidade fiscal</b> — é o que garante o ressarcimento de crédito em
30 dias.</li>
</ul>
<div class="card"><p class="t">Próximo passo sugerido</p>
<p>Agendar uma reunião de 1 hora para iniciar a <b>revisão do cadastro de produtos (NCM)</b> e o
cronograma de parametrização do sistema emissor — os dois trabalhos que precisam começar ainda em
2026.</p></div>"""))

    # ------------------------------------------------------------ item 10
    A(f"""
{h2("base", "Base das informações e responsabilidades")}
<p><b>De onde vêm os números deste estudo.</b> Todos os cálculos foram feitos exclusivamente a partir
das informações fiscais e contábeis fornecidas pela empresa ao escritório. O escritório não realizou
auditoria, conferência física ou validação independente desses dados.</p>
<p><b>Responsabilidade pela veracidade dos dados.</b> A exatidão, a integridade e a atualização das
informações prestadas são de responsabilidade exclusiva da empresa e de seus representantes legais,
nos termos do art. 1.177 do Código Civil e da NBC PG 100. Caso existam operações não informadas,
documentos não entregues, cadastros desatualizados — especialmente o regime tributário de clientes e
fornecedores — ou <b>classificação fiscal (NCM) incorreta de produtos</b>, os resultados aqui
apresentados podem se alterar de forma significativa.</p>
<p><b>Natureza do documento.</b> Trata-se de estudo projetivo de caráter orientativo, elaborado com
base na legislação e nas alíquotas de referência conhecidas até a data deste trabalho — Emenda
Constitucional nº 132/2023, Lei Complementar nº 214/2025 e Lei Complementar nº 227/2026. A
regulamentação segue em andamento e alíquotas, regras de transição e critérios de crédito poderão ser
alterados pelos órgãos competentes. Este documento não constitui apuração definitiva de tributos nem
garantia de resultado financeiro futuro.</p>
<p><b>Escopo deste estudo.</b> O objeto deste laudo é exclusivamente o impacto da Reforma Tributária
do consumo (CBS, IBS e Imposto Seletivo) sobre a operação atual da empresa, no regime em que ela hoje
se encontra — {emp.get('regime_curto', emp.get('regime_descricao',''))}. <b>Não integram este
trabalho</b> a avaliação de mudança de regime de IRPJ/CSLL, o tratamento fiscal de créditos
presumidos na base desses tributos, nem qualquer estudo de reorganização societária — matérias que
dependem de informações adicionais e de análise própria. Questões controvertidas de natureza jurídica
devem ser submetidas a <b>advogado tributarista</b>.</p>
<p><b>Decisão final.</b> A escolha do regime tributário e a estratégia de preço são atos de gestão
privativos da empresa. O papel do escritório é fornecer as informações técnicas necessárias a essa
decisão.</p>
<p><b>Revisão.</b> Este estudo é atualizado <b>mensalmente</b>, conforme a consultoria contratada.
Havendo mudança relevante na legislação, no perfil de clientes e fornecedores, no mix de produtos ou
no faturamento, os números serão refeitos e comunicados.</p>
<p><b>Ciência do cliente.</b> Ao receber este relatório, a empresa declara estar ciente de que as
conclusões refletem os dados por ela fornecidos e de que se responsabiliza pela veracidade e
integralidade dessas informações.</p>
<p style="margin-top:14px">{esc.get('cidade','')}, {per.get('data_extenso','')}.</p>
<table class="sig">
<tr><td><div class="line"></div>{esc.get('nome','')}</td>
<td><div class="line"></div>{emp.get('nome_curto', emp.get('nome',''))} — Representante legal</td></tr>
</table>
<p style="text-align:center;margin-top:26px"><small>{esc.get('nome','').upper()} · {esc.get('endereco','')}<br>
{esc.get('contato1','')} | {esc.get('contato2','')} · Estamos à disposição para apresentar este
estudo pessoalmente.</small></p>
</body></html>""")
    doc = "".join(H)
    for chave, numero in sec.items():
        doc = doc.replace(f"[[{chave}]]", str(numero))
    return doc


def main():
    ap = argparse.ArgumentParser(description="Gera o laudo em PDF.")
    ap.add_argument("params")
    ap.add_argument("-o", "--saida", default=None)
    a = ap.parse_args()
    p = json.load(open(a.params, encoding="utf-8"))
    r = calcular(p)
    html = construir(p, r)

    nome = a.saida or os.path.join(
        g(p, "saida", "pasta", padrao="."),
        f"Laudo_Reforma_Tributaria_{g(p,'empresa','arquivo',padrao='CLIENTE')}"
        f"_{g(p,'periodo','arquivo',padrao='periodo')}.pdf")
    rodape = g(p, "escritorio", "nome", padrao="Consultoria Contábil")
    footer_html = (
        "<div style=\"font-family:'DejaVu Sans',Arial,sans-serif;font-size:7.3pt;"
        "color:#8a8a8a;width:100%;text-align:center;\">"
        f"{rodape} &middot; página <span class='pageNumber'></span> de "
        "<span class='totalPages'></span></div>")
    html_para_pdf(html, nome, rodape_html=footer_html)
    print(f"PDF gerado: {nome}")


if __name__ == "__main__":
    main()
