import pandas as pd
import streamlit as st

from comum import (ANTES, DEPOIS, JANELA, TINTA_2, cartoes, contexto, faixa, figura, k, kpi, marcar,
                   mes_ano, mil, mostrar, no_periodo, pct, pp, secao, titulo_do_trecho, var)

c = contexto()
d, inicio, antes_de = c["d"], c["inicio"], c["antes_de"]
caixa = k.caixa_mensal(d["movimentacao"])
res = k.comparar_antes_depois(caixa["resultado"], inicio)
ent = k.comparar_antes_depois(caixa["entradas"], inicio)
venda = k.comparar_antes_depois(k.venda_mensal(d["tratamento"]), inicio)
fases, fases_ent = k.media_por_fase(caixa["resultado"]), k.media_por_fase(caixa["entradas"])
verm_a = k.meses_no_vermelho(caixa["resultado"][(caixa.index >= antes_de) & (caixa.index < inicio)])
verm_d = k.meses_no_vermelho(caixa["resultado"][caixa.index >= inicio])
cons_a = k.filtrar_periodo(d["consulta"], antes_de, inicio - pd.DateOffset(days=1))
cons_d = k.filtrar_periodo(d["consulta"], inicio, c["ultimo"])
dep_a, dep_d = k.dependencia_do_maior_canal(cons_a), k.dependencia_do_maior_canal(cons_d)
p = d["parcela"]
inad_a = k.inadimplencia(p[p["vencimento"] < c["marco"]["credito"]])
inad_d = k.inadimplencia(p[p["vencimento"] >= c["marco"]["credito"]])

antes_txt = "todos fecharam no vermelho" if verm_a == JANELA else f"{verm_a} fecharam no vermelho"
depois_txt = {0: "nenhum", 1: "só 1"}.get(verm_d, str(verm_d))
faixa("Início · Resumo",
      f"Nos {JANELA} meses antes das mudanças, {antes_txt}. Nos {JANELA} meses depois, {depois_txt}.",
      "Por que a clínica passou a gastar mais do que vendia, e quais mudanças trouxeram o resultado de volta "
      f"para acima do ponto de empate? Antes: {c['ANTES']}. Depois: {c['DEPOIS']}. Médias por mês.")

dif = res["depois"] - res["antes"]
m = st.columns(4)
kpi(m[0], "Lucro por mês", mil(res["depois"]), ("+" if dif >= 0 else "") + mil(dif),
    compara=f"antes {mil(res['antes'])}", ajuda="Entradas menos despesas, parcela e amortização do empréstimo.")
kpi(m[1], "Entradas por mês", mil(ent["depois"]), var(ent["variacao"]), compara=f"antes {mil(ent['antes'])}",
    ajuda="Dinheiro de tratamentos e consultas que entrou na conta.")
kpi(m[2], "Venda por mês", mil(venda["depois"]), var(venda["variacao"]), compara=f"meta {mil(125000)}",
    ajuda="Valor dos tratamentos fechados no mês.")
kpi(m[3], "Inadimplência do carnê", pct(inad_d), pp(inad_d - inad_a), melhor="desce",
    compara=f"antes {pct(inad_a)}", ajuda="Carnê vencido e não pago ÷ carnê que já venceu. Antes: parcelas vencidas de "
    f"{mes_ano(p.loc[p['credito_proprio'].astype(bool), 'vencimento'].min())} a {mes_ano(c['marco']['credito'] - pd.DateOffset(days=1))}. Depois: de "
    f"{mes_ano(c['marco']['credito'])} a {mes_ano(c['ultimo'])}.")

