# Metodologia de cálculo

Como o laudo transforma a escrituração do cliente em projeção de imposto até 2033. Leia antes de
preencher o `params.json` — cada seção aqui corresponde a um bloco daquele arquivo.

## Índice

1. [A base de débito](#1-a-base-de-débito)
2. [A base de crédito](#2-a-base-de-crédito)
3. [Quadro A — carga declarada](#3-quadro-a--carga-declarada-o-que-sai-em-guia)
4. [Quadro B — efeito na margem](#4-quadro-b--efeito-na-margem-o-que-muda-no-resultado)
5. [Split payment](#5-split-payment)
6. [Produtos e NCM](#6-produtos-e-ncm)
7. [Erros que custam caro](#7-erros-que-custam-caro)

---

## 1. A base de débito

O IBS e a CBS incidem sobre o **valor da operação**. O art. 12, § 2º, da LC 214/2025 exclui dessa
base o próprio IBS, a própria CBS, o IPI, o ICMS e o ISS. Ou seja: são tributos calculados **"por
fora"**, somados ao preço na nota, como o IPI é hoje — e não embutidos nele, como ICMS e PIS/COFINS.

```
base_débito(ano) = receita_bruta − IPI − (ICMS_destacado_nas_vendas × fator_ICMS(ano))
                                       − (ISS_destacado × fator_ISS(ano))
```

Três decisões que precisam de atenção:

**O IPI sai da base em todos os anos, inclusive nos anteriores a 2027.** A receita bruta escriturada
normalmente já inclui o IPI destacado. Como o IPI é zerado em 2027 e o preço tende a cair no mesmo
montante, projetar sobre a receita com IPI superestima a base. Se a empresa não é contribuinte de
IPI, o campo simplesmente fica zero.

**O ICMS/ISS residual acompanha o cronograma.** Entre 2029 e 2032 o ICMS e o ISS caem para 90%, 80%,
70% e 60%; conforme caem, a base do IBS/CBS aumenta. Em 2033 estão extintos e a base é a receita
cheia sem IPI.

**Frete destacado na nota integra a base.** Ele é parte do valor da operação.

## 2. A base de crédito

Aqui está o coração do trabalho, e a diferença entre um laudo genérico e um laudo útil.

```
base_crédito = CMV (ou custo dos serviços) + despesas creditáveis
crédito(ano) = base_crédito × alíquota(ano)
```

O art. 47 da LC 214/2025 dá crédito sobre **toda aquisição de bem ou serviço utilizada na atividade
econômica**, e o art. 57 admite expressamente crédito sobre itens que a Receita historicamente
glosava no PIS/COFINS: plano de assistência à saúde, vale-transporte, alimentação, educação,
fardamento e creche fornecidos a empregados.

### Gera crédito

- Mercadorias para revenda e insumos (o CMV, em regime de competência)
- Fretes, carretos e serviços de transporte
- Importações — o IBS/CBS pago no desembaraço gera crédito integral (arts. 63 e seguintes)
- Serviços de terceiros de qualquer natureza, inclusive **honorários advocatícios e contábeis**
- Energia elétrica, água, telefone e comunicação
- Aluguéis de bem imóvel de locador contribuinte
- Manutenção, reparos, material de uso e consumo, software e processamento de dados
- Comissões, viagens e estadas
- Plano de saúde, vale-transporte e alimentação de empregados (art. 57)

### Não gera crédito

- **Folha de pagamento e encargos** — salários, 13º, férias, INSS, FGTS, provisões. É a maior
  distorção contra empresas intensivas em mão de obra, e precisa estar dita no laudo de prestador de
  serviço.
- **Depreciação** — o crédito foi tomado na aquisição do bem; creditar a depreciação é contar duas
  vezes.
- Tributos e taxas, contribuições a fundos estaduais vinculados a benefícios
- Juros, tarifas bancárias e despesas financeiras (regime específico)
- Amostras grátis e brindes concedidos — são saída, não aquisição
- Bens e serviços de uso e consumo pessoal dos sócios (art. 57, caput)

### A distinção que produz o ganho

No `params.json`, cada despesa creditável tem uma marca `credita_piscofins_hoje` (`true`/`false`).
Isso importa porque o ganho real da Reforma para a maioria das empresas não é a alíquota — é o
**alargamento da base de crédito**.

- No **Lucro Real**, o PIS/COFINS não cumulativo já credita mercadoria, frete, energia e aluguel. O
  que hoje **não** credita — honorários, serviços de terceiros, telefone, manutenção, material de
  uso e consumo, software, benefícios a empregados — passa a creditar a 26,5%. Marque esses como
  `false`.
- No **Lucro Presumido**, o PIS/COFINS é cumulativo: **nada** credita hoje. Marque tudo como
  `false`, inclusive o CMV. O ganho tende a ser expressivo.

O script soma automaticamente os itens marcados `false` na linha "base de crédito nova", que é o
insumo do Quadro B.

## 3. Quadro A — carga declarada (o que sai em guia)

Para cada ano, em valores mensais médios:

```
IBS/CBS líquido = débito − crédito
ICMS líquido    = (ICMS_destacado − crédito_presumido) × fator_ICMS(ano)
PIS/COFINS      = valor apurado × (1 se ano ≤ 2026, senão 0)
IPI             = valor apurado × (1 se ano ≤ 2026, senão 0)
Fundos          = contrapartidas do benefício × fator_ICMS(ano)
TOTAL           = soma dos cinco
```

Em **2026** as alíquotas de CBS (0,90%) e IBS (0,10%) são de teste e compensáveis com PIS/COFINS
(LC 214/2025, art. 348), então o IBS/CBS líquido do ano é zero — mas o débito e o crédito são
exibidos, porque a empresa precisa emitir a nota corretamente e conferir os valores.

Este quadro responde "quanto vou recolher". É o que o cliente pergunta primeiro.

## 4. Quadro B — efeito na margem (o que muda no resultado)

O Quadro A engana quando o cliente vende para PJ contribuinte, porque parte do imposto declarado é
repassada e creditada pelo comprador. O Quadro B isola o que de fato muda no resultado, sob a
premissa explícita de que **o preço líquido ao cliente é mantido**:

```
+ créditos novos   = base_crédito_nova × alíquota(ano)
− perda do benefício = crédito_presumido × (1 − fator_ICMS(ano))
+ fim dos fundos     = contrapartidas × (1 − fator_ICMS(ano))
− custo do split     = crédito(ano) × prazo_ressarcimento_meses × custo_capital ÷ 12
= efeito por mês
```

Quando o cliente vende a **consumidor final ou a optantes do Simples**, o repasse não existe: a
premissa cai e o efeito relevante passa a ser o próprio Quadro A. Nesse caso, diga isso no texto e
apresente o Quadro B apenas como piso otimista, ou substitua-o por uma proporção — a fatia de
receita que vai para PJ contribuinte multiplicada pelo efeito repassável.

## 5. Split payment

Arts. 31 a 35 da LC 214/2025: o IBS e a CBS da venda são separados e recolhidos no momento da
liquidação financeira. O valor nem chega ao caixa da empresa.

O que quantificar:
- **Débito bruto retido por mês** — o valor que deixa de transitar no caixa.
- **Crédito a recuperar por mês** — o que fica represado até o ressarcimento.
- **Capital de giro parado** = crédito × prazo de ressarcimento em meses.
- **Custo financeiro** = capital parado × custo de capital anual ÷ 12.

Os arts. 39 a 41 preveem ressarcimento em até 30 dias para contribuinte em programa de conformidade
e prazos maiores nos demais casos. Vale dizer ao cliente que conformidade fiscal deixou de ser
questão de imagem e virou questão de fluxo de caixa — em empresa endividada de curto prazo, esse é
frequentemente o achado mais acionável do laudo inteiro.

## 6. Produtos e NCM

Agrupe as saídas por NCM (só os CFOPs de venda) e verifique item a item se algum entra nas listas de
alíquota reduzida da LC 214/2025 ou no rol do Imposto Seletivo.

**Reduções existem para:** saúde, educação, dispositivos médicos, medicamentos, transporte coletivo
de passageiros, produtos agropecuários e insumos, produções artísticas e culturais, cesta básica
nacional (alíquota zero) e profissões regulamentadas (redução de 30%).

**O Imposto Seletivo alcança** (art. 409 e seguintes): fumo, bebidas alcoólicas, bebidas açucaradas,
veículos, embarcações e aeronaves, bens minerais e concursos de prognósticos.

Produtos industriais e metalúrgicos comuns — arames, rolamentos, correntes, abrasivos, motores,
peças — **não constam de nenhuma lista de redução**. Dizer isso com todas as letras tem valor: o
cliente para de esperar um benefício que não vem, e para de temer um Imposto Seletivo que não o
alcança.

Sempre feche com a ressalva de que a classificação fiscal é responsabilidade da empresa e recomende
revisão formal de NCM antes de 2027 — a partir da CBS o código passa a determinar diretamente a
alíquota e alimenta o campo `cClassTrib` da nota fiscal.

## 7. Erros que custam caro

**Projetar sobre receita não conciliada.** Remessa para armazém geral, transferência entre
estabelecimentos e devolução não são venda. Em uma importadora, a remessa (CFOP 5905) pode superar o
próprio faturamento.

**Esquecer o crédito presumido escondido em "outras receitas operacionais".** Empresas com benefício
estadual costumam registrar o crédito presumido como receita, não como redução do ICMS. Quem olha só
a linha de dedução da receita bruta conclui que o ICMS custa 2% quando custa 0,3% — e projeta uma
perda muito menor do que a real.

**Tratar o IPI como custo da empresa.** Ele é cobrado por fora e creditado pelo comprador
contribuinte. Entra na carga declarada, mas não na margem.

**Usar estimativa de perfil de cliente quando há dado medido.** Se o ranking de clientes existe, use
o valor apurado e diga qual fatia ele cobre. "Estimamos 30% de vendas para PJ" vale muito menos que
"medimos 17,4% no Top 10, que responde por 27% da receita".

**Comparar carga "por dentro" com carga "por fora" sem avisar.** ICMS e PIS/COFINS estão embutidos
no preço de hoje; IBS e CBS serão somados a ele. Sempre explique que o preço de tabela deixa de ser
comparável e que o cliente vai precisar de uma tabela de conversão.
