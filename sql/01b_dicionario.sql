-- Dicionário de dados: o que significa cada tabela e cada coluna.
-- O documento docs/dicionario-de-dados.md é gerado a partir daqui (python -m src.etl.dicionario).

SET search_path TO clinica;

COMMENT ON TABLE acao_cobranca IS 'Um contato de cobrança feito para uma parcela.';
COMMENT ON COLUMN acao_cobranca.id_acao IS 'Identificador do contato.';
COMMENT ON COLUMN acao_cobranca.id_parcela IS 'Parcela cobrada.';
COMMENT ON COLUMN acao_cobranca.id_etapa IS 'Etapa da régua que gerou o contato; vazio quando o contato foi feito sem régua (antes da mudança).';
COMMENT ON COLUMN acao_cobranca.data IS 'Dia do contato.';
COMMENT ON COLUMN acao_cobranca.acao IS 'O que foi feito: mensagem, ligação, alerta de negativação, negativação ou cobrança jurídica.';

COMMENT ON TABLE agendamento IS 'Um horário marcado para um paciente, realizado ou não.';
COMMENT ON COLUMN agendamento.id_agendamento IS 'Identificador do horário.';
COMMENT ON COLUMN agendamento.id_paciente IS 'Paciente marcado.';
COMMENT ON COLUMN agendamento.id_escala IS 'Período de consultório e dentista em que o horário foi marcado.';
COMMENT ON COLUMN agendamento.id_agendamento_origem IS 'Horário que este substitui, quando é remarcação. Cada horário é remarcado no máximo uma vez.';
COMMENT ON COLUMN agendamento.data_solicitacao IS 'Dia em que o horário foi pedido.';
COMMENT ON COLUMN agendamento.inicio IS 'Data e hora marcadas.';
COMMENT ON COLUMN agendamento.duracao_min IS 'Tempo reservado na cadeira, em minutos.';
COMMENT ON COLUMN agendamento.status IS 'O que aconteceu: agendado, realizado, falta (não veio e não avisou), desmarcado ou remarcado.';
COMMENT ON COLUMN agendamento.desmarcado_por IS 'Quem desmarcou: paciente ou clínica. Só existe quando o horário foi desmarcado ou remarcado.';
COMMENT ON COLUMN agendamento.data_desmarcacao IS 'Quando o horário foi desmarcado.';

COMMENT ON TABLE agendamento_item IS 'Um item do tratamento marcado em um agendamento.';
COMMENT ON COLUMN agendamento_item.id_agendamento IS 'Horário marcado.';
COMMENT ON COLUMN agendamento_item.id_item IS 'Item do tratamento que seria feito nesse horário. Um horário pode ter vários itens, e um item pode passar por vários horários até ser feito.';

COMMENT ON TABLE analise_credito IS 'Uma consulta de score antes de aprovar o carnê. Só existe depois da mudança de crédito.';
COMMENT ON COLUMN analise_credito.id_analise IS 'Identificador da análise.';
COMMENT ON COLUMN analise_credito.id_paciente IS 'Paciente analisado.';
COMMENT ON COLUMN analise_credito.id_tratamento IS 'Tratamento que seria pago no carnê.';
COMMENT ON COLUMN analise_credito.data IS 'Dia da consulta ao score.';
COMMENT ON COLUMN analise_credito.score IS 'Pontuação de crédito, de 0 a 1000.';
COMMENT ON COLUMN analise_credito.restricao IS 'Se o paciente tinha restrição no nome.';
COMMENT ON COLUMN analise_credito.aprovado IS 'Se o carnê foi aprovado (score mínimo de 450 e sem restrição).';

