# Alíquotas e cronograma de transição

Base legal: Emenda Constitucional nº 132/2023 (arts. 125 a 133 do ADCT), Lei Complementar nº
214/2025 e Lei Complementar nº 227/2026.

## A tabela que o laudo usa

| Ano | CBS | IBS estadual | IBS municipal | Total IBS+CBS | ICMS/ISS vigentes | IPI | PIS/COFINS |
|---|---|---|---|---|---|---|---|
| 2026 | 0,90% | 0,05% | 0,05% | 1,00% | 100% | vigente | vigentes |
| 2027 | 8,80% | 0,05% | 0,05% | 8,90% | 100% | zerado¹ | extintos |
| 2028 | 8,80% | 0,05% | 0,05% | 8,90% | 100% | zerado¹ | extintos |
| 2029 | 8,80% | 1,593% | 0,177% | 10,57% | 90% | zerado¹ | extintos |
| 2030 | 8,80% | 3,186% | 0,354% | 12,34% | 80% | zerado¹ | extintos |
| 2031 | 8,80% | 4,779% | 0,531% | 14,11% | 70% | zerado¹ | extintos |
| 2032 | 8,80% | 6,372% | 0,708% | 15,88% | 60% | zerado¹ | extintos |
| 2033 | 8,80% | 15,930% | 1,770% | 26,50% | extintos | zerado¹ | extintos |

¹ Exceto Zona Franca de Manaus.

O IBS é rateado entre estado e município na proporção de 9 para 1 (17,70% = 15,93% + 1,77%). Entre
2029 e 2032 ele entra a 10%, 20%, 30% e 40% da alíquota cheia, exatamente na medida em que ICMS e
ISS recuam para 90%, 80%, 70% e 60%.

## 2026 — o ano de teste

CBS de 0,90% e IBS de 0,10%, **compensáveis com PIS e COFINS** (LC 214/2025, art. 348). Na prática
não há imposto adicional a pagar, mas há obrigação de destacar corretamente na nota. Erro aqui gera
multa por obrigação acessória mesmo sem imposto devido — vale dizer isso ao cliente, porque é o
único ano em que se pode errar barato.

## O teto de 26,5% e a estimativa do CGIBS

O art. 348 da LC 214/2025 fixa **26,50%** como teto da alíquota de referência somada. Use esse
número como cenário base — é o parâmetro legal vigente.

Em 29/07/2026 o Comitê Gestor do IBS publicou a **Resolução CGIBS nº 14**, adotando IBS de 18,70%
como premissa de projeção orçamentária para 2027, o que implica um total de referência de **27,91%**
— acima do teto, o que aciona o dever de o Executivo propor medidas corretivas ao Congresso.

Trate isso como sensibilidade, não como cenário base: apresente a conta pelo teto legal e mostre em
um quadro à parte quanto o imposto líquido de 2033 subiria a 27,91%. É a leitura conservadora e
defensável ao mesmo tempo, e evita que o laudo envelheça mal.

## A redução dos benefícios estaduais de ICMS

O art. 128, § 1º, do ADCT determina que os benefícios de ICMS sejam reduzidos em **10% em 2029, 20%
em 2030, 30% em 2031 e 40% em 2032**, extinguindo-se em 2033 com o próprio imposto.

No modelo, o mesmo `fator_ICMS` do ano multiplica três linhas de uma vez, o que mantém tudo
coerente: o ICMS destacado, o crédito presumido do benefício e as contrapartidas (contribuições a
fundos estaduais, como FUNDOSOCIAL e fundos de educação em Santa Catarina).

Lembre-se: contrapartida que deixa de ser devida é economia. Em benefícios onerosos o fim do
benefício vem acompanhado do fim da contribuição ao fundo, e isso reduz um pouco a perda líquida.

## O que some e quando

| Tributo | Último ano | Substituto |
|---|---|---|
| PIS | 2026 | CBS |
| COFINS | 2026 | CBS |
| IPI | 2026 (alíquota zerada em 2027) | IS, só para produtos específicos |
| ICMS | 2032 | IBS |
| ISS | 2032 | IBS |

## Outras regras de transição que aparecem nos laudos

**Alíquota interestadual de 4% para mercadoria importada** (Resolução do Senado Federal nº 13/2012):
deixa de existir junto com o ICMS. Importadoras e distribuidoras de produto importado perdem essa
vantagem — vale citar quando ela explicar uma carga de ICMS anormalmente baixa hoje.

**Princípio do destino:** o IBS passa a ser devido no estado do comprador. Empresas que escolheram
seu estado de estabelecimento por razão tributária precisam reavaliar essa escolha para depois de
2033, quando a logística passa a pesar mais que o imposto.

**Regimes específicos** (combustíveis, serviços financeiros, planos de saúde, seguros, bens imóveis,
sociedades cooperativas): não seguem esta tabela. Se o cliente estiver em um deles, não use o motor
padrão sem antes conferir o capítulo próprio da LC 214/2025.

## Como citar no laudo

Toda afirmação normativa vai com o artigo. Os que mais aparecem:

- Base de cálculo e exclusão de IPI/ICMS/ISS — LC 214/2025, art. 12, § 2º
- Crédito amplo — LC 214/2025, art. 47
- Crédito de benefícios a empregados — LC 214/2025, art. 57
- Crédito na importação — LC 214/2025, arts. 63 e seguintes
- Split payment — LC 214/2025, arts. 31 a 35
- Ressarcimento de saldo credor — LC 214/2025, arts. 39 a 41
- Alíquotas-teste de 2026 e teto de referência — LC 214/2025, art. 348
- Imposto Seletivo — LC 214/2025, art. 409 e seguintes
- Cronograma de transição — EC 132/2023, arts. 125 a 133 do ADCT
- Redução dos benefícios de ICMS — ADCT, art. 128, § 1º

Quando não tiver certeza de um artigo, escreva no laudo que o ponto deve ser confirmado no texto
atualizado da LC 214/2025 ou em fonte oficial (RFB ou Comitê Gestor do IBS). Inventar dispositivo é
o único erro irrecuperável deste trabalho.
