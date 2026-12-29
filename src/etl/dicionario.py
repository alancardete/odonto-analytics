"""Gera docs/dicionario-de-dados.md a partir das descrições guardadas no banco.

Termina com erro se alguma coluna estiver sem descrição: assim o dicionário nunca fica
desatualizado em relação ao schema.

Uso: python -m src.etl.dicionario
"""

import sys

from src.etl.load import RAIZ, conectar

SAIDA = RAIZ / "docs" / "dicionario-de-dados.md"

COLUNAS = """
SELECT c.relname AS tabela, obj_description(c.oid, 'pg_class') AS descricao_tabela,
       a.attname AS coluna, format_type(a.atttypid, a.atttypmod) AS tipo, NOT a.attnotnull AS aceita_vazio,
       col_description(c.oid, a.attnum) AS descricao,
       EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conrelid = c.oid AND k.contype = 'p'
               AND a.attnum = ANY (k.conkey)) AS chave_primaria,
       (SELECT r.relname FROM pg_constraint k JOIN pg_class r ON r.oid = k.confrelid
        WHERE k.conrelid = c.oid AND k.contype = 'f' AND k.conkey = ARRAY[a.attnum] LIMIT 1) AS referencia
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
WHERE n.nspname = 'clinica' AND c.relkind = 'r'
ORDER BY c.relname, a.attnum
"""

VISOES = """
SELECT c.relname, obj_description(c.oid, 'pg_class')
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'clinica' AND c.relkind = 'v' ORDER BY c.relname
"""


def gerar():
    with conectar() as con, con.cursor() as cur:
        cur.execute(COLUNAS)
        linhas = cur.fetchall()
        cur.execute(VISOES)
        visoes = cur.fetchall()
    faltando = [f"{t}.{c}" for t, _, c, _, _, d, _, _ in linhas if not d]
    if faltando:
        print("Colunas sem descrição:", ", ".join(faltando))
        return 1
    tabelas = {}
    for t, dt, c, tipo, vazio, d, pk, ref in linhas:
        tabelas.setdefault(t, (dt, []))[1].append((c, tipo, vazio, d, pk, ref))
    texto = [
        "# Dicionário de dados",
        "",
        "Gerado a partir do banco por `python -m src.etl.dicionario`. Os dados são fictícios.",
        "",
        f"São {len(tabelas)} tabelas no schema `clinica`. **PK** é a chave primária; **FK → tabela** é a chave "
        "estrangeira. Valores em reais usam `numeric(12,2)`.",
        "",
        "## Visões da análise",
        "",
        "| Visão | O que é uma linha |",
        "| --- | --- |",
    ]
    texto += [f"| `{v}` | {d or ''} |" for v, d in visoes]
    for t, (dt, cols) in tabelas.items():
        texto += ["", f"## {t}", "", dt or "", "", "| Coluna | Tipo | Vazio? | Chave | Significado |",
                  "| --- | --- | --- | --- | --- |"]
        for c, tipo, vazio, d, pk, ref in cols:
            chave = "PK" if pk else ""
            if ref:
                chave = (chave + " " if chave else "") + f"FK → {ref}"
            texto.append(f"| `{c}` | {tipo} | {'sim' if vazio else 'não'} | {chave} | {d} |")
    SAIDA.write_text("\n".join(texto) + "\n", encoding="utf-8")
    print(f"{SAIDA.relative_to(RAIZ)}: {len(tabelas)} tabelas, {len(linhas)} colunas, todas descritas.")
    return 0


if __name__ == "__main__":
    sys.exit(gerar())