COMMENT ON TABLE anotacao_prontuario IS 'Uma anotação no prontuário do paciente. O histórico completo é a visão vw_prontuario.';
COMMENT ON COLUMN anotacao_prontuario.id_anotacao IS 'Identificador da anotação.';
COMMENT ON COLUMN anotacao_prontuario.id_paciente IS 'Paciente.';
COMMENT ON COLUMN anotacao_prontuario.data_hora IS 'Quando a anotação foi feita.';
COMMENT ON COLUMN anotacao_prontuario.tipo IS 'Assunto: clínica, negociação, cobrança, financeiro ou outro.';
COMMENT ON COLUMN anotacao_prontuario.anotacao IS 'Texto da anotação.';
COMMENT ON COLUMN anotacao_prontuario.id_agendamento IS 'Atendimento a que a anotação se refere, quando houver.';
COMMENT ON COLUMN anotacao_prontuario.id_tratamento IS 'Tratamento a que a anotação se refere, quando houver.';
COMMENT ON COLUMN anotacao_prontuario.id_acao IS 'Contato de cobrança registrado. Preenchido só nas anotações de cobrança.';

COMMENT ON TABLE calendario IS 'Um dia do período dos dados.';
COMMENT ON COLUMN calendario.data IS 'O dia.';
COMMENT ON COLUMN calendario.ano IS 'Ano.';
COMMENT ON COLUMN calendario.mes IS 'Mês, de 1 a 12.';
COMMENT ON COLUMN calendario.dia_util IS 'Se a clínica abre: segunda a sexta, fora dos feriados.';
COMMENT ON COLUMN calendario.feriado IS 'Se é feriado nacional.';

COMMENT ON TABLE canal_captacao IS 'Um canal de onde vêm os pacientes.';
COMMENT ON COLUMN canal_captacao.id_canal IS 'Identificador do canal.';
COMMENT ON COLUMN canal_captacao.nome IS 'Indicação, lista de reativação, social selling, planejamento ou tráfego pago.';

COMMENT ON TABLE categoria_financeira IS 'Uma categoria de entrada ou saída do caixa.';
COMMENT ON COLUMN categoria_financeira.id_categoria IS 'Identificador da categoria.';
COMMENT ON COLUMN categoria_financeira.id_categoria_pai IS 'Categoria que agrupa esta (os itens de custo fixo ficam em Custos fixos).';
COMMENT ON COLUMN categoria_financeira.nome IS 'Nome da categoria.';
COMMENT ON COLUMN categoria_financeira.tipo IS 'Receita (soma no caixa) ou despesa (subtrai).';
COMMENT ON COLUMN categoria_financeira.grupo IS 'Para que a categoria serve na análise: venda, fixo, variável, eventual, devolução, financiamento, amortização, investimento, antecipação ou saldo inicial.';

COMMENT ON TABLE consulta IS 'Uma consulta realizada: inicial, de planejamento ou de revisão. É um tipo de procedimento.';
COMMENT ON COLUMN consulta.id_consulta IS 'O mesmo identificador do procedimento.';
COMMENT ON COLUMN consulta.id_canal IS 'Canal de onde o paciente veio.';
COMMENT ON COLUMN consulta.tipo IS 'Inicial (resolve a demanda principal), planejamento (paciente que já fechou tratamento volta para ver as outras demandas; canal Planejamento) ou revisão (terminou tudo o que foi aprovado e volta 6 meses depois; canal Lista de reativação).';
COMMENT ON COLUMN consulta.modalidade IS 'Como foi paga: doação (isenta com 2 kg de alimento ou um brinquedo), paga, ou menor de 12 anos (sempre paga).';

COMMENT ON TABLE consultorio IS 'Um consultório (cadeira) da clínica.';
COMMENT ON COLUMN consultorio.id_consultorio IS 'Identificador do consultório.';
COMMENT ON COLUMN consultorio.nome IS 'Nome do consultório.';

COMMENT ON TABLE dentista IS 'Um dentista da clínica. Nomes fictícios.';
COMMENT ON COLUMN dentista.id_dentista IS 'Identificador do dentista.';
COMMENT ON COLUMN dentista.id_especialidade IS 'Especialidade: o dentista só faz procedimentos dela.';
COMMENT ON COLUMN dentista.nome IS 'Nome fictício.';
COMMENT ON COLUMN dentista.ativo IS 'Se ainda atende na clínica.';

