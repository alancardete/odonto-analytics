import pandas as pd
import streamlit as st

from comum import (ANTES, AZUL, AZUL_CLARO, DOURADO, MARINHO, ROSADO, TINTA_2, VERMELHO, cartoes, contexto,
                   faixa, figura, k, kpi, marcar, mes_ano, mil, mostrar, pct, pp, real, secao)

c = contexto()
d, f, inicio, antes_de = c["d"], c["f"], c["inicio"], c["antes_de"]
mov = d["movimentacao"]
caixa = k.caixa_mensal(mov)
cx_a, cx_d = caixa[(caixa.index >= antes_de) & (caixa.index < inicio)], caixa[caixa.index >= inicio]
fixo, empate = k.custo_fixo_mensal(mov), k.ponto_de_empate_mensal(mov)
hora_a = k.comparar_antes_depois(k.hora_clinica_mensal(mov, d["horas_cadeira"]), inicio)["antes"]
margem_a, margem_d = k.margem_do_resultado(cx_a), k.margem_do_resultado(cx_d)
peso_a, peso_d = (k.peso_do_custo_fixo(fixo[x.index], x["entradas"]) for x in (cx_a, cx_d))
folga_a, folga_d = (k.folga_sobre_o_empate(x["entradas"], empate[x.index]) for x in (cx_a, cx_d))
cobre_a, cobre_d = k.cobertura_da_divida(cx_a), k.cobertura_da_divida(cx_d)

faixa("Financeiro · Gastos e caixa",
      f"Antes, a clínica perdia {real(-margem_a * 100)} a cada R$ 100 que entravam. Agora, lucra {real(margem_d * 100)}.",
      f"Antes: {c['ANTES']}. Depois: {c['DEPOIS']}.")

m = st.columns(4)
kpi(m[0], "A clínica dá lucro?", pct(margem_d), pp(margem_d - margem_a),
    compara=f"de margem de lucro. Antes, {pct(margem_a)}: prejuízo.",
    ajuda="Lucro ÷ entradas. Aqui, lucro é o que sobra no caixa depois das despesas, da parcela e da amortização do empréstimo.")
kpi(m[1], "Quanto a entrada pode cair?", pct(folga_d), pp(folga_d - folga_a),
    compara=f"até chegar ao prejuízo. Antes, ela precisava subir {pct(-folga_a, 0)}.",
    ajuda="Distância entre as entradas e o ponto de empate, o valor em que a clínica fecha no zero.")
kpi(m[2], "O custo fixo ainda pesa?", pct(peso_d), pp(peso_d - peso_a), melhor="desce",
    compara=f"do que entra vai para ele. Antes, {pct(peso_a, 0)}.",
    ajuda="Custo fixo ÷ entradas. Aluguel, salários, marketing e as contas que não dependem da venda.")
kpi(m[3], "O empréstimo cabe no caixa?", f"{cobre_d:.1f} vezes".replace(".", ","),
    compara="a dívida do mês, em média. Antes, " + ("não pagava nem uma." if cobre_a < 1 else
                                                               f"{cobre_a:.1f}.".replace(".", ",")),
    ajuda="Entradas menos despesas, antes da dívida, ÷ parcela mais amortização extra.")

st.write("")
with st.container(border=True):
    cx = caixa[(caixa.index >= c["de"]) & (caixa.index <= c["ate"])]
    sempre = (cx_d["resultado"] > 0).all()
    fig = figura(f"Desde {mes_ano(inicio)}, entra mais do que sai todos os meses" if sempre
                 else "Entradas, saídas e saldo de cada mês", 430)
    poucos = len(cx) <= 12
    for nome, cor, saldo in [("Saldo positivo", "#a9c3e4", cx["resultado"].clip(lower=0)),
                             ("Saldo negativo", ROSADO, cx["resultado"].clip(upper=0))]:
        saldo = saldo[saldo != 0]
        rotulo = [f"<b>{mil(v).replace('R$ ', '').replace(' mil', '')}</b>" for v in saldo] if poucos else None
        fig.add_bar(x=saldo.index, y=saldo, name=nome, marker_color=cor, text=rotulo, textposition="outside",
                    textfont=dict(size=12, color=TINTA_2), hovertemplate="R$ %{y:,.0f}")
    fig.add_scatter(x=cx.index, y=cx["entradas"], name="Entradas", line=dict(color=AZUL, width=3),
                    mode="lines+markers", marker=dict(size=7), hovertemplate="R$ %{y:,.0f}")
    fig.add_scatter(x=cx.index, y=cx["entradas"] - cx["resultado"], name="Saídas",
                    line=dict(color=VERMELHO, width=3), mode="lines+markers", marker=dict(size=7),
                    hovertemplate="R$ %{y:,.0f}")
    fig.update_layout(bargap=0.45, barmode="relative")
    marcar(fig, inicio - pd.DateOffset(days=15))
    mostrar(fig)
    st.caption("As barras são o saldo do mês: entradas menos saídas" + (", em R$ mil. " if poucos else ". ")
               + "As saídas já incluem a parcela e a amortização do empréstimo.")

