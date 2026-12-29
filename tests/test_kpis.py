"""Testes dos indicadores, com tabelas pequenas montadas à mão.

Cada indicador tem um caso normal, um caso limite (tabela vazia ou divisão por zero)
e, quando existe, um caso da regra de negócio.
"""

import pandas as pd
import pytest

from src.metrics import kpis as k

JAN, FEV = pd.Timestamp("2025-01-01"), pd.Timestamp("2025-02-01")
REF = pd.Timestamp("2025-03-31")


def proc(linhas):
    colunas = ["id_procedimento", "mes", "id_consultorio", "dentista", "especialidade", "tipo", "consulta",
               "valor_liquido", "duracao_min", "repasse", "laboratorio"]
    return pd.DataFrame(linhas, columns=colunas)


def mov(linhas):
    df = pd.DataFrame(linhas, columns=["mes", "tipo", "grupo", "valor", "categoria", "categoria_pai"])
    df["data"] = df["mes"]
    df["valor_com_sinal"] = df["valor"].where(df["tipo"] == "receita", -df["valor"])
    return df


def parcela(vencimento, valor, pago=0.0, dias_ate_pagar=None, carne=True, substituida=False):
    venc = pd.Timestamp(vencimento)
    aberto = pago < valor and not substituida and venc < REF
    dias = (REF - venc).days if aberto else 0
    if not aberto or substituida:
        faixa = None
    elif dias <= 2:
        faixa = "vencido"
    elif dias <= 15:
        faixa = "curto prazo"
    elif dias <= 60:
        faixa = "médio prazo"
    else:
        faixa = "longo prazo"
    return {"vencimento": venc, "mes_vencimento": venc.replace(day=1), "valor": valor, "valor_pago": pago,
            "dias_ate_pagar": dias_ate_pagar, "credito_proprio": carne, "substituida": substituida,
            "data_referencia": REF, "dias_atraso": dias, "faixa": faixa}


# ---------------- Financeiro ----------------

def test_receita_soma_o_liquido_por_mes():
    p = proc([[1, JAN, 2, "A", "Clínico geral", "Profilaxia", False, 300.0, 30, 20, 0],
              [2, JAN, 1, "B", "Consultas", "Consulta", True, 0.0, 30, 0, 0],
              [3, FEV, 2, "A", "Clínico geral", "Restauração", False, 350.0, 45, 25, 0]])
    r = k.receita_mensal(p)
    assert r[JAN] == 300.0 and r[FEV] == 350.0


def test_receita_vazia():
    assert k.receita_mensal(proc([])).empty


def test_venda_ignora_tratamento_anterior_aos_dados():
    t = pd.DataFrame({"mes": [JAN, JAN], "valor_total": [1000.0, 5000.0], "anterior_aos_dados": [False, True]})
    assert k.venda_mensal(t)[JAN] == 1000.0


def test_caixa_separa_operacao_e_emprestimo():
    m = mov([[JAN, "receita", "venda", 10000.0, "Recebimento", "Recebimento"],
             [JAN, "receita", "financiamento", 50000.0, "Empréstimo recebido", "Empréstimo recebido"],
             [JAN, "despesa", "fixo", 6000.0, "Aluguel", "Custos fixos"],
             [JAN, "despesa", "variavel", 1000.0, "Impostos", "Impostos"],
             [JAN, "despesa", "financiamento", 2000.0, "Parcela do empréstimo", "Parcela do empréstimo"]])
    c = k.caixa_mensal(m).loc[JAN]
    assert c["entradas"] == 10000.0
    assert c["resultado_operacional"] == 3000.0
    assert c["resultado"] == 1000.0  # o empréstimo recebido não é resultado


def test_saldo_acumulado():
    m = mov([[JAN, "receita", "saldo_inicial", 500.0, "Saldo inicial", "Saldo inicial"],
             [FEV, "despesa", "fixo", 200.0, "Aluguel", "Custos fixos"]])
    s = k.saldo_acumulado(m)
    assert s[JAN] == 500.0 and s[FEV] == 300.0


def test_ponto_de_empate():
    # fixos 6.000, variáveis 25% das entradas: empate = 6.000 / 0,75 = 8.000
    m = mov([[JAN, "receita", "venda", 10000.0, "R", "R"],
             [JAN, "despesa", "fixo", 6000.0, "Aluguel", "Custos fixos"],
             [JAN, "despesa", "variavel", 2500.0, "Impostos", "Impostos"]])
    assert k.ponto_de_empate_mensal(m)[JAN] == pytest.approx(8000.0)


def test_ponto_de_empate_sem_entrada_nao_divide_por_zero():
    m = mov([[JAN, "despesa", "fixo", 6000.0, "Aluguel", "Custos fixos"]])
    assert pd.isna(k.ponto_de_empate_mensal(m)[JAN])


