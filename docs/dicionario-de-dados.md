# Dicionário de dados

Gerado a partir do banco por `python -m src.etl.dicionario`. Os dados são fictícios.

São 32 tabelas no schema `clinica`. **PK** é a chave primária; **FK → tabela** é a chave estrangeira. Valores em reais usam `numeric(12,2)`.

## Visões da análise

| Visão | O que é uma linha |
| --- | --- |
| `vw_agenda` | Um horário marcado e o que aconteceu com ele. |
| `vw_consulta` | Uma consulta, o canal de origem e o valor que ela fechou. |
| `vw_data_referencia` | A data em que a situação das parcelas é medida: o último dia dos dados. |
| `vw_emprestimo` | Os dados do empréstimo, para calcular os juros. |
| `vw_faixa_amortizacao` | A regra de quanto amortizar além da parcela do empréstimo. |
| `vw_horas_cadeira` | As horas de cadeira disponíveis em um dia útil de um consultório. |
| `vw_marco` | As datas das mudanças. |
| `vw_meta` | A meta de vendas de cada mês. |
| `vw_movimentacao` | Uma entrada ou saída do caixa, com categoria, grupo e sinal. |
| `vw_ortodontia_mes` | Um mês de um paciente da ortodontia convencional: se veio e se foi cobrado. |
| `vw_parcela` | Uma parcela e a sua situação na data de referência: paga, a vencer, em atraso ou renegociada, com a faixa de atraso. |
| `vw_procedimento` | Um atendimento realizado, com valor líquido, duração, dentista e custo direto. |
| `vw_prontuario` | Um acontecimento na história do paciente. O tratamento fechado mostra o valor vendido; o cancelamento mostra o valor dos itens não feitos. |
| `vw_tratamento` | Um tratamento fechado, com valor vendido (todos os itens, inclusive os cancelados depois) e canal de origem. |

## acao_cobranca

Um contato de cobrança feito para uma parcela.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_acao` | bigint | não | PK | Identificador do contato. |
| `id_parcela` | bigint | não | FK → parcela | Parcela cobrada. |
| `id_etapa` | smallint | sim | FK → regua_cobranca | Etapa da régua que gerou o contato; vazio quando o contato foi feito sem régua (antes da mudança). |
| `data` | date | não |  | Dia do contato. |
| `acao` | text | não |  | O que foi feito: mensagem, ligação, alerta de negativação, negativação ou cobrança jurídica. |

## agendamento

Um horário marcado para um paciente, realizado ou não.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_agendamento` | bigint | não | PK | Identificador do horário. |
| `id_paciente` | bigint | não | FK → paciente | Paciente marcado. |
| `id_escala` | bigint | não | FK → escala | Período de consultório e dentista em que o horário foi marcado. |
| `id_agendamento_origem` | bigint | sim | FK → agendamento | Horário que este substitui, quando é remarcação. Cada horário é remarcado no máximo uma vez. |
| `data_solicitacao` | date | não |  | Dia em que o horário foi pedido. |
| `inicio` | timestamp without time zone | não |  | Data e hora marcadas. |
| `duracao_min` | smallint | não |  | Tempo reservado na cadeira, em minutos. |
| `status` | text | não |  | O que aconteceu: agendado, realizado, falta (não veio e não avisou), desmarcado ou remarcado. |
| `desmarcado_por` | text | sim |  | Quem desmarcou: paciente ou clínica. Só existe quando o horário foi desmarcado ou remarcado. |
| `data_desmarcacao` | timestamp without time zone | sim |  | Quando o horário foi desmarcado. |

## agendamento_item