e = d["emprestimo"].iloc[0]
aj = k.antecipacao_e_juros_mensal(mov, d["emprestimo"])
antecipacao = aj.loc[aj["antecipacao"] > 0, "antecipacao"].mean()
faixas = d["faixa_amortizacao"].sort_values("crescimento_minimo")
regra = k.regra_de_amortizacao(caixa, faixas)
divida = k.saldo_devedor(mov, d["emprestimo"])
parcela, taxa, valor, hoje = caixa["parcela_emprestimo"].max(), e["taxa_mensal"], e["valor"], divida.index[-1]
falta, pago = divida.iloc[-1], valor - divida.iloc[-1]
minimo = faixas["parte_da_parcela"].iloc[0]
reforma = mov.loc[mov["grupo"] == "investimento", "valor"].sum()
so_parcela = k.simular_divida(valor, taxa, parcela, 0.0, e["data_contratacao"])
previsto = k.simular_divida(falta, taxa, parcela, parcela * minimo, hoje)
antes_do_prazo = len(so_parcela) - len(divida) - len(previsto) + 1
poupa = so_parcela["juros"].sum() - aj["juros"].sum() - previsto["juros"].sum()
curto = lambda v: mil(v).replace(",0 ", " ")
secao("Como quitar o empréstimo o mais rápido possível?")
cartoes([
    ("O problema", f"Em {mes_ano(e['data_contratacao'])}, a clínica trocou a antecipação do cartão, que custava "
                   f"{real(antecipacao)} por mês, por um empréstimo de {curto(valor)}: {curto(reforma)} para a reforma e "
                   f"{curto(valor - reforma)} de giro. Só com a parcela de {real(parcela)}, a dívida iria até "
                   f"{mes_ano(so_parcela.index[-1])}."),
    ("A solução", f"Desde {mes_ano(regra.index[0])}, a amortização é uma conta fixa: no mínimo {pct(minimo, 0)} de uma "
                  f"parcela a mais ({real(parcela * minimo)}) todo mês. Quando o lucro do mês cresce, paga mais. "
                  "Nesta regra, lucro do mês = o que sobra no caixa depois da parcela."),
    ("Quanto já foi pago", f"{curto(pago)} da dívida até {mes_ano(hoje)}, ou {pct(pago / valor, 0)}. Só nos "
                           f"{len(regra)} meses do plano foram {curto(divida[regra.index[0] - pd.DateOffset(months=1)] - falta)}."),
    ("Quanto falta", f"{curto(falta)}. Pagando só o mínimo daqui para a frente, a dívida acaba em "
                     f"{mes_ano(previsto.index[-1])}, em {len(previsto) - 1} meses. Se o lucro do mês crescer, acaba antes."),
], numerar=True)
st.write("")
with st.container(border=True):
    fig = figura(f"Com o plano, a dívida acaba {antes_do_prazo} meses antes e poupa {curto(poupa)} de juros", 380)
    for nome, serie, cor, traco in [("Se pagasse só a parcela", so_parcela["saldo"], ANTES, "dot"),
                                    ("Dívida", divida, AZUL, "solid"),
                                    ("Previsto, só com o mínimo", previsto["saldo"], AZUL_CLARO, "dot")]:
        fig.add_scatter(x=serie.index, y=serie, name=nome, mode="lines", line=dict(color=cor, width=4, dash=traco),
                        hovertemplate="R$ %{y:,.0f}")
    for quando, cor in [(previsto.index[-1], AZUL), (so_parcela.index[-1], TINTA_2)]:
        fig.add_annotation(x=quando, y=0, text=f"<b>quitada<br>{mes_ano(quando)}</b>", showarrow=False, yshift=26,
                           xshift=24, font=dict(size=12, color=cor))
    fig.add_annotation(x=hoje, y=falta, text=f"<b>faltam<br>{curto(falta)}</b>", showarrow=False, xshift=-32, yshift=-20,
                       font=dict(size=12, color=AZUL))
    fig.update_yaxes(title="Quanto ainda se deve (R$)", rangemode="tozero")
    marcar(fig, regra.index[0] - pd.DateOffset(days=15), "início do plano")
    mostrar(fig)

