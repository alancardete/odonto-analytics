import pandas as pd
import streamlit as st

from comum import (AZUL, DOURADO, RAMPA, TINTA_2, cartoes, contexto, cores_periodo, faixa, figura, k, kpi, marcar,
                   mes_ano, mil, mostrar, no_periodo, pct, pp, real, secao)

c = contexto()
d, marco = c["d"], c["marco"]
p = d["parcela"]
pa, pd_ = p[p["vencimento"] < marco["credito"]], p[p["vencimento"] >= marco["credito"]]
inad_a, inad_d = k.inadimplencia(pa), k.inadimplencia(pd_)
inad_rd = k.inadimplencia(pd_, contar_renegociadas=True)
rec_a, rec_d = k.taxa_de_recuperacao(pa), k.taxa_de_recuperacao(pd_)
dias_a, dias_d = k.prazo_medio_de_recebimento(pa), k.prazo_medio_de_recebimento(pd_)
nc, cob = k.mensalidade_nao_cobrada(d["ortodontia_mes"]), k.mensalidade_cobrada(d["ortodontia_mes"])
ag = k.aging(p)
em_atraso = ag.sum()

faixa("Cobrança · Inadimplência",
      f"A inadimplência do carnê caiu de {pct(inad_a)} para {pct(inad_d)} com score, "
      "entrada integral e régua de cobrança.",
      f"Antes: parcelas vencidas de {mes_ano(p.loc[p['credito_proprio'].astype(bool), 'vencimento'].min())} a "
      f"{mes_ano(marco['credito'] - pd.DateOffset(days=1))}. Depois: de {mes_ano(marco['credito'])} a "
      f"{mes_ano(c['ultimo'])}. Inadimplência: carnê vencido há mais de 2 dias e não pago ÷ "
      "carnê que já venceu.")

m = st.columns(4)
kpi(m[0], "Inadimplência do carnê", pct(inad_d), pp(inad_d - inad_a), melhor="desce", compara=f"antes {pct(inad_a)}",
    ajuda=f"Contando as parcelas renegociadas como não pagas, fica em {pct(inad_rd)}.")
kpi(m[1], "Recuperação de atrasos", pct(rec_d), pp(rec_d - rec_a), compara=f"antes {pct(rec_a)}",
    ajuda="Das parcelas que atrasaram mais de 2 dias, quanto do valor foi pago.")
kpi(m[2], "Dias até pagar", f"{dias_d:.1f}".replace(".", ","),
    f"{dias_d - dias_a:+.1f}".replace(".", ",").replace("-", "−"), melhor="desce",
    compara=f"antes {dias_a:.1f}".replace(".", ","), ajuda="Dias entre o vencimento e o pagamento, pesado pelo valor.")
kpi(m[3], "Carnê em atraso", real(em_atraso), compara=f"{pct(ag['longo prazo'] / em_atraso, 0)} há mais de 60 dias",
    ajuda="Tudo o que está vencido e não pago no fim de mar/2026, somando os atrasos desde 2024.")

st.write("")
with st.container(border=True):
    serie = no_periodo(k.inadimplencia_por_mes_de_vencimento(p), c)
    fig = figura("Todos os meses depois da mudança ficaram abaixo dos meses de antes" if serie[serie.index >= marco["credito"]].max()
                 < serie[serie.index < marco["credito"]].min() else "Inadimplência por mês de vencimento", 370)
    fig.add_bar(x=serie.index, y=serie, marker_color=cores_periodo(serie.index, marco["credito"]),
                hovertemplate="%{x|%m/%Y}: %{y:.1%}<extra></extra>")
    fig.update_layout(yaxis_tickformat=".0%", showlegend=False, hovermode="closest")
    marcar(fig, marco["credito"] - pd.DateOffset(days=15), "score e cobrança diária")
    mostrar(fig)
    st.caption("Régua de cobrança: a sequência de contatos com o paciente, com dia certo para cada um conforme o "
               f"atraso aumenta. As parcelas mais novas tiveram menos tempo para atrasar: parte da queda pode vir disso. Contando as "
               f"renegociadas como não pagas, o depois fica em {pct(inad_rd)}.")

with st.container(border=True):
    parte = ag["longo prazo"] / em_atraso
    fig = figura(f"{pct(parte, 0)} do atraso é dívida antiga, com mais de 60 dias", 270)
    nomes = {"vencido": "Vencido (1 a 2 dias)", "curto prazo": "Curto (3 a 15 dias)",
             "médio prazo": "Médio (16 a 60 dias)", "longo prazo": "Longo (mais de 60 dias)"}
    fig.add_bar(y=[nomes[x] for x in ag.index], x=ag.values, orientation="h", marker_color=RAMPA[: len(ag)],
                text=[f"<b>{real(v)}</b>" for v in ag.values], textposition="outside", cliponaxis=False,
                textfont=dict(size=13, color=TINTA_2), hovertemplate="R$ %{x:,.0f}<extra></extra>")
    fig.update_layout(showlegend=False, hovermode="closest", margin=dict(r=80))
    fig.update_xaxes(showticklabels=False)
    fig.update_yaxes(tickformat=None, showgrid=False, autorange="reversed", tickfont=dict(size=13))
    mostrar(fig)
    st.caption("A faixa longa soma tudo o que ficou sem pagar desde 2024, enquanto as curtas juntam só alguns dias. "
               "É a dívida mais difícil de receber e segue para a cobrança jurídica.")

secao("Ortodontia: quanto se perdia quando o paciente faltava?")
antigas = nc[nc.index < marco["ortodontia"]]
total = antigas + cob.reindex(antigas.index)
col1, col2 = st.columns([2.2, 1])
with col1.container(border=True):
    nc_p, cob_p = no_periodo(nc, c), no_periodo(cob, c)
    fig = figura("O dinheiro que a clínica nem chegava a cobrar", 380)
    fig.add_bar(x=cob_p.index, y=cob_p, name="Mensalidade cobrada", marker_color=AZUL, hovertemplate="R$ %{y:,.0f}")
    fig.add_bar(x=nc_p.index, y=nc_p, name="Não cobrada: o paciente faltou", marker_color=DOURADO,
                text=[f"<b>{v / 1000:.1f}</b>".replace(".", ",") if v > 0 else "" for v in nc_p]
                if len(nc_p) <= 12 else None, textposition="outside", textfont=dict(size=13, color=TINTA_2),
                hovertemplate="R$ %{y:,.0f}")
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    marcar(fig, marco["ortodontia"] - pd.DateOffset(days=15), "cobrança<br>todo mês")
    mostrar(fig)
    st.caption("Em cima de cada barra, o valor não cobrado no mês, em R$ mil. O total diminui aos poucos porque há "
               "cada vez menos pacientes com aparelho convencional.")
with col2:
    cartoes([
        ("O problema", "No aparelho convencional, a clínica só cobrava quando o paciente vinha. Se ele faltava, "
                       "o mês passava sem cobrança."),
        (f"{mil(antigas.sum())} não cobrados", f"De {mes_ano(antigas.index.min())} a {mes_ano(antigas.index.max())}: "
         f"{real(antigas.mean())} por mês, ou {pct(antigas.sum() / total.sum(), 0)} das mensalidades."),
        ("A solução", f"Desde {mes_ano(marco['ortodontia'])}, a mensalidade é cobrada todo mês, com ou sem visita. "
                      "O valor não cobrado foi a zero."),
    ])
