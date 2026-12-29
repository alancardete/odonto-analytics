"""Indicadores da Clínica Modelo.

Cada função recebe DataFrames com as colunas das visões de sql/02_views.sql e devolve
um número ou uma tabela. Nenhuma função abre conexão com o banco. O dashboard chama
estas funções e só faz contas simples de apresentação, como projetar um ano.
"""

import pandas as pd

# Regras de negócio usadas nas contas (docs de regras, seção 10)
IMPOSTO = 0.12
DENTAL_POR_ATENDIMENTO = 8.00
OCUPACAO_BASE_HORA_CLINICA = 0.70   # a hora clínica divide o custo por 70% das horas
CONSULTORIOS_ATENDIMENTO = (2, 3)  # o consultório 1 é avaliado pelas vendas
DIAS_SEM_COBRANCA = 2              # 1 e 2 dias: o boleto pode estar compensando

GRUPOS_OPERACIONAIS = ("fixo", "variavel", "eventual", "antecipacao", "devolucao")


def _por_mes(df, coluna, valor, nome):
    if df.empty:
        return pd.Series(dtype=float, name=nome)
    return df.groupby(coluna)[valor].sum().rename(nome).astype(float)


def _divide(a, b):
    return float(a) / float(b) if b else 0.0


# ---------------- Financeiro ----------------

def receita_mensal(procedimentos):
    """Receita: o que foi realizado, pelo valor líquido (bruto menos desconto), no mês do atendimento.

    A isenção da consulta entra como desconto de 100%, então soma zero.
    """
    return _por_mes(procedimentos, "mes", "valor_liquido", "receita")


def venda_mensal(tratamentos):
    """Venda: o valor dos tratamentos fechados, no mês do fechamento.

    Tratamentos fechados antes do início dos dados ficam de fora.
    """
    novos = tratamentos[~tratamentos["anterior_aos_dados"].astype(bool)]
    return _por_mes(novos, "mes", "valor_total", "venda")


def caixa_mensal(movimentacoes):
    """Caixa: o que entrou e saiu da conta em cada mês.

    - entradas: recebimentos de tratamento e de consulta (grupo venda);
    - despesas operacionais: fixas, variáveis, eventuais, antecipação e devolução;
    - resultado operacional: entradas menos despesas operacionais;
    - resultado: depois da parcela e da amortização extra do empréstimo.
    Empréstimo recebido, reforma (paga com ele) e saldo inicial não são resultado.
    """
    m = movimentacoes
    tabela = pd.DataFrame({
        "entradas": _por_mes(m[(m["tipo"] == "receita") & (m["grupo"] == "venda")], "mes", "valor", "entradas"),
        "despesas_operacionais": _por_mes(m[(m["tipo"] == "despesa") & m["grupo"].isin(GRUPOS_OPERACIONAIS)],
                                          "mes", "valor", "despesas_operacionais"),
        "parcela_emprestimo": _por_mes(m[(m["tipo"] == "despesa") & (m["grupo"] == "financiamento")],
                                       "mes", "valor", "parcela_emprestimo"),
        "amortizacao_extra": _por_mes(m[(m["tipo"] == "despesa") & (m["grupo"] == "amortizacao")],
                                      "mes", "valor", "amortizacao_extra"),
    }).fillna(0.0)
    tabela["resultado_operacional"] = tabela["entradas"] - tabela["despesas_operacionais"]
    tabela["resultado"] = (tabela["resultado_operacional"] - tabela["parcela_emprestimo"]
                           - tabela["amortizacao_extra"])
    return tabela.sort_index()


def saldo_acumulado(movimentacoes):
    """Saldo da conta ao fim de cada mês: receitas menos despesas, acumulado desde o saldo inicial."""
    return movimentacoes.groupby("mes")["valor_com_sinal"].sum().sort_index().cumsum().rename("saldo")


def despesa_por_categoria(movimentacoes, nivel="categoria_pai"):
    """Total de despesas por categoria (ou pela categoria-mãe, que junta os custos fixos)."""
    d = movimentacoes[movimentacoes["tipo"] == "despesa"]
    return d.groupby(nivel)["valor"].sum().sort_values(ascending=False)


