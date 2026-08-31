# -*- coding: utf-8 -*-
"""Motor de cálculo do laudo de Reforma Tributária — clientes Lucro Real e Lucro Presumido.

Uso:  python modelo.py params.json [-o resultado.json]

Lê o params.json do cliente, projeta a carga sobre o consumo de 2026 a 2033, imprime as
tabelas no terminal e grava resultado.json, consumido por gerar_laudo.py e gerar_xlsx.py.

A metodologia está em references/metodologia-calculo.md. Em resumo:
  base_débito  = receita bruta - IPI - (ICMS+ISS destacados x fator do ano)
  base_crédito = CMV + despesas creditáveis
  Quadro A     = imposto declarado em guia, ano a ano
  Quadro B     = efeito na margem, sob premissa de repasse pleno ao cliente PJ contribuinte
"""
import argparse
import json
import sys

CBS_PLENA = 0.0880          # LC 214/2025 — CBS de referência a partir de 2027
CBS_TESTE = 0.0090          # art. 348 — alíquota-teste de 2026
IBS_TESTE = 0.0010          # art. 348 — alíquota-teste de 2026
PROP_ESTADUAL = 0.90        # rateio do IBS entre estado (90%) e município (10%)

# ADCT art. 128, § 1º — ICMS/ISS e benefícios remanescentes em cada ano
FATOR_ICMS = {2026: 1.00, 2027: 1.00, 2028: 1.00, 2029: 0.90,
              2030: 0.80, 2031: 0.70, 2032: 0.60, 2033: 0.00}
# ADCT art. 125 — IBS como fração da alíquota cheia
FRACAO_IBS = {2026: None, 2027: None, 2028: None, 2029: 0.10,
              2030: 0.20, 2031: 0.30, 2032: 0.40, 2033: 1.00}
ANOS = list(range(2026, 2034))


def g(d, *chave, padrao=0.0):
    """Lê uma chave aninhada com tolerância a campos ausentes."""
    for k in chave:
        if not isinstance(d, dict) or k not in d or d[k] is None:
            return padrao
        d = d[k]
    return d


def tabela_aliquotas(aliq_2033):
    """Monta a tabela de alíquotas a partir da alíquota de referência de 2033."""
    ibs_cheio = aliq_2033 - CBS_PLENA
    linhas = {}
    for ano in ANOS:
        if ano == 2026:
            cbs, ibs = CBS_TESTE, IBS_TESTE
        elif FRACAO_IBS[ano] is None:          # 2027 e 2028 — IBS simbólico
            cbs, ibs = CBS_PLENA, IBS_TESTE
        else:
            cbs, ibs = CBS_PLENA, ibs_cheio * FRACAO_IBS[ano]
        linhas[ano] = dict(
            ano=ano, cbs=cbs,
            ibs_estadual=ibs * PROP_ESTADUAL,
            ibs_municipal=ibs * (1 - PROP_ESTADUAL),
            ibs=ibs, total=cbs + ibs,
            fator_icms=FATOR_ICMS[ano],
            ipi_vigente=1 if ano <= 2026 else 0,
            piscofins_vigentes=1 if ano <= 2026 else 0,
        )
    return linhas


