"""Peças comuns do dashboard: dados, filtros, formatos, cores e gráficos.

Os indicadores são calculados em src/metrics/kpis.py; aqui e nas páginas só há contas simples de apresentação.
"""

import sys
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.etl.source import carregar  # noqa: E402
from src.metrics import kpis as k  # noqa: E402

# Cores: azul, cinza, branco e dourado. Cinza é o antes, azul o depois, dourado o destaque.
MARINHO, AZUL, AZUL_CLARO = "#0b2545", "#1d5fae", "#6aaeea"
DOURADO = "#e8c766"
VERMELHO, ROSADO = "#c8453b", "#e0948d"  # só para o dinheiro que sai e o mês no prejuízo
TINTA, TINTA_2 = "#14213d", "#5b6675"
ANTES, CINZA_CLARO, LINHA = "#a7b1bb", "#e4e8ec", "#d9dee4"
DEPOIS = AZUL
# canais em ordem fixa (paleta testada para daltonismo)
CANAIS = {"Tráfego pago": "#1d5fae", "Indicação": "#dab044", "Lista de reativação": "#6aaeea",
          "Social selling": "#17315f", "Planejamento": "#2f8fb5"}
RAMPA = ["#c9dcf2", "#8ab4e6", "#4a86d0", "#1d4f91"]  # faixas de atraso, da menor para a maior
FONTE = "Inter, 'Segoe UI', sans-serif"

AVISO = ("Dados fictícios, gerados por código. O cenário parte da passagem do autor por uma clínica real, "
         "não identificada; os valores foram alterados.")
MESES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
JANELA = 6  # meses comparados de cada lado do início das mudanças
PERIODOS = ["12 meses", "Desde 2024"]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
body, p, li, label, input, h1, h2, h3, h4 {{font-family: {FONTE};}}
.block-container {{padding-top: 4.2rem; padding-bottom: 3rem; max-width: 1240px;}}

