# Planejamento Tributário para a Reforma

Plugin com as 4 skills que formam a ferramenta "Planejamento Tributário para
a Reforma" do escritório Cesar & Rodrigues: importação de dados do Domínio
Sistemas, geração de laudos e relatórios de impacto da Reforma Tributária
(EC 132/2023, LC 214/2025), e consultoria sobre regimes tributários.

## Skills incluídas

| Skill | O que faz |
|---|---|
| `importar-dominio-reforma` | Porta de entrada: lê Balancete, D.R.E., Movimentação de Entrada e Saída, SPED Fiscal/EFD-Contribuições e PGDAS-D exportados do Domínio Sistemas e monta os dados de entrada das outras duas skills de laudo/relatório. |
| `laudo-reforma-pj` | Gera o laudo de impacto da Reforma para clientes PJ fora do Simples (Lucro Real e Lucro Presumido) — PDF pronto para o cliente + planilha de memória de cálculo com fórmulas vivas. |
| `relatorio-reforma-cliente` | Gera o relatório padrão de impacto da Reforma para clientes do Simples Nacional, em linguagem simples e pronto para apresentar. |
| `fiscal-regimes-brasil` | Skill de apoio para dúvidas de enquadramento e comparação entre Simples Nacional, Lucro Presumido e Lucro Real (IRPJ, CSLL, PIS/COFINS, DAS, fator R etc.). |

## Como usar

Depois de instalado, as skills são acionadas automaticamente quando o
usuário pede coisas como "importa o balancete do Domínio", "gera o laudo da
reforma para o cliente X" ou "faz o relatório do simulador para o cliente Y",
ou explicitamente com `/importar-dominio-reforma`, `/laudo-reforma-pj`,
`/relatorio-reforma-cliente` e `/fiscal-regimes-brasil`.

## Roda sem Python instalado na máquina

As skills `laudo-reforma-pj` e `relatorio-reforma-cliente` usam scripts Python (cálculo,
planilha XLSX, gráficos e PDF). Para que qualquer colega do escritório consiga usar o plugin
sem instalar nada, ele usa em `_runtime/python/` um Python portátil (a distribuição oficial
"embeddable" da Python Software Foundation) com as bibliotecas necessárias (`openpyxl`,
`numpy`, `pillow`, `matplotlib`, `pymupdf`, `websocket-client`). Esse runtime **não fica
versionado no repositório** (ficaria pesado demais para um git) — na primeira vez que uma
skill rodar sem encontrar `_runtime/python/`, ela mesma executa `_runtime/instalar.ps1`, que
baixa o Python portátil e instala as bibliotecas (só precisa de internet nessa primeira vez;
depois fica pronto). Os passos dos `SKILL.md` sempre chamam esse Python embutido primeiro,
caindo para o `python`/`python3` do sistema só se nem isso funcionar.

O PDF (laudo e relatório) é gerado chamando o **Microsoft Edge ou Google Chrome já instalados
na máquina** em modo headless, via protocolo DevTools — não usa weasyprint nem exige nenhuma
biblioteca nativa (GTK/Pango/Cairo) separada. Como o Windows já vem com o Edge, isso não exige
nenhuma instalação extra na prática.

Consequências:
- **Só Windows** (o bootstrap baixa a build `embed-amd64`, e é um script PowerShell). Para usar
  em Mac/Linux seria preciso um `instalar.sh` equivalente buscando a build daquele sistema.
- **Precisa de Edge ou Chrome instalado** para gerar PDF (praticamente garantido em qualquer
  máquina Windows atual).
- **A primeira execução de cada skill, em cada máquina, demora um pouco mais** (baixa e instala
  ~180 MB de bibliotecas) e precisa de internet. Das próximas vezes em diante é instantâneo.

## Dependência importante

A skill `laudo-reforma-pj` chama, no Passo 3 do seu fluxo, o script de
recálculo de fórmulas da skill nativa `xlsx` (usada para conferir a planilha
de memória de cálculo depois de gerada). O caminho desse script varia por
ambiente (Cowork/cloud vs. desktop/CLI), então o Passo 3 já localiza o
`recalc.py` sozinho em tempo de execução (`find ~/.claude -iname recalc.py`)
em vez de assumir um caminho fixo. Se nenhum `recalc.py` for encontrado no
ambiente de quem estiver usando o plugin — caso em que a skill `xlsx` nativa
não está sincronizada localmente —, a skill instrui a pedir para o Claude
recalcular/conferir a planilha manualmente em vez de travar o fluxo.

## Identidade visual

As skills `laudo-reforma-pj` e `relatorio-reforma-cliente` já trazem a logo
e o template visuais do escritório Cesar & Rodrigues (pasta `assets/` de
cada skill). Quem for reaproveitar o plugin para outro escritório deve
trocar esses arquivos de logo e ajustar as referências de identidade visual
em `assets/template.html` (relatorio-reforma-cliente) antes de usar com
outros clientes.
