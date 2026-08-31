# Simples Nacional — estrutura e lógica de cálculo

Base legal central: Lei Complementar 123/2006 e alterações, Resoluções do Comitê Gestor do Simples Nacional (CGSN). **Os percentuais, faixas e limites abaixo são estruturais e mudam raramente, mas confirme os valores vigentes por pesquisa antes de citar um número ao cliente — não confie apenas no que está escrito aqui.**

## Lógica geral

O Simples Nacional unifica em uma guia (DAS) os seguintes tributos: IRPJ, CSLL, PIS/COFINS, IPI (se industrial), CPP (contribuição previdenciária patronal, salvo Anexo IV) e, conforme a atividade, ICMS ou ISS.

O cálculo é feito por faixas de receita bruta acumulada nos últimos 12 meses (RBT12), com alíquota efetiva calculada pela fórmula:

```
Alíquota efetiva = ((RBT12 × Alíquota nominal da faixa) − Parcela a deduzir da faixa) / RBT12
```

Isso evita o efeito "degrau" — a alíquota nominal da tabela não é aplicada diretamente sobre o faturamento do mês.

## Anexos

Cada anexo tem sua própria tabela de alíquotas e sua própria partilha entre os tributos:

- **Anexo I** — Comércio
- **Anexo II** — Indústria (inclui IPI na partilha)
- **Anexo III** — Serviços em geral (locação de bens móveis, alguns serviços técnicos), desde que não sujeitos ao Fator R
- **Anexo IV** — Serviços específicos (construção civil, vigilância, limpeza, advocacia, entre outros listados em lei) — não inclui CPP na guia; o cliente recolhe INSS patronal à parte
- **Anexo V** — Serviços intelectuais/técnicos (ex: engenharia, tecnologia, consultoria, auditoria) quando o Fator R for inferior ao limite — alíquotas mais altas que o Anexo III

A atividade (CNAE) determina o anexo-base; para atividades sujeitas ao Fator R, o anexo efetivo (III ou V) depende do cálculo abaixo.

## Fator R

Aplicável às atividades listadas no §5º-I do art. 18 da LC 123/2006 (tipicamente serviços intelectuais). Fórmula:

```
Fator R = Folha de pagamento (com encargos) dos últimos 12 meses / Receita bruta dos últimos 12 meses
```

Se o Fator R atingir o percentual mínimo definido em lei, a empresa tributa pelo Anexo III (mais vantajoso); abaixo disso, tributa pelo Anexo V. **Confirme o percentual mínimo vigente por pesquisa** — isso é exatamente o tipo de número que não deve ser citado de memória.

Isso tem implicação prática direta para o cliente: aumentar a folha (contratar, formalizar pró-labore mais alto) pode reduzir a carga tributária ao mudar de Anexo V para Anexo III. É um ponto de consultoria valioso quando o cliente está no V e próximo do limite.

## Sublimites e teto

- Teto de receita bruta para permanecer no Simples Nacional (nacional)
- Sublimite para recolhimento de ICMS/ISS dentro do Simples (estadual) — acima dele, a empresa continua no Simples para os tributos federais, mas recolhe ICMS/ISS por fora, pela regra do regime normal
- Ambos os valores mudam por lei/resolução — **pesquisar sempre**

## Obrigações acessórias típicas

- PGDAS-D (apuração mensal, gera o DAS)
- DEFIS (declaração anual)
- Escrituração contábil (Livro Caixa para ME/EPP optantes, salvo obrigatoriedade de contabilidade completa por outra norma, ex: distribuição de lucros acima do limite presumido)
- eSocial e obrigações trabalhistas normais

## Pontos de risco fiscal comuns

- Excesso de receita bruta sem monitoramento (gera exclusão do regime, às vezes retroativa)
- Atividade não permitida no Simples (algumas atividades são vedadas por lei)
- Distribuição de lucros acima do percentual de presunção do Anexo correspondente sem contabilidade que comprove lucro efetivo maior — pode gerar tributação do excedente como rendimento tributável do sócio
- Erro de enquadramento de anexo/Fator R, com efeito retroativo se identificado em fiscalização
