---
name: "relatorio-reforma-cliente"
description: "Gera o relatório padrão Cesar & Rodrigues de análise da Reforma Tributária (LC 214/2025) para clientes do Simples Nacional, em linguagem simples e pronto para apresentar. Use sempre que o usuário anexar ou citar um relatório/PDF do Simulador do Simples Nacional ou planilhas de ranking de clientes/fornecedores — mesmo sem dizer nada além de anexar —, ou pedir \"análise da reforma para o cliente X\", \"comparativo regime unificado x híbrido\", \"simulação CBS e IBS\", \"relatório do simulador para apresentar ao cliente\", \"refaz esse relatório no nosso padrão\". Também use para atualizar um relatório já emitido com novos números. Se o usuário anexar uma declaração PGDAS-D exportada do Domínio Sistemas, use primeiro a skill importar-dominio-reforma, que extrai os dados e já continua para cá sozinha; um PGDAS-D de outra origem (ex.: baixado direto do e-CAC) pode ser lido direto aqui."
---

# Relatório da Reforma Tributária — padrão Cesar & Rodrigues

Converte a análise técnica (Simulador do Simples Nacional / e-auditoria, declarações
PGDAS-D e rankings de clientes/fornecedores) em um documento em linguagem simples, com a
identidade visual do escritório, pronto para o contador apresentar ao cliente.

## Fluxo de trabalho

O plugin usa um Python embutido em `_runtime/python/` (na raiz do plugin) com todas as
bibliotecas já instaladas — não depende de Python nem de poppler-utils no sistema. Na primeira
vez que essa pasta não existir (instalação via git, sem o runtime pré-baixado), instale-a
automaticamente — só precisa de internet nessa primeira vez. Todo comando `python` abaixo
assume:

```bash
PY="../../_runtime/python/python.exe"
if [ ! -x "$PY" ]; then
  powershell -ExecutionPolicy Bypass -File "../../_runtime/instalar.ps1"
fi
[ -x "$PY" ] || PY=python3
```

(caia para o `python3` do sistema só se nem isso funcionar — ex.: ambiente de desenvolvimento).

### 1. Coletar os dados

Extrair sempre da fonte anexada. **Nunca inventar números (sem achismo).**

```bash
"$PY" assets/pdf_para_texto.py "<arquivo>.pdf"
```

Fontes possíveis:
- **PDF do simulador / e-auditoria:** cabeçalho, segregação de receita, tabelas de Vendas/Compras,
  médias unificado x híbrido, alíquotas por ano, série ano a ano do gráfico comparativo.
- **Declarações PGDAS-D:** receita (RPA), RBT12, DAS pago e composição por tributo (IRPJ, CSLL,
  COFINS, PIS, INSS/CPP, ICMS, ISS) por mês — é a **situação real** da empresa.
- **Planilha de ranking de clientes/fornecedores:** percentuais e valores medidos por situação
  tributária (Simples / não optante / pessoa física / exterior) — perfil **medido**.

Se algum dado faltar, **perguntar ao usuário** antes de montar o documento.

### 2. Extrair a série ano a ano do gráfico comparativo (quando houver simulador)

```bash
"$PY" reference/extrair_serie.py "<arquivo>.pdf" --media-unif <X> --media-hib <Y>
```

**Sempre conferir** se as médias fecham antes de seguir.

### 3. Gerar os gráficos

```bash
"$PY" assets/gerar_graficos.py dados.json ./saida
```

Para laudos ancorados em PGDAS-D, gerar também: receita x DAS mês a mês, composição do DAS por
tributo, comparativo de regimes e crédito entregue x imposto a mais.

### 4. Montar o documento

Copiar `assets/template.html`, substituir os marcadores e escrever os blocos interpretativos caso a
caso seguindo `reference/padrao_analise.md`. Copiar `assets/logo_header.png` e os gráficos.

### 5. Renderizar e conferir

```bash
"$PY" assets/gerar_pdf.py relatorio.html "Reforma_Tributaria_<CLIENTE>_Cliente.pdf"
"$PY" assets/pdf_para_imagens.py "Reforma_Tributaria_<CLIENTE>_Cliente.pdf" ./conferencia 70
```

Checklist: nenhum `{{marcador}}` sobrando; sem página em branco no fim; legendas sem sobrepor o
título; médias/percentuais iguais aos da fonte; se houver projeção modelada, validar contra um caso
já conferido (erro típico 1–2%).

## Regras fixas — nunca alterar

1. **Linguagem** para o cliente, não para o contador. Sem jargão sem explicação.
2. **Resumo em 1 minuto** na primeira página, com a recomendação explícita e os números-chave.
3. **Base das informações e responsabilidades** é cláusula fixa — copiar literalmente, não suavizar.
4. **Campo de assinatura das duas partes** ao final, com local e data.
5. **Contatos:** tiago@cesarerodrigues.com.br | andre@cesarerodrigues.com.br —
   Travessa Reinaldo de Brito, 53, Centro, Itajaí/SC.
6. **Ressalva do crédito de entrada:** sempre alertar sobre o crédito das compras na opção híbrida.
7. **Nunca** apresentar a projeção como apuração definitiva de tributo.

8. **Só percentuais medidos — sem achismo.** O perfil de clientes/fornecedores deve vir do que está
   efetivamente apurado (ranking / PGDAS-D). Deixar explícito o que é **medido** e o que é **estimativa
   modelada**. Quando a projeção for modelada pelo escritório (sem e-auditoria), incluir um item
   **"Premissas do modelo"** listando cada parâmetro e os limites, e calibrar contra um laudo validado.