/* menu lateral */
[data-testid="stSidebar"] {{background: linear-gradient(180deg, {MARINHO} 0%, #13315c 100%);}}
[data-testid="stNavSectionHeader"] {{color: {DOURADO} !important; letter-spacing: .08em;
    text-transform: uppercase; font-size: .72rem !important; font-weight: 600;}}
[data-testid="stSidebarNavLink"] {{border-radius: 8px;}}
[data-testid="stSidebarHeader"] img {{height: 44px !important; max-width: 230px;}}
[data-testid="stSidebarNavLink"][aria-current="page"] {{background: rgba(232,199,102,.16);
    box-shadow: inset 3px 0 0 {DOURADO};}}
.nota-lateral {{color: #a9bcd6; font-size: .76rem; line-height: 1.45; border-top: 1px solid rgba(255,255,255,.12);
    padding-top: 12px; margin-top: 8px;}}

/* faixa de título */
.faixa {{background: linear-gradient(120deg, {MARINHO} 0%, #163d73 60%, {AZUL} 100%); border-radius: 18px;
    padding: 26px 30px 24px; margin-bottom: 18px; position: relative; overflow: hidden;}}
.faixa:after {{content: ""; position: absolute; right: -60px; top: -60px; width: 220px; height: 220px;
    border-radius: 50%; border: 2px solid rgba(232,199,102,.35);}}
.faixa .pagina {{color: {DOURADO}; font-size: .75rem; font-weight: 600; letter-spacing: .12em;
    text-transform: uppercase;}}
.faixa h1 {{color: #fff !important; font-size: 1.55rem !important; font-weight: 700 !important;
    line-height: 1.3 !important; margin: 6px 0 6px !important; padding: 0 !important; max-width: 900px;}}
.faixa p {{color: #c9d6e8; font-size: .92rem; margin: 0; max-width: 900px;}}

/* cartões de indicador */
.kpi {{background: #fff; border: 1px solid {LINHA}; border-radius: 14px; padding: 16px 18px 14px;
    box-shadow: 0 1px 2px rgba(11,37,69,.05); border-top: 3px solid {AZUL};}}
.kpi .rotulo {{color: {TINTA_2}; font-size: .78rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: .04em; display: flex; justify-content: space-between; gap: 6px; min-height: 2.5em;
    line-height: 1.25;}}
.kpi .rotulo i {{font-style: normal; color: #9aa5b1; cursor: help;}}
.kpi .valor {{color: {MARINHO}; font-size: 1.75rem; font-weight: 700; margin: 6px 0 6px; white-space: nowrap; letter-spacing: -.01em;}}
.kpi .chip {{display: inline-block; border-radius: 999px; padding: 2px 10px; font-size: .78rem; font-weight: 600;}}
.kpi .bom {{background: #e6effa; color: {AZUL};}}
.kpi .ruim {{background: #faf1d9; color: {TINTA_2};}}
.kpi .vazio {{visibility: hidden;}}
.kpi .neutro {{background: #eef1f4; color: {TINTA_2};}}
.kpi .compara {{display: block; color: #8792a0; font-size: .8rem; line-height: 1.4; margin-top: 8px;}}
.kpi:has(.compara.longa) .compara, .kpi .compara.longa {{min-height: 2.8em;}}

/* cartões de texto e caixas com borda */
.grade {{display: grid; grid-template-columns: repeat(auto-fit, minmax(min(215px, 100%), 1fr)); gap: 16px;}}
.cartao {{background: #fff; border: 1px solid {LINHA}; border-radius: 14px; padding: 18px 20px;
    box-shadow: 0 1px 2px rgba(11,37,69,.05);}}
.cartao .num {{color: {TINTA_2}; font-size: .74rem; font-weight: 700; letter-spacing: .1em;}}
.cartao b {{display: block; margin: 2px 0 6px; color: {MARINHO}; font-size: 1.02rem;}}
.cartao span {{color: {TINTA_2}; font-size: .9rem; line-height: 1.5;}}
[data-testid="stMain"] [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {{background: #fff; border-radius: 14px !important;
    border-color: {LINHA} !important; box-shadow: 0 1px 2px rgba(11,37,69,.05);}}
[data-testid="stAlert"] {{border-radius: 12px;}}
.secao {{color: {MARINHO}; font-weight: 700; font-size: 1.05rem; margin: 22px 0 10px;
    display: flex; align-items: center; gap: 10px;}}
/* tabela com barras */
.rolagem {{overflow-x: auto;}}
.tabela {{width: 100%; border-collapse: collapse; font-size: .88rem; color: {TINTA};}}
.tabela th {{color: {TINTA_2}; font-weight: 600; font-size: .74rem; text-transform: uppercase; letter-spacing: .04em;
    text-align: left; padding: 6px 8px; border-bottom: 1px solid {LINHA};}}
.tabela td {{padding: 9px 8px; border-bottom: 1px solid #eef1f4; white-space: nowrap;}}
.tabela tr:last-child td {{border-bottom: none;}}
.tabela .n {{text-align: right; font-variant-numeric: tabular-nums;}}
.tabela th.n {{text-align: right;}}
.tabela .ponto {{display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 8px;}}
.tabela .antes {{color: #8792a0;}}
.tabela .barra {{display: inline-block; width: 90px; height: 8px; background: #eef1f4; border-radius: 4px;
    vertical-align: middle; margin-right: 8px; overflow: hidden;}}
.tabela .barra i {{display: block; height: 100%; background: {AZUL}; border-radius: 4px;}}
.secao:before {{content: ""; width: 4px; height: 18px; border-radius: 2px; background: {DOURADO};}}
/* tela estreita: cartões de indicador em duas linhas */
@media (max-width: 1250px) {{
    [data-testid="stHorizontalBlock"]:has(.kpi) {{flex-wrap: wrap; row-gap: 2rem;}}
    [data-testid="stHorizontalBlock"]:has(.kpi) > [data-testid="stColumn"] {{
        min-width: calc(50% - 1rem); flex: 1 1 45%;}}
    .tabela .barra {{display: none;}}
    .tabela td, .tabela th {{padding-left: 5px !important; padding-right: 5px !important;}}
    .tabela {{font-size: .8rem;}}
}}
</style>
"""


@st.cache_data(show_spinner="Carregando os dados...")
def dados():
    # os dados não mudam com o app aberto: lidos uma vez só
    return carregar()


def mes_ano(m):
    m = pd.Timestamp(m)
    return f"{MESES_PT[m.month - 1]}/{m.year}"


def real(v, casas=0):
    texto = f"{abs(v):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{'−' if v < 0 else ''}R$ {texto}"


def mil(v):
    return f"{'−' if v < 0 else ''}R$ {abs(v) / 1000:,.1f} mil".replace(".", ",")


def pp(v):
    """Diferença entre duas taxas, em pontos percentuais."""
    return f"{v * 100:+.1f} p.p.".replace(".", ",", 1).replace("-", "−")


def pct(v, casas=1):
    return f"{v * 100:.{casas}f}%".replace(".", ",").replace("-", "−")


def var(v):
    """Variação percentual com sinal: +63,0% ou −16,3%."""
    return f"{v * 100:+.1f}%".replace(".", ",").replace("-", "−")


def contexto():
    """Dados, datas das mudanças e filtros escolhidos no menu."""
    d = dados()
    inicio = k.inicio_das_mudancas(d["marco"])
    marco = {r.area: pd.Timestamp(r.data_inicio) for r in d["marco"].itertuples()}
    ultimo = pd.Timestamp(d["movimentacao"]["mes"].max())
    antes_de = inicio - pd.DateOffset(months=JANELA)
    if st.session_state.get("periodo") == PERIODOS[1]:
        de, ate = pd.Timestamp(d["movimentacao"]["mes"].min()), ultimo
    else:
        de, ate = antes_de, ultimo
    f = {nome: (k.filtrar_periodo(df, de, ate) if "mes" in df.columns else df) for nome, df in d.items()}
    return {
        "d": d, "f": f, "de": pd.Timestamp(de), "ate": pd.Timestamp(ate), "inicio": inicio, "marco": marco,
        "antes_de": antes_de, "ultimo": ultimo,
        "ANTES": f"{mes_ano(antes_de)} a {mes_ano(inicio - pd.DateOffset(months=1))}",
        "DEPOIS": f"{mes_ano(inicio)} a {mes_ano(ultimo)}",
    }


def faixa(pagina, titulo, subtitulo=None):
    """Título da página: nome em dourado, a frase principal e uma linha de explicação."""
    sub = f"<p>{escape(subtitulo)}</p>" if subtitulo else ""
    st.markdown(f'<div class="faixa"><div class="pagina">{escape(pagina)}</div><h1>{escape(titulo)}</h1>{sub}</div>',
                unsafe_allow_html=True)


def secao(texto):
    st.markdown(f'<div class="secao">{escape(texto)}</div>', unsafe_allow_html=True)


def kpi(col, rotulo, valor, variacao=None, melhor="sobe", compara=None, ajuda=None):
    """Cartão de indicador. melhor: 'sobe', 'desce' ou None (sem julgar a variação)."""
    chip = '<span class="chip vazio">·</span>'  # mantém a mesma altura em todos os cartões
    if variacao is not None:
        texto = str(variacao)
        sinal = -1 if texto.startswith(("−", "-")) else 1
        seta = "▲" if sinal > 0 else "▼"
        tipo = "neutro" if melhor is None else ("bom" if (sinal > 0) == (melhor == "sobe") else "ruim")
        chip = f'<span class="chip {tipo}">{seta} {escape(texto.lstrip("+−-"))}</span>'
    classe = "compara longa" if compara and len(compara) > 26 else "compara"
    extra = f'<span class="{classe}">{escape(compara) if compara else "&nbsp;"}</span>'
    dica = f'<i title="{escape(ajuda)}">ⓘ</i>' if ajuda else ""
    col.markdown(f'<div class="kpi"><div class="rotulo"><span>{escape(rotulo)}</span>{dica}</div>'
                 f'<div class="valor">{escape(valor)}</div>{chip}{extra}</div>', unsafe_allow_html=True)


def cartoes(itens, numerar=False):
    """Linha de cartões de texto, todos com a mesma altura: [(título, texto), ...]."""
    html = ""
    for i, (titulo, texto) in enumerate(itens, start=1):
        num = f'<div class="num">{i:02d}</div>' if numerar else ""
        html += f'<div class="cartao">{num}<b>{escape(titulo)}</b><span>{escape(texto)}</span></div>'
    st.markdown(f'<div class="grade">{html}</div>', unsafe_allow_html=True)


def figura(titulo, altura=340):
    fig = go.Figure()
    fig.update_layout(title=dict(text=f"<b>{titulo}</b>", font=dict(size=15, color=MARINHO, family=FONTE),
                                 x=0, xanchor="left", y=0.97),
                      height=altura, margin=dict(l=8, r=8, t=52, b=8), plot_bgcolor="white",
                      paper_bgcolor="white", font=dict(size=12, color=TINTA_2, family=FONTE), bargap=0.28,
                      legend=dict(orientation="h", y=-0.16, x=0, font=dict(size=12)), hovermode="x unified",
                      separators=",.",
                      hoverlabel=dict(bgcolor="white", bordercolor=LINHA, font=dict(color=TINTA, family=FONTE)))
    fig.update_xaxes(showgrid=False, linecolor=LINHA, tickformat="%m/%y", ticks="")
    fig.update_yaxes(tickformat=",.0f", gridcolor="#eef1f4", zeroline=True, zerolinecolor="#b9c2cc", zerolinewidth=1)
    return fig


def mostrar(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def marcar(fig, quando, texto="início das mudanças"):
    fig.add_vline(x=quando, line_dash="dot", line_color=DOURADO, line_width=2)
    fig.add_annotation(x=quando, y=1.0, yref="paper", text=texto, showarrow=False, xanchor="left",
                       xshift=5, font=dict(color=TINTA_2, size=11, family=FONTE))


def cores_periodo(indice, quando):
    return [DEPOIS if pd.Timestamp(m) >= quando else ANTES for m in indice]


def no_periodo(serie, c):
    """Recorta uma série mensal para o período escolhido no menu."""
    return serie[(serie.index >= c["de"]) & (serie.index <= c["ate"])]


def titulo_do_trecho(fig, inicio, fim, texto, cor):
    """Escreve o nome e a média de um trecho (antes ou depois) no alto do gráfico."""
    meio = pd.Timestamp(inicio) + (pd.Timestamp(fim) - pd.Timestamp(inicio)) / 2
    fig.add_annotation(x=meio, y=1.0, yref="paper", text=texto, showarrow=False, yanchor="bottom",
                       font=dict(size=13, color=cor, family=FONTE))