COMMENT ON TABLE emprestimo IS 'Um empréstimo contratado pela clínica.';
COMMENT ON COLUMN emprestimo.id_emprestimo IS 'Identificador do empréstimo.';
COMMENT ON COLUMN emprestimo.data_contratacao IS 'Dia em que o dinheiro entrou.';
COMMENT ON COLUMN emprestimo.valor IS 'Valor emprestado, em reais.';
COMMENT ON COLUMN emprestimo.taxa_mensal IS 'Juros ao mês (0,018 = 1,8%).';
COMMENT ON COLUMN emprestimo.qtd_parcelas IS 'Número de parcelas.';

COMMENT ON TABLE faixa_amortizacao IS 'Regra de quanto pagar além da parcela do empréstimo, conforme o lucro cresce.';
COMMENT ON COLUMN faixa_amortizacao.id_faixa IS 'Identificador da faixa.';
COMMENT ON COLUMN faixa_amortizacao.id_emprestimo IS 'Empréstimo que a regra amortiza.';
COMMENT ON COLUMN faixa_amortizacao.vigencia_inicio IS 'Dia em que a regra começou.';
COMMENT ON COLUMN faixa_amortizacao.crescimento_minimo IS 'Quanto o lucro precisa crescer sobre o mês anterior (0,20 = 20%). Zero é o mínimo, pago todo mês.';
COMMENT ON COLUMN faixa_amortizacao.parte_da_parcela IS 'Quanto pagar a mais, em parte da parcela (0,60 = 60%).';

COMMENT ON TABLE escala IS 'Um período (manhã ou tarde) de um consultório com um dentista.';
COMMENT ON COLUMN escala.id_escala IS 'Identificador do período.';
COMMENT ON COLUMN escala.data IS 'Dia.';
COMMENT ON COLUMN escala.id_consultorio IS 'Consultório.';
COMMENT ON COLUMN escala.id_dentista IS 'Dentista que atende no período.';
COMMENT ON COLUMN escala.periodo IS 'Manhã (8h às 12h) ou tarde (14h às 18h).';

COMMENT ON TABLE especialidade IS 'Uma especialidade odontológica.';
COMMENT ON COLUMN especialidade.id_especialidade IS 'Identificador da especialidade.';
COMMENT ON COLUMN especialidade.nome IS 'Consultas, clínico geral, ortodontia ou cirurgia.';

COMMENT ON TABLE faixa_comissao IS 'Uma faixa de percentual dentro de uma regra de comissão.';
COMMENT ON COLUMN faixa_comissao.id_faixa IS 'Identificador da faixa.';
COMMENT ON COLUMN faixa_comissao.id_regra IS 'Regra a que a faixa pertence.';
COMMENT ON COLUMN faixa_comissao.faturamento_minimo IS 'Base mínima do mês para valer esta faixa, em reais.';
COMMENT ON COLUMN faixa_comissao.percentual IS 'Percentual pago sobre a base (0,01 = 1%).';

COMMENT ON TABLE fila_espera IS 'Um paciente esperando vaga em uma especialidade.';
COMMENT ON COLUMN fila_espera.id_fila IS 'Identificador da entrada na fila.';
COMMENT ON COLUMN fila_espera.id_paciente IS 'Paciente.';
COMMENT ON COLUMN fila_espera.id_especialidade IS 'Especialidade esperada.';
COMMENT ON COLUMN fila_espera.data_entrada IS 'Dia em que entrou na fila.';
COMMENT ON COLUMN fila_espera.data_saida IS 'Dia em que saiu; vazio se ainda espera.';
COMMENT ON COLUMN fila_espera.resultado IS 'Agendado ou desistiu (40 dias sem vaga).';

