"""Dashboard da Clínica Modelo (dados fictícios).

Este arquivo só lê os dados e desenha. Toda conta está em src/metrics/kpis.py.
Uso: streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.etl.source import carregar  # noqa: E402
from src.metrics import kpis as k  # noqa: E402

st.set_page_config(page_title="Clínica Modelo: do sintoma à solução", layout="wide")

CINZA, DESTAQUE, ALERTA, CLARO = "#9aa5a1", "#00463c", "#d1495b", "#cfd8d5"
AVISO = ("Dados fictícios, gerados por código. A Clínica Modelo não existe: o cenário foi adaptado "
         "da experiência do autor em uma clínica real, com valores alterados (LGPD).")


@st.cache_data(show_spinner="Carregando os dados...")
def dados():
    # cache: os dados não mudam enquanto o app está aberto, então são lidos uma vez só
    return carregar()


def real(v, casas=0):
    texto = f"{abs(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{'−' if v < 0 else ''}R$ {texto}"


def pct(v, casas=1):
    return f"{v * 100:.{casas}f}%".replace(".", ",")


def grafico(fig, altura=360):
    fig.update_layout(height=altura, margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.15), font=dict(size=13))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#eeeeee")
    st.plotly_chart(fig, width="stretch")


def marcar_mudanca(fig, inicio):
    fig.add_vline(x=inicio, line_dash="dash", line_color=DESTAQUE)
    fig.add_annotation(x=inicio, y=1.06, yref="paper", text="início das mudanças", showarrow=False,
                       font=dict(color=DESTAQUE, size=12))


def cores_antes_depois(indice, inicio):
    return [DESTAQUE if pd.Timestamp(m) >= inicio else CINZA for m in indice]


d = dados()
inicio = k.inicio_das_mudancas(d["marco"])
meses = sorted(d["movimentacao"]["mes"].unique())

with st.sidebar:
    st.header("Filtros")
    de, ate = st.select_slider("Período", options=meses, value=(meses[0], meses[-1]),
                               format_func=lambda m: pd.Timestamp(m).strftime("%m/%Y"))
    dentistas = ["Todos"] + sorted(d["procedimento"]["dentista"].unique())
    dentista = st.selectbox("Dentista (telas de operação)", dentistas)
    st.caption("Os números de antes e depois comparam sempre os 12 meses anteriores com os 12 meses "
               "seguintes ao início das mudanças, em janeiro de 2026.")
    st.caption(AVISO)

f = {nome: (k.filtrar_periodo(df, de, ate) if "mes" in df.columns else df) for nome, df in d.items()}
proc_op = f["procedimento"] if dentista == "Todos" else f["procedimento"][f["procedimento"]["dentista"] == dentista]
agenda_op = f["agenda"] if dentista == "Todos" else f["agenda"][f["agenda"]["dentista"] == dentista]

caixa = k.caixa_mensal(d["movimentacao"])
st.title("Clínica Modelo: do sintoma à solução")
st.caption(AVISO)

abas = st.tabs(["A história", "Comercial", "Financeiro", "Operação", "Cobrança", "Um paciente"])

# ---------------- A história (4 C's) ----------------
with abas[0]:
    fases = k.media_por_fase(caixa["resultado"])
    fases_entradas = k.media_por_fase(caixa["entradas"])
    res = k.comparar_antes_depois(caixa["resultado"], inicio)
    vermelho_antes = k.meses_no_vermelho(caixa["resultado"][(caixa.index >= inicio - pd.DateOffset(months=12))
                                                             & (caixa.index < inicio)])
    vermelho_depois = k.meses_no_vermelho(caixa["resultado"][caixa.index >= inicio])
    consultas_antes = k.filtrar_periodo(d["consulta"], inicio - pd.DateOffset(months=12), inicio - pd.DateOffset(days=1))
    consultas_depois = k.filtrar_periodo(d["consulta"], inicio, d["consulta"]["mes"].max())
    dep_antes = k.dependencia_do_maior_canal(consultas_antes)
    dep_depois = k.dependencia_do_maior_canal(consultas_depois)
    p = d["parcela"]
    inad_antes = k.inadimplencia(p[p["vencimento"] < pd.Timestamp("2026-02-01")])
    inad_depois = k.inadimplencia(p[p["vencimento"] >= pd.Timestamp("2026-02-01")])

    st.subheader(f"A clínica passou {vermelho_antes} dos 12 meses de 2025 no vermelho. "
                 f"Depois das mudanças, foram {vermelho_depois}.")
    st.markdown("**Pergunta:** por que a clínica passou a gastar mais do que vendia, e quais mudanças trazem "
                "o resultado de volta acima do ponto de empate?")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Resultado médio por mês", real(res["depois"]), delta=real(res["depois"] - res["antes"]),
              help="Entradas menos despesas e a parcela do empréstimo. Antes: 2025. Depois: 2026.")
    c2.metric("Entradas médias por mês", real(k.comparar_antes_depois(caixa["entradas"], inicio)["depois"]),
              delta=pct(k.comparar_antes_depois(caixa["entradas"], inicio)["variacao"]),
              help="Dinheiro de tratamentos e consultas que entrou na conta.")
    c3.metric("Valor fechado no maior canal", pct(dep_depois), delta=pct(dep_depois - dep_antes),
              delta_color="inverse", help="Quanto da venda depende de um só canal de captação.")
    c4.metric("Inadimplência do carnê", pct(inad_depois), delta=pct(inad_depois - inad_antes), delta_color="inverse",
              help="Carnê vencido e não pago ÷ carnê que já venceu. Antes e depois da mudança de crédito.")

    fig = go.Figure(go.Bar(x=caixa.index, y=caixa["resultado"], marker_color=[
        ALERTA if v < 0 else (DESTAQUE if pd.Timestamp(m) >= inicio else CINZA)
        for m, v in caixa["resultado"].items()], name="Resultado do mês"))
    marcar_mudanca(fig, inicio)
    fig.update_layout(title="Resultado do mês, depois da parcela do empréstimo")
    grafico(fig, 380)

    st.markdown("#### Contexto, conflito, conclusão e consequência")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
**Contexto.** Nos primeiros 8 meses, a clínica vendia bem: entradas de {real(fases_entradas['Crescimento'])}
por mês e resultado de {real(fases['Crescimento'])}. Contando com isso, aumentou o custo fixo, fez uma reforma
e contratou um empréstimo.

**Conflito.** As vendas ficaram instáveis e o custo continuou alto. Na fase de instabilidade, o resultado médio
foi de {real(fases['Instabilidade'])} por mês. A venda dependia de um canal, o tráfego pago, que respondia por
{pct(dep_antes, 0)} do valor fechado em 2025.
""")
    with col2:
        st.markdown(f"""
**Conclusão.** A causa não era um mês ruim, e sim o processo: captação concentrada em um canal,
custo fixo que só subia, preço sem o custo da cadeira, carnê aprovado sem análise e cobrança sem
controle. As mudanças atacaram cada causa (veja as outras abas).

**Consequência.** Sem as mudanças, o ritmo de 2025 levaria a {real(res['antes'] * 12)} em um ano.
Com elas, o resultado de 2026 foi de {real(res['depois'] * 12)}. Ainda abaixo da meta de vendas:
a clínica saiu do vermelho, mas não chegou ao ideal.
""")
    st.info("Ponto de atenção: as mudanças começaram perto umas das outras (janeiro a março de 2026). "
            "Os dados mostram o efeito do conjunto; separar o efeito exato de cada uma tem limite.")

