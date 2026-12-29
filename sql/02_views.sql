-- Visões da análise: juntam as tabelas e fazem os cálculos de cada linha.
-- As somas e médias ficam no Python (src/metrics/kpis.py).
-- A data de referência é o último dia do calendário, para o resultado não mudar com o dia em que se roda.

SET search_path TO clinica;

CREATE OR REPLACE VIEW vw_data_referencia AS
SELECT max(data) AS data_referencia FROM calendario;

-- Um atendimento realizado, com custo direto e quem atendeu
CREATE OR REPLACE VIEW vw_procedimento AS
SELECT p.id_procedimento,
       a.inicio::date                              AS data,
       date_trunc('month', a.inicio)::date         AS mes,
       a.id_paciente,
       coalesce(p.id_tratamento, i.id_tratamento)  AS id_tratamento,
       e.id_consultorio,
       d.id_dentista,
       d.nome                                      AS dentista,
       es.nome                                     AS especialidade,
       tp.nome                                     AS tipo,
       (c.id_consulta IS NOT NULL)                 AS consulta,
       p.valor_bruto,
       p.desconto,
       p.valor_bruto - p.desconto                  AS valor_liquido,
       p.duracao_min,
       coalesce(pr.repasse_dentista, 0)            AS repasse,
       coalesce(pr.custo_laboratorio, 0)           AS laboratorio
FROM procedimento p
JOIN agendamento a        ON a.id_agendamento = p.id_agendamento
JOIN escala e             ON e.id_escala = a.id_escala
JOIN dentista d           ON d.id_dentista = e.id_dentista
JOIN especialidade es     ON es.id_especialidade = d.id_especialidade
JOIN tipo_procedimento tp ON tp.id_tipo_procedimento = p.id_tipo_procedimento
LEFT JOIN consulta c      ON c.id_consulta = p.id_procedimento
LEFT JOIN item_tratamento i ON i.id_item = p.id_item
LEFT JOIN tabela_preco pr ON pr.id_tipo_procedimento = p.id_tipo_procedimento
                         AND a.inicio::date BETWEEN pr.vigencia_inicio AND coalesce(pr.vigencia_fim, 'infinity');

-- Um horário marcado e o que aconteceu com ele
CREATE OR REPLACE VIEW vw_agenda AS
SELECT a.id_agendamento,
       a.inicio::date                      AS data,
       date_trunc('month', a.inicio)::date AS mes,
       e.id_consultorio,
       e.id_dentista,
       d.nome                              AS dentista,
       a.status,
       a.duracao_min
FROM agendamento a
JOIN escala e   ON e.id_escala = a.id_escala
JOIN dentista d ON d.id_dentista = e.id_dentista;

-- Horas de cadeira disponíveis: 8 por dia útil em cada consultório, abrindo o período ou não
CREATE OR REPLACE VIEW vw_horas_cadeira AS
SELECT c.data,
       date_trunc('month', c.data)::date AS mes,
       co.id_consultorio,
       8.0                               AS horas
FROM calendario c
CROSS JOIN consultorio co
WHERE c.dia_util;

-- Uma consulta e o que ela gerou
CREATE OR REPLACE VIEW vw_consulta AS
SELECT c.id_consulta,
       a.inicio::date                      AS data,
       date_trunc('month', a.inicio)::date AS mes,
       a.id_paciente,
       ca.nome                             AS canal,
       c.tipo,
       c.modalidade,
       count(t.id_tratamento) > 0          AS fechou,
       coalesce(sum(v.valor_total), 0)     AS valor_fechado
FROM consulta c
JOIN procedimento p     ON p.id_procedimento = c.id_consulta
JOIN agendamento a      ON a.id_agendamento = p.id_agendamento
JOIN canal_captacao ca  ON ca.id_canal = c.id_canal
LEFT JOIN tratamento t  ON t.id_consulta = c.id_consulta
LEFT JOIN (SELECT id_tratamento, sum(valor_tabela - desconto) AS valor_total
           FROM item_tratamento GROUP BY id_tratamento) v ON v.id_tratamento = t.id_tratamento
GROUP BY c.id_consulta, a.inicio, a.id_paciente, ca.nome, c.tipo, c.modalidade;