COMMENT ON TABLE forma_pagamento IS 'Uma forma de pagamento.';
COMMENT ON COLUMN forma_pagamento.id_forma IS 'Identificador da forma.';
COMMENT ON COLUMN forma_pagamento.nome IS 'Dinheiro, PIX, cartão de débito, cartão de crédito ou carnê.';
COMMENT ON COLUMN forma_pagamento.credito_proprio IS 'Se o risco é da clínica (carnê). Só estas parcelas entram na inadimplência.';
COMMENT ON COLUMN forma_pagamento.taxa IS 'Taxa cobrada pela operadora sobre o valor (0,0349 = 3,49%).';

COMMENT ON TABLE item_tratamento IS 'Um procedimento contratado dentro de um tratamento.';
COMMENT ON COLUMN item_tratamento.id_item IS 'Identificador do item.';
COMMENT ON COLUMN item_tratamento.id_tratamento IS 'Tratamento a que pertence.';
COMMENT ON COLUMN item_tratamento.id_tipo_procedimento IS 'Procedimento contratado.';
COMMENT ON COLUMN item_tratamento.valor_tabela IS 'Valor do item no fechamento, conforme o caso.';
COMMENT ON COLUMN item_tratamento.desconto IS 'Desconto dado no item (à vista ou PIX, até 8%).';
COMMENT ON COLUMN item_tratamento.data_cancelamento IS 'Dia em que o item foi cancelado; vazio se não foi.';

COMMENT ON TABLE marco_mudanca IS 'Data em que uma mudança de processo começou. Separa o antes do depois.';
COMMENT ON COLUMN marco_mudanca.id_marco IS 'Identificador do marco.';
COMMENT ON COLUMN marco_mudanca.area IS 'Área da mudança: comercial, comissão, crédito, cobrança, ortodontia, preço, caixa, gastos, agenda ou empréstimo.';
COMMENT ON COLUMN marco_mudanca.data_inicio IS 'Dia em que a mudança começou.';
COMMENT ON COLUMN marco_mudanca.descricao IS 'O que mudou.';

COMMENT ON TABLE meta_mensal IS 'A meta de vendas de um mês.';
COMMENT ON COLUMN meta_mensal.mes IS 'Primeiro dia do mês.';
COMMENT ON COLUMN meta_mensal.meta_vendas IS 'Meta de vendas do mês, em reais.';

COMMENT ON TABLE movimentacao IS 'Um valor que entrou ou saiu do caixa.';
COMMENT ON COLUMN movimentacao.id_movimentacao IS 'Identificador da movimentação.';
COMMENT ON COLUMN movimentacao.id_categoria IS 'Categoria; o tipo dela diz se soma ou subtrai.';
COMMENT ON COLUMN movimentacao.id_parcela IS 'Parcela recebida, quando é recebimento de tratamento.';
COMMENT ON COLUMN movimentacao.id_procedimento IS 'Consulta paga na hora.';
COMMENT ON COLUMN movimentacao.id_tratamento IS 'Tratamento devolvido, quando é devolução.';
COMMENT ON COLUMN movimentacao.id_emprestimo IS 'Empréstimo, quando é o valor recebido, uma parcela ou uma amortização extra.';
COMMENT ON COLUMN movimentacao.data IS 'Dia em que o dinheiro entrou ou saiu.';
COMMENT ON COLUMN movimentacao.valor IS 'Valor, sempre positivo.';
COMMENT ON COLUMN movimentacao.descricao IS 'Detalhe livre (por exemplo, o dentista do repasse).';

COMMENT ON TABLE paciente IS 'Um paciente da clínica. Nomes e datas fictícios.';
COMMENT ON COLUMN paciente.id_paciente IS 'Identificador do paciente.';
COMMENT ON COLUMN paciente.nome IS 'Nome fictício, gerado por biblioteca.';
COMMENT ON COLUMN paciente.data_nascimento IS 'Data de nascimento.';
COMMENT ON COLUMN paciente.data_cadastro IS 'Dia do cadastro na clínica.';

