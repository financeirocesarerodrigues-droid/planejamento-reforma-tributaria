# Lucro Real — estrutura e lógica de cálculo

Base legal central: Decreto 9.580/2018 (RIR), Lei 9.430/1996, Lei 12.973/2014 (ajustes de convergência ao CPC), IN RFB vigente. **Alíquotas de IRPJ/CSLL e o adicional de IRPJ mudam raramente, mas confirme por pesquisa mesmo assim — e sempre confirme o limite de faturamento que torna o Lucro Real obrigatório (não opcional).**

## Quando é obrigatório

Determinadas empresas são obrigadas ao Lucro Real independentemente de escolha, entre elas (verificar lista vigente):
- Receita bruta total no ano-calendário anterior acima do teto legal
- Instituições financeiras e equiparadas
- Empresas com lucros/rendimentos do exterior
- Empresas que usufruem de benefícios fiscais de isenção/redução de IRPJ condicionados ao Lucro Real
- Empresas de factoring

## Lógica geral

Parte do lucro contábil efetivo (apurado conforme CPC/legislação societária) e faz ajustes fiscais via LALUR (Livro de Apuração do Lucro Real), na parte A (adições e exclusões) e parte B (controle de valores com efeito em períodos futuros, ex: prejuízo fiscal, diferenças temporárias).

```
Lucro Real = Lucro líquido contábil (+) Adições (−) Exclusões (−) Compensações
IRPJ = Lucro Real × alíquota (+ adicional sobre a parcela que exceder o limite do período)
CSLL = Base de cálculo da CSLL (com ajustes próprios, nem sempre idênticos aos do IRPJ) × alíquota
```

### Adições comuns
Despesas não dedutíveis para fins fiscais mesmo que contabilizadas: multas de natureza não compensatória (ex: multas fiscais punitivas), provisões não dedutíveis, doações fora dos limites/condições legais, depreciação acima da taxa fiscalmente aceita, entre outras previstas em lei.

### Exclusões comuns
Receitas ou valores que a lei permite excluir da base fiscal mesmo que estejam no resultado contábil: dividendos recebidos de outras PJ (em regra), reversão de provisões anteriormente adicionadas, resultado positivo de equivalência patrimonial (em regra), entre outras.

### Compensação de prejuízos fiscais
Existe uma trava percentual sobre o lucro real do período que limita quanto do prejuízo fiscal acumulado (parte B do LALUR) pode ser compensado em cada período — não se compensa 100% do lucro do período com prejuízo acumulado, mesmo havendo saldo suficiente. **Confirmar o percentual vigente da trava.**

## Periodicidade de apuração

Duas formas:
- **Trimestral definitivo** — apura e tributa a cada trimestre, isoladamente
- **Anual, por estimativa mensal** — recolhe mensalmente por estimativa (com base em percentual de presunção sobre a receita do mês, similar à lógica do Presumido, ou por balancete de redução/suspensão) e ajusta na apuração anual definitiva em 31/12

A escolha entre trimestral e anual por estimativa é feita no início do ano-calendário (ou no início de atividade) e vale para o ano todo — não dá para trocar no meio do ano. Empresas com receita sazonal ou picos concentrados costumam se beneficiar do anual por estimativa com balancete de suspensão/redução, para não recolher imposto sobre uma estimativa que não reflete o resultado real do período.

## PIS/COFINS

Regime não cumulativo (em regra, salvo exceções legais específicas): alíquotas nominais mais altas que o cumulativo, mas **com direito a crédito** sobre insumos, energia, aluguéis, depreciação de bens do ativo imobilizado usados na produção, entre outros itens previstos em lei. Empresas com estrutura de custos intensiva em insumos tributados tendem a ter carga efetiva menor do que a alíquota nominal sugere.

## Obrigações acessórias típicas

- Escrituração contábil completa (Diário e Razão) sempre obrigatória
- LALUR/e-LALUR (Parte A e Parte B) via ECF
- ECF (Escrituração Contábil Fiscal, anual)
- DCTF mensal
- EFD-Contribuições (PIS/COFINS não cumulativo, com créditos)
- SPED Fiscal conforme o caso
- Recolhimentos mensais por estimativa, se optante por essa forma

## Quando o Real tende a ser vantajoso

- Margem de lucro real **menor** que o percentual de presunção que se aplicaria no Presumido (empresa "pagaria mais" no Presumido por presunção não refletir a realidade)
- Prejuízo fiscal no período ou expectativa de prejuízo (no Presumido tributa mesmo com prejuízo; no Real, sem lucro real, não há base de IRPJ/CSLL)
- Estrutura relevante de créditos de PIS/COFINS não cumulativo
- Empresa já obrigada ao regime por faturamento ou natureza da atividade

## Pontos de risco fiscal comuns

- Adições/exclusões incorretas ou não registradas no LALUR
- Compensação de prejuízo fiscal acima da trava permitida
- Escolha de forma de apuração (trimestral x anual por estimativa) inadequada ao perfil de receita da empresa, gerando recolhimento de caixa maior que o necessário
- Créditos de PIS/COFINS não aproveitados ou aproveitados indevidamente (item que não gera direito a crédito por lei)
