-- Testes de qualidade do dado. Cada consulta devolve as linhas que quebram uma regra.
-- Com o dado correto, todas devolvem zero linha. Rodar com: python -m src.etl.checks

-- check: procedimento registrado em agendamento que não foi realizado
SELECT p.id_procedimento, a.status
FROM clinica.procedimento p
JOIN clinica.agendamento a ON a.id_agendamento = p.id_agendamento
WHERE a.status <> 'realizado';

-- check: atendimento em dia em que a clínica não abriu
SELECT a.id_agendamento, a.inicio
FROM clinica.agendamento a
JOIN clinica.calendario c ON c.data = a.inicio::date
WHERE NOT c.dia_util;

-- check: pagamento anterior à emissão da parcela
SELECT id_parcela, emissao, data_pagamento
FROM clinica.vw_parcela
WHERE data_pagamento < emissao;

-- check: recebido mais do que o valor da parcela
SELECT id_parcela, valor, valor_pago
FROM clinica.vw_parcela
WHERE valor_pago > valor;

-- check: valor negativo ou zerado onde não pode
SELECT 'movimentacao' AS tabela, id_movimentacao AS id FROM clinica.movimentacao WHERE valor <= 0
UNION ALL SELECT 'parcela', id_parcela FROM clinica.parcela WHERE valor <= 0
UNION ALL SELECT 'procedimento', id_procedimento FROM clinica.procedimento WHERE valor_bruto < desconto;

-- check: soma das parcelas diferente do valor do tratamento (reconciliação)
SELECT t.id_tratamento, t.valor_total, sum(p.valor) AS soma_parcelas
FROM clinica.vw_tratamento t
JOIN clinica.parcela p ON p.id_tratamento = t.id_tratamento AND p.id_renegociacao_substituta IS NULL
WHERE t.tipo IN ('geral', 'autoligado') AND NOT t.anterior_aos_dados
GROUP BY t.id_tratamento, t.valor_total
HAVING abs(sum(p.valor) - t.valor_total) > 0.01;

-- check: tratamento fechado depois da consulta sem parcela nenhuma
SELECT t.id_tratamento
FROM clinica.vw_tratamento t
WHERE t.tipo IN ('geral', 'autoligado') AND NOT t.anterior_aos_dados
  AND NOT EXISTS (SELECT 1 FROM clinica.parcela p WHERE p.id_tratamento = t.id_tratamento);

-- check: data fora da janela dos dados
WITH janela AS (SELECT min(data) AS j_inicio, max(data) AS j_fim FROM clinica.calendario)
SELECT 'agendamento' AS tabela, id_agendamento AS id FROM clinica.agendamento, janela
 WHERE inicio::date NOT BETWEEN janela.j_inicio AND janela.j_fim
UNION ALL SELECT 'movimentacao', id_movimentacao FROM clinica.movimentacao, janela
 WHERE data NOT BETWEEN janela.j_inicio AND janela.j_fim
UNION ALL SELECT 'acao_cobranca', id_acao FROM clinica.acao_cobranca, janela
 WHERE data NOT BETWEEN janela.j_inicio AND janela.j_fim
UNION ALL SELECT 'anotacao_prontuario', id_anotacao FROM clinica.anotacao_prontuario, janela
 WHERE data_hora::date NOT BETWEEN janela.j_inicio AND janela.j_fim
UNION ALL SELECT 'tratamento', id_tratamento FROM clinica.tratamento, janela
 WHERE id_consulta IS NOT NULL AND data_fechamento NOT BETWEEN janela.j_inicio AND janela.j_fim;

-- check: paciente do tratamento diferente do paciente da consulta que o originou
SELECT t.id_tratamento
FROM clinica.tratamento t
JOIN clinica.procedimento p ON p.id_procedimento = t.id_consulta
JOIN clinica.agendamento a  ON a.id_agendamento = p.id_agendamento
WHERE a.id_paciente <> t.id_paciente;

-- check: procedimento feito por dentista de outra especialidade
SELECT p.id_procedimento
FROM clinica.procedimento p
JOIN clinica.agendamento a        ON a.id_agendamento = p.id_agendamento
JOIN clinica.escala e             ON e.id_escala = a.id_escala
JOIN clinica.dentista d           ON d.id_dentista = e.id_dentista
JOIN clinica.tipo_procedimento tp ON tp.id_tipo_procedimento = p.id_tipo_procedimento
WHERE tp.id_especialidade <> d.id_especialidade;

-- check: tipo de consulta que não combina com o canal
SELECT c.id_consulta, c.tipo, ca.nome
FROM clinica.consulta c
JOIN clinica.canal_captacao ca ON ca.id_canal = c.id_canal
WHERE (c.tipo = 'planejamento') <> (ca.nome = 'Planejamento')
   OR (c.tipo = 'revisao') <> (ca.nome = 'Lista de reativação');

-- check: dois atendimentos ao mesmo tempo no mesmo consultório
SELECT a1.id_agendamento, a2.id_agendamento
FROM clinica.agendamento a1
JOIN clinica.escala e1 ON e1.id_escala = a1.id_escala
JOIN clinica.agendamento a2 ON a2.id_agendamento > a1.id_agendamento
JOIN clinica.escala e2 ON e2.id_escala = a2.id_escala AND e2.id_consultorio = e1.id_consultorio
WHERE a1.status IN ('realizado', 'falta') AND a2.status IN ('realizado', 'falta')
  AND a1.inicio::date = a2.inicio::date
  AND a1.inicio < a2.inicio + make_interval(mins => a2.duracao_min)
  AND a2.inicio < a1.inicio + make_interval(mins => a1.duracao_min);

-- check: agendamento remarcado sem o novo horário
SELECT a.id_agendamento
FROM clinica.agendamento a
WHERE a.status = 'remarcado'
  AND NOT EXISTS (SELECT 1 FROM clinica.agendamento n WHERE n.id_agendamento_origem = a.id_agendamento);

-- check: cobrança registrada sem anotação no prontuário
SELECT ac.id_acao
FROM clinica.acao_cobranca ac
WHERE NOT EXISTS (SELECT 1 FROM clinica.anotacao_prontuario an WHERE an.id_acao = ac.id_acao);

-- check: score consultado antes da mudança de crédito
SELECT ac.id_analise
FROM clinica.analise_credito ac
JOIN clinica.marco_mudanca m ON m.area = 'credito'
WHERE ac.data < m.data_inicio;