def test_hora_clinica():
    # 7.000 de custo fixo, 100 horas de cadeira: 7.000 / (100 × 70%) = 100 por hora
    m = mov([[JAN, "despesa", "fixo", 7000.0, "Aluguel", "Custos fixos"]])
    h = pd.DataFrame({"mes": [JAN] * 2, "id_consultorio": [1, 2], "horas": [50.0, 50.0]})
    assert k.hora_clinica_mensal(m, h)[JAN] == pytest.approx(100.0)


def test_lucro_real_inclui_cadeira_e_imposto():
    p = proc([[1, JAN, 2, "A", "Clínico geral", "Profilaxia", False, 300.0, 30, 20, 0]])
    linha = k.lucro_por_procedimento(p, hora_clinica=100.0).loc["Profilaxia"]
    # cadeira 50 + dentista 20 + material 8 + imposto 36 = 114
    assert linha["custo"] == pytest.approx(114.0)
    assert linha["lucro_real"] == pytest.approx(186.0)
    assert linha["lucro_imaginado"] == pytest.approx(280.0)


def test_lucro_ignora_atendimento_gratuito():
    p = proc([[1, JAN, 2, "A", "Clínico geral", "Retorno", False, 0.0, 30, 0, 0]])
    assert k.lucro_por_procedimento(p, 100.0).empty


def test_juros_do_emprestimo_pela_tabela_price():
    m = mov([[JAN, "despesa", "financiamento", 600.0, "Parcela do empréstimo", "Parcela do empréstimo"],
             [FEV, "despesa", "financiamento", 600.0, "Parcela do empréstimo", "Parcela do empréstimo"]])
    e = pd.DataFrame({"valor": [10000.0], "taxa_mensal": [0.01]})
    j = k.antecipacao_e_juros_mensal(m, e)["juros"]
    assert j[JAN] == pytest.approx(100.0)
    assert j[FEV] == pytest.approx((10000.0 - 500.0) * 0.01)  # o saldo caiu 500 de amortização


# ---------------- Operacional ----------------

def test_ocupacao_em_tres_partes():
    a = pd.DataFrame({"mes": [JAN] * 3, "id_consultorio": [2, 2, 1], "status": ["realizado", "falta", "realizado"],
                      "duracao_min": [120, 60, 600]})
    h = pd.DataFrame({"mes": [JAN, JAN], "id_consultorio": [2, 1], "horas": [10.0, 10.0]})
    o = k.ocupacao_mensal(a, h).loc[JAN]
    assert o["real"] == pytest.approx(0.2)
    assert o["falsa"] == pytest.approx(0.1)
    assert o["ociosa"] == pytest.approx(0.7)  # o consultório 1 fica fora


def test_taxa_de_falta_ignora_desmarcados():
    a = pd.DataFrame({"status": ["realizado"] * 9 + ["falta", "remarcado", "desmarcado"]})
    assert k.taxa_de_falta(a) == pytest.approx(0.1)


def test_taxa_de_falta_sem_agenda():
    assert k.taxa_de_falta(pd.DataFrame({"status": []})) == 0.0


def test_receita_por_hora_de_cadeira():
    p = proc([[1, JAN, 2, "A", "Clínico geral", "Profilaxia", False, 300.0, 30, 20, 0],
              [2, JAN, 1, "B", "Consultas", "Consulta", True, 250.0, 30, 0, 0]])
    h = pd.DataFrame({"mes": [JAN, JAN], "id_consultorio": [2, 1], "horas": [10.0, 10.0]})
    assert k.receita_por_hora_de_cadeira(p, h)[JAN] == pytest.approx(30.0)


def test_ticket_medio_sem_consulta_nem_gratuito():
    p = proc([[1, JAN, 2, "A", "Clínico geral", "Profilaxia", False, 300.0, 30, 20, 0],
              [2, JAN, 2, "A", "Clínico geral", "Restauração", False, 400.0, 45, 25, 0],
              [3, JAN, 2, "A", "Clínico geral", "Retorno", False, 0.0, 30, 0, 0],
              [4, JAN, 1, "B", "Consultas", "Consulta", True, 250.0, 30, 0, 0]])
    assert k.ticket_medio(p) == 350.0


def test_ticket_medio_vazio():
    assert k.ticket_medio(proc([])) == 0.0


# ---------------- Comercial ----------------

def consultas():
    return pd.DataFrame({"id_consulta": [1, 2, 3, 4], "mes": [JAN] * 4,
                         "canal": ["Tráfego pago", "Tráfego pago", "Indicação", "Indicação"],
                         "fechou": [True, False, True, True], "valor_fechado": [1000.0, 0.0, 2000.0, 1000.0]})