def ponto_de_empate_mensal(movimentacoes):
    """Ponto de empate: o faturamento em que as contas do mês e a dívida são pagas sem sobra.

    custo que não depende da venda (fixo + eventual + parcela e amortização do empréstimo)
    ÷ (1 − custos variáveis ÷ entradas).
    """
    m = movimentacoes
    entradas = _por_mes(m[(m["tipo"] == "receita") & (m["grupo"] == "venda")], "mes", "valor", "e")
    fixos = _por_mes(m[(m["tipo"] == "despesa") & m["grupo"].isin(["fixo", "eventual", "financiamento", "amortizacao"])],
                     "mes", "valor", "f")
    variaveis = _por_mes(m[(m["tipo"] == "despesa") & m["grupo"].isin(["variavel", "antecipacao"])],
                         "mes", "valor", "v")
    t = pd.concat([entradas, fixos, variaveis], axis=1).fillna(0.0)
    margem = 1 - t["v"] / t["e"].where(t["e"] > 0)
    return (t["f"] / margem.where(margem > 0)).rename("ponto_de_empate").sort_index()


def custo_fixo_mensal(movimentacoes):
    """Custo fixo pago em cada mês: aluguel, salários, marketing e as outras contas que não dependem da venda."""
    m = movimentacoes
    return _por_mes(m[(m["tipo"] == "despesa") & (m["grupo"] == "fixo")], "mes", "valor", "custo_fixo")


def margem_do_resultado(caixa):
    """De tudo o que entrou no período, a parte que sobrou (negativa quando faltou)."""
    return _divide(caixa["resultado"].sum(), caixa["entradas"].sum())


def peso_do_custo_fixo(custo_fixo, entradas):
    """De tudo o que entrou, a parte que foi embora em custo fixo."""
    return _divide(custo_fixo.sum(), entradas.sum())


def folga_sobre_o_empate(entradas, empate):
    """Quanto a entrada pode cair até a clínica fechar no zero. Negativa: já está abaixo do ponto de empate."""
    return _divide(entradas.mean() - empate.mean(), entradas.mean())


def cobertura_da_divida(caixa):
    """Quantas vezes o dinheiro gerado pela operação paga a dívida do mês: parcela e amortização extra."""
    return _divide(caixa["resultado_operacional"].sum(),
                   (caixa["parcela_emprestimo"] + caixa["amortizacao_extra"]).sum())


def amortizacao_mensal(movimentacoes, emprestimo):
    """O que abate a dívida em cada mês: parcela mais amortização extra, menos os juros."""
    juros = antecipacao_e_juros_mensal(movimentacoes, emprestimo)["juros"]
    caixa = caixa_mensal(movimentacoes)
    pago = caixa["parcela_emprestimo"] + caixa["amortizacao_extra"]
    pago = pago[pago > 0]
    return (pago - juros.reindex(pago.index).fillna(0.0)).rename("amortizacao")


def simular_divida(valor, taxa, parcela, extra, contratacao):
    """Mês a mês até quitar, pagando a parcela e mais `extra`: juros, amortização extra e o que ainda se deve."""
    if parcela + extra <= valor * taxa:
        raise ValueError("O pagamento não cobre os juros: a dívida nunca acabaria.")
    mes = pd.Timestamp(contratacao).replace(day=1)
    linhas = [(mes, 0.0, 0.0, float(valor))]
    saldo = float(valor)
    while saldo > 0.005:
        mes += pd.DateOffset(months=1)
        juros = saldo * taxa
        saldo = max(saldo + juros - parcela, 0.0)
        a_mais = min(extra, saldo)
        saldo -= a_mais
        linhas.append((mes, juros, a_mais, saldo))
    return pd.DataFrame(linhas, columns=["mes", "juros", "extra", "saldo"]).set_index("mes")


