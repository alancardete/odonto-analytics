"""Dashboard da Clínica Modelo (dados fictícios).

Este arquivo monta o menu e os filtros. Cada página fica em app/paginas, e toda conta
de indicador está em src/metrics/kpis.py.
Uso: streamlit run app/streamlit_app.py
"""


from pathlib import Path

import streamlit as st

from comum import AVISO, CSS, PERIODOS

st.set_page_config(page_title="Clínica Modelo", page_icon=":material/dentistry:", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
PASTA = Path(__file__).parent
# com o menu fechado, o nome aparece sobre o fundo claro: usa a versão de letras escuras
st.logo(str(PASTA / "logo.svg"), size="large", icon_image=str(PASTA / "logo_menu_fechado.svg"))

menu = st.navigation({
    "Geral": [
        st.Page("paginas/inicio.py", title="Início", icon=":material/home:", default=True),
        st.Page("paginas/sobre.py", title="Sobre os dados", icon=":material/info:"),
    ],
    "Painéis": [
        st.Page("paginas/comercial.py", title="Comercial", icon=":material/storefront:"),
        st.Page("paginas/financeiro.py", title="Financeiro", icon=":material/payments:"),
        st.Page("paginas/operacao.py", title="Operação", icon=":material/event_available:"),
        st.Page("paginas/cobranca.py", title="Cobrança", icon=":material/receipt_long:"),
    ],
})

with st.sidebar:
    st.segmented_control("Período dos gráficos", PERIODOS, default=PERIODOS[0], key="periodo", width="stretch")
    st.caption("Muda os gráficos por mês. O antes e depois usa 6 meses de cada lado; na cobrança, compara as "
               "parcelas vencidas antes e depois de nov/2025.")
    st.markdown(f'<div class="nota-lateral">{AVISO}</div>', unsafe_allow_html=True)

menu.run()
