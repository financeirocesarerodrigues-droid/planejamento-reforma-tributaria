---
name: laudo-reforma-pj
description: "Gera o laudo Cesar & Rodrigues de impacto da Reforma Tributária (EC 132/2023, LC 214/2025) para clientes PJ fora do Simples — Lucro Real e Lucro Presumido — em PDF pronto para o cliente mais planilha de memória de cálculo com fórmulas vivas. Use quando já houver um params.json (ou dados já extraídos) do cliente pronto para montar o laudo, ou quando o usuário pedir explicitamente o laudo sem anexar arquivos brutos — inclusive em frases como 'laudo da reforma para o cliente X', 'analisa o impacto da reforma nessa empresa', 'refaz o laudo desse mês', 'esse cliente vai pagar mais imposto com a reforma'. Se o usuário anexar arquivos BRUTOS do Domínio Sistemas (DRE, balancete, movimentação de entrada e saída, SPED) — mesmo sem dizer nada além de anexar —, use primeiro a skill importar-dominio-reforma: ela extrai os dados e já continua para cá sozinha. Use também para analisar produtos e NCM à luz das alíquotas reduzidas da LC 214/2025, ou quando mencionarem o simulador do e-Auditoria para empresa de Lucro Real ou Presumido. NÃO use para clientes do Simples Nacional — para esses existe a skill relatorio-reforma-cliente."
---

# Laudo de Reforma Tributária — clientes Lucro Real e Lucro Presumido

Este é o laudo mensal que o escritório entrega aos clientes PJ fora do Simples. Ele responde uma
pergunta só, em linguagem que o dono da empresa entende: **o que a Reforma faz com o imposto e com a
margem desta empresa, ano a ano, até 2033.**

O produto final são dois arquivos:

| Arquivo | Para quem | O que é |
|---|---|---|
| `Laudo_Reforma_Tributaria_<CLIENTE>_<PERIODO>.pdf` | o cliente | 10 páginas, layout Cesar & Rodrigues, pronto para assinar |
| `Memoria_Calculo_Reforma_<CLIENTE>_<PERIODO>.xlsx` | o escritório | 7 abas com fórmulas vivas — muda a premissa, recalcula tudo |

---

## Regras fixas do escritório

Estas três decisões já foram tomadas. Não são preferências de estilo — são posicionamento
profissional, e reabri-las gera retrabalho e cobrança indevida do cliente.

**1. Nunca tratar do Fundo de Compensação de Benefícios Fiscais do ICMS.** A elegibilidade dos
regimes especiais de crédito presumido (TTD 409/410 de SC e equivalentes de outros estados) ainda é
matéria incerta. Colocar isso no laudo faz o cliente cobrar do escritório uma providência que
ninguém consegue garantir. Nada de habilitação, prazos, Portaria RFB nº 635/2025 ou art. 384 da
LC 214/2025.

**O que continua entrando:** a *redução escalonada* do benefício — 10% em 2029, 20% em 2030, 30% em
2031, 40% em 2032 e extinção em 2033, por força do art. 128, § 1º, do ADCT. Isso é o motor
aritmético da projeção; sem ele os números não se explicam. O que sai é só a discussão sobre
compensação.

**2. Nunca comparar regimes de IRPJ/CSLL.** O laudo é sobre a Reforma do consumo, e a Reforma não
altera IRPJ nem CSLL. Um comparativo Real x Presumido depende de ECF, saldo de prejuízo fiscal no
e-LALUR e tratamento fiscal de subvenções — informações que não estão no escopo. Se os números
gritarem uma oportunidade (margem muito acima da presunção, por exemplo), traga isso **ao usuário na
conversa**, não ao cliente no documento.

**3. O item final do laudo declara o escopo explicitamente.** Um parágrafo dizendo que o trabalho
cobre apenas o impacto de CBS, IBS e Imposto Seletivo sobre o regime atual, e que não integram o
estudo mudança de regime de IRPJ/CSLL nem reorganização societária. Isso protege dos dois lados: o
cliente não cobra o que não foi prometido, e fica registrado o porquê.

---

## Como o laudo se constrói

### Passo 1 — Leia os arquivos do cliente e concilie antes de calcular