COMMENT ON TABLE parcela IS 'Uma parcela a receber. A situação (paga, em atraso, faixa) é calculada na visão vw_parcela.';
COMMENT ON COLUMN parcela.id_parcela IS 'Identificador da parcela.';
COMMENT ON COLUMN parcela.id_tratamento IS 'Tratamento que a parcela paga.';
COMMENT ON COLUMN parcela.id_forma IS 'Forma de pagamento desta parcela; um tratamento pode misturar formas.';
COMMENT ON COLUMN parcela.id_renegociacao_origem IS 'Renegociação que criou a parcela, quando houver.';
COMMENT ON COLUMN parcela.id_renegociacao_substituta IS 'Renegociação que substituiu a parcela; a parcela substituída deixa de ser cobrada.';
COMMENT ON COLUMN parcela.numero IS 'Número da parcela no tratamento.';
COMMENT ON COLUMN parcela.entrada IS 'Se a parcela é a entrada (ou parte dela).';
COMMENT ON COLUMN parcela.origem IS 'De onde nasceu: plano de pagamento, visita (ortodontia convencional, antes), recorrente (mensalidade, depois) ou renegociação.';
COMMENT ON COLUMN parcela.vencimento IS 'Dia do vencimento.';
COMMENT ON COLUMN parcela.valor IS 'Valor da parcela, em reais.';

COMMENT ON TABLE pausa_tratamento IS 'Uma pausa no tratamento por falta de pagamento. Só existe depois da mudança de cobrança.';
COMMENT ON COLUMN pausa_tratamento.id_pausa IS 'Identificador da pausa.';
COMMENT ON COLUMN pausa_tratamento.id_tratamento IS 'Tratamento pausado.';
COMMENT ON COLUMN pausa_tratamento.data_inicio IS 'Dia em que a pausa começou (15 dias de atraso).';
COMMENT ON COLUMN pausa_tratamento.data_fim IS 'Dia em que o tratamento voltou; vazio se ainda está pausado.';

COMMENT ON TABLE procedimento IS 'Um atendimento realizado, inclusive consulta e retorno.';
COMMENT ON COLUMN procedimento.id_procedimento IS 'Identificador do atendimento.';
COMMENT ON COLUMN procedimento.id_agendamento IS 'Horário em que foi feito.';
COMMENT ON COLUMN procedimento.id_item IS 'Item do tratamento realizado. Cada item é realizado uma vez só.';
COMMENT ON COLUMN procedimento.id_tratamento IS 'Tratamento, quando o atendimento não tem item: ortodontia e retornos.';
COMMENT ON COLUMN procedimento.id_tipo_procedimento IS 'Procedimento feito.';
COMMENT ON COLUMN procedimento.valor_bruto IS 'Valor antes do desconto.';
COMMENT ON COLUMN procedimento.desconto IS 'Desconto. Na consulta isenta, é o valor inteiro.';
COMMENT ON COLUMN procedimento.duracao_min IS 'Tempo de cadeira usado, em minutos.';

COMMENT ON TABLE regra_comissao IS 'Uma regra de pagamento da dentista de consultas, válida por um período.';
COMMENT ON COLUMN regra_comissao.id_regra IS 'Identificador da regra.';
COMMENT ON COLUMN regra_comissao.id_dentista IS 'Dentista a que a regra se aplica.';
COMMENT ON COLUMN regra_comissao.vigencia_inicio IS 'Primeiro dia de validade.';
COMMENT ON COLUMN regra_comissao.vigencia_fim IS 'Último dia de validade; vazio se ainda vale.';
COMMENT ON COLUMN regra_comissao.base IS 'Sobre o que se calcula a comissão: valor fechado (antes) ou valor recebido (depois).';
COMMENT ON COLUMN regra_comissao.fixo IS 'Valor fixo mensal, em reais.';
COMMENT ON COLUMN regra_comissao.bonus_valor_minimo IS 'Tratamento acima deste valor dá bônus.';
COMMENT ON COLUMN regra_comissao.bonus_valor IS 'Valor do bônus por tratamento.';

