"""Carga dos CSV de data/raw no PostgreSQL.

Recria o schema a cada execução, então rodar duas vezes dá o mesmo resultado.
Usa COPY: o banco lê o arquivo inteiro de uma vez, em vez de receber um INSERT
por linha, o que é muito mais rápido.

Uso: python -m src.etl.load
"""

import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

from src.generate.generate import TABELAS

RAIZ = Path(__file__).resolve().parents[2]
SQL = RAIZ / "sql"
DADOS = RAIZ / "data" / "raw"
ARQUIVOS_SQL = ["01_schema.sql", "01b_dicionario.sql", "02_views.sql"]


def conectar():
    load_dotenv(RAIZ / ".env")
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit("Defina DATABASE_URL no arquivo .env (veja .env.example).")
    return psycopg2.connect(url)


def rodar_sql(cur, nome):
    caminho = SQL / nome
    if caminho.exists():
        cur.execute(caminho.read_text(encoding="utf-8"))


def carregar():
    with conectar() as con, con.cursor() as cur:
        rodar_sql(cur, ARQUIVOS_SQL[0])
        # O schema termina com COMMIT; a carga abre a sua própria transação
        cur.execute("BEGIN")
        cur.execute("SET search_path TO clinica")
        cur.execute("SET CONSTRAINTS ALL DEFERRED")
        for tabela in TABELAS:
            arquivo = DADOS / f"{tabela}.csv"
            with arquivo.open(encoding="utf-8") as f:
                colunas = f.readline().strip()
                f.seek(0)
                cur.copy_expert(f"COPY {tabela} ({colunas}) FROM STDIN WITH (FORMAT csv, HEADER true)", f)
        # As sequências seguem o maior ID carregado, para um INSERT futuro não colidir
        cur.execute("""
            SELECT c.table_name, c.column_name
            FROM information_schema.columns c
            WHERE c.table_schema = 'clinica' AND c.is_identity = 'YES'
        """)
        for tabela, coluna in cur.fetchall():
            cur.execute(f"SELECT setval(pg_get_serial_sequence('{tabela}', '{coluna}'), "
                        f"coalesce(max({coluna}), 1)) FROM {tabela}")
        rodar_sql(cur, ARQUIVOS_SQL[1])
        rodar_sql(cur, ARQUIVOS_SQL[2])
        for tabela in TABELAS:
            cur.execute(f"SELECT count(*) FROM {tabela}")
            print(f"{tabela:22s} {cur.fetchone()[0]:7d} linhas")


if __name__ == "__main__":
    carregar()
