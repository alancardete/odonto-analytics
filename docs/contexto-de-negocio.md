# Contexto de negócio

## Origem do cenário

O cenário parte da minha passagem por uma única clínica real, não identificada: a rotina, os problemas e as soluções serviram de referência. Os valores do cenário foram alterados, e todos os registros (pacientes, dentistas, agendamentos e pagamentos) são fictícios, gerados por código. Para respeitar a LGPD e a confidencialidade do negócio, a clínica virou uma versão fictícia, a **Clínica Modelo**.

Nenhum registro de paciente, dentista ou pagamento real está neste repositório.

## A clínica

A Clínica Modelo tem 3 consultórios e funciona de segunda a sexta, das 8h às 18h, com pausa das 12h às 14h.

| Consultório | Especialidade | Papel |
| --- | --- | --- |
| 1 | Consultas | Porta de entrada: é onde os tratamentos são fechados. A dentista de consultas atende três dias por semana |
| 2 | Clínico geral | Profilaxia, restauração e prótese |
| 3 | Ortodontia e cirurgia | As duas especialidades dividem a semana |

Há três tipos de consulta:

- **inicial:** todo paciente novo passa por ela, que resolve a demanda principal;
- **planejamento:** o paciente que já fechou um tratamento volta para ver as outras demandas;
- **revisão:** o paciente que terminou tudo o que foi aprovado volta 6 meses depois, para ver se está tudo bem.

Se o paciente aceita o plano, nasce um **tratamento**, formado por um ou mais procedimentos. O pagamento pode combinar dinheiro, PIX, cartão e carnê próprio.

## A história

| Fase | O que aconteceu |
| --- | --- |
| Crescimento (meses 1 a 8) | As vendas chegam perto da meta (o melhor mês fica em R$ 121 mil, para uma meta de R$ 125 mil), e os gastos sobem aos poucos |
| Expansão (meses 9 a 14) | A clínica faz um empréstimo e uma reforma, e as vendas começam a oscilar |
| Instabilidade (meses 15 a 21) | Meses bons e fracos se alternam, mas os gastos continuam altos |
| Depois das mudanças (meses 22 a 27) | De outubro a dezembro de 2025 entram as soluções (a amortização do empréstimo começa antes, em julho); os dados vão até março de 2026 |

## Diagnóstico e soluções

Cada problema segue o mesmo caminho: o sintoma que aparece nos números, a causa no processo, a solução que apliquei e o indicador que mostra se ela funcionou.

### 1. Vendas instáveis

- **Sintoma:** um mês vende bem, e o seguinte fica bem abaixo.
- **Causa:** falta de organização para manter vários canais de captação ao mesmo tempo. A clínica concentrava o esforço em um canal e esquecia os outros, e o foco estava no tráfego pago, que trazia pouco retorno. Quando esse canal enfraquecia, nada compensava, e as vendas caíam. Além disso, parte dos fechamentos é de valor baixo, e a comissão da dentista de consultas é paga quando o paciente paga a entrada, mesmo que ele não pague o resto.
- **Solução aplicada:** orientação do comercial para trabalhar 5 canais de captação ao mesmo tempo, cada um com a sua estratégia e o seu acompanhamento de resultado. Canais diferentes trazem pacientes diferentes:

| Canal | Como funciona |
| --- | --- |
| **Indicação** | A base de tudo. Cada paciente atendido é estimulado a indicar amigos e familiares |
| **Listas de reativação** | Contato com pacientes antigos, faltosos e com orçamentos que não foram fechados |
| **Social selling** | Contato no privado com quem interage com a clínica nas redes sociais, gerando leads orgânicos |
| **Planejamento** | Revisão dos pacientes em tratamento para oferecer os tratamentos que ainda faltam |
| **Tráfego pago** | Anúncios nas redes sociais e no Google |

  A comissão passou a ser calculada sobre o que a clínica recebe, liberada ao bater a meta, com bônus para tratamentos maiores.
- **Como medir:** consultas, taxa de fechamento e valor fechado **por canal**; quanto das vendas depende de um só canal; custo por paciente novo no tráfego pago; valor fechado por dia.

### 2. Gastos acima do que entra

- **Sintoma:** a clínica fatura, mas o dinheiro não sobra.
- **Causa:** o custo fixo subiu na fase boa, como se as vendas daquela fase fossem durar, e não caiu quando elas caíram.
- **Solução aplicada:** usar o ponto de empate como limite. Um gasto fixo novo só entra se o faturamento médio dos últimos meses o sustentar. No estoque de materiais, cada consultório passou a ter um estoque interno, reposto uma vez por semana a partir do estoque geral, que fica com o financeiro. As compras passaram a ser feitas a cada 2 semanas.
- **Como medir:** resultado do mês e distância entre o faturamento e o ponto de empate.

### 3. Lucro menor que o esperado

- **Sintoma:** os procedimentos parecem lucrativos, mas o resultado do mês não confirma.
- **Causa:** o preço considera o pagamento do dentista e uma margem média. A hora da cadeira e os impostos ficam de fora.
- **Solução aplicada:** calcular o custo completo de cada procedimento pela hora clínica e rever os preços. A cirurgia foi revista por estar abaixo da margem alvo de 40%; a manutenção ortodôntica, que já passava dela, teve só um reajuste.
- **Como medir:** lucro real por procedimento, comparado ao lucro que a clínica imaginava ter.

