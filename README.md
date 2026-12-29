# odonto-analytics

Diagnóstico de uma clínica odontológica com dados: do sintoma à causa, e da causa a uma solução que se pode medir.

> **Sobre os dados:** o cenário parte da minha passagem por uma clínica odontológica real, que não é identificada. Para respeitar a LGPD e a confidencialidade do negócio, a clínica virou uma versão fictícia, a **Clínica Modelo**. Os valores foram alterados, e todos os registros (pacientes, dentistas, agendamentos e pagamentos) são gerados por código. Nenhum registro real está neste repositório.

![A história no dashboard](assets/screenshots/01-historia.png)

## A pergunta

**Por que a clínica passou a gastar mais do que vendia, e quais mudanças trazem o resultado de volta para acima do ponto de empate?**

A decisão em jogo é onde agir primeiro: cortar custo, mudar o comercial, mexer no preço ou apertar o crédito. A resposta curta é que **o problema principal era a venda depender de um só canal**. Os outros cinco problemas agravavam esse.

## Para quem

| Público | O que procura | Onde olhar |
| --- | --- | --- |
| Dono da clínica | Resultado, risco e o que decidir | Aba **A história** e esta página |
| Gestão e comercial | Onde está a perda e o que mudar | Abas **Comercial**, **Financeiro** e **Cobrança** |
| Recepção e financeiro | O que muda na rotina | Aba **Operação** e o **prontuário** de um paciente |

A conclusão é a mesma para os três públicos; o que muda é a profundidade.

## A história em quatro partes

**Contexto.** Nos primeiros 8 meses, a clínica vendia bem: as entradas eram de R$ 111,8 mil por mês e sobravam R$ 21,3 mil. Contando com isso, ela subiu o custo fixo de R$ 41,5 mil para R$ 51,9 mil, fez uma reforma e contratou um empréstimo.

**Conflito.** As vendas ficaram instáveis e o custo não caiu. Em 2025, a clínica fechou **10 dos 12 meses no vermelho**, com perda média de R$ 9,5 mil por mês depois da parcela do empréstimo. O tráfego pago respondia por 64% do valor fechado; quando ele oscilava (de 31 a 79 consultas por mês), nada compensava.

**Conclusão.** A causa estava no processo, e não em um mês ruim. O comercial trabalhava um canal só, o custo fixo só subia, o preço não contava o custo da cadeira, o carnê era aprovado sem análise e a cobrança não tinha controle. Cada solução ataca uma dessas causas (tabela abaixo).

**Consequência.** Sem mudança, o ritmo de 2025 levaria a uma perda de R$ 114 mil em um ano. Com as mudanças, 2026 terminou com R$ 179 mil de resultado e 1 mês no vermelho. A clínica saiu do vermelho, mas a venda média (R$ 81 mil) **ainda está abaixo da meta** de R$ 125 mil.

## Por que as vendas caíram: os 5 porquês

| Porquê | Resposta | Evidência nos dados |
| --- | --- | --- |
| 1. Por que o resultado ficou negativo? | As entradas ficaram abaixo do ponto de empate | Em 10 meses de 2025, as entradas não chegaram ao ponto de empate, que era de R$ 101,6 mil |
| 2. Por que as entradas caíram? | A venda caiu e oscilou | A venda média foi de R$ 99,3 mil por mês no crescimento e de R$ 72,3 mil na instabilidade |
| 3. Por que a venda oscilou? | As consultas do tráfego pago caíram e variaram muito | A média caiu de 68 para 54 consultas por mês, com meses entre 31 e 79 |
| 4. Por que isso derrubou tudo? | Os outros canais quase não existiam, e o tráfego pago fecha menos | Os outros quatro canais somavam 18 consultas por mês. Em 2025, o tráfego pago fechou 35% das consultas; a indicação, 59%; o planejamento, 63% |
| 5. Por que a clínica dependia de um canal? | Não havia rotina nem acompanhamento por canal, e a comissão era paga sobre o fechado | **Causa de processo:** é sobre ela que a solução age |

## Problemas, causas, soluções e resultado

As soluções foram aplicadas por mim na operação. Os números comparam os 12 meses de 2025 com os 12 de 2026.