Um item do tratamento marcado em um agendamento.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_agendamento` | bigint | não | PK FK → agendamento | Horário marcado. |
| `id_item` | bigint | não | PK FK → item_tratamento | Item do tratamento que seria feito nesse horário. Um horário pode ter vários itens, e um item pode passar por vários horários até ser feito. |

## analise_credito

Uma consulta de score antes de aprovar o carnê. Só existe depois da mudança de crédito.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_analise` | bigint | não | PK | Identificador da análise. |
| `id_paciente` | bigint | não | FK → paciente | Paciente analisado. |
| `id_tratamento` | bigint | sim | FK → tratamento | Tratamento que seria pago no carnê. |
| `data` | date | não |  | Dia da consulta ao score. |
| `score` | smallint | não |  | Pontuação de crédito, de 0 a 1000. |
| `restricao` | boolean | não |  | Se o paciente tinha restrição no nome. |
| `aprovado` | boolean | não |  | Se o carnê foi aprovado (score mínimo de 450 e sem restrição). |

## anotacao_prontuario

Uma anotação no prontuário do paciente. O histórico completo é a visão vw_prontuario.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_anotacao` | bigint | não | PK | Identificador da anotação. |
| `id_paciente` | bigint | não | FK → paciente | Paciente. |
| `data_hora` | timestamp without time zone | não |  | Quando a anotação foi feita. |
| `tipo` | text | não |  | Assunto: clínica, negociação, cobrança, financeiro ou outro. |
| `anotacao` | text | não |  | Texto da anotação. |
| `id_agendamento` | bigint | sim | FK → agendamento | Atendimento a que a anotação se refere, quando houver. |
| `id_tratamento` | bigint | sim | FK → tratamento | Tratamento a que a anotação se refere, quando houver. |
| `id_acao` | bigint | sim | FK → acao_cobranca | Contato de cobrança registrado. Preenchido só nas anotações de cobrança. |

## calendario

Um dia do período dos dados.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `data` | date | não | PK | O dia. |
| `ano` | smallint | não |  | Ano. |
| `mes` | smallint | não |  | Mês, de 1 a 12. |
| `dia_util` | boolean | não |  | Se a clínica abre: segunda a sexta, fora dos feriados. |
| `feriado` | boolean | não |  | Se é feriado nacional. |

## canal_captacao

Um canal de onde vêm os pacientes.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_canal` | smallint | não | PK | Identificador do canal. |
| `nome` | text | não |  | Indicação, lista de reativação, social selling, planejamento ou tráfego pago. |

## categoria_financeira

Uma categoria de entrada ou saída do caixa.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_categoria` | smallint | não | PK | Identificador da categoria. |
| `id_categoria_pai` | smallint | sim | FK → categoria_financeira | Categoria que agrupa esta (os itens de custo fixo ficam em Custos fixos). |
| `nome` | text | não |  | Nome da categoria. |
| `tipo` | text | não |  | Receita (soma no caixa) ou despesa (subtrai). |
| `grupo` | text | não |  | Para que a categoria serve na análise: venda, fixo, variável, eventual, devolução, financiamento, amortização, investimento, antecipação ou saldo inicial. |

## consulta

Uma consulta realizada: inicial, de planejamento ou de revisão. É um tipo de procedimento.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_consulta` | bigint | não | PK FK → procedimento | O mesmo identificador do procedimento. |
| `id_canal` | smallint | não | FK → canal_captacao | Canal de onde o paciente veio. |
| `tipo` | text | não |  | Inicial (resolve a demanda principal), planejamento (paciente que já fechou tratamento volta para ver as outras demandas; canal Planejamento) ou revisão (terminou tudo o que foi aprovado e volta 6 meses depois; canal Lista de reativação). |
| `modalidade` | text | não |  | Como foi paga: doação (isenta com 2 kg de alimento ou um brinquedo), paga, ou menor de 12 anos (sempre paga). |

## consultorio

Um consultório (cadeira) da clínica.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_consultorio` | smallint | não | PK | Identificador do consultório. |
| `nome` | text | não |  | Nome do consultório. |

## dentista

Um dentista da clínica. Nomes fictícios.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_dentista` | smallint | não | PK | Identificador do dentista. |
| `id_especialidade` | smallint | não | FK → especialidade | Especialidade: o dentista só faz procedimentos dela. |
| `nome` | text | não |  | Nome fictício. |
| `ativo` | boolean | não |  | Se ainda atende na clínica. |

## emprestimo

