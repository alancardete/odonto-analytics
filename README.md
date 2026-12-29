# odonto-analytics

Diagnóstico de uma clínica odontológica com dados: do sintoma à causa, e da causa a uma solução que se pode medir.

**[Abrir o dashboard](https://odonto-analytics.streamlit.app/)** (se estiver em pausa, clique no botão para reativar e espere cerca de um minuto)

> **Sobre os dados:** o cenário parte da minha passagem por uma única clínica real, não identificada: a rotina, os problemas e as soluções serviram de referência. Os valores do cenário foram alterados, e todos os registros (pacientes, dentistas, agendamentos e pagamentos) são fictícios, gerados por código. Para respeitar a LGPD e a confidencialidade do negócio, a clínica virou uma versão fictícia, a **Clínica Modelo**. Os dados vão de janeiro de 2024 a março de 2026, mês em que saí da gerência.

![Página inicial do dashboard](assets/screenshots/01-inicio.png)

## A pergunta

**Por que a clínica passou a gastar mais do que vendia, e quais mudanças trazem o resultado de volta para acima do ponto de empate?**

A decisão em jogo é onde agir primeiro: cortar custo, mudar o comercial, mexer no preço ou apertar o crédito. A resposta curta é que **o problema principal era a venda depender de um só canal**. Os outros seis problemas agravavam esse.

## Para quem

| Público | O que procura | Onde olhar |
| --- | --- | --- |
| Dono da clínica | Resultado, risco e o que decidir | Página **Início** e esta página |
| Gestão e comercial | Onde está a perda e o que mudar | Painéis **Comercial**, **Financeiro** e **Cobrança** |
| Recepção e financeiro | O que muda na rotina | Painel **Operação**; a história de cada paciente fica na visão `vw_prontuario`, no banco |

A conclusão é a mesma para os três públicos; o que muda é a profundidade.

## A história em quatro partes

**Contexto.** De janeiro a agosto de 2024, a clínica, que já atendia havia anos, vendia bem: as entradas eram de R$ 97,7 mil por mês e o lucro, de R$ 14,3 mil. Contando com isso, ela subiu o custo fixo de R$ 41,5 mil para R$ 51,9 mil. Em setembro de 2024, um empréstimo de R$ 180 mil entrou no lugar da antecipação do cartão: R$ 35 mil foram para uma reforma e o resto virou giro de caixa.

**Conflito.** As vendas ficaram instáveis e o custo não caiu. De março a setembro de 2025, a clínica fechou **6 dos 7 meses no vermelho**, com perda média de R$ 10,7 mil por mês (abril a setembro) depois de pagar o empréstimo. O tráfego pago respondia por 64% do valor fechado; quando ele oscilava (de 28 a 80 consultas por mês), nada compensava. E a cadeira ficava ociosa: em dois dias da semana não havia consulta.

**Conclusão.** A causa estava no processo, e não em um mês ruim. O comercial trabalhava um canal só, o custo fixo só subia, o preço não contava o custo da cadeira, o carnê era aprovado sem análise, a cobrança não tinha controle e a agenda deixava horas vazias. Cada solução ataca uma dessas causas (tabela abaixo).

**Consequência.** Sem mudança, o ritmo de antes levaria a uma perda de R$ 128 mil em um ano. Nos 6 meses depois das mudanças (outubro de 2025 a março de 2026), o lucro médio foi de R$ 9,2 mil por mês, já descontada a amortização do empréstimo, sem nenhum mês no vermelho: no ritmo de um ano, R$ 111 mil. A clínica saiu do vermelho, mas a venda média (R$ 97,2 mil) **ainda está abaixo da meta** de R$ 125 mil.

## Por que as vendas caíram: os 5 porquês

| Porquê | Resposta | Evidência nos dados |
| --- | --- | --- |
| 1. Por que o resultado ficou negativo? | As entradas ficaram abaixo do ponto de empate | Em 5 dos 6 meses antes das mudanças, as entradas não chegaram ao ponto de empate, que era de R$ 99,3 mil |
| 2. Por que as entradas caíram? | A venda caiu e oscilou | A venda média foi de R$ 81,8 mil por mês no crescimento e de R$ 58,4 mil na instabilidade |
| 3. Por que a venda oscilou? | As consultas do tráfego pago caíram e variaram muito | A média caiu de 61 para 47 consultas por mês, com meses entre 28 e 80 |
| 4. Por que isso derrubou tudo? | Os outros canais quase não existiam, e o tráfego pago fecha menos que a indicação e o planejamento | Os outros quatro canais somavam 17 consultas por mês. De abril a setembro de 2025, o tráfego pago fechou 33% das consultas; a indicação, 49%; o planejamento, 63%. A reativação (23%) e o social selling (9%) fecharam menos, mas com poucas consultas: 13 e 11 em 6 meses |
| 5. Por que a clínica dependia de um canal? | Não havia rotina nem acompanhamento por canal, e a comissão era paga sobre o fechado | **Causa de processo:** é sobre ela que a solução age |

## Problemas, causas, soluções e resultado

As soluções foram aplicadas por mim na operação, entre outubro e dezembro de 2025; a amortização do empréstimo começou antes, em julho. Aqui, lucro é o que sobra no caixa depois das despesas e do pagamento do empréstimo. Os números comparam os 6 meses antes (abril a setembro de 2025) com os 6 meses depois (outubro de 2025 a março de 2026). A exceção é a cobrança: inadimplência e recuperação comparam as parcelas vencidas de fevereiro de 2024 a outubro de 2025 com as vencidas de novembro de 2025 a março de 2026.

| Problema | Causa | Solução que apliquei | Resultado nos dados |
| --- | --- | --- | --- |
| Vendas instáveis | Captação concentrada em um canal, que fecha menos que a indicação e o planejamento | 5 canais ao mesmo tempo (indicação, listas de reativação, social selling, planejamento e tráfego pago) e comissão sobre o que a clínica recebe | O maior canal caiu de 64% para 37% do valor fechado; o fechamento subiu de 37% para 48%; a venda subiu 63% (veja a simulação abaixo) |
| Gastos acima do que entra | O custo fixo subiu na fase boa e não caiu | Custo fixo limitado ao ponto de empate e estoque por consultório | O custo fixo caiu de R$ 51,9 mil para R$ 45,5 mil; o ponto de empate, de R$ 99,3 mil para R$ 89,5 mil, com a amortização do empréstimo na conta |
| Lucro menor que o esperado | O preço não contava a cadeira nem o imposto | Preço calculado pela hora clínica (R$ 146) | A cirurgia dava R$ 194 de lucro real, e não os R$ 446 que a clínica imaginava. De dezembro a março, os dados mostram R$ 205 por cirurgia, porque a maioria delas ainda era de tratamentos fechados no preço antigo. No preço novo (R$ 665), o lucro esperado é de cerca de R$ 305 |
| Dívida longa | A clínica trocou a antecipação do cartão (10% das vendas) por um empréstimo de R$ 180 mil e pagava só a parcela de R$ 6,8 mil, até setembro de 2027 | Amortização como conta fixa: no mínimo 60% de uma parcela a mais todo mês. Se o lucro do mês (o que sobra no caixa depois da parcela) cresce 20% sobre o anterior, 100%; se cresce 40%, 150% | Em 9 meses (julho de 2025 a março de 2026), a dívida caiu de R$ 145,2 mil para R$ 51,9 mil. Só com o mínimo, acaba em setembro de 2026, 12 meses antes do prazo |
| Ortodontia rendendo menos | No aparelho convencional, quem não vinha não pagava | Mensalidade recorrente | R$ 61,6 mil deixaram de ser cobrados de janeiro a novembro de 2025; de dezembro de 2025 a março de 2026, nada |
| Inadimplência alta | Carnê sem score, entrada dividida e cobrança sem controle | Score antes do carnê, entrada integral, régua de cobrança e pausa do tratamento | A inadimplência caiu de 12,3% para 4,6%. Contando como não pagas as parcelas vencidas que foram renegociadas, caiu de 12,3% para 8,2%. A recuperação de atrasos subiu de 53% para 76%. O que os dados separam e o que não separam está nos pontos de atenção |
| Cadeira ociosa | Em dois dias da semana não havia consulta, e a agenda deixava horas vazias | Agenda reprogramada nas mesmas cadeiras: o clínico geral passou a fazer consulta nos dias sem a dentista de consultas, no tempo que ficava ocioso | A ocupação real dos consultórios de atendimento (2 e 3) subiu de 41% para 55% na média e chegou a 65% em fevereiro de 2026. Dos 14 pontos, cerca de 4 são consultas que passaram do consultório 1, fora da conta, para o 2. Nos 3 consultórios, a ocupação foi de 34% para 42%. O clínico geral fez quase 1 de cada 3 consultas depois da mudança |

O detalhe de cada problema está em [docs/contexto-de-negocio.md](docs/contexto-de-negocio.md), e a leitura dos resultados, no [estudo de caso](docs/estudo-de-caso.md).

## Pontos de atenção

- **A venda de +63% está no alto da faixa.** Os dados vêm de uma semente fixa (42). Com outras 32 sementes e as mesmas regras, a mediana foi de +43%, e metade das simulações ficou entre +34% e +53% (mínimo de +27%, máximo de +69%). Só 3 das 32 passaram de +63%. A direção é a mesma em todas; o tamanho do efeito, não.
- **A meta de ocupação só apareceu no fim.** A meta era de 60% a 65%. A média dos 6 meses ficou em 55%; janeiro chegou a 59%, e só fevereiro (65%) ficou dentro da faixa. Parte da alta são consultas que mudaram de consultório.
- **Os dados não separam o score da entrada integral.** Nesta simulação, os contratos novos e os antigos ficaram parecidos (4,3% e 3,7%, só parcelas do plano), mas são poucos contratos: 28 novos com parcela já vencida, sem contar as renegociadas. Somando 32 simulações, os novos têm inadimplência menor (6,2% contra 9,7%). O efeito é do conjunto da política de crédito (score e entrada integral); os dados não separam uma coisa da outra. Parte da queda também vem das mensalidades da ortodontia (5,4%), que só existem no depois, e da exclusão das parcelas renegociadas.
- **O depois tem só 6 meses**, e inclui dezembro e janeiro, que têm menos movimento no cenário; a menor venda do depois foi em janeiro. É pouco tempo para dizer que o resultado se mantém.
- **As mudanças começaram perto umas das outras**, de outubro a dezembro de 2025. Os dados mostram o efeito do conjunto; separar o efeito exato de cada uma tem limite. A amortização do empréstimo é de julho de 2025, então 3 dos 6 meses do antes já pagam esse valor a mais. As datas de cada mudança ficam na tabela `marco_mudanca`, e por isso dá para ver cada indicador mudar no seu mês.
- **A inadimplência depois da mudança é medida sobre parcelas mais novas**, que tiveram menos tempo para atrasar. Parte da queda pode vir disso. E o número principal não conta as parcelas trocadas por renegociação, porque a dívida passa para as parcelas novas; contando-as como não pagas, o depois sobe de 4,6% para 8,2%.
- **A quitação do empréstimo é previsão.** Os dados param em março de 2026, quando faltavam R$ 51,9 mil. O prazo de setembro de 2026 supõe que a clínica continue pagando pelo menos o mínimo do plano. O caixa de março (R$ 140,0 mil) permitiria quitar tudo de uma vez, mas deixaria só cerca de um mês de despesas de reserva. Com a dívida quitada, o lucro seria de R$ 22,2 mil por mês, e não de R$ 9,2 mil, se o ritmo se mantiver. Não é o mesmo que nunca ter feito o empréstimo: nesse caso, a clínica ainda pagaria a antecipação do cartão.
- **Mais canais dão mais trabalho** ao comercial. O custo de tempo da equipe não aparece nos dados.

## Como foi feito

Python gera os dados → PostgreSQL guarda e confere → Python calcula e testa os indicadores → Streamlit mostra o dashboard.

- **Modelo de dados:** 32 tabelas normalizadas no schema `clinica`, com chaves e restrições que reduzem as incoerências, e checks que detectam as que sobram. O antes e o depois ficam no mesmo modelo: preço, comissão e régua de cobrança têm data de início e de fim, e cada mudança tem a sua data. Veja o [dicionário de dados](docs/dicionario-de-dados.md).
- **Prontuário:** a visão `vw_prontuario` junta a história de cada paciente em ordem de data: consultas, tratamentos, atendimentos, parcelas, pagamentos, cobranças e anotações.
- **Qualidade:** 26 testes em SQL ([sql/03_checks.sql](sql/03_checks.sql)), entre eles um de reconciliação: a soma das parcelas de cada tratamento tem que bater com o valor vendido. Todos devolvem zero linha.
- **Indicadores:** uma função por indicador em [src/metrics/kpis.py](src/metrics/kpis.py), com 50 testes. Os indicadores são calculados em `kpis.py`; o dashboard só faz contas simples de apresentação.

### Decisões técnicas

| Decisão | Por quê |
| --- | --- |
| Modelo normalizado, com visões para a análise | O mesmo modelo guarda o antes e o depois sem duplicar dado. As visões fazem as contas de cada linha, e o Python agrega |
| Nada derivado guardado em tabela | A situação da parcela, a faixa de atraso e o total do tratamento são calculados pela data. Assim não existe número desatualizado |
| Faixas de atraso da rotina da clínica (1 a 2 dias, 3 a 15, 16 a 60, acima de 60) | Cada faixa corresponde a uma ação de cobrança. As faixas genéricas de 30, 60 e 90 dias não correspondem a nada |
| Receita por hora de cadeira e hora clínica | A cadeira é o recurso escasso, e custa quase o mesmo vazia ou ocupada |
| Venda, receita e caixa separados | Uma clínica pode vender bem em um mês e ficar sem dinheiro em caixa |
| PostgreSQL com cópia das visões em `data/sample` | Com o banco, tudo é conferido por restrições e testes; sem banco, o dashboard abre com a cópia |
| Gerador com semente fixa | Quem rodar chega aos mesmos números das imagens |

## Como rodar

Sem banco, o dashboard abre com a cópia das visões que está no repositório:

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

Para refazer tudo a partir do gerador, com um PostgreSQL (copie `.env.example` para `.env` e preencha `DATABASE_URL`):

```bash
python -m src.generate.generate   # gera os CSV em data/raw
python -m src.etl.load            # cria o schema e carrega (pode rodar de novo, não duplica)
python -m src.etl.checks          # 26 testes de qualidade
pytest                            # 50 testes dos indicadores
python -m src.etl.source          # atualiza a cópia das visões em data/sample
python -m src.etl.dicionario      # gera o dicionário de dados
```

## Limitações

Os dados são fictícios, gerados por código, e reproduzem os problemas descritos acima. O projeto demonstra o **método**: como sair da operação para o diagnóstico, e do diagnóstico para a solução. Os resultados não devem ser lidos como números de uma clínica real nem do setor. A forma como o cenário foi montado está em [data/README.md](data/README.md).

## Próximos passos

| Versão | Análise | O que entra |
| --- | --- | --- |
| v0.1 (esta) | Descritiva e diagnóstica | O que aconteceu e por quê |
| v0.2 | Preditiva | Projeção de faturamento e recebimentos, com tendência e sazonalidade |
| v0.3 | Prescritiva | Simulador: preço, custo, desconto e falta recalculando o resultado |

## Uso de IA

Usei IA como apoio na estruturação do projeto e na automação de partes do trabalho: código de base, gerador de dados, carga e rotinas repetitivas. As regras de negócio, a aprovação de cada decisão de modelagem e a validação de cada etapa são minhas.
