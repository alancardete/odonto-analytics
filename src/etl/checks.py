"""Roda os testes de qualidade de sql/03_checks.sql e mostra quantas linhas cada um devolveu.

Termina com erro se algum teste devolver linha: nesse caso o problema está no gerador,
não no teste.

Uso: python -m src.etl.checks
"""

import sys

from src.etl.load import SQL, conectar


def ler_checks():
    checks, nome, linhas = [], None, []
    for linha in (SQL / "03_checks.sql").read_text(encoding="utf-8").splitlines():
        if linha.startswith("-- check:"):
            if nome:
                checks.append((nome, "\n".join(linhas)))
            nome, linhas = linha.removeprefix("-- check:").strip(), []
        elif nome and not linha.startswith("--"):
            linhas.append(linha)
    if nome:
        checks.append((nome, "\n".join(linhas)))
    return checks


def rodar():
    falhas = 0
    with conectar() as con, con.cursor() as cur:
        for nome, sql in ler_checks():
            cur.execute(sql.strip().rstrip(";"))
            n = len(cur.fetchall())
            falhas += n > 0
            print(f"{'OK   ' if n == 0 else 'FALHA'} {n:5d}  {nome}")
    return falhas


if __name__ == "__main__":
    sys.exit(1 if rodar() else 0)