| Problema | Causa | Solução que apliquei | Resultado nos dados |
| --- | --- | --- | --- |
| Vendas instáveis | Captação em um canal só, o de pior fechamento | 5 canais ao mesmo tempo (indicação, listas de reativação, social selling, planejamento e tráfego pago) e comissão sobre o que a clínica recebe | O maior canal caiu de 64% para 35% do valor fechado; o fechamento subiu de 40% para 46%; a venda subiu 16% |
| Gastos acima do que entra | O custo fixo subiu na fase boa e não caiu | Custo fixo limitado ao ponto de empate e estoque por consultório | O custo fixo caiu de R$ 51,9 mil para R$ 45,0 mil; o ponto de empate, de R$ 101,6 mil para R$ 81,7 mil |
| Lucro menor que o esperado | O preço não contava a cadeira nem o imposto | Preço calculado pela hora clínica (R$ 148) | A cirurgia dava R$ 156 de lucro real, e não os R$ 436 que a clínica imaginava; com o preço revisto, passou a R$ 281 |
| Caixa apertado | A antecipação do cartão tirava 10% das vendas | Empréstimo temporário com juros menores | A antecipação custava R$ 3,2 mil por mês; os juros, R$ 2,3 mil |
| Ortodontia rendendo menos | No aparelho convencional, quem não vinha não pagava | Mensalidade recorrente | R$ 81 mil deixaram de ser cobrados em 2025; de março a dezembro de 2026, nada |
| Inadimplência alta | Carnê sem score, entrada dividida e cobrança sem controle | Score antes do carnê, entrada integral, régua de cobrança e pausa do tratamento | A inadimplência caiu de 18,5% para 3,8%; a recuperação de atrasos subiu de 47% para 78% |

O detalhe de cada problema está em [docs/contexto-de-negocio.md](docs/contexto-de-negocio.md), e a leitura dos resultados, no [estudo de caso](docs/estudo-de-caso.md).

## Pontos de atenção

- **A cadeira continua ociosa.** A ocupação real subiu só de 48% para 50%, longe da meta de 70%. Vender mais não encheu a agenda do clínico geral.
- **As mudanças começaram perto umas das outras**, de janeiro a março de 2026. Os dados mostram o efeito do conjunto; separar o efeito exato de cada uma tem limite. As datas de cada mudança ficam na tabela `marco_mudanca`, e por isso dá para ver cada indicador mudar no seu mês.
- **A inadimplência de 2026 é medida sobre parcelas mais novas**, que tiveram menos tempo para atrasar. Parte da queda vem disso.
- **O empréstimo é uma dívida** de 36 parcelas, que vai até 2027.
- **Mais canais dão mais trabalho** ao comercial. O custo de tempo da equipe não aparece nos dados.

## Como foi feito

Python gera os dados → PostgreSQL guarda e confere → Python calcula e testa os indicadores → Streamlit mostra o dashboard.

- **Modelo de dados:** 31 tabelas normalizadas no schema `clinica`, com chaves e restrições que impedem dado incoerente. O antes e o depois ficam no mesmo modelo: preço, comissão e régua de cobrança têm data de início e de fim, e cada mudança tem a sua data. Veja o [dicionário de dados](docs/dicionario-de-dados.md).
- **Prontuário:** a visão `vw_prontuario` junta a história de cada paciente em ordem de data: consultas, tratamentos, atendimentos, parcelas, pagamentos, cobranças e anotações.
- **Qualidade:** 15 testes em SQL ([sql/03_checks.sql](sql/03_checks.sql)), entre eles um de reconciliação: a soma das parcelas de cada tratamento tem que bater com o valor vendido. Todos devolvem zero linha.
- **Indicadores:** uma função por indicador em [src/metrics/kpis.py](src/metrics/kpis.py), com 33 testes. O dashboard não faz conta nenhuma: ele só chama essas funções.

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
python -m src.etl.checks          # 15 testes de qualidade
pytest                            # 33 testes dos indicadores
python -m src.etl.source          # atualiza a cópia das visões em data/sample
python -m src.etl.dicionario      # gera o dicionário de dados
```

## Limitações

Os dados são gerados por código e reproduzem os problemas descritos acima de propósito. O projeto demonstra o **método**: como sair da operação para o diagnóstico, e do diagnóstico para a solução. Os resultados não devem ser lidos como números de uma clínica real nem do setor. A forma como cada problema foi gerado está em [data/README.md](data/README.md).

## Próximos passos

| Versão | Análise | O que entra |
| --- | --- | --- |
| v0.1 (esta) | Descritiva e diagnóstica | O que aconteceu e por quê |
| v0.2 | Preditiva | Projeção de faturamento e recebimentos, com tendência e sazonalidade |
| v0.3 | Prescritiva | Simulador: preço, custo, desconto e falta recalculando o resultado |

## Uso de IA

Usei IA como apoio na estruturação do projeto e na automação de partes do trabalho: código de base, gerador de dados, carga e rotinas repetitivas. As regras de negócio, a aprovação de cada decisão de modelagem e a validação de cada etapa são minhas.
