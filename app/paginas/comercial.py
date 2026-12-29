import pandas as pd
import streamlit as st

from comum import (AZUL, AZUL_CLARO, CANAIS, CINZA_CLARO, DOURADO, MARINHO, TINTA_2, contexto, faixa, figura, k, kpi,
                   marcar, mil, mostrar, pct, pp, real, secao, var)

c = contexto()
d, f, inicio = c["d"], c["f"], c["inicio"]
cons_a = k.filtrar_periodo(d["consulta"], c["antes_de"], inicio - pd.DateOffset(days=1))
cons_d = k.filtrar_periodo(d["consulta"], inicio, c["ultimo"])
dep_a, dep_d = k.dependencia_do_maior_canal(cons_a), k.dependencia_do_maior_canal(cons_d)
fech_a, fech_d = k.taxa_de_fechamento(cons_a), k.taxa_de_fechamento(cons_d)
venda = k.comparar_antes_depois(k.venda_mensal(d["tratamento"]), inicio)
vfd = k.comparar_antes_depois(k.valor_fechado_por_dia(d["consulta"], d["horas_cadeira"]), inicio)
meio = pd.DateOffset(days=15)

trafego_a = cons_a[cons_a["canal"] == "Tráfego pago"]
outros_a = cons_a[cons_a["canal"] != "Tráfego pago"]
por_mes_a = trafego_a.groupby("mes").size()
funil_a, funil_d = k.funil_por_canal(cons_a), k.funil_por_canal(cons_d)
parte_d = funil_d["participacao_no_valor"]
fech_traf, fech_outros = k.taxa_de_fechamento(trafego_a), k.taxa_de_fechamento(outros_a)

faixa("Comercial · Dependência de um canal",
      f"A venda dependia do tráfego pago: {pct(dep_a, 0)} do valor fechado vinha dele. "
      f"Com os 5 canais de captação, essa dependência caiu para {pct(parte_d['Tráfego pago'], 0)}.",
      f"O maior canal passou a ser {parte_d.idxmax()}, com {pct(dep_d, 0)}. Antes: {c['ANTES']}. Depois: {c['DEPOIS']}.")

m = st.columns(4)
kpi(m[0], "Dependência do maior canal", pct(dep_d), pp(dep_d - dep_a), melhor="desce",
    compara=f"antes {pct(dep_a)}", ajuda="Parte do valor fechado que veio do canal mais forte.")
kpi(m[1], "Taxa de fechamento", pct(fech_d), pp(fech_d - fech_a), compara=f"antes {pct(fech_a)}",
    ajuda="Consultas que viraram tratamento ÷ total de consultas.")
kpi(m[2], "Venda por mês", mil(venda["depois"]), var(venda["variacao"]), compara=f"meta {mil(125000)}",
    ajuda="Valor dos tratamentos fechados no mês.")
kpi(m[3], "Valor fechado por dia", real(vfd["depois"]), var(vfd["variacao"]), compara=f"antes {real(vfd['antes'])}",
    ajuda="Valor fechado nas consultas ÷ dias de trabalho.")

st.write("")
with st.container(border=True):
    fig = figura("De qual canal veio o valor fechado", 270)
    partes = {"Antes": funil_a["participacao_no_valor"], "Depois": parte_d}
    for canal, cor in CANAIS.items():
        valores = [partes[p].get(canal, 0) for p in ["Depois", "Antes"]]
        fig.add_bar(y=["Depois", "Antes"], x=valores, name=canal, orientation="h", marker_color=cor,
                    marker_line=dict(color="white", width=2),
                    text=[pct(v, 0) if v >= 0.06 else "" for v in valores], textposition="inside",
                    insidetextanchor="middle", textfont=dict(size=14,
                                  color=MARINHO if canal in ("Indicação", "Lista de reativação") else "white"),
                    hovertemplate=f"{canal}: %{{x:.0%}}<extra></extra>")
    fig.update_layout(barmode="stack", hovermode="closest", bargap=0.35, legend_traceorder="normal")
    fig.update_xaxes(tickformat=".0%", range=[0, 1], showgrid=False, showticklabels=False)
    fig.update_yaxes(tickformat=None, showgrid=False, zeroline=False, tickfont=dict(size=13))
    mostrar(fig)
    st.caption(f"Antes: {c['ANTES']}. Depois: {c['DEPOIS']}. Parte de cada canal de captação no valor fechado.")