### 4. Ortodontia rendendo menos

- **Sintoma:** a agenda da ortodontia está cheia, mas a receita não acompanha.
- **Causa:** no aparelho convencional, o paciente só paga quando vem. Quem fica meses sem aparecer também fica sem pagar.
- **Solução aplicada:** mensalidade recorrente, cobrada todo mês enquanto o tratamento estiver ativo.
- **Como medir:** mensalidade não cobrada por ausência.

### 5. Dívida longa

- **Sintoma:** a parcela do empréstimo sai todo mês, e a dívida demora a cair.
- **Causa:** as vendas no cartão eram antecipadas, com perda de 10% do valor. Em setembro de 2024, antes da minha gestão, a clínica trocou a antecipação por um empréstimo de R$ 180 mil: R$ 35 mil para uma reforma e R$ 145 mil de giro de caixa. Ela pagava só a parcela de R$ 6,8 mil, e a dívida iria até setembro de 2027.
- **Solução aplicada:** desde julho de 2025, um plano para quitar o mais rápido possível, tratado como conta fixa. Além da parcela, a clínica amortiza **no mínimo 60% de uma parcela** todo mês. Quando o lucro do mês (o que sobra no caixa depois da parcela) cresce sobre o anterior, paga mais:

| Lucro do mês, comparado ao anterior | Amortização além da parcela | Total pago no mês |
| --- | --- | --- |
| Qualquer resultado (mínimo) | 60% de uma parcela | 1,6 parcela |
| Cresceu 20% ou mais | 100% | 2 parcelas |
| Cresceu 40% ou mais | 150% | 2,5 parcelas |

  Quando a dívida termina, a clínica fica sem a antecipação, sem a parcela e com o giro de caixa das parcelas do cartão.
- **Como medir:** quanto já foi pago, quanto falta e em que mês a dívida acaba.

### 6. Inadimplência alta

- **Sintoma:** uma parte relevante do carnê vence e não é paga.
- **Causa:** o carnê é aprovado sem consulta de score, a entrada pode ser dividida, a cobrança não tem controle diário e o tratamento continua mesmo sem pagamento.
- **Solução aplicada:** uma política de pagamento com entrada, parcelas e parcela mínima definidas pelo valor do tratamento; score antes de aprovar o carnê; entrada integral; e uma régua de cobrança com ações em datas definidas. O tratamento pode ser pausado, se isso estiver no contrato e não afetar urgências.
- **Como medir:** inadimplência por faixa de atraso.

### 7. Cadeira ociosa

- **Sintoma:** a agenda tem horas vazias, e em dois dias da semana não há consulta, porque a dentista de consultas não atende nesses dias.
- **Causa:** a agenda é montada por dentista, e não pelo uso da cadeira. Quem procura consulta nesses dias espera, e uma parte desiste.
- **Solução aplicada:** reprogramar a agenda, nas mesmas cadeiras. O clínico geral passa a fazer consulta nos dias sem a dentista de consultas, no tempo que ficava ocioso. O pós-consulta (planejamento) continua com a dentista de consultas. A meta é chegar a 60% a 65% de ocupação, sem lotar a cadeira.
- **Como medir:** ocupação real, falsa e ociosa dos consultórios de atendimento.

## Principais indicadores

**Taxa de ocupação.** Horas de cadeira ocupadas divididas pelas horas disponíveis. É apresentada em três partes: **real** (atendimento feito), **falsa** (o paciente faltou sem avisar) e **ociosa** (ninguém agendado).

**Hora clínica.** Custos fixos do mês divididos por 70% das horas de cadeira disponíveis (a ocupação usada como base). Mostra quanto custa manter uma cadeira aberta por uma hora.

**Receita por hora de cadeira.** Receita líquida dividida pelas horas de cadeira disponíveis. A cadeira custa quase o mesmo vazia ou ocupada, e por isso esse número diz mais do que o faturamento sozinho.

**Valor fechado por dia.** Total dos tratamentos fechados a partir das consultas, por dia de trabalho. É como a dentista de consultas é avaliada, porque o resultado dela está no que fecha, não no que executa.

**Inadimplência.** Parcelas de carnê vencidas e não pagas, divididas por tudo que já venceu no carnê. O cartão de crédito não entra, porque o risco é da operadora.

**Ponto de empate.** O faturamento que paga todas as contas do mês, incluindo a parcela e a amortização do empréstimo, sem sobra.

### Venda, receita e caixa

O projeto separa três números que costumam ser confundidos:

| Número | O que é |
| --- | --- |
| **Venda** | O que o paciente fechou |
| **Receita** | O que já foi realizado |
| **Caixa** | O que de fato entrou ou saiu da conta |

Uma clínica pode vender bem em um mês e, mesmo assim, ficar sem dinheiro em caixa.

### Faixas de atraso

As faixas seguem a rotina de cobrança de uma clínica, não os cortes genéricos de 30, 60 e 90 dias.

| Faixa | Atraso | Por que existe |
| --- | --- | --- |
| Vencido | 1 a 2 dias | O boleto ainda pode estar compensando |
| Curto prazo | 3 a 15 dias | Contato direto com o paciente |
| Médio prazo | 16 dias a 2 meses | Negativação e renegociação |
| Longo prazo | Acima de 2 meses | Cobrança jurídica |
