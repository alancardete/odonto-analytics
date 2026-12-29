import pandas as pd
import streamlit as st

from comum import (AZUL, CINZA_CLARO, DOURADO, JANELA, TINTA_2, contexto, faixa, figura, k, kpi, marcar, mes_ano, mostrar,
                   pct, pp, real, secao, var)

c = contexto()
d, f, inicio = c["d"], c["f"], c["inicio"]

oc_real = k.ocupacao_mensal(d["agenda"], d["horas_cadeira"])["real"]
oc_c = k.comparar_antes_depois(oc_real, inicio)
oc_3 = k.comparar_antes_depois(k.ocupacao_mensal(d["agenda"], d["horas_cadeira"], consultorios=(1, 2, 3))["real"],
                               inicio)
pico = oc_real[oc_real.index >= inicio]

faixa("Operação · Cadeira ociosa",
      f"Com a agenda reprogramada, a ocupação real passou de {pct(oc_c['antes'], 0)} para "
      f"{pct(oc_c['depois'], 0)} e chegou a {pct(pico.max(), 0)} em {mes_ano(pico.idxmax())}.",
      "A meta era 60% a 65%, sem lotar a cadeira. Ocupação dos consultórios de atendimento (2 e 3).")

dentista = st.selectbox("Dentista", ["Todos"] + sorted(d["agenda"]["dentista"].unique()))
if dentista == "Todos":
    salas, sua_agenda, proc = (2, 3), d["agenda"], f["procedimento"]
    nome_salas = "consultórios 2 e 3"
else:
    sua_agenda = d["agenda"][d["agenda"]["dentista"] == dentista]
    proc = f["procedimento"][f["procedimento"]["dentista"] == dentista]
    salas = tuple(sorted(int(s) for s in sua_agenda["id_consultorio"].unique()))
    nome_salas = "consultório " + " e ".join(str(s) for s in salas)
    colegas = sorted(set(d["agenda"].loc[d["agenda"]["id_consultorio"].isin(salas), "dentista"]) - {dentista})
    st.caption(f"{dentista} atende no {nome_salas}" + (f", dividido com {' e '.join(colegas)}" if colegas else "")
               + ". A ocupação e a receita por hora são do consultório; atendimentos e faltas são só de quem foi "
               "escolhido.")

oc_sala = k.comparar_antes_depois(k.ocupacao_mensal(d["agenda"], d["horas_cadeira"], consultorios=salas)["real"], inicio)
atend = k.comparar_antes_depois(k.atendimentos_mensal(sua_agenda), inicio)
rph = k.comparar_antes_depois(k.receita_por_hora_de_cadeira(d["procedimento"], d["horas_cadeira"], salas), inicio)
falta_a = k.taxa_de_falta(k.filtrar_periodo(sua_agenda, c["antes_de"], inicio - pd.DateOffset(days=1)))
falta_d = k.taxa_de_falta(k.filtrar_periodo(sua_agenda, inicio, c["ultimo"]))

hora = k.comparar_antes_depois(k.hora_clinica_mensal(d["movimentacao"], d["horas_cadeira"]), inicio)["depois"]
faltas_d = sua_agenda[(sua_agenda["mes"] >= inicio) & (sua_agenda["status"] == "falta")]
perdidas = faltas_d["duracao_min"].sum() / 60 / JANELA
horas_txt = {0: "Menos de 1 hora de cadeira perdida por mês.", 1: "É 1 hora de cadeira perdida por mês."}.get(
    round(perdidas), f"São {perdidas:.0f} horas de cadeira perdidas por mês.")

m = st.columns(4)
kpi(m[0], "Ocupação da cadeira", pct(oc_sala["depois"]), pp(oc_sala["depois"] - oc_sala["antes"]),
    compara=f"antes {pct(oc_sala['antes'])}" + (
        f". Faltam {(0.60 - oc_sala['depois']) * 100:.0f} p.p. para a meta." if dentista == "Todos"
        and oc_sala["depois"] < 0.60 else ""),
    ajuda=f"De cada 100 horas de cadeira abertas, quantas tiveram atendimento ({nome_salas}).")