secao("Tráfego pago: muita consulta, pouco fechamento")
col1, col2 = st.columns(2)
with col1.container(border=True):
    t = f["consulta"][f["consulta"]["canal"] == "Tráfego pago"]
    serie = t.groupby("mes")["fechou"].agg(["sum", "size"])
    fig = figura("Consultas do tráfego pago por mês", 340)
    fig.add_bar(x=serie.index, y=serie["sum"], name="Fechou tratamento", marker_color=AZUL,
                hovertemplate="%{y} fecharam")
    fig.add_bar(x=serie.index, y=serie["size"] - serie["sum"], name="Não fechou", marker_color=CINZA_CLARO,
                hovertemplate="%{y} não fecharam")
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    marcar(fig, inicio - meio)
    mostrar(fig)
    st.caption(f"Antes das mudanças, o tráfego pago trazia de {por_mes_a.min()} a {por_mes_a.max()} consultas por "
               f"mês, mas só {pct(fech_traf, 0)} viravam tratamento, contra {pct(fech_outros, 0)} dos outros canais. "
               "Com mais clínicas disputando o mesmo anúncio, o volume oscilava e muita consulta chegava sem perfil "
               "para fechar.")
with col2.container(border=True):
    v = f["consulta"].assign(origem=f["consulta"]["canal"].where(f["consulta"]["canal"] == "Tráfego pago",
                                                                 "Outros canais"))
    v = v.groupby(["mes", "origem"])["valor_fechado"].sum().unstack(fill_value=0)
    fig = figura("Valor fechado por mês", 340)
    fig.add_bar(x=v.index, y=v.get("Tráfego pago", 0), name="Tráfego pago", marker_color=AZUL,
                hovertemplate="R$ %{y:,.0f}")
    fig.add_bar(x=v.index, y=v.get("Outros canais", 0), name="Outros 4 canais", marker_color=AZUL_CLARO,
                hovertemplate="R$ %{y:,.0f}")
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    fig.add_hline(y=125000, line_color=DOURADO, line_width=2, line_dash="dash")
    fig.add_annotation(x=v.index.min(), y=125000, text="<b>meta R$ 125 mil</b>", showarrow=False, xanchor="left",
                       yanchor="bottom", font=dict(size=11, color=TINTA_2))
    marcar(fig, inicio - meio, "")
    mostrar(fig)
    st.caption("Em 32 simulações com outras sementes do gerador, a alta da venda ficou entre +27% e +69% "
               "(mediana +43%). O resultado desta base fica na parte de cima dessa faixa.")


def linha_do_funil(canal, a, dp):
    """Uma linha da tabela: antes em cinza, depois em destaque, com a barra da taxa de fechamento."""
    def par(antes, depois):
        return f'<td class="n"><span class="antes">{antes}</span></td><td class="n"><b>{depois}</b></td>'
    taxa = dp["taxa_de_fechamento"]
    return (f'<tr><td><span class="ponto" style="background:{CANAIS[canal]}"></span>{canal}</td>'
            + par(int(a["consultas"]), int(dp["consultas"])) + par(int(a["fechamentos"]), int(dp["fechamentos"]))
            + par(real(a["valor_fechado"]), real(dp["valor_fechado"]))
            + f'<td class="n"><span class="antes">{pct(a["taxa_de_fechamento"], 0)}</span></td>'
            f'<td><span class="barra"><i style="width:{taxa * 100:.0f}%"></i></span><b>{pct(taxa, 0)}</b></td></tr>')


secao("Funil por canal de captação")
with st.container(border=True):
    grupos = "".join(f'<th colspan="2" style="text-align:center">{g}</th>'
                     for g in ["Consultas", "Fecharam", "Valor fechado", "Taxa de fechamento"])
    linhas = "".join(linha_do_funil(canal, funil_a.loc[canal], funil_d.loc[canal]) for canal in CANAIS)
    st.markdown(f'<div class="rolagem"><table class="tabela"><tr><th>Canal</th>{grupos}</tr><tr><th></th>'
                + '<th class="n">antes</th><th class="n">depois</th>' * 3
                + f'<th class="n">antes</th><th>depois</th></tr>{linhas}</table></div>', unsafe_allow_html=True)
    st.caption("Totais dos 6 meses antes e dos 6 meses depois. Taxa de fechamento: de cada 100 consultas do canal, "
               "quantas viraram tratamento.")
st.caption("A comissão da dentista de consultas passou a ser calculada sobre o que a clínica recebe, "
           "e não mais sobre o valor fechado.")