# ---------------- Comercial ----------------
with abas[1]:
    funil_a = k.funil_por_canal(consultas_antes)
    funil_d = k.funil_por_canal(consultas_depois)
    st.subheader(f"A venda dependia do tráfego pago: {pct(dep_antes, 0)} do valor fechado. "
                 f"Com os 5 canais, o maior caiu para {pct(dep_depois, 0)}.")
    c1, c2, c3 = st.columns(3)
    fech_a, fech_d = k.taxa_de_fechamento(consultas_antes), k.taxa_de_fechamento(consultas_depois)
    c1.metric("Taxa de fechamento", pct(fech_d), delta=pct(fech_d - fech_a),
              help="Consultas que viraram tratamento ÷ total de consultas.")
    vfd = k.valor_fechado_por_dia(d["consulta"], d["horas_cadeira"])
    vfd_c = k.comparar_antes_depois(vfd, inicio)
    c2.metric("Valor fechado por dia", real(vfd_c["depois"]), delta=pct(vfd_c["variacao"]),
              help="Valor fechado nas consultas ÷ dias de trabalho. É como a dentista de consultas é avaliada.")
    venda = k.comparar_antes_depois(k.venda_mensal(d["tratamento"]), inicio)
    c3.metric("Venda média por mês", real(venda["depois"]), delta=pct(venda["variacao"]),
              help="Valor dos tratamentos fechados no mês.")

    por_canal = f["consulta"].groupby(["mes", "canal"])["valor_fechado"].sum().unstack(fill_value=0)
    fig = go.Figure()
    paleta = {"Tráfego pago": ALERTA, "Indicação": DESTAQUE, "Lista de reativação": "#4f8a7f",
              "Social selling": "#8fb9ae", "Planejamento": "#c8ddd6"}
    for canal in por_canal.columns:
        fig.add_bar(x=por_canal.index, y=por_canal[canal], name=canal, marker_color=paleta.get(canal, CINZA))
    fig.update_layout(barmode="stack", title="Valor fechado por canal: um canal só, depois cinco")
    marcar_mudanca(fig, inicio)
    grafico(fig)

    col1, col2 = st.columns(2)
    formato = {"valor_fechado": real, "taxa_de_fechamento": pct, "participacao_no_valor": pct}
    col1.markdown("**2025 (antes)**")
    col1.dataframe(funil_a.style.format(formato), width="stretch")
    col2.markdown("**2026 (depois)**")
    col2.dataframe(funil_d.style.format(formato), width="stretch")
    st.caption("A comissão da dentista de consultas passou a ser calculada sobre o que a clínica recebe, "
               "e não mais sobre o valor fechado.")