9. **Regra de decisão manter x sair do DAS.** Sair do Simples Nacional Unificado (DAS) para o Simples
   Híbrido só compensa se a fatia da receita que vai para **clientes que efetivamente usam o crédito**
   superar o **ponto de virada** (~53% a 75% conforme compras e créditos). Apresentar sempre a tabela de
   sensibilidade com o ponto de virada e a fatia medida. Consumidor final → manter no DAS; B2B/industrial
   que exige crédito → sair (híbrido).

10. **Quadro "Como ler o ganho líquido" — OBRIGATÓRIO sempre que houver a tabela de crédito × imposto.**
    O "ganho líquido" **não é caixa da empresa**: o imposto a mais sai do caixa da empresa; o crédito é
    aproveitado pelo cliente. O ganho só vira dinheiro se a empresa recuperar o valor via (1)
    retenção/volume, (2) preço, (3) ganhar a concorrência. Inserir logo abaixo da tabela o quadro abaixo,
    ajustando X = imposto a mais/mês e Y = crédito entregue/mês (do ano de referência):

```html
<div class="destaque avoid">
  <b>Como ler o "ganho líquido" — cuidado, ele não cai direto no seu caixa.</b><br>
  As duas primeiras colunas estão em <b>bolsos diferentes</b>. O <b>imposto a mais</b> (R$ X/mês) é o que a
  <b>sua empresa</b> paga a mais ao sair do DAS — dinheiro que sai do seu caixa. O <b>crédito ao cliente</b>
  (R$ Y/mês) é o crédito de CBS/IBS que o <b>seu cliente</b> passa a aproveitar no imposto <i>dele</i> — não
  entra no seu caixa. O <b>ganho líquido</b> (R$ Y−X) é apenas a diferença: mostra que <b>você entrega ao
  cliente mais valor do que o custo que assume</b>.
  <br><br>
  Esse ganho só vira dinheiro seu quando você <b>captura parte desse valor de volta</b>: (1) <b>retenção e
  volume</b> — o cliente PJ continua comprando de quem lhe dá crédito; (2) <b>preço</b> — o cliente ganha o
  crédito e topa pagar um pouco mais; (3) <b>ganhar a concorrência</b> — em vendas para empresa, quem entrega
  crédito cheio leva o pedido. Existe uma faixa de <b>R$ X a R$ Y/mês</b> para negociar preço ou condição
  que deixa os dois lados melhores — e o R$ (Y−X) é a folga desse "ganha-ganha". Por isso o crédito só é
  vantagem quando os clientes são PJ que usam crédito; para consumidor final o mesmo cálculo dá negativo.
</div>
```

11. **Split payment** (quando a recomendação for sair do DAS): apresentar como ponto de gestão de
    **capital de giro**, não como custo tributário — valor retido na fonte/mês, capital que deixa de
    circular no ano e custo financeiro estimado (~15% a.a.).

12. **Nomenclatura conforme a atividade — "vende" x "presta serviços".** Adaptar todo texto e títulos
    que se referem à relação com o cliente conforme o tipo de operação da empresa:
    - **Só serviço** (ex.: logística, manutenção, consultoria): usar **"para quem você presta serviços"**,
      "serviços prestados", "seus tomadores"; nunca "vende/vendas".
    - **Só comércio** (ex.: loja, revenda): usar **"para quem você vende"**, "vendas", "clientes/compradores".
    - **Comércio e serviço** (misto): **separar as duas parcelas** — quanto é comércio (mercadorias) e
      quanto é serviço — e usar a expressão adequada em cada uma; na ficha e no perfil, informar o split
      (ex.: "serviços 72% / mercadorias 28%"). Identificar a natureza pelo PGDAS-D (linhas de "Revenda de
      mercadorias" x "Prestação de serviços") e pelos CFOPs.
    Aplicar em títulos de seção (4.1), tabelas, resumo e leituras. Frase genérica sobre a Reforma pode usar
    "impostos sobre vendas e serviços".

13. **Quem realmente usa o crédito.** O crédito de CBS/IBS só tem valor para quem é **contribuinte
    brasileiro** desses impostos. Clientes **no exterior** (mesmo quando o serviço é tributado no Brasil
    porque o resultado ocorre aqui — não é exportação imune) **não aproveitam** o crédito; tratá-los como
    fatia que **não** favorece sair do DAS. Confirmar com o usuário se a receita ao exterior é tributada
    (resultado no Brasil) ou imune (resultado no exterior) — isso muda o enquadramento. Não presumir
    imunidade sem confirmação.

## Paleta (identidade visual do escritório)

| Uso | Cor |
|---|---|
| Dourado principal (títulos, cabeçalho de tabela, barras) | `#C9A227` |
| Dourado escuro (destaques, bordas) | `#8C7318` |
| Dourado claro (3ª série de gráfico) | `#E8C55C` |
| Cinza grafite (texto, 2ª série de gráfico) | `#4F4F4E` / `#58595B` |
| Fundos creme (quadros, linhas alternadas) | `#FBF8F0` / `#F4EFE0` |
| Linhas e bordas | `#E3DCC7` |

Fonte DejaVu Sans. A4, margens 18/16/20/16 mm. Toda menção a "DAS" no texto deve aparecer como
"Simples Nacional Unificado (DAS)".