with st.container(border=True):
    fig = figura("Quanto mais o lucro do mês cresce, mais a clínica amortiza", 360)
    fig.add_bar(x=regra.index, y=[parcela] * len(regra), name="Parcela", marker_color=ANTES,
                hovertemplate="R$ %{y:,.0f}")
    fig.add_bar(x=regra.index, y=regra["valor"], name="Amortização", marker_color=AZUL, hovertemplate="R$ %{y:,.0f}",
                text=[f"<b>+{pct(p, 0)}</b>" for p in regra["parte"]], textposition="outside",
                textfont=dict(size=13, color=AZUL))
    cresceu = ["prejuízo" if lucro < 0 else "após<br>prejuízo" if pd.isna(v) else f"lucro<br>{'+' if v >= 0 else '−'}{pct(abs(v), 0)}"
               for lucro, v in zip(regra["lucro"], regra["cresceu"])]
    fig.update_xaxes(tickangle=0, tickvals=regra.index,
                     ticktext=[f"{mes_ano(m).replace('/20', '/')}<br>{v}" for m, v in zip(regra.index, cresceu)])
    fig.update_yaxes(range=[0, parcela * 3])
    fig.update_layout(barmode="stack", legend_traceorder="normal", legend_y=-0.3)
    mostrar(fig)
    def degrau(f):
        c0 = f["crescimento_minimo"]
        return (f"cresceu {pct(c0, 0)} ou mais" if c0 else "qualquer resultado (o mínimo)")
    st.caption("A regra compara o lucro do mês ao do mês anterior. " + " · ".join(
        f"{degrau(f).capitalize()}: +{pct(f['parte_da_parcela'], 0)} da parcela, "
        f"{1 + f['parte_da_parcela']:.1f} parcelas no total".replace(".", ",") for _, f in faixas.iterrows()) + ".")

    st.markdown(f"**Daqui para a frente: como quitar os {curto(falta)} que faltam?**")
    partes = [0.0, *faixas["parte_da_parcela"]]
    planos = k.planos_ate_quitar(falta, taxa, parcela, hoje, partes)
    nomes = ["Só a parcela", f"Mínimo (+{pct(minimo, 0)})"] + [f"Todo mês +{pct(p, 0)}" for p in partes[2:]]
    tabela = pd.DataFrame({
        "Amortização": nomes,
        "Total por mês": planos["por_mes"].map(real).values,
        "Acaba em": [f"{mes_ano(p['fim'])} ({int(p['meses'])} meses)" for _, p in planos.iterrows()],
        "Juros que faltam": planos["juros"].map(real).values,
    })
    em_conta = k.saldo_acumulado(mov).iloc[-1]
    vista = k.quitar_de_uma_vez(em_conta, falta, cx_d["despesas_operacionais"].mean())
    if vista["resta"] > 0:
        tabela.loc[len(tabela)] = ["Tudo de uma vez", f"{real(falta)}, uma só vez", f"{mes_ano(hoje)} (na hora)", real(0)]
    st.dataframe(tabela.style.apply(lambda l: ["background-color: #e6eefb; font-weight: 600"
                                               if l.name == 1 else ""] * len(l), axis=1),
                 hide_index=True, width="stretch")
    st.caption("Previsão a partir da dívida atual. Em azul, o mínimo do plano: o prazo real fica entre ele e a linha "
               f"de +{pct(partes[-1], 0)}, conforme o lucro do mês.")
    if vista["resta"] > 0:
        st.info(f"**E quitar tudo de uma vez?** Em {mes_ano(hoje)}, a clínica tem {curto(em_conta)} em conta. Pagando os "
                f"{curto(falta)}, a dívida acaba na hora e poupa {curto(planos['juros'].iloc[1])} de juros em relação ao "
                f"mínimo. Restam {curto(vista['resta'])}, que cobrem "
                f"cerca de {vista['meses_de_despesa']:.0f} mês de despesas. "
                "É o caminho mais rápido, mas deixa pouca reserva se vier um mês fraco.", icon=":material/payments:")