Peça (ou localize entre os anexos) o mínimo viável: **DRE e balancete do período** e o **relatório de
movimentação de entrada e saída** com NCM, CFOP e tributos por item. Relatórios de entradas/saídas
por parceiro e rankings de clientes/fornecedores enriquecem muito, mas não são bloqueantes.

Antes de qualquer projeção, feche três conciliações. Elas evitam o erro mais caro deste trabalho —
projetar sobre uma base errada, o que produz um laudo bonito e falso:

- **Receita.** Some os CFOPs de venda da movimentação e compare com a receita bruta da DRE. A
  diferença esperada é frete destacado e IPI; qualquer coisa além disso você precisa explicar.
- **Tributos.** Some ICMS, PIS, COFINS e IPI item a item e compare com as deduções da receita bruta.
- **Exclusões.** Liste o que você tirou e por quê — remessas, transferências entre estabelecimentos,
  devoluções, amostras. Em importadoras e distribuidoras a remessa para armazém geral (CFOP 5905)
  costuma ser enorme e não é venda; incluí-la infla a receita em milhões.

Registre os critérios: eles vão para a aba "Fontes e critérios" e para o item 10 do laudo. É o que
permite refazer o mesmo laudo no mês seguinte e chegar ao mesmo lugar.

### Passo 2 — Monte o `params.json`

Todo o cálculo é dirigido por um único arquivo. Copie `scripts/exemplo_params.json`, preencha com os
números conciliados e leia `references/metodologia-calculo.md` para entender o que entra em cada
campo — sobretudo **quais despesas geram crédito de IBS/CBS** e **quais delas já geravam crédito de
PIS/COFINS**, que é a distinção que produz o ganho da não-cumulatividade plena.

### Passo 3 — Rode os três scripts

O plugin usa um Python embutido em `_runtime/python/` (na raiz do plugin) com todas as
bibliotecas já instaladas — não depende de Python no sistema. Na primeira vez que essa pasta
não existir (instalação via git, sem o runtime pré-baixado), instale-a automaticamente com o
script abaixo — só precisa de internet nessa primeira vez; nas próximas já está pronto. Caia
para o `python` do sistema só se nem isso funcionar (ex.: ambiente de desenvolvimento):

```bash
PY="../../_runtime/python/python.exe"
if [ ! -x "$PY" ]; then
  powershell -ExecutionPolicy Bypass -File "../../_runtime/instalar.ps1"
fi
[ -x "$PY" ] || PY=python
"$PY" scripts/modelo.py params.json           # → resultado.json (memória de cálculo)
"$PY" scripts/gerar_laudo.py params.json      # → PDF
"$PY" scripts/gerar_xlsx.py params.json       # → XLSX
```

`modelo.py` imprime as tabelas no terminal — **leia o que ele imprimiu antes de gerar o PDF**. Se um
ano der um número que te surpreende, quase sempre é a base de crédito ou a base de débito que está
errada, não o motor.

Depois de gerar o Excel, recalcule e confira que não sobrou erro de fórmula, usando o script
`recalc.py` da skill nativa `xlsx`. O caminho dele varia por ambiente, então localize antes de
rodar:

```bash
RECALC=$(find ~/.claude -iname recalc.py 2>/dev/null | head -1)
if [ -n "$RECALC" ]; then
  python "$RECALC" Memoria_Calculo_*.xlsx 90
else
  echo "recalc.py não encontrado neste ambiente — peça para o Claude recalcular a planilha manualmente (skill xlsx) antes de seguir."
fi
```

Se o `find` não achar nada (ambiente sem a skill `xlsx` sincronizada localmente, como um desktop
Windows/CLI comum), não trave o laudo por isso: peça ao Claude para abrir a skill `xlsx` nativa e
recalcular/conferir as fórmulas da planilha por esse caminho, ou confira manualmente as células de
totais e de 2033 antes de entregar.

### Passo 4 — Escreva os textos

Os scripts montam a estrutura, as tabelas e os números. **A leitura é sua.** Cada quadro do laudo tem
um bloco de comentário abaixo dele, e é ali que o trabalho de consultor acontece — o cliente não
precisa de uma tabela, precisa de saber o que ela significa para ele. Os textos vão no
`params.json`, campo `textos`, e `references/estrutura-do-laudo.md` traz o roteiro item a item com o
tom certo.

### Passo 5 — Confira antes de entregar