Um empréstimo contratado pela clínica.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_emprestimo` | smallint | não | PK | Identificador do empréstimo. |
| `data_contratacao` | date | não |  | Dia em que o dinheiro entrou. |
| `valor` | numeric(12,2) | não |  | Valor emprestado, em reais. |
| `taxa_mensal` | numeric(6,5) | não |  | Juros ao mês (0,018 = 1,8%). |
| `qtd_parcelas` | smallint | não |  | Número de parcelas. |

## escala

Um período (manhã ou tarde) de um consultório com um dentista.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_escala` | bigint | não | PK | Identificador do período. |
| `data` | date | não | FK → calendario | Dia. |
| `id_consultorio` | smallint | não | FK → consultorio | Consultório. |
| `id_dentista` | smallint | não | FK → dentista | Dentista que atende no período. |
| `periodo` | text | não |  | Manhã (8h às 12h) ou tarde (14h às 18h). |

## especialidade

Uma especialidade odontológica.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_especialidade` | smallint | não | PK | Identificador da especialidade. |
| `nome` | text | não |  | Consultas, clínico geral, ortodontia ou cirurgia. |

## faixa_amortizacao

Regra de quanto pagar além da parcela do empréstimo, conforme o lucro cresce.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_faixa` | smallint | não | PK | Identificador da faixa. |
| `id_emprestimo` | smallint | não | FK → emprestimo | Empréstimo que a regra amortiza. |
| `vigencia_inicio` | date | não |  | Dia em que a regra começou. |
| `crescimento_minimo` | numeric(5,4) | não |  | Quanto o lucro precisa crescer sobre o mês anterior (0,20 = 20%). Zero é o mínimo, pago todo mês. |
| `parte_da_parcela` | numeric(5,4) | não |  | Quanto pagar a mais, em parte da parcela (0,60 = 60%). |

## faixa_comissao

Uma faixa de percentual dentro de uma regra de comissão.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_faixa` | smallint | não | PK | Identificador da faixa. |
| `id_regra` | smallint | não | FK → regra_comissao | Regra a que a faixa pertence. |
| `faturamento_minimo` | numeric(12,2) | não |  | Base mínima do mês para valer esta faixa, em reais. |
| `percentual` | numeric(5,4) | não |  | Percentual pago sobre a base (0,01 = 1%). |

## fila_espera

Um paciente esperando vaga em uma especialidade.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_fila` | bigint | não | PK | Identificador da entrada na fila. |
| `id_paciente` | bigint | não | FK → paciente | Paciente. |
| `id_especialidade` | smallint | não | FK → especialidade | Especialidade esperada. |
| `data_entrada` | date | não |  | Dia em que entrou na fila. |
| `data_saida` | date | sim |  | Dia em que saiu; vazio se ainda espera. |
| `resultado` | text | sim |  | Agendado ou desistiu (40 dias sem vaga). |

## forma_pagamento

Uma forma de pagamento.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_forma` | smallint | não | PK | Identificador da forma. |
| `nome` | text | não |  | Dinheiro, PIX, cartão de débito, cartão de crédito ou carnê. |
| `credito_proprio` | boolean | não |  | Se o risco é da clínica (carnê). Só estas parcelas entram na inadimplência. |
| `taxa` | numeric(5,4) | não |  | Taxa cobrada pela operadora sobre o valor (0,0349 = 3,49%). |

## item_tratamento

Um procedimento contratado dentro de um tratamento.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_item` | bigint | não | PK | Identificador do item. |
| `id_tratamento` | bigint | não | FK → tratamento | Tratamento a que pertence. |
| `id_tipo_procedimento` | smallint | não | FK → tipo_procedimento | Procedimento contratado. |
| `valor_tabela` | numeric(12,2) | não |  | Valor do item no fechamento, conforme o caso. |
| `desconto` | numeric(12,2) | não |  | Desconto dado no item (à vista ou PIX, até 8%). |
| `data_cancelamento` | date | sim |  | Dia em que o item foi cancelado; vazio se não foi. |

## marco_mudanca