-- Um tratamento fechado, com o valor vendido e o canal de origem
CREATE OR REPLACE VIEW vw_tratamento AS
SELECT t.id_tratamento,
       t.id_paciente,
       t.tipo,
       t.data_fechamento,
       date_trunc('month', t.data_fechamento)::date AS mes,
       t.data_conclusao,
       t.data_cancelamento,
       t.mensalidade,
       (t.id_consulta IS NULL)                      AS anterior_aos_dados,
       ca.nome                                      AS canal,
       coalesce(v.valor_total, 0)                   AS valor_total,
       coalesce(v.itens, 0)                         AS itens
FROM tratamento t
LEFT JOIN consulta c      ON c.id_consulta = t.id_consulta
LEFT JOIN canal_captacao ca ON ca.id_canal = c.id_canal
LEFT JOIN (SELECT id_tratamento, sum(valor_tabela - desconto) AS valor_total, count(*) AS itens
           FROM item_tratamento GROUP BY id_tratamento) v ON v.id_tratamento = t.id_tratamento;

-- Uma parcela e a sua situação na data de referência
CREATE OR REPLACE VIEW vw_parcela AS
WITH pago AS (
    SELECT id_parcela, sum(valor) AS valor_pago, max(data) AS data_pagamento
    FROM movimentacao WHERE id_parcela IS NOT NULL GROUP BY id_parcela
), base AS (
    SELECT pa.id_parcela, pa.id_tratamento, t.id_paciente, t.tipo AS tipo_tratamento,
           f.nome AS forma, f.credito_proprio, pa.numero, pa.entrada, pa.origem,
           CASE WHEN pa.origem = 'renegociacao' THEN r.data
                WHEN pa.origem = 'visita' THEN pa.vencimento
                WHEN pa.origem = 'recorrente' THEN date_trunc('month', pa.vencimento)::date
                ELSE t.data_fechamento END                      AS emissao,
           pa.vencimento, pa.valor,
           (pa.id_renegociacao_substituta IS NOT NULL)         AS substituida,
           coalesce(pg.valor_pago, 0)                          AS valor_pago,
           pg.data_pagamento,
           ref.data_referencia
    FROM parcela pa
    JOIN tratamento t      ON t.id_tratamento = pa.id_tratamento
    JOIN forma_pagamento f ON f.id_forma = pa.id_forma
    LEFT JOIN renegociacao r ON r.id_renegociacao = pa.id_renegociacao_origem
    LEFT JOIN pago pg      ON pg.id_parcela = pa.id_parcela
    CROSS JOIN vw_data_referencia ref
)
SELECT b.*,
       date_trunc('month', b.vencimento)::date AS mes_vencimento,
       CASE WHEN b.valor_pago >= b.valor THEN 'paga'
            WHEN b.substituida THEN 'renegociada'
            WHEN b.vencimento >= b.data_referencia THEN 'a vencer'
            ELSE 'em atraso' END              AS situacao,
       CASE WHEN b.valor_pago < b.valor AND NOT b.substituida AND b.vencimento < b.data_referencia
            THEN b.data_referencia - b.vencimento ELSE 0 END AS dias_atraso,
       CASE WHEN b.data_pagamento IS NOT NULL THEN greatest(b.data_pagamento - b.vencimento, 0)
            END                                AS dias_ate_pagar,
       CASE WHEN b.valor_pago >= b.valor OR b.substituida OR b.vencimento >= b.data_referencia THEN NULL
            WHEN b.data_referencia - b.vencimento <= 2  THEN 'vencido'
            WHEN b.data_referencia - b.vencimento <= 15 THEN 'curto prazo'
            WHEN b.data_referencia - b.vencimento <= 60 THEN 'médio prazo'
            ELSE 'longo prazo' END             AS faixa
FROM base b;

-- Uma entrada ou saída do caixa, com o sinal já aplicado
CREATE OR REPLACE VIEW vw_movimentacao AS
SELECT m.id_movimentacao,
       m.data,
       date_trunc('month', m.data)::date AS mes,
       cf.nome                            AS categoria,
       coalesce(pai.nome, cf.nome)        AS categoria_pai,
       cf.tipo,
       cf.grupo,
       m.valor,
       CASE WHEN cf.tipo = 'receita' THEN m.valor ELSE -m.valor END AS valor_com_sinal,
       m.id_parcela, m.id_procedimento, m.id_tratamento, m.id_emprestimo