def regra_de_amortizacao(caixa, faixas):
    """O que a regra manda pagar além da parcela em cada mês, desde que ela começou.

    O lucro (já com a parcela paga) é comparado ao do mês anterior: a maior faixa alcançada vale.
    A faixa 0 é o mínimo, pago todo mês. Depois de um mês sem lucro não há como medir o crescimento: vale o mínimo.
    """
    lucro = caixa["resultado"] + caixa["amortizacao_extra"]
    anterior = lucro.shift(1)
    cresceu = (lucro / anterior.where(anterior > 0) - 1).round(6).rename("cresceu")
    faixas = faixas.sort_values("crescimento_minimo")
    parte = cresceu.fillna(0.0).clip(lower=0).map(
        lambda c: float(faixas.loc[faixas["crescimento_minimo"] <= c, "parte_da_parcela"].max()))
    t = pd.DataFrame({"lucro": lucro, "cresceu": cresceu, "parte": parte, "valor": parte * caixa["parcela_emprestimo"]})
    return t[t.index >= faixas["vigencia_inicio"].min()]


def saldo_devedor(movimentacoes, emprestimo):
    """Quanto ainda se deve do empréstimo no fim de cada mês, desde a contratação."""
    e = emprestimo.iloc[0]
    contratacao = pd.Timestamp(e["data_contratacao"]).replace(day=1)
    abatido = amortizacao_mensal(movimentacoes, emprestimo).cumsum()
    return pd.concat([pd.Series({contratacao: float(e["valor"])}), float(e["valor"]) - abatido]).rename("saldo")


def planos_ate_quitar(devendo, taxa, parcela, hoje, partes):
    """Daqui para a frente: quando a dívida acaba e quanto se paga de juros, conforme a parte paga a mais."""
    linhas = []
    for parte in partes:
        s = simular_divida(devendo, taxa, parcela, parcela * parte, hoje)
        linhas.append({"parte": parte, "por_mes": parcela * (1 + parte), "meses": len(s) - 1, "fim": s.index[-1],
                       "juros": s["juros"].sum()})
    t = pd.DataFrame(linhas).set_index("parte")
    t["economia"] = t["juros"].iloc[0] - t["juros"]
    return t


def quitar_de_uma_vez(saldo_em_conta, devendo, despesa_do_mes):
    """O caixa que resta depois de pagar toda a dívida e quantos meses de despesa ele cobre."""
    resta = saldo_em_conta - devendo
    return {"resta": resta, "meses_de_despesa": _divide(resta, despesa_do_mes)}


def lucro_sem_divida(caixa):
    """Lucro médio por mês com a dívida e sem ela (sem parcela nem amortização), e a margem sem ela."""
    return {"com": float(caixa["resultado"].mean()), "sem": float(caixa["resultado_operacional"].mean()),
            "margem_sem": _divide(caixa["resultado_operacional"].sum(), caixa["entradas"].sum())}


def hora_clinica_mensal(movimentacoes, horas):
    """Hora clínica: custo fixo do mês ÷ (horas de cadeira do mês × 70%).

    Mostra quanto custa manter uma cadeira aberta por uma hora.
    """
    fixo = _por_mes(movimentacoes[(movimentacoes["tipo"] == "despesa") & (movimentacoes["grupo"] == "fixo")],
                    "mes", "valor", "fixo")
    disponivel = _por_mes(horas, "mes", "horas", "horas") * OCUPACAO_BASE_HORA_CLINICA
    return (fixo / disponivel).dropna().rename("hora_clinica").sort_index()


def lucro_por_procedimento(procedimentos, hora_clinica):
    """Lucro real de cada tipo de procedimento, comparado ao lucro que a clínica imaginava ter.

    custo = cadeira (hora clínica × duração) + dentista + material + laboratório + imposto.
    A clínica calculava só preço − dentista − laboratório, sem cadeira nem imposto.
    """
    p = procedimentos[~procedimentos["consulta"].astype(bool) & (procedimentos["valor_liquido"] > 0)]
    if p.empty:
        return pd.DataFrame()
    g = p.groupby("tipo").agg(preco_medio=("valor_liquido", "mean"), duracao_media=("duracao_min", "mean"),
                              dentista=("repasse", "mean"), laboratorio=("laboratorio", "mean"),
                              quantidade=("id_procedimento", "count"))
    g["cadeira"] = g["duracao_media"] / 60 * hora_clinica
    g["material"] = DENTAL_POR_ATENDIMENTO
    g["imposto"] = g["preco_medio"] * IMPOSTO
    g["custo"] = g[["cadeira", "dentista", "material", "laboratorio", "imposto"]].sum(axis=1)
    g["lucro_real"] = g["preco_medio"] - g["custo"]
    g["lucro_imaginado"] = g["preco_medio"] - g["dentista"] - g["laboratorio"]
    return g.sort_values("quantidade", ascending=False)