- Os totais do PDF e do XLSX batem entre si e com a DRE.
- Nenhuma menção a Fundo de Compensação, Lucro Presumido como alternativa, e-LALUR ou ECF.
- Todo percentual citado no texto existe em alguma tabela.
- Toda afirmação normativa tem artigo citado.
- O parágrafo de escopo está no item 10.

---

## O que decide a conclusão: para quem o cliente vende

Este é o eixo de todo o laudo, e é onde a maioria dos estudos de reforma erra. A carga *declarada*
quase sempre sobe. O que muda de empresa para empresa é se essa carga a mais **é repassável**.

- **Cliente PJ contribuinte** (indústria, atacado, construtora) credita 100% do IBS/CBS destacado.
  O imposto maior não encarece o produto para ele — o risco do seu cliente é de **margem** na
  renegociação, porque o preço "limpo" fica visível na nota. Nesses casos, mostre o quadro de efeito
  na margem (Quadro B), que é muito menor que a leitura ingênua da carga bruta.
- **Consumidor final ou optante do Simples** não credita nada. Aí a carga a mais é **custo direto**,
  e a conclusão do laudo muda de tom.

Meça isso com números do próprio cliente — ranking de clientes com situação tributária consultada —
e nunca por estimativa. Quando só houver o Top 10 apurado, diga exatamente isso: "fatia medida no
Top 10", e não extrapole para a cauda.

---

## Quando o cliente não se encaixa no molde

O motor cobre as quatro situações mais comuns do escritório. Leia o bloco correspondente em
`references/por-regime.md` antes de preencher o `params.json`:

| Situação | O que muda | Onde ler |
|---|---|---|
| Lucro Real, PIS/COFINS não cumulativos | Crédito já existe hoje; o ganho vem do alargamento da base | `por-regime.md` § 1 |
| Lucro Presumido, PIS/COFINS cumulativos | Hoje paga 3,65% **sem crédito nenhum** — o ganho da Reforma costuma ser grande | `por-regime.md` § 2 |
| Prestador de serviço (ISS) | Pouco crédito, folha alta — costuma ser o mais penalizado; ver redução de 30% das profissões regulamentadas | `por-regime.md` § 3 |
| Indústria/importadora com IPI e benefício estadual | IPI zerado em 2027; crédito presumido escalonado | `por-regime.md` § 4 |
| Varejo com consumidor final | Sem repasse — Quadro B vira custo direto | `por-regime.md` § 5 |

Empresas com mais de um estabelecimento em estados diferentes, regimes específicos (combustíveis,
serviços financeiros, planos de saúde) ou Zona Franca de Manaus fogem deste molde. Nesses casos use
o motor para a parte geral e trate a especificidade em capítulo próprio, dizendo com clareza no item
10 o que ficou de fora.

---

## Arquivos desta skill

- `references/metodologia-calculo.md` — as bases de débito e de crédito, o que credita e o que não
  credita, e a diferença entre carga declarada (Quadro A) e efeito na margem (Quadro B). **Leia
  antes de preencher o `params.json`.**
- `references/aliquotas-e-transicao.md` — a tabela de alíquotas 2026–2033 com base legal, o
  tratamento do ICMS/ISS residual e a sensibilidade de alíquota de referência.
- `references/por-regime.md` — o que muda em cada um dos cinco perfis acima.
- `references/estrutura-do-laudo.md` — o roteiro dos 10 itens, com o tom de cada um e o que nunca
  entra.
- `scripts/modelo.py`, `scripts/gerar_laudo.py`, `scripts/gerar_xlsx.py` — motor de cálculo, PDF e
  planilha.
- `scripts/exemplo_params.json` — modelo preenchido com um caso real de importadora no Lucro Real.
- `assets/logo-cesar-rodrigues.png` — o logo do cabeçalho.

## Contatos e rodapé

O laudo sai com o cabeçalho e o rodapé do escritório. Confirme os dados com o usuário se ele não os
informar — eles ficam no `params.json`, bloco `escritorio`, e os padrões são:

- Contato: tiago@cesarerodrigues.com.br | andre@cesarerodrigues.com.br
- Endereço: Travessa Reinaldo de Brito, 53, Centro, Itajaí/SC
- Rodapé: "Cesar & Rodrigues Consultoria Contábil · página N de M"
