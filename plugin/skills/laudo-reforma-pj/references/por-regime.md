# O que muda em cada perfil de cliente

O motor é o mesmo; o que muda é como você preenche o `params.json` e onde está a história do laudo.
Leia o bloco do seu cliente antes de calcular.

---

## 1. Lucro Real — PIS/COFINS não cumulativos

**Como identificar na escrituração.** A razão COFINS ÷ PIS fica próxima de 4,6 (7,6% ÷ 1,65%).
Existem contas de "PIS a recuperar" e "COFINS a recuperar" com saldo — só o regime não cumulativo
acumula crédito.

**Preenchimento.** Informe o PIS e a COFINS **líquidos** apurados (já descontados os créditos), como
aparecem nas deduções da receita bruta da DRE. Marque `credita_piscofins_hoje: true` para
mercadorias/CMV, fretes na operação de venda, energia elétrica e aluguéis de PJ; marque `false` para
todo o resto.

**Onde está a história.** O ganho vem do alargamento da base de crédito, não da alíquota. Compare:
hoje a empresa credita 9,25% sobre uma base estreita; em 2033 credita 26,5% sobre uma base larga.
Em empresas com muita despesa de serviço — advogado, contador, TI, manutenção terceirizada — esse
alargamento pode compensar boa parte do aumento nominal.

**Cuidado.** O crédito de PIS/COFINS-Importação é calculado sobre uma base majorada (inclui o ICMS e
os próprios tributos), enquanto o crédito de IBS/CBS é sobre o valor da operação. Se a empresa
importa muito, o crédito de hoje pode ser proporcionalmente maior do que a base contábil sugere —
registre isso como premissa em vez de deixar a diferença sem explicação.

---

## 2. Lucro Presumido — PIS/COFINS cumulativos

**Como identificar.** PIS de 0,65% e COFINS de 3,00% sobre a receita, sem contas de crédito a
recuperar. Total de 3,65% da receita bruta, invariável.

**Preenchimento.** Marque **todas** as despesas com `credita_piscofins_hoje: false`, **inclusive o
CMV** — no regime cumulativo não existe crédito de espécie alguma. A "base de crédito nova" passa a
ser igual à base de crédito total.

**Onde está a história.** Esta é frequentemente a melhor notícia que o escritório dá em um laudo de
reforma. A empresa sai de 3,65% sem crédito para um regime com crédito amplo. Para comércio e
distribuição com CMV alto e margem apertada, a carga sobre o consumo pode cair de forma expressiva.
Faça a conta antes de escrever a conclusão — não presuma que a Reforma sempre aumenta.

**Cuidados específicos.**
- Não confunda a base do PIS/COFINS presumido com a base do IRPJ presumido; o laudo só usa a
  primeira.
- Se a empresa tem receita financeira relevante, ela é tributada de forma distinta hoje e no novo
  modelo — trate à parte.
- Empresa perto do limite de R$ 78 milhões pode ser obrigada ao Lucro Real no ano seguinte. Isso
  **não** entra no laudo (é comparação de regime, que não fazemos), mas vale avisar o usuário na
  conversa.

---

## 3. Prestador de serviço — ISS

**Preenchimento.** Preencha `iss` e `iss_destacado_vendas` no lugar do ICMS; deixe IPI e crédito
presumido em zero. Em vez de CMV, use o custo dos serviços prestados que corresponda a **aquisições
de terceiros** — nunca a folha própria.

**Onde está a história.** É o perfil mais penalizado da Reforma, e o laudo precisa dizer isso com
franqueza em vez de suavizar. O motivo é estrutural: o principal custo do prestador é a folha de
pagamento, e **folha não gera crédito**. Uma empresa que hoje paga ISS de 2% a 5% mais PIS/COFINS
cumulativo de 3,65% passa a uma alíquota de 26,5% sobre uma base de valor adicionado que é quase
toda a receita.