st.write("")
with st.container(border=True):
    serie = no_periodo(caixa["resultado"], c)
    fig = figura("Lucro ou prejuízo de cada mês (em R$ mil)", 400)
    poucos = len(serie) <= 12
    fig.add_bar(x=serie.index, y=serie, marker_color=[DEPOIS if mes >= inicio else ANTES for mes in serie.index],
                name="Lucro", text=[f"<b>{mil(v).replace('R$ ', '').replace(' mil', '')}</b>" for v in serie] if poucos else None,
                textposition="outside", textfont=dict(size=13, color=TINTA_2), cliponaxis=False,
                hovertemplate="%{x|%m/%Y}: R$ %{y:,.0f}<extra></extra>")
    fig.update_layout(showlegend=False, hovermode="closest", bargap=0.35)
    meio = pd.DateOffset(days=15)
    if poucos:
        fig.update_layout(margin=dict(t=90))
        titulo_do_trecho(fig, antes_de - meio, inicio - meio, f"<b>Antes</b> · média {mil(res['antes'])}", TINTA_2)
        titulo_do_trecho(fig, inicio - meio, c["ultimo"] + meio, f"<b>Depois</b> · média {mil(res['depois'])}", DEPOIS)
        fig.update_xaxes(tickvals=serie.index, ticktext=[mes_ano(m).replace("/20", "/") for m in serie.index])
        fig.update_yaxes(showticklabels=False, showgrid=False)
    else:
        fig.update_yaxes(tickvals=[-20000, 0, 20000, 40000], ticktext=["−20", "0", "20", "40"])
    marcar(fig, inicio - meio, "" if poucos else "início das mudanças")
    mostrar(fig)
    st.caption("Lucro = tudo o que entrou − despesas − parcela e amortização do empréstimo. "
               "Barra abaixo do zero é mês com prejuízo. Cinza: antes das mudanças. Azul: depois.")

secao("A história em quatro partes")
cartoes([
    ("Contexto", "De janeiro a agosto de 2024, a clínica, que já atendia havia anos, vendia bem: entradas de "
                 f"{mil(fases_ent['Crescimento'])} por mês e lucro de {mil(fases['Crescimento'])}. "
                 "Contando com isso, subiu o custo fixo. Em set/2024, um empréstimo entrou no lugar da "
                 "antecipação do cartão e pagou uma reforma."),
    ("Conflito", f"As vendas ficaram instáveis e o custo não caiu. A venda dependia do tráfego pago "
                 f"({pct(dep_a, 0)} do valor fechado); quando ele oscilava, nada compensava. "
                 "Em dois dias da semana não havia consulta."),
    ("Conclusão", "A causa estava no processo: um canal só, custo fixo que só subia, preço sem o custo da "
                  "cadeira, carnê sem análise, cobrança sem controle e agenda com horas vazias."),
    ("Consequência", f"No ritmo de antes, a perda seria de {mil(-res['antes'] * 12)} em um ano. Depois das "
                     f"mudanças, o ritmo é de {mil(res['depois'] * 12)}. A venda ainda está abaixo da meta."),
], numerar=True)

secao("Onde olhar")
col = st.columns(4)
links = [("paginas/comercial.py", "Comercial", f"A dependência do maior canal caiu de {pct(dep_a, 0)} para {pct(dep_d, 0)}."),
         ("paginas/financeiro.py", "Financeiro", "O lucro do mês e o plano para quitar o empréstimo."),
         ("paginas/operacao.py", "Operação", "Ocupação da cadeira e a agenda reprogramada."),
         ("paginas/cobranca.py", "Cobrança", f"Inadimplência do carnê de {pct(inad_a)} para {pct(inad_d)}.")]
for cl, (pagina, nome, texto) in zip(col, links):
    with cl.container(border=True):
        st.page_link(pagina, label=nome, icon=":material/arrow_forward:")
        st.caption(texto)

st.write("")
st.info(f"Ponto de atenção: as mudanças começaram perto umas das outras ({mes_ano(inicio)} a "
        f"{mes_ano(c['marco']['preco'])}) e o depois tem só {JANELA} meses. Os dados mostram o efeito do conjunto.",
        icon=":material/visibility:")