def test_taxa_de_fechamento_geral_e_por_canal():
    c = consultas()
    assert k.taxa_de_fechamento(c) == 0.75
    por = k.taxa_de_fechamento(c, por="canal")
    assert por["Tráfego pago"] == 0.5 and por["Indicação"] == 1.0


def test_taxa_de_fechamento_sem_consultas():
    assert k.taxa_de_fechamento(consultas().iloc[0:0]) == 0.0


def test_dependencia_do_maior_canal():
    assert k.dependencia_do_maior_canal(consultas()) == 0.75


def test_funil_por_canal():
    f = k.funil_por_canal(consultas())
    assert f.loc["Indicação", "fechamentos"] == 2
    assert f["participacao_no_valor"].sum() == pytest.approx(1.0)


def test_valor_fechado_por_dia():
    h = pd.DataFrame({"mes": [JAN] * 4, "id_consultorio": [1, 1, 2, 2],
                      "data": pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-02", "2025-01-03"]),
                      "horas": [8.0] * 4})
    assert k.valor_fechado_por_dia(consultas(), h)[JAN] == 2000.0


# ---------------- Cobrança ----------------

def test_parcela_com_10_dias_de_atraso_e_curto_prazo():
    assert parcela("2025-03-21", 100.0)["faixa"] == "curto prazo"


def test_parcela_com_20_dias_de_atraso_e_medio_prazo():
    assert parcela("2025-03-11", 100.0)["faixa"] == "médio prazo"


def test_inadimplencia_so_carne_e_sem_os_dois_primeiros_dias():
    p = pd.DataFrame([
        parcela("2025-01-10", 100.0, pago=100.0, dias_ate_pagar=0),
        parcela("2025-01-10", 100.0),                    # não paga
        parcela("2025-03-30", 100.0),                    # 1 dia: ainda pode estar compensando
        parcela("2025-01-10", 500.0, carne=False),       # cartão: risco da operadora
    ])
    assert k.inadimplencia(p) == pytest.approx(0.5)


def test_inadimplencia_ignora_parcela_renegociada():
    p = pd.DataFrame([parcela("2025-01-10", 100.0, substituida=True),
                      parcela("2025-01-10", 100.0, pago=100.0, dias_ate_pagar=0)])
    assert k.inadimplencia(p) == 0.0


def test_inadimplencia_sem_parcelas():
    assert k.inadimplencia(pd.DataFrame([parcela("2025-04-10", 100.0)])) == 0.0


def test_aging_nas_faixas_da_clinica():
    p = pd.DataFrame([parcela("2025-03-21", 100.0), parcela("2025-03-11", 200.0),
                      parcela("2024-12-01", 300.0, pago=50.0)])
    a = k.aging(p)
    assert list(a.index) == k.FAIXAS
    assert a["curto prazo"] == 100.0 and a["médio prazo"] == 200.0 and a["longo prazo"] == 250.0


def test_prazo_medio_pesado_pelo_valor():
    p = pd.DataFrame([parcela("2025-01-10", 100.0, pago=100.0, dias_ate_pagar=0),
                      parcela("2025-01-10", 300.0, pago=300.0, dias_ate_pagar=10)])
    assert k.prazo_medio_de_recebimento(p) == pytest.approx(7.5)


def test_taxa_de_recuperacao():
    p = pd.DataFrame([parcela("2025-01-10", 100.0, pago=100.0, dias_ate_pagar=20),  # atrasou e pagou
                      parcela("2025-01-10", 100.0),                                 # atrasou e não pagou
                      parcela("2025-01-10", 100.0, pago=100.0, dias_ate_pagar=1)])  # pagou em dia
    assert k.taxa_de_recuperacao(p) == pytest.approx(0.5)


def test_mensalidade_nao_cobrada_conta_zero_nos_meses_cobrados():
    o = pd.DataFrame({"mes": [JAN, JAN, FEV], "mensalidade": [150.0, 160.0, 150.0],
                      "cobrado": [False, True, True]})
    s = k.mensalidade_nao_cobrada(o)
    assert s[JAN] == 150.0 and s[FEV] == 0.0


# ---------------- Antes e depois ----------------

def test_comparar_antes_depois():
    meses = pd.date_range("2025-01-01", periods=24, freq="MS")
    s = pd.Series([100.0] * 12 + [150.0] * 12, index=meses)
    r = k.comparar_antes_depois(s, pd.Timestamp("2026-01-01"))
    assert r == {"antes": 100.0, "depois": 150.0, "variacao": 0.5}


def test_inicio_das_mudancas_ignora_o_emprestimo():
    m = pd.DataFrame({"area": ["caixa", "comercial", "credito"],
                      "data_inicio": pd.to_datetime(["2024-09-01", "2026-01-01", "2026-02-01"])})
    assert k.inicio_das_mudancas(m) == pd.Timestamp("2026-01-01")