**O que atenua, e vale verificar:**
- **Profissões regulamentadas** têm redução de 30% (advocacia, contabilidade, engenharia,
  arquitetura, medicina, odontologia, entre outras). Confirme se a atividade do cliente está no rol.
- **Saúde, educação e transporte coletivo de passageiros** têm redução de 60%.
- O **cliente PJ contribuinte** credita 100% — se o prestador atende empresas, o repasse funciona e o
  Quadro B é muito mais brando que o Quadro A. Se atende pessoa física, não há repasse.
- Serviços exportados não sofrem incidência, com manutenção dos créditos.

**Cuidado.** Sociedades uniprofissionais que hoje recolhem ISS fixo por profissional perdem esse
regime. Quando for o caso, isso costuma ser o achado principal do laudo.

---

## 4. Indústria e importadora — IPI e benefício estadual de ICMS

**Preenchimento.** Informe o IPI apurado (débito menos crédito) e, se houver benefício estadual, o
`credito_presumido_icms` e as `contrapartidas_beneficio` (contribuições a fundos vinculadas ao
benefício). Procure o crédito presumido em **outras receitas operacionais** — raramente ele está
como redução do ICMS.

**Onde está a história.** Dois movimentos em direções opostas:
- Em 2027 o IPI é zerado e o PIS/COFINS some. Para quem paga IPI relevante, os primeiros anos da
  Reforma costumam ser de **alívio**.
- De 2029 em diante o benefício estadual encolhe 10% ao ano até desaparecer, e é isso que vira a
  conta. Deixe o gráfico do ano de virada explícito — o cliente precisa saber quando a curva cruza.

**Sobre importação.** O IBS/CBS pago no desembaraço gera crédito integral, então a importação é
neutra no novo modelo. Vale contrastar: hoje ela só é neutra por causa do benefício estadual. Se a
empresa importa muito, some ao capítulo de caixa — ela paga o imposto na entrada e só recupera na
venda, o que agrava o efeito do split payment.

**Zona Franca de Manaus** tem tratamento próprio (arts. 450 e seguintes) e o IPI **não** é zerado
para produtos com similar produzido na ZFM. Não use o motor padrão sem tratar isso à parte.

---

## 5. Comércio e varejo com consumidor final

**Preenchimento.** Igual ao Lucro Real ou Presumido conforme o caso, mas preencha com atenção o
bloco `perfil_clientes`: a fatia da receita que vai para PJ contribuinte é o parâmetro que decide a
conclusão.

**Onde está a história.** Aqui **não há repasse**. O consumidor final não credita nada, então cada
real de imposto a mais é custo direto ou perda de competitividade. O Quadro B, que nos outros
perfis suaviza a conclusão, aqui perde sentido — apresente o Quadro A como o número que importa e
diga por quê.

**O que verificar antes de concluir:**
- Muitos produtos de varejo alimentar estão na **cesta básica nacional (alíquota zero)** ou têm
  **redução de 60%**. Isso pode mudar completamente a conta. Nunca conclua sem passar o mix de NCM
  pelas listas.
- Se parte relevante das vendas vai para PJ (construtoras comprando de loja de material de
  construção, por exemplo), meça essa fatia e mostre o ponto de equilíbrio — a partir de que
  percentual de clientes PJ a conta vira.
- Substituição tributária de ICMS acaba. Para quem hoje compra com ST e revende sem débito, a
  mudança de fluxo de caixa e de formação de preço é grande e merece capítulo próprio.

---

## Uma nota sobre o tom da conclusão

O reflexo é escrever que a Reforma aumenta a carga. Nem sempre aumenta — no Lucro Presumido com CMV
alto ela costuma reduzir, e no Lucro Real com muita despesa de serviço os primeiros anos são de
alívio. Faça a conta primeiro e escreva a conclusão depois. Um laudo que anuncia catástrofe e mostra
uma tabela de economia perde a confiança do cliente para sempre; um que mostra o alívio de 2027 e
avisa da virada de 2031 constrói exatamente a relação que a consultoria mensal precisa.