def calcular(p):
    M = int(g(p, "periodo", "meses", padrao=6)) or 6
    d = p["dre"]

    receita = g(d, "receita_bruta")
    ipi = g(d, "ipi")
    icms = g(d, "icms")
    iss = g(d, "iss")
    pis = g(d, "pis")
    cofins = g(d, "cofins")
    cred_pres = g(d, "credito_presumido_icms")
    contrap = g(d, "contrapartidas_beneficio")
    cmv = g(d, "cmv")
    icms_dest = g(d, "icms_destacado_vendas", padrao=icms)
    iss_dest = g(d, "iss_destacado_vendas", padrao=iss)

    if receita <= 0:
        sys.exit("ERRO: dre.receita_bruta precisa ser maior que zero.")

    # ---- bases de crédito -------------------------------------------------
    despesas = p.get("despesas_creditaveis", [])
    desp_total = sum(x["valor"] for x in despesas)
    # o que hoje NÃO gera crédito de PIS/COFINS e passará a gerar de IBS/CBS
    desp_nova = sum(x["valor"] for x in despesas if not x.get("credita_piscofins_hoje"))
    cmv_credita_hoje = g(p, "cmv_credita_piscofins_hoje", padrao=None)
    if cmv_credita_hoje is None:                       # padrão por regime
        cmv_credita_hoje = (p.get("regime") != "lucro_presumido")
    base_credito = cmv + desp_total
    base_credito_nova = desp_nova + (0.0 if cmv_credita_hoje else cmv)

    # ---- carga atual ------------------------------------------------------
    icms_liquido = icms - cred_pres
    carga_atual = pis + cofins + icms_liquido + iss + ipi + contrap

    aliq = tabela_aliquotas(g(p, "premissas", "aliquota_2033", padrao=0.2650))

    # ---- Quadro A — carga declarada ---------------------------------------
    quadro_a = []
    for ano in ANOS:
        a = aliq[ano]
        f = a["fator_icms"]
        base_deb = receita - ipi - (icms_dest + iss_dest) * f
        debito = base_deb * a["total"]
        credito = base_credito * a["total"]
        # 2026: alíquotas-teste compensáveis com PIS/COFINS (art. 348, § 4º)
        liquido = 0.0 if ano == 2026 else debito - credito
        quadro_a.append(dict(
            ano=ano, aliquota=a["total"], base_debito=base_deb, base_credito=base_credito,
            debito=debito, credito=credito, ibscbs=liquido,
            icms_liquido=icms_liquido * f, iss=iss * f,
            piscofins=(pis + cofins) * a["piscofins_vigentes"],
            ipi=ipi * a["ipi_vigente"], contrapartidas=contrap * f,
            total=liquido + icms_liquido * f + iss * f
                  + (pis + cofins) * a["piscofins_vigentes"]
                  + ipi * a["ipi_vigente"] + contrap * f,
        ))
    for l in quadro_a:
        l["pct_receita"] = l["total"] / receita
        l["dif_vs_hoje"] = l["total"] - carga_atual

    # ---- Quadro B — efeito na margem --------------------------------------
    custo_cap = g(p, "premissas", "custo_capital", padrao=0.15)
    prazo = g(p, "premissas", "prazo_ressarcimento_meses", padrao=2)
    quadro_b = []
    for l in quadro_a:
        if l["ano"] == 2026:
            continue
        f = aliq[l["ano"]]["fator_icms"]
        creditos_novos = base_credito_nova * l["aliquota"]
        perda_beneficio = -cred_pres * (1 - f)
        fim_fundos = contrap * (1 - f)
        # crédito represado até o ressarcimento, remunerado ao custo de capital
        custo_split = -l["credito"] * prazo * custo_cap / 12
        efeito = creditos_novos + perda_beneficio + fim_fundos + custo_split
        quadro_b.append(dict(ano=l["ano"], creditos_novos=creditos_novos,
                             perda_beneficio=perda_beneficio, fim_fundos=fim_fundos,
                             custo_split=custo_split, efeito=efeito))

    # ---- sensibilidade de alíquota ----------------------------------------
    alt = g(p, "premissas", "aliquota_alternativa", padrao=0.0)
    base_2033 = quadro_a[-1]["base_debito"]
    sensibilidade = [dict(nome="Teto legal — LC 214/2025, art. 348",
                          aliquota=g(p, "premissas", "aliquota_2033", padrao=0.2650),
                          liquido=(base_2033 - base_credito)
                                  * g(p, "premissas", "aliquota_2033", padrao=0.2650))]
    if alt:
        sensibilidade.append(dict(
            nome=g(p, "premissas", "aliquota_alternativa_fonte",
                   padrao="Cenário alternativo"),
            aliquota=alt, liquido=(base_2033 - base_credito) * alt))

    return dict(
        meses=M, receita=receita, carga_atual=carga_atual, icms_liquido=icms_liquido,
        base_credito=base_credito, base_credito_nova=base_credito_nova,
        despesas_total=desp_total, cmv_credita_hoje=bool(cmv_credita_hoje),
        aliquotas=aliq, quadro_a=quadro_a, quadro_b=quadro_b,
        sensibilidade=sensibilidade,
        acumulado_a=sum(l["dif_vs_hoje"] * (12 / M) for l in quadro_a if l["ano"] >= 2027),
        acumulado_b=sum(l["efeito"] * (12 / M) for l in quadro_b),
    )