Data em que uma mudança de processo começou. Separa o antes do depois.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_marco` | smallint | não | PK | Identificador do marco. |
| `area` | text | não |  | Área da mudança: comercial, comissão, crédito, cobrança, ortodontia, preço, caixa, gastos, agenda ou empréstimo. |
| `data_inicio` | date | não |  | Dia em que a mudança começou. |
| `descricao` | text | não |  | O que mudou. |

## meta_mensal

A meta de vendas de um mês.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `mes` | date | não | PK | Primeiro dia do mês. |
| `meta_vendas` | numeric(12,2) | não |  | Meta de vendas do mês, em reais. |

## movimentacao

Um valor que entrou ou saiu do caixa.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_movimentacao` | bigint | não | PK | Identificador da movimentação. |
| `id_categoria` | smallint | não | FK → categoria_financeira | Categoria; o tipo dela diz se soma ou subtrai. |
| `id_parcela` | bigint | sim | FK → parcela | Parcela recebida, quando é recebimento de tratamento. |
| `id_procedimento` | bigint | sim | FK → procedimento | Consulta paga na hora. |
| `id_tratamento` | bigint | sim | FK → tratamento | Tratamento devolvido, quando é devolução. |
| `id_emprestimo` | smallint | sim | FK → emprestimo | Empréstimo, quando é o valor recebido, uma parcela ou uma amortização extra. |
| `data` | date | não |  | Dia em que o dinheiro entrou ou saiu. |
| `valor` | numeric(12,2) | não |  | Valor, sempre positivo. |
| `descricao` | text | sim |  | Detalhe livre (por exemplo, o dentista do repasse). |

## paciente

Um paciente da clínica. Nomes e datas fictícios.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_paciente` | bigint | não | PK | Identificador do paciente. |
| `nome` | text | não |  | Nome fictício, gerado por biblioteca. |
| `data_nascimento` | date | não |  | Data de nascimento. |
| `data_cadastro` | date | não |  | Dia do cadastro na clínica. |

## parcela

Uma parcela a receber. A situação (paga, em atraso, faixa) é calculada na visão vw_parcela.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_parcela` | bigint | não | PK | Identificador da parcela. |
| `id_tratamento` | bigint | não | FK → tratamento | Tratamento que a parcela paga. |
| `id_forma` | smallint | não | FK → forma_pagamento | Forma de pagamento desta parcela; um tratamento pode misturar formas. |
| `id_renegociacao_origem` | bigint | sim | FK → renegociacao | Renegociação que criou a parcela, quando houver. |
| `id_renegociacao_substituta` | bigint | sim | FK → renegociacao | Renegociação que substituiu a parcela; a parcela substituída deixa de ser cobrada. |
| `numero` | smallint | não |  | Número da parcela no tratamento. |
| `entrada` | boolean | não |  | Se a parcela é a entrada (ou parte dela). |
| `origem` | text | não |  | De onde nasceu: plano de pagamento, visita (ortodontia convencional, antes), recorrente (mensalidade, depois) ou renegociação. |
| `vencimento` | date | não |  | Dia do vencimento. |
| `valor` | numeric(12,2) | não |  | Valor da parcela, em reais. |

## pausa_tratamento

Uma pausa no tratamento por falta de pagamento. Só existe depois da mudança de cobrança.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_pausa` | bigint | não | PK | Identificador da pausa. |
| `id_tratamento` | bigint | não | FK → tratamento | Tratamento pausado. |
| `data_inicio` | date | não |  | Dia em que a pausa começou (15 dias de atraso). |
| `data_fim` | date | sim |  | Dia em que o tratamento voltou; vazio se ainda está pausado. |

## procedimento

Um atendimento realizado, inclusive consulta e retorno.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_procedimento` | bigint | não | PK | Identificador do atendimento. |
| `id_agendamento` | bigint | não | FK → agendamento | Horário em que foi feito. |
| `id_item` | bigint | sim | FK → item_tratamento | Item do tratamento realizado. Cada item é realizado uma vez só. |
| `id_tratamento` | bigint | sim | FK → tratamento | Tratamento, quando o atendimento não tem item: ortodontia e retornos. |
| `id_tipo_procedimento` | smallint | não | FK → tipo_procedimento | Procedimento feito. |
| `valor_bruto` | numeric(12,2) | não |  | Valor antes do desconto. |
| `desconto` | numeric(12,2) | não |  | Desconto. Na consulta isenta, é o valor inteiro. |
| `duracao_min` | smallint | não |  | Tempo de cadeira usado, em minutos. |

