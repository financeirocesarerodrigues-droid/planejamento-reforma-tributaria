# Marcadores do template.html

## Dados diretos (texto simples, já formatado em pt-BR)

| Marcador | Exemplo | Origem |
|---|---|---|
| `{{EMPRESA}}` | GRUPO AQUARELLA TINTAS | cabeçalho do simulador |
| `{{CENARIO}}` | Análise Aquarella 3 | cabeçalho |
| `{{COMPETENCIA}}` | 06/2026 | cabeçalho |
| `{{FATURAMENTO}}` | R$ 331.786,79 | "Receitas" |
| `{{COMPRAS_TOTAL}}` | R$ 65.256,75 | "Aquisições" |
| `{{EXPORTACAO}}` | R$ 0,00 | "Receita de exportações" |
| `{{IMPOSTO_SELETIVO}}` | R$ 0,00 (a empresa não tem) | "Receita sujeita ao IS" |
| `{{DATA_ESTUDO}}` | 20/07/2026 | data de emissão |
| `{{CIDADE_DATA}}` | Itajaí (SC), 20 de julho de 2026. | fixo do escritório + data |
| `{{MEDIA_A}}` | R$ 9.719,84 | média anual regime unificado |
| `{{MEDIA_B}}` | R$ 32.237,77 | média anual regime híbrido |
| `{{DIFERENCA_PCT}}` | 231,67% | diferença percentual do simulador |
| `{{DIFERENCA_VALOR}}` | R$ 22.517,93 | **calcular:** MEDIA_B − MEDIA_A |
| `{{DIFERENCA_ARREDONDADA}}` | R$ 22,5 mil | versão redonda para o resumo |
| `{{PCT_VENDAS_PF}}` / `{{VL_VENDAS_PF}}` | 58,03% / R$ 87.654,38 | tabela Vendas |
| `{{PCT_VENDAS_SIMPLES}}` / `{{VL_VENDAS_SIMPLES}}` | 15,00% / R$ 49.768,02 | tabela Vendas |
| `{{PCT_VENDAS_LUCRO}}` / `{{VL_VENDAS_LUCRO}}` | 26,97% / R$ 89.482,90 | tabela Vendas |
| `{{PCT_FORN_SIMPLES}}` / `{{VL_FORN_SIMPLES}}` | 0,00% / R$ 0,00 | tabela Compras |
| `{{PCT_FORN_LUCRO}}` / `{{VL_FORN_LUCRO}}` | 100,00% / R$ 65.256,75 | tabela Compras |

## Blocos de texto (HTML, escritos caso a caso)

Seguir `padrao_analise.md`. Cada bloco entra como HTML pronto.

### `{{RESUMO_RECOMENDACAO}}`
Um ou dois `<li>` dentro do "Resumo em 1 minuto": a recomendação (Opção A ou B),
o porquê em uma frase, e a ressalva de reavaliação anual.

### `{{LEITURA_BENEFICIO}}`
`<p>` interpretando o percentual de receita com/sem benefício fiscal.

### `{{LEITURA_CLIENTES}}`
`<p>` começando com `<b>Leitura:</b>` — quanto do faturamento vem de clientes que
não usam crédito e quanto vem dos que usam.

### `{{LEITURA_FORNECEDORES}}`
`<p>` começando com `<b>Leitura:</b>` — capacidade de aproveitar crédito de entrada.

### `{{ANALISE_PRATICA}}`
Parágrafo de conclusão + `<ul>` com os dois argumentos (a favor de cada opção) +
parágrafo fechando por que um pesa mais.

### `{{PROXIMOS_PASSOS}}`
`<ul>` com 4 a 6 itens do banco de recomendações.

## Blocos fixos — não mexer

- Item 1 (tabela de-para dos tributos) e o quadro "O que é crédito de imposto?"
- Item 2 (tabela comparativa das duas opções)
- Item 3 (tabela de alíquotas da transição) — só atualizar se a legislação mudar
- Quadro "Importante sobre esses números" (crédito de entrada)
- Quadro "Ponto de atenção" (ajuste do mercado)
- **Item 8 inteiro** (Base das informações e responsabilidades)
- Quadro "Ciência do cliente", assinaturas e rodapé