with st.container(border=True):
    livre, livre_antes = k.lucro_sem_divida(cx_d), k.lucro_sem_divida(cx_a)
    fig = figura(f"Com a dívida quitada, o lucro seria de {mil(livre['sem'])} por mês, e não de {mil(livre['com'])}", 360)
    na_divida = cx_d["resultado_operacional"] - cx_d["resultado"]
    fig.add_bar(x=cx_d.index, y=cx_d["resultado"], name="Lucro hoje, pagando a dívida", marker_color=AZUL,
                hovertemplate="R$ %{y:,.0f}")
    fig.add_bar(x=cx_d.index, y=na_divida, name="O que vai para a dívida e viraria lucro", marker_color=DOURADO,
                hovertemplate="R$ %{y:,.0f}", textposition="outside", textfont=dict(size=13, color=TINTA_2),
                text=[f"<b>{mil(v).replace('R$ ', '').replace(' mil', '')}</b>" for v in cx_d["resultado_operacional"]])
    fig.update_xaxes(tickvals=cx_d.index, ticktext=[mes_ano(m) for m in cx_d.index])
    fig.update_yaxes(range=[0, cx_d["resultado_operacional"].max() * 1.15])
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    mostrar(fig)
    texto = (f"Em cima de cada barra, o lucro com a dívida quitada, em R$ mil. No ritmo destes {len(cx_d)} meses, "
             f"seriam {curto(livre['sem'] * 12)} em um ano, ou {pct(livre['margem_sem'], 0)} do que entra. "
             "A parte da parcela que abate a dívida sai do caixa, mas não é despesa; só os juros são. ")
    if vista["resta"] > 0 and livre["sem"] > 0:
        texto += (f"Quitando tudo de uma vez, o lucro repõe os {curto(falta)} em cerca de "
                  f"{falta / livre['sem']:.0f} meses. ")
    if livre_antes["sem"] < 0:
        texto += (f"Antes das mudanças, dos {mil(-livre_antes['com'])} de perda média por mês, {mil(livre_antes['sem'] - livre_antes['com'])} "
                  "iam para a dívida. Mesmo sem ela, a clínica não teria lucro: a média seria de "
                  f"{mil(livre_antes['sem'])}.")
    st.caption(texto)
    st.caption(f"Vale para a dívida já quitada e supõe que o ritmo destes {len(cx_d)} meses continue. Não é o mesmo que "
               "nunca ter feito o empréstimo: nesse caso, a clínica ainda pagaria a antecipação do cartão.")

secao("O preço cobria todos os custos?")
with st.container(border=True):
    g = k.lucro_por_procedimento(k.filtrar_periodo(d["procedimento"], antes_de, inicio - pd.DateOffset(days=1)),
                                 hora_a).drop(index="Instalação do aparelho autoligado", errors="ignore")
    g = g.assign(margem=g["lucro_real"] / g["preco_medio"]).sort_values("margem")
    partes = [("Dentista e laboratório", g["dentista"] + g["laboratorio"], ANTES, MARINHO),
              ("Cadeira e material", g["cadeira"] + g["material"], DOURADO, MARINHO),
              ("Imposto", g["imposto"], AZUL_CLARO, MARINHO), ("Lucro da clínica", g["lucro_real"], AZUL, "white")]
    fig = figura(f"{g.index[0]} era o procedimento com a menor margem de lucro: para onde vão R$ 100 cobrados", 360)
    for nome, valor, cor, letra in partes:
        v = valor / g["preco_medio"] * 100
        fig.add_bar(y=g.index, x=v, name=nome, orientation="h", marker_color=cor,
                    marker_line=dict(color="white", width=2), text=[f"R$ {x:.0f}" for x in v], textposition="inside",
                    insidetextanchor="middle", textangle=0, textfont=dict(color=letra, size=13),
                    hovertemplate=nome + ": R$ %{x:.0f}<extra></extra>")
    fig.update_layout(barmode="stack", hovermode="closest", legend_traceorder="normal", bargap=0.35)
    fig.update_xaxes(showticklabels=False, range=[0, 100])
    fig.update_yaxes(tickformat=None, showgrid=False, tickfont=dict(size=13))
    mostrar(fig)
    cir = g.loc["Cirurgia"]
    st.caption("Antes, a clínica só descontava do preço o dentista e o laboratório (parte cinza) e achava que o resto "
               "era lucro. Faltava contar a cadeira, o material e o imposto. Na cirurgia, achava que lucrava "
               f"{real(cir['lucro_imaginado'])} e lucrava {real(cir['lucro_real'])}. Por isso o preço dela foi "
               f"revisto em {mes_ano(c['marco']['preco'])}. Médias de {c['ANTES']}.")

with st.expander("Despesas do período por categoria"):
    despesas = k.despesa_por_categoria(f["movimentacao"])
    st.dataframe(despesas.to_frame("Total").style.format(real), width="stretch")