# ---------------- Financeiro ----------------
with abas[2]:
    pe = k.ponto_de_empate_mensal(d["movimentacao"])
    cx = caixa.loc[(caixa.index >= de) & (caixa.index <= ate)]
    pe_f = pe.loc[(pe.index >= de) & (pe.index <= ate)]
    abaixo = int((cx["entradas"] < pe_f.reindex(cx.index)).sum())
    st.subheader(f"Em {abaixo} de {len(cx)} meses, as entradas ficaram abaixo do ponto de empate.")
    fig = go.Figure()
    fig.add_scatter(x=cx.index, y=cx["entradas"], name="Entradas", line=dict(color=DESTAQUE, width=3))
    fig.add_scatter(x=pe_f.index, y=pe_f, name="Ponto de empate", line=dict(color=ALERTA, dash="dot"))
    fig.add_scatter(x=cx.index, y=cx["despesas_operacionais"] + cx["parcela_emprestimo"], name="Saídas",
                    line=dict(color=CINZA))
    fig.update_layout(title="Entradas contra o ponto de empate")
    marcar_mudanca(fig, inicio)
    grafico(fig)

    col1, col2 = st.columns(2)
    with col1:
        hc = k.hora_clinica_mensal(d["movimentacao"], d["horas_cadeira"])
        hora = float(hc.loc[(hc.index >= inicio - pd.DateOffset(months=12)) & (hc.index < inicio)].mean())
        lucro = k.lucro_por_procedimento(k.filtrar_periodo(d["procedimento"], inicio - pd.DateOffset(months=12),
                                                           inicio - pd.DateOffset(days=1)), hora)
        st.markdown(f"**A cadeira custa {real(hora)} por hora, e o preço antigo não contava isso.**")
        lucro = lucro.drop(index="Instalação do aparelho autoligado", errors="ignore")
        fig = go.Figure()
        fig.add_bar(x=lucro.index, y=lucro["lucro_imaginado"], name="Lucro que a clínica imaginava", marker_color=CLARO)
        fig.add_bar(x=lucro.index, y=lucro["lucro_real"], name="Lucro real", marker_color=DESTAQUE)
        fig.update_layout(barmode="group", title="Lucro por procedimento em 2025")
        grafico(fig, 340)
        st.caption("Custo = cadeira (hora clínica × duração) + dentista + material + laboratório + 12% de imposto. "
                   "Em março de 2026, cirurgia e manutenção ortodôntica tiveram o preço revisto.")
    with col2:
        aj = k.antecipacao_e_juros_mensal(d["movimentacao"], d["emprestimo"])
        ant = aj.loc[aj["antecipacao"] > 0, "antecipacao"].mean()
        jur = aj.loc[aj["juros"] > 0, "juros"].mean()
        st.markdown(f"**Antecipar o cartão custava {real(ant)} por mês; os juros do empréstimo, {real(jur)}.**")
        fig = go.Figure()
        fig.add_bar(x=aj.index, y=aj["antecipacao"], name="Antecipação do cartão", marker_color=ALERTA)
        fig.add_bar(x=aj.index, y=aj["juros"], name="Juros do empréstimo", marker_color=CINZA)
        fig.update_layout(barmode="overlay", title="O custo de antecipar foi trocado por juros menores")
        grafico(fig, 340)
        st.caption("O empréstimo é uma dívida temporária: 36 parcelas. Ele trocou a antecipação, que tirava "
                   "10% das vendas no cartão, e financiou a reforma.")
    despesas = k.despesa_por_categoria(f["movimentacao"])
    st.markdown("**Despesas do período por categoria**")
    st.dataframe(despesas.to_frame("total").style.format(real), width="stretch")