## regra_comissao

Uma regra de pagamento da dentista de consultas, válida por um período.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_regra` | smallint | não | PK | Identificador da regra. |
| `id_dentista` | smallint | não | FK → dentista | Dentista a que a regra se aplica. |
| `vigencia_inicio` | date | não |  | Primeiro dia de validade. |
| `vigencia_fim` | date | sim |  | Último dia de validade; vazio se ainda vale. |
| `base` | text | não |  | Sobre o que se calcula a comissão: valor fechado (antes) ou valor recebido (depois). |
| `fixo` | numeric(12,2) | não |  | Valor fixo mensal, em reais. |
| `bonus_valor_minimo` | numeric(12,2) | sim |  | Tratamento acima deste valor dá bônus. |
| `bonus_valor` | numeric(12,2) | sim |  | Valor do bônus por tratamento. |

## regua_cobranca

Uma etapa da régua de cobrança.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_etapa` | smallint | não | PK | Identificador da etapa. |
| `vigencia_inicio` | date | não |  | Primeiro dia de validade. |
| `vigencia_fim` | date | sim |  | Último dia de validade; vazio se ainda vale. |
| `dia_atraso` | smallint | não |  | Dia de atraso em que a etapa acontece. |
| `acao` | text | não |  | O que fazer nesse dia. |

## renegociacao

Uma renegociação de parcelas em atraso.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_renegociacao` | bigint | não | PK | Identificador da renegociação. |
| `id_tratamento` | bigint | não | FK → tratamento | Tratamento renegociado. |
| `data` | date | não |  | Dia da renegociação. |

## tabela_preco

O preço de um procedimento em um período. O preço muda sem apagar o anterior.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_preco` | integer | não | PK | Identificador da linha. |
| `id_tipo_procedimento` | smallint | não | FK → tipo_procedimento | Procedimento. |
| `vigencia_inicio` | date | não |  | Primeiro dia de validade. |
| `vigencia_fim` | date | sim |  | Último dia de validade; vazio se ainda vale. |
| `preco` | numeric(12,2) | não |  | Preço de referência, em reais. |
| `repasse_dentista` | numeric(12,2) | não |  | Quanto o dentista recebe por procedimento. |
| `custo_laboratorio` | numeric(12,2) | não |  | Custo de laboratório por procedimento (prótese). |

## tipo_procedimento

Um procedimento que a clínica faz.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_tipo_procedimento` | smallint | não | PK | Identificador do procedimento. |
| `id_especialidade` | smallint | não | FK → especialidade | Especialidade que o faz. |
| `nome` | text | não |  | Nome do procedimento. |
| `duracao_padrao_min` | smallint | não |  | Duração padrão, em minutos. |

## tratamento

Um tratamento fechado a partir de uma consulta.

| Coluna | Tipo | Vazio? | Chave | Significado |
| --- | --- | --- | --- | --- |
| `id_tratamento` | bigint | não | PK | Identificador do tratamento. |
| `id_paciente` | bigint | não | FK → paciente | Paciente. |
| `id_consulta` | bigint | sim | FK → consulta | Consulta que originou o tratamento; vazio só nos tratamentos anteriores ao início dos dados. |
| `tipo` | text | não |  | Geral, ortodontia autoligada (pacote) ou ortodontia convencional (por mês). |
| `data_fechamento` | date | não |  | Dia em que o paciente fechou. |
| `mensalidade` | numeric(12,2) | sim |  | Valor mensal; só na ortodontia convencional. |
| `data_conclusao` | date | sim |  | Dia em que terminou; vazio se está em andamento. |
| `data_cancelamento` | date | sim |  | Dia em que foi cancelado; vazio se não foi. |
