import streamlit as st

from comum import AVISO, cartoes, contexto, faixa, mes_ano, secao

c = contexto()
marcos = c["d"]["marco"].sort_values("data_inicio")

faixa("Geral · Sobre os dados", "Clínica Modelo: um cenário fictício com rotina de clínica real.", AVISO)

cartoes([
    ("Período", f"De {mes_ano(c['d']['movimentacao']['mes'].min())} a {mes_ano(c['ultimo'])}. "
                f"As comparações usam os 6 meses antes ({c['ANTES']}) e os 6 depois ({c['DEPOIS']})."),
    ("A clínica", "3 consultórios: consultas, clínico geral, e ortodontia e cirurgia, que dividem a semana."),
    ("Os dados", "PostgreSQL com 32 tabelas, testes de qualidade em SQL e indicadores testados em Python."),
])

secao("Quando cada mudança começou")
with st.container(border=True):
    areas = {"caixa": "Caixa", "emprestimo": "Empréstimo", "agenda": "Agenda", "comercial": "Comercial", "comissao": "Comissão",
             "gastos": "Gastos", "cobranca": "Cobrança", "credito": "Crédito", "ortodontia": "Ortodontia",
             "preco": "Preço"}
    tabela = marcos.assign(data_inicio=marcos["data_inicio"].map(mes_ano),
                           area=marcos["area"].map(lambda a: areas.get(a, a)))[["data_inicio", "area", "descricao"]]
    st.dataframe(tabela.rename(columns={"data_inicio": "Início", "area": "Área", "descricao": "O que mudou"}),
                 width="stretch", hide_index=True)