# ---------------- Operação ----------------
with abas[3]:
    oc = k.ocupacao_mensal(agenda_op, f["horas_cadeira"])
    oc_c = k.comparar_antes_depois(k.ocupacao_mensal(d["agenda"], d["horas_cadeira"])["real"], inicio)
    st.subheader(f"A cadeira ficou ociosa mais da metade do tempo: ocupação real de {pct(oc_c['antes'], 0)} "
                 f"em 2025 e {pct(oc_c['depois'], 0)} em 2026, contra a meta de 70%.")
    fig = go.Figure()
    fig.add_bar(x=oc.index, y=oc["real"], name="Real", marker_color=DESTAQUE)
    fig.add_bar(x=oc.index, y=oc["falsa"], name="Falsa (faltou sem avisar)", marker_color=ALERTA)
    fig.add_bar(x=oc.index, y=oc["ociosa"], name="Ociosa", marker_color=CLARO)
    fig.update_layout(barmode="stack", title="Ocupação dos consultórios 2 e 3", yaxis_tickformat=".0%")
    grafico(fig)
    c1, c2, c3 = st.columns(3)
    c1.metric("Taxa de falta", pct(k.taxa_de_falta(agenda_op)), help="Faltas ÷ (realizados + faltas).")
    rph = k.receita_por_hora_de_cadeira(proc_op, f["horas_cadeira"])
    c2.metric("Receita por hora de cadeira", real(rph.mean() if len(rph) else 0),
              help="Receita líquida dos consultórios 2 e 3 ÷ horas de cadeira disponíveis neles.")
    c3.metric("Ticket médio", real(k.ticket_medio(proc_op)),
              help="Receita líquida ÷ procedimentos, sem consultas nem atendimentos gratuitos.")
    st.markdown("**Produtividade por dentista**")
    st.dataframe(k.produtividade_por_dentista(proc_op).style.format(
        {"receita": real, "horas": "{:.0f}", "receita_por_hora_atendida": real}), width="stretch")

