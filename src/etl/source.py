"""De onde o dashboard lê os dados.

Com DATABASE_URL definida, lê as visões do PostgreSQL. Sem ela, lê a cópia das mesmas
visões salva em data/sample/, para o projeto abrir sem instalar banco.

Uso, para atualizar a cópia: python -m src.etl.source
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]
AMOSTRA = RAIZ / "data" / "sample"

VISOES = [
    "vw_data_referencia", "vw_procedimento", "vw_agenda", "vw_horas_cadeira", "vw_consulta",
    "vw_tratamento", "vw_parcela", "vw_movimentacao", "vw_ortodontia_mes", "vw_marco",
    "vw_emprestimo", "vw_faixa_amortizacao", "vw_meta", "vw_prontuario",
]

COLUNAS_DATA = {
    "data", "mes", "vencimento", "data_referencia", "emissao", "data_pagamento", "data_fechamento",
    "data_conclusao", "data_cancelamento", "mes_vencimento", "data_inicio", "data_contratacao", "data_hora",
    "vigencia_inicio",
}


def _datas(df):
    for coluna in df.columns.intersection(list(COLUNAS_DATA)):
        df[coluna] = pd.to_datetime(df[coluna])
    for coluna in df.columns:
        if df[coluna].dtype == object and coluna not in COLUNAS_DATA:
            convertido = pd.to_numeric(df[coluna], errors="coerce")
            if convertido.notna().sum() == df[coluna].notna().sum() and df[coluna].notna().any():
                df[coluna] = convertido
    return df


def url_do_banco():
    load_dotenv(RAIZ / ".env")
    return os.environ.get("DATABASE_URL")


def carregar(usar_banco=None):
    """Devolve um dicionário {nome da visão sem 'vw_': DataFrame}."""
    url = url_do_banco()
    usar_banco = bool(url) if usar_banco is None else usar_banco
    dados = {}
    if usar_banco:
        import psycopg2
        with psycopg2.connect(url) as con:
            for v in VISOES:
                dados[v.removeprefix("vw_")] = _datas(pd.read_sql(f"SELECT * FROM clinica.{v}", con))
    else:
        for v in VISOES:
            dados[v.removeprefix("vw_")] = _datas(pd.read_csv(AMOSTRA / f"{v}.csv.gz"))
    return dados


def salvar_amostra():
    AMOSTRA.mkdir(parents=True, exist_ok=True)
    for nome, df in carregar(usar_banco=True).items():
        # a visão não garante a ordem das linhas; ordenar deixa o arquivo igual a cada carga
        df = df.sort_values(list(df.columns), kind="stable", na_position="last").reset_index(drop=True)
        df.to_csv(AMOSTRA / f"vw_{nome}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
        print(f"vw_{nome:20s} {len(df):7d} linhas")


if __name__ == "__main__":
    salvar_amostra()