# ----------------------------------------------------------------- impressão
def br(v, c=2):
    return f"{v:,.{c}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def imprimir(p, r):
    M, rec = r["meses"], r["receita"]
    print("=" * 108)
    print(f"{g(p,'empresa','nome',padrao='(sem nome)')} — {g(p,'periodo','rotulo',padrao='')}")
    print("=" * 108)
    print(f"{'Receita bruta':<44}{br(rec):>18}{br(rec/M):>18}   100,00%")
    for rot, v in [("Carga atual sobre o consumo", r["carga_atual"]),
                   ("  ICMS líquido (após crédito presumido)", r["icms_liquido"]),
                   ("Base de crédito (CMV + despesas)", r["base_credito"]),
                   ("Base de crédito NOVA (hoje vedada)", r["base_credito_nova"])]:
        print(f"{rot:<44}{br(v):>18}{br(v/M):>18}{v/rec*100:>10.2f}%")
    print(f"\n{'CMV gera crédito de PIS/COFINS hoje?':<44}"
          f"{'sim' if r['cmv_credita_hoje'] else 'não (regime cumulativo)':>18}")

    print("\n" + "=" * 118)
    print("QUADRO A — imposto sobre consumo declarado (valores MENSAIS médios)")
    print("=" * 118)
    print(f"{'Ano':<6}{'Alíq.':>8}{'Débito':>15}{'Crédito':>15}{'IBS/CBS':>15}"
          f"{'ICMS+ISS':>13}{'PIS/COF+IPI':>14}{'TOTAL':>15}{'% rec':>8}{'vs hoje':>14}")
    for l in r["quadro_a"]:
        print(f"{l['ano']:<6}{l['aliquota']*100:>7.2f}%{br(l['debito']/M):>15}"
              f"{br(l['credito']/M):>15}{br(l['ibscbs']/M):>15}"
              f"{br((l['icms_liquido']+l['iss'])/M):>13}"
              f"{br((l['piscofins']+l['ipi'])/M):>14}{br(l['total']/M):>15}"
              f"{l['pct_receita']*100:>7.2f}%{br(l['dif_vs_hoje']/M):>14}")
    print(f"\nCarga atual: {br(r['carga_atual']/M)}/mês "
          f"({r['carga_atual']/rec*100:.2f}% da receita bruta)")
    print(f"Impacto acumulado 2027-2033 (carga declarada): {br(r['acumulado_a'])}")

    if r["quadro_b"]:
        print("\n" + "=" * 108)
        print("QUADRO B — efeito na margem (premissa: preço líquido mantido; cliente PJ credita 100%)")
        print("=" * 108)
        print(f"{'Ano':<6}{'+Créd. novos':>16}{'-Perda benef.':>16}{'+Fim fundos':>14}"
              f"{'-Custo split':>15}{'= Efeito/mês':>16}{'Efeito/ano':>16}")
        for l in r["quadro_b"]:
            print(f"{l['ano']:<6}{br(l['creditos_novos']/M):>16}{br(l['perda_beneficio']/M):>16}"
                  f"{br(l['fim_fundos']/M):>14}{br(l['custo_split']/M):>15}"
                  f"{br(l['efeito']/M):>16}{br(l['efeito']*12/M):>16}")
        print(f"Efeito acumulado 2027-2033: {br(r['acumulado_b'])}")

    print("\n" + "=" * 108)
    print("SENSIBILIDADE — alíquota de referência em 2033 (IBS/CBS líquido por mês)")
    for s in r["sensibilidade"]:
        print(f"  {s['nome']:<52}{s['aliquota']*100:>7.2f}%  {br(s['liquido']/M):>16}")
    print()


def main():
    ap = argparse.ArgumentParser(description="Motor de cálculo do laudo de Reforma Tributária.")
    ap.add_argument("params", help="caminho do params.json do cliente")
    ap.add_argument("-o", "--saida", default="resultado.json")
    a = ap.parse_args()
    p = json.load(open(a.params, encoding="utf-8"))
    r = calcular(p)
    imprimir(p, r)
    json.dump(r, open(a.saida, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"Memória de cálculo gravada em {a.saida}")


if __name__ == "__main__":
    main()