# ---------------- Cobrança ----------------
with abas[4]:
    st.subheader(f"A inadimplência do carnê caiu de {pct(inad_antes)} para {pct(inad_depois)} "
                 f"com score, entrada integral e régua de cobrança.")
    serie = k.inadimplencia_por_mes_de_vencimento(d["parcela"])
    fig = go.Figure(go.Bar(x=serie.index, y=serie, marker_color=cores_antes_depois(serie.index, pd.Timestamp("2026-02-01"))))
    fig.update_layout(title="Inadimplência por mês de vencimento", yaxis_tickformat=".0%")
    marcar_mudanca(fig, pd.Timestamp("2026-02-01"))
    grafico(fig)
    col1, col2 = st.columns(2)
    with col1:
        ag = k.aging(d["parcela"])
        st.markdown("**Carnê em aberto por faixa de atraso**")
        fig = go.Figure(go.Bar(x=ag.index, y=ag.values, marker_color=[CINZA, CINZA, CINZA, ALERTA]))
        fig.update_layout(title="A dívida se acumula no longo prazo")
        grafico(fig, 320)
        st.caption("Faixas da rotina da clínica: vencido (1 a 2 dias, o boleto pode estar compensando), "
                   "curto (3 a 15), médio (16 a 60) e longo prazo (acima de 60 dias).")
    with col2:
        pa, pdp = p[p["vencimento"] < pd.Timestamp("2026-02-01")], p[p["vencimento"] >= pd.Timestamp("2026-02-01")]
        a1, a2 = st.columns(2)
        a1.metric("Recuperação de atrasos", pct(k.taxa_de_recuperacao(pdp)),
                  delta=pct(k.taxa_de_recuperacao(pdp) - k.taxa_de_recuperacao(pa)),
                  help="Das parcelas que atrasaram mais de 2 dias, quanto do valor foi pago.")
        a2.metric("Dias até pagar", f"{k.prazo_medio_de_recebimento(pdp):.1f}".replace(".", ","),
                  delta=f"{k.prazo_medio_de_recebimento(pdp) - k.prazo_medio_de_recebimento(pa):.1f}".replace(".", ","),
                  delta_color="inverse", help="Dias entre o vencimento e o pagamento, pesado pelo valor.")
        nc = k.mensalidade_nao_cobrada(d["ortodontia_mes"])
        st.markdown("**Ortodontia convencional: mensalidade que deixava de ser cobrada**")
        fig = go.Figure(go.Bar(x=nc.index, y=nc, marker_color=cores_antes_depois(nc.index, pd.Timestamp("2026-03-01"))))
        fig.update_layout(title="Sem mensalidade recorrente, quem faltava não pagava")
        grafico(fig, 260)

# ---------------- Um paciente ----------------
with abas[5]:
    st.subheader("Um paciente conta a história; o número agregado é o que a sustenta.")
    pront = d["prontuario"]
    cobrados = pront.loc[pront["evento"] == "cobrança", "id_paciente"].value_counts()
    opcoes = cobrados.index[:15].tolist()
    nomes = {i: f"Paciente {i}" for i in opcoes}
    escolhido = st.selectbox("Paciente com histórico de cobrança", opcoes, format_func=nomes.get)
    hist = pront[pront["id_paciente"] == escolhido].sort_values("data_hora")
    st.dataframe(hist[["data_hora", "evento", "descricao", "valor"]].rename(columns={
        "data_hora": "quando", "descricao": "detalhe"}).style.format({"valor": lambda v: real(v, 2)}, na_rep=""),
        width="stretch", hide_index=True)
    st.caption("Este é o prontuário: a visão vw_prontuario junta consultas, tratamentos, atendimentos, "
               "parcelas, pagamentos, cobranças e anotações em ordem de data.")

st.divider()
st.caption(AVISO)