def antecipacao_e_juros_mensal(movimentacoes, emprestimo):
    """Custo da antecipação do cartão comparado aos juros do empréstimo, por mês.

    Os juros de cada mês são o saldo devedor anterior × taxa. A amortização extra diminui os juros seguintes.
    """
    m = movimentacoes
    antecipacao = _por_mes(m[m["grupo"] == "antecipacao"], "mes", "valor", "antecipacao")
    parcelas = _por_mes(m[(m["tipo"] == "despesa") & m["grupo"].isin(["financiamento", "amortizacao"])],
                        "mes", "valor", "pago").sort_index()
    juros = []
    if not emprestimo.empty and not parcelas.empty:
        e = emprestimo.iloc[0]
        saldo, taxa = float(e["valor"]), float(e["taxa_mensal"])
        for mes, pago in parcelas.items():
            j = saldo * taxa
            saldo -= pago - j
            juros.append((mes, j))
    juros = pd.DataFrame(juros, columns=["mes", "juros"]).set_index("mes")["juros"] if juros \
        else pd.Series(dtype=float, name="juros")
    return pd.concat([antecipacao, juros.rename("juros")], axis=1).fillna(0.0).sort_index()


# ---------------- Operacional ----------------

def ocupacao_mensal(agenda, horas, consultorios=CONSULTORIOS_ATENDIMENTO):
    """Taxa de ocupação dos consultórios de atendimento, em três partes.

    - real: horas de atendimento feito;
    - falsa: horas reservadas para quem faltou sem avisar;
    - ociosa: o resto das horas de cadeira disponíveis.
    A conta é da cadeira: um período que não abriu conta como ocioso.
    """
    a = agenda[agenda["id_consultorio"].isin(consultorios)]
    h = horas[horas["id_consultorio"].isin(consultorios)]
    disponivel = _por_mes(h, "mes", "horas", "disponivel")
    real = _por_mes(a[a["status"] == "realizado"], "mes", "duracao_min", "real") / 60
    falsa = _por_mes(a[a["status"] == "falta"], "mes", "duracao_min", "falsa") / 60
    t = pd.concat([disponivel, real, falsa], axis=1).fillna(0.0)
    t = t[t["disponivel"] > 0]
    out = pd.DataFrame({"real": t["real"] / t["disponivel"], "falsa": t["falsa"] / t["disponivel"]})
    out["ociosa"] = (1 - out["real"] - out["falsa"]).clip(lower=0)
    return out.sort_index()


def atendimentos_mensal(agenda):
    """Quantidade de agendamentos realizados em cada mês."""
    return agenda[agenda["status"] == "realizado"].groupby("mes").size().rename("atendimentos").sort_index()


def taxa_de_falta(agenda):
    """Falta: o paciente não veio e não avisou. Faltas ÷ (atendimentos realizados + faltas)."""
    realizados = (agenda["status"] == "realizado").sum()
    faltas = (agenda["status"] == "falta").sum()
    return _divide(faltas, realizados + faltas)


def receita_por_hora_de_cadeira(procedimentos, horas, consultorios=CONSULTORIOS_ATENDIMENTO):
    """Receita líquida dos consultórios de atendimento ÷ horas de cadeira disponíveis neles, por mês."""
    p = procedimentos[procedimentos["id_consultorio"].isin(consultorios)]
    h = horas[horas["id_consultorio"].isin(consultorios)]
    receita = _por_mes(p, "mes", "valor_liquido", "r")
    disponivel = _por_mes(h, "mes", "horas", "h")
    return (receita / disponivel).dropna().rename("receita_por_hora").sort_index()


def ticket_medio(procedimentos):
    """Receita líquida ÷ procedimentos executados, sem consultas nem atendimentos gratuitos."""
    p = procedimentos[~procedimentos["consulta"].astype(bool) & (procedimentos["valor_liquido"] > 0)]
    return _divide(p["valor_liquido"].sum(), len(p))