COMMENT ON TABLE regua_cobranca IS 'Uma etapa da régua de cobrança.';
COMMENT ON COLUMN regua_cobranca.id_etapa IS 'Identificador da etapa.';
COMMENT ON COLUMN regua_cobranca.vigencia_inicio IS 'Primeiro dia de validade.';
COMMENT ON COLUMN regua_cobranca.vigencia_fim IS 'Último dia de validade; vazio se ainda vale.';
COMMENT ON COLUMN regua_cobranca.dia_atraso IS 'Dia de atraso em que a etapa acontece.';
COMMENT ON COLUMN regua_cobranca.acao IS 'O que fazer nesse dia.';

COMMENT ON TABLE renegociacao IS 'Uma renegociação de parcelas em atraso.';
COMMENT ON COLUMN renegociacao.id_renegociacao IS 'Identificador da renegociação.';
COMMENT ON COLUMN renegociacao.id_tratamento IS 'Tratamento renegociado.';
COMMENT ON COLUMN renegociacao.data IS 'Dia da renegociação.';

COMMENT ON TABLE tabela_preco IS 'O preço de um procedimento em um período. O preço muda sem apagar o anterior.';
COMMENT ON COLUMN tabela_preco.id_preco IS 'Identificador da linha.';
COMMENT ON COLUMN tabela_preco.id_tipo_procedimento IS 'Procedimento.';
COMMENT ON COLUMN tabela_preco.vigencia_inicio IS 'Primeiro dia de validade.';
COMMENT ON COLUMN tabela_preco.vigencia_fim IS 'Último dia de validade; vazio se ainda vale.';
COMMENT ON COLUMN tabela_preco.preco IS 'Preço de referência, em reais.';
COMMENT ON COLUMN tabela_preco.repasse_dentista IS 'Quanto o dentista recebe por procedimento.';
COMMENT ON COLUMN tabela_preco.custo_laboratorio IS 'Custo de laboratório por procedimento (prótese).';

COMMENT ON TABLE tipo_procedimento IS 'Um procedimento que a clínica faz.';
COMMENT ON COLUMN tipo_procedimento.id_tipo_procedimento IS 'Identificador do procedimento.';
COMMENT ON COLUMN tipo_procedimento.id_especialidade IS 'Especialidade que o faz.';
COMMENT ON COLUMN tipo_procedimento.nome IS 'Nome do procedimento.';
COMMENT ON COLUMN tipo_procedimento.duracao_padrao_min IS 'Duração padrão, em minutos.';

COMMENT ON TABLE tratamento IS 'Um tratamento fechado a partir de uma consulta.';
COMMENT ON COLUMN tratamento.id_tratamento IS 'Identificador do tratamento.';
COMMENT ON COLUMN tratamento.id_paciente IS 'Paciente.';
COMMENT ON COLUMN tratamento.id_consulta IS 'Consulta que originou o tratamento; vazio só nos tratamentos anteriores ao início dos dados.';
COMMENT ON COLUMN tratamento.tipo IS 'Geral, ortodontia autoligada (pacote) ou ortodontia convencional (por mês).';
COMMENT ON COLUMN tratamento.data_fechamento IS 'Dia em que o paciente fechou.';
COMMENT ON COLUMN tratamento.mensalidade IS 'Valor mensal; só na ortodontia convencional.';
COMMENT ON COLUMN tratamento.data_conclusao IS 'Dia em que terminou; vazio se está em andamento.';
COMMENT ON COLUMN tratamento.data_cancelamento IS 'Dia em que foi cancelado; vazio se não foi.';