kpi(m[1], "Atendimentos por mês", f"{atend['depois']:.0f}", var(atend["variacao"]),
    compara=f"antes {atend['antes']:.0f}, com as mesmas cadeiras.", ajuda="Agendamentos realizados, incluindo as consultas.")
kpi(m[2], "Receita por hora de cadeira", real(rph["depois"]), var(rph["variacao"]),
    compara=f"antes {real(rph['antes'])}." + (
        f" A hora clínica custa {real(hora)}." if dentista == "Todos" else ""), ajuda=f"Receita líquida ÷ horas de cadeira abertas ({nome_salas}).")
kpi(m[3], "Taxa de falta", pct(falta_d), pp(falta_d - falta_a), melhor="desce",
    compara=f"antes {pct(falta_a)}. {horas_txt}",
    ajuda="Paciente que não veio e não avisou ÷ (realizados + faltas).")

st.write("")
with st.container(border=True):
    oc = k.ocupacao_mensal(f["agenda"], f["horas_cadeira"], consultorios=salas)
    vazia = k.comparar_antes_depois(
        k.ocupacao_mensal(d["agenda"], d["horas_cadeira"], consultorios=salas)["ociosa"], inicio)
    fig = figura(f"A cadeira ficava vazia {pct(vazia['antes'], 0)} do tempo; agora, {pct(vazia['depois'], 0)} "
                 f"({nome_salas})", 400)
    fig.add_bar(x=oc.index, y=oc["real"], name="Com paciente", marker_color=AZUL, hovertemplate="%{y:.0%}")
    fig.add_bar(x=oc.index, y=oc["falsa"], name="Reservada, mas o paciente faltou", marker_color=DOURADO,
                hovertemplate="%{y:.0%}")
    fig.add_bar(x=oc.index, y=oc["ociosa"], name="Vazia", marker_color=CINZA_CLARO, hovertemplate="%{y:.0%}")
    fig.update_layout(barmode="stack", yaxis_tickformat=".0%", legend_traceorder="normal")
    if dentista == "Todos":
        for y in (0.60, 0.65):
            fig.add_hline(y=y, line_color=TINTA_2, line_width=1, line_dash="dash", layer="above")
        fig.add_annotation(x=oc.index.min(), y=0.65, text="<b>meta 60–65%</b>", showarrow=False, yanchor="bottom",
                           xanchor="left", bgcolor="white", font=dict(size=11, color=TINTA_2))
    marcar(fig, c["marco"]["agenda"] - pd.DateOffset(days=15), "agenda nova")
    mostrar(fig)
    st.caption(f"Desde {mes_ano(c['marco']['agenda'])}, o clínico geral faz a consulta nos dias em que a dentista "
               "de consultas não atende. O pós-consulta continua com ela. Contando também o consultório de consultas, "
               f"a ocupação dos 3 foi de {pct(oc_3['antes'], 0)} para {pct(oc_3['depois'], 0)}.")

secao("Produtividade por dentista")
with st.container(border=True):
    prod = k.produtividade_por_dentista(proc).reset_index().rename(columns={
        "dentista": "Dentista", "especialidade": "Especialidade", "procedimentos": "Procedimentos",
        "receita": "Receita", "horas": "Horas atendidas", "receita_por_hora_atendida": "Receita por hora"})
    st.dataframe(prod.style.format({"Receita": real, "Horas atendidas": "{:.0f}", "Receita por hora": real}),
                 width="stretch", hide_index=True)
    if dentista == "Todos":
        t = prod[prod["Especialidade"] != "Consultas"].sort_values("Receita por hora")
        pior, melhor = t.iloc[0], t.iloc[-1]
        st.caption(f"{melhor['Especialidade']} é o que mais rende por hora atendida ({real(melhor['Receita por hora'])}) "
                   f"e {pior['Especialidade'].lower()} o que menos rende ({real(pior['Receita por hora'])}). A consulta "
                   "rende pouco sozinha: o papel dela é trazer os tratamentos.")