def produtividade_por_dentista(procedimentos):
    """Procedimentos, receita líquida e horas de atendimento de cada dentista."""
    g = procedimentos.groupby(["dentista", "especialidade"]).agg(
        procedimentos=("id_procedimento", "count"), receita=("valor_liquido", "sum"),
        horas=("duracao_min", lambda s: s.sum() / 60))
    g["receita_por_hora_atendida"] = g["receita"] / g["horas"]
    return g.sort_values("receita", ascending=False)


# ---------------- Comercial ----------------

def taxa_de_fechamento(consultas, por=None):
    """Consultas que viraram tratamento ÷ total de consultas. Com `por`, uma taxa por grupo."""
    if por is None:
        return _divide(consultas["fechou"].astype(bool).sum(), len(consultas))
    return consultas.groupby(por)["fechou"].apply(lambda s: s.astype(bool).mean()).rename("taxa_de_fechamento")


def funil_por_canal(consultas):
    """Consultas, fechamentos, taxa de fechamento e valor fechado de cada canal de captação."""
    g = consultas.groupby("canal").agg(consultas=("id_consulta", "count"),
                                       fechamentos=("fechou", lambda s: int(s.astype(bool).sum())),
                                       valor_fechado=("valor_fechado", "sum"))
    g["taxa_de_fechamento"] = g["fechamentos"] / g["consultas"]
    g["participacao_no_valor"] = g["valor_fechado"] / g["valor_fechado"].sum() if g["valor_fechado"].sum() else 0.0
    return g.sort_values("valor_fechado", ascending=False)


def dependencia_do_maior_canal(consultas):
    """Parte do valor fechado que veio do canal mais forte. Quanto maior, mais frágil a venda."""
    valor = consultas.groupby("canal")["valor_fechado"].sum()
    return _divide(valor.max(), valor.sum()) if len(valor) else 0.0


def valor_fechado_por_dia(consultas, horas):
    """Valor fechado nas consultas ÷ dias de trabalho do mês. É o indicador da dentista de consultas."""
    dias = horas[horas["id_consultorio"] == 1].groupby("mes")["data"].nunique()
    valor = _por_mes(consultas, "mes", "valor_fechado", "v")
    return (valor / dias).dropna().rename("valor_fechado_por_dia").sort_index()


# ---------------- Cobrança ----------------

def _carne_vencido(parcelas, contar_renegociadas=False):
    """Parcelas de carnê vencidas há mais de 2 dias.

    Por padrão, as trocadas por renegociação ficam de fora: a dívida passa para as parcelas novas.
    """
    p = parcelas[parcelas["credito_proprio"].astype(bool)]
    if not contar_renegociadas:
        p = p[~p["substituida"].astype(bool)]
    return p[(p["data_referencia"] - p["vencimento"]).dt.days > DIAS_SEM_COBRANCA]


def inadimplencia(parcelas, contar_renegociadas=False):
    """Inadimplência: valor de carnê vencido e não pago ÷ valor de carnê que já venceu.

    O cartão de crédito não entra, porque o risco é da operadora. As parcelas com 1 ou 2 dias
    ficam de fora, porque o boleto pode estar compensando. Com contar_renegociadas=True, a parcela
    vencida que foi renegociada conta como não paga (a leitura mais dura).
    """
    v = _carne_vencido(parcelas, contar_renegociadas)
    aberto = (v["valor"] - v["valor_pago"]).clip(lower=0).sum()
    return _divide(aberto, v["valor"].sum())


def inadimplencia_por_mes_de_vencimento(parcelas):
    """Inadimplência das parcelas de carnê que venceram em cada mês."""
    v = _carne_vencido(parcelas).assign(aberto=lambda d: (d["valor"] - d["valor_pago"]).clip(lower=0))
    g = v.groupby("mes_vencimento")[["aberto", "valor"]].sum()
    return (g["aberto"] / g["valor"]).rename("inadimplencia").sort_index()


FAIXAS = ["vencido", "curto prazo", "médio prazo", "longo prazo"]