FROM movimentacao m
JOIN categoria_financeira cf ON cf.id_categoria = m.id_categoria
LEFT JOIN categoria_financeira pai ON pai.id_categoria = cf.id_categoria_pai;

-- Um mês de um paciente da ortodontia convencional: se veio e se foi cobrado
CREATE OR REPLACE VIEW vw_ortodontia_mes AS
WITH ativos AS (
    SELECT t.id_tratamento, t.mensalidade,
           greatest(date_trunc('month', t.data_fechamento) + interval '1 month',
                    (SELECT min(data) FROM calendario))::date AS primeiro_mes,
           date_trunc('month', coalesce(t.data_conclusao, (SELECT data_referencia FROM vw_data_referencia)))::date
                                                              AS ultimo_mes
    FROM tratamento t
    WHERE t.tipo = 'convencional'
), meses AS (
    SELECT a.id_tratamento, a.mensalidade, gs::date AS mes
    FROM ativos a, generate_series(a.primeiro_mes, a.ultimo_mes, interval '1 month') gs
)
SELECT m.id_tratamento, m.mes, m.mensalidade,
       EXISTS (SELECT 1 FROM procedimento p JOIN agendamento a ON a.id_agendamento = p.id_agendamento
               WHERE p.id_tratamento = m.id_tratamento
                 AND date_trunc('month', a.inicio)::date = m.mes) AS veio,
       EXISTS (SELECT 1 FROM parcela pa
               WHERE pa.id_tratamento = m.id_tratamento
                 AND date_trunc('month', pa.vencimento)::date = m.mes) AS cobrado
FROM meses m;

-- Datas das mudanças, para separar o antes do depois
CREATE OR REPLACE VIEW vw_marco AS
SELECT area, data_inicio, descricao FROM marco_mudanca;

-- Parâmetros que a análise usa e que estão nas tabelas
CREATE OR REPLACE VIEW vw_emprestimo AS
SELECT id_emprestimo, data_contratacao, valor, taxa_mensal, qtd_parcelas FROM emprestimo;

CREATE OR REPLACE VIEW vw_faixa_amortizacao AS
SELECT id_emprestimo, vigencia_inicio, crescimento_minimo, parte_da_parcela FROM faixa_amortizacao;

CREATE OR REPLACE VIEW vw_meta AS
SELECT mes, meta_vendas FROM meta_mensal;

COMMENT ON VIEW vw_data_referencia IS 'A data em que a situação das parcelas é medida: o último dia dos dados.';
COMMENT ON VIEW vw_procedimento    IS 'Um atendimento realizado, com valor líquido, duração, dentista e custo direto.';
COMMENT ON VIEW vw_agenda          IS 'Um horário marcado e o que aconteceu com ele.';
COMMENT ON VIEW vw_horas_cadeira   IS 'As horas de cadeira disponíveis em um dia útil de um consultório.';
COMMENT ON VIEW vw_consulta        IS 'Uma consulta, o canal de origem e o valor que ela fechou.';
COMMENT ON VIEW vw_tratamento      IS 'Um tratamento fechado, com valor vendido (todos os itens, inclusive os cancelados depois) e canal de origem.';
COMMENT ON VIEW vw_parcela         IS 'Uma parcela e a sua situação na data de referência: paga, a vencer, em atraso ou renegociada, com a faixa de atraso.';
COMMENT ON VIEW vw_movimentacao    IS 'Uma entrada ou saída do caixa, com categoria, grupo e sinal.';
COMMENT ON VIEW vw_ortodontia_mes  IS 'Um mês de um paciente da ortodontia convencional: se veio e se foi cobrado.';
COMMENT ON VIEW vw_marco           IS 'As datas das mudanças.';
COMMENT ON VIEW vw_emprestimo      IS 'Os dados do empréstimo, para calcular os juros.';
COMMENT ON VIEW vw_faixa_amortizacao IS 'A regra de quanto amortizar além da parcela do empréstimo.';
COMMENT ON VIEW vw_meta            IS 'A meta de vendas de cada mês.';
