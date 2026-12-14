#!/usr/bin/env python3
"""Valida o formato das colunas de curadoria do Wordinario.

Uso:
    venv/bin/python .claude/skills/curadoria-wordinario/validate.py ARQUIVO.xlsx [len_03 len_04 ...]

Sem abas, valida len_03 a len_08 (as que entram no lançamento).
"""

import re
import sys

import pandas as pd

DEFAULT_SHEETS = [f"len_{n:02d}" for n in range(3, 9)]
WIKT = re.compile(r"^\s*\d+\.\s*\(")  # "1. (subst.) ..."
BLANK = "___"


def blank(value):
    return pd.isna(value) or str(value).strip() == ""


def items(value):
    return [p.strip() for p in str(value).split(";") if p.strip()]


def check_row(row, cols):
    problems = []
    word = str(row["word"]).strip()
    length = int(row.name_len)

    if len(word.split(",")[0]) != length:
        problems.append(f"tem {len(word)} letras, aba é de {length}")

    for col in ("definition", "sentences", "success"):
        if col in cols and blank(row[col]):
            problems.append(f"{col} vazio")

    if "definition" in cols and not blank(row["definition"]):
        d = str(row["definition"])
        if WIKT.match(d) or " | " in d:
            problems.append("definition no formato do Wiktionary")
        if re.search(rf"\b{re.escape(word)}\b", d, re.IGNORECASE):
            problems.append("definition contém a própria palavra")

    if "sentences" in cols and not blank(row["sentences"]):
        s = str(row["sentences"])
        if " | " in s:
            problems.append("sentences usa ' | ' em vez de ';'")
        if re.search(r"_{4,}", s):
            problems.append("lacuna com mais de 3 underlines")
        for frase in items(s.replace(" | ", ";")):
            if BLANK not in frase:
                problems.append(f"frase sem ___: {frase[:50]!r}")
            # "___s"/"___es" é plural, permitido (o jogo não tem plurais)
            elif re.search(r"___(?!e?s\b)[a-zà-ú]|[a-zà-ú]___", frase, re.IGNORECASE):
                problems.append(f"lacuna colada em letras: {frase[:50]!r}")

    if "success" in cols and not blank(row["success"]) and BLANK in str(row["success"]):
        problems.append("success com lacuna")

    return problems


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    book = pd.ExcelFile(path)
    sheets = sys.argv[2:] or [s for s in DEFAULT_SHEETS if s in book.sheet_names]

    total = 0
    for sheet in sheets:
        df = pd.read_excel(path, sheet_name=sheet)
        cols = set(df.columns)
        df["name_len"] = int(sheet[-2:])
        dups = df["word"][df["word"].duplicated()].tolist()
        rows = [(r["word"], check_row(r, cols)) for _, r in df.iterrows()]
        rows = [(w, p) for w, p in rows if p]
        empty_only = sum(all(x.endswith("vazio") for x in p) for _, p in rows)

        print(f"== {sheet}: {len(df)} palavras, {len(rows)} com pendências ({empty_only} só com células vazias)")
        if dups:
            print(f"   duplicadas: {', '.join(map(str, dups))}")
        for word, problems in rows:
            real = [p for p in problems if not p.endswith("vazio")]
            if real:
                print(f"   {word}: {'; '.join(real)}")
        total += len(rows)

    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