def aging(parcelas):
    """Valor em aberto do carnê em cada faixa de atraso da clínica (não as faixas genéricas de 30/60/90)."""
    p = parcelas[parcelas["credito_proprio"].astype(bool) & parcelas["faixa"].notna()]
    aberto = (p["valor"] - p["valor_pago"]).clip(lower=0)
    return aberto.groupby(p["faixa"]).sum().reindex(FAIXAS, fill_value=0.0).rename("em_aberto")


def prazo_medio_de_recebimento(parcelas):
    """Dias, em média, entre o vencimento e o pagamento das parcelas de carnê pagas, pesado pelo valor."""
    p = parcelas[parcelas["credito_proprio"].astype(bool) & parcelas["dias_ate_pagar"].notna()]
    return _divide((p["dias_ate_pagar"] * p["valor"]).sum(), p["valor"].sum())


def taxa_de_recuperacao(parcelas):
    """Das parcelas de carnê que atrasaram mais de 2 dias, quanto do valor acabou pago."""
    p = parcelas[parcelas["credito_proprio"].astype(bool) & ~parcelas["substituida"].astype(bool)]
    atrasou_e_pagou = p[p["dias_ate_pagar"].fillna(-1) > DIAS_SEM_COBRANCA]
    em_aberto = p[p["dias_atraso"] > DIAS_SEM_COBRANCA]
    recuperado = atrasou_e_pagou["valor"].sum()
    return _divide(recuperado, recuperado + em_aberto["valor"].sum())


def mensalidade_nao_cobrada(ortodontia):
    """Mensalidades da ortodontia convencional que não foram cobradas porque o paciente não veio.

    Não é inadimplência: no modelo antigo a cobrança só nasce na visita.
    """
    valor = ortodontia["mensalidade"].where(~ortodontia["cobrado"].astype(bool), 0.0)
    return valor.groupby(ortodontia["mes"]).sum().rename("nao_cobrado").astype(float).sort_index()


def mensalidade_cobrada(ortodontia):
    """Mensalidades da ortodontia convencional que foram cobradas em cada mês."""
    valor = ortodontia["mensalidade"].where(ortodontia["cobrado"].astype(bool), 0.0)
    return valor.groupby(ortodontia["mes"]).sum().rename("cobrado").astype(float).sort_index()


# ---------------- Antes e depois ----------------

def inicio_das_mudancas(marcos):
    """A primeira data das mudanças comerciais e de gestão (o empréstimo, de 2024, fica de fora)."""
    return pd.Timestamp(marcos.loc[~marcos["area"].isin(["caixa", "emprestimo"]), "data_inicio"].min())


def comparar_antes_depois(serie, inicio, meses=6):
    """Média mensal dos meses antes e dos meses depois da data (6 e 6, por padrão), e a variação."""
    s = serie.copy()
    s.index = pd.to_datetime(s.index)
    antes = s[(s.index < inicio) & (s.index >= inicio - pd.DateOffset(months=meses))]
    depois = s[(s.index >= inicio) & (s.index < inicio + pd.DateOffset(months=meses))]
    a, d = float(antes.mean()) if len(antes) else 0.0, float(depois.mean()) if len(depois) else 0.0
    return {"antes": a, "depois": d, "variacao": _divide(d - a, abs(a)) if a else 0.0}


def filtrar_periodo(df, inicio, fim, coluna="mes"):
    """Linhas cujo mês está entre inicio e fim (inclusive)."""
    datas = pd.to_datetime(df[coluna])
    return df[(datas >= pd.Timestamp(inicio)) & (datas <= pd.Timestamp(fim))]


# Períodos da análise: as fases do cenário e as mudanças
FASES = {
    "Crescimento": ("2024-01-01", "2024-08-01"),
    "Expansão": ("2024-09-01", "2025-02-01"),
    "Instabilidade": ("2025-03-01", "2025-09-01"),
    "Depois das mudanças": ("2025-10-01", "2026-03-01"),
}


def media_por_fase(serie):
    """Média mensal de uma série em cada fase da análise."""
    s = serie.copy()
    s.index = pd.to_datetime(s.index)
    return pd.Series({f: float(s[(s.index >= a) & (s.index <= b)].mean()) for f, (a, b) in FASES.items()})


def meses_no_vermelho(serie):
    """Quantos meses tiveram resultado negativo."""
    return int((serie < 0).sum())
