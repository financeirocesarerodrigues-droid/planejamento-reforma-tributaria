# Lucro Presumido — estrutura e lógica de cálculo

Base legal central: Decreto 9.580/2018 (RIR), Lei 9.249/1995 e 9.430/1996, IN RFB vigente sobre IRPJ/CSLL. **Percentuais de presunção, teto de receita bruta para opção pelo regime, e alíquotas devem ser confirmados por pesquisa — mudam por lei e o teto costuma ser o ponto mais sensível (empresa que ultrapassa é obrigada a migrar para o Lucro Real).**

## Lógica geral

Em vez de apurar o lucro real contábil, a Receita presume uma margem de lucro sobre a receita bruta, conforme a atividade, e tributa IRPJ e CSLL sobre essa base presumida — independentemente do lucro efetivo da empresa. PIS/COFINS são apurados pelo regime cumulativo (sem direito a créditos), com alíquotas próprias sobre o faturamento.

```
Base de cálculo IRPJ = Receita bruta × percentual de presunção (varia por atividade)
Base de cálculo CSLL = Receita bruta × percentual de presunção (varia por atividade, diferente do IRPJ)

IRPJ = Base de cálculo × alíquota (+ adicional de IRPJ sobre a parcela que exceder o limite trimestral)
CSLL = Base de cálculo × alíquota
```

Percentuais de presunção variam conforme a atividade (ex: comércio/indústria em geral tem percentual menor que serviços em geral, que por sua vez costuma ser maior que serviços hospitalares/transporte de carga, que têm percentual intermediário). **Não cite os percentuais de memória — pesquise pela atividade específica do cliente.**

## Periodicidade

Apuração trimestral (não mensal, não anual como o Lucro Real por estimativa). Isso significa: se a empresa tem lucro efetivo muito superior à presunção em um trimestre e prejuízo real em outro, não há compensação entre trimestres do mesmo jeito que no Lucro Real anual — cada trimestre é apurado isoladamente.

## PIS/COFINS

Regime cumulativo: alíquotas mais baixas que o não cumulativo, mas **sem direito a crédito** sobre insumos, aluguéis, etc. Isso é decisivo na comparação com o Lucro Real para empresas com muitos créditos possíveis (ex: indústria com insumos tributados) — o Presumido pode ser pior nesses casos mesmo com alíquota nominal menor.

## Quando o Presumido tende a ser vantajoso

- Margem de lucro real da empresa é **maior** que o percentual de presunção da atividade (a empresa "paga menos do que pagaria" porque a presunção é conservadora para ela)
- Poucos créditos de PIS/COFINS a aproveitar (empresa de serviços, pouca folha de insumos tributados)
- Simplicidade de apuração é prioridade (não precisa de controle contábil tão granular quanto o Lucro Real, embora a escrituração contábil completa continue recomendável e muitas vezes obrigatória para fins societários)

## Obrigações acessórias típicas

- DCTF (mensal)
- ECF (Escrituração Contábil Fiscal, anual)
- EFD-Contribuições (PIS/COFINS)
- SPED Fiscal/Contribuições conforme o caso
- Escrituração contábil (Livro Diário e Razão) — em regra obrigatória; dispensa restrita a hipóteses específicas

## Limite de receita bruta

Existe um teto de receita bruta total no ano-calendário anterior para poder optar pelo Presumido. Empresa que ultrapassa esse teto é obrigada a apurar pelo Lucro Real no ano seguinte. **Pesquisar o valor vigente** — é um dos números mais importantes de confirmar, porque erro aqui gera apuração pelo regime errado.

## Pontos de risco fiscal comuns

- Aplicar o percentual de presunção errado para a atividade (empresas com atividades mistas precisam segregar receitas por percentual correto)
- Distribuir lucro acima do valor presumido líquido de tributos sem contabilidade que respalde lucro efetivo maior, sujeitando o excedente a tributação na pessoa física do sócio
- Ultrapassar o teto de receita bruta sem planejar a transição para o Lucro Real (inclusive quanto a créditos de PIS/COFINS que passam a existir no Real)
