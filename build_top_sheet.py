#!/usr/bin/env python3
"""Pega as N palavras mais conhecidas de cada aba de uma planilha.

"Mais conhecida" = maior Zipf score do wordfreq (frequência de uso em
português). Células com duas formas ("ele,ela") usam a maior nota entre elas.
Mantém todas as colunas da planilha de entrada e adiciona `score`.

Uso:
    venv/bin/python build_top_sheet.py output/word_data_filtered_pt_definitions.xlsx
    venv/bin/python build_top_sheet.py ENTRADA --top 100 --out output/word_data_pt_final.xlsx
"""

import argparse
from pathlib import Path

import pandas as pd
from wordfreq import zipf_frequency


def score(word):
    forms = [f.strip() for f in str(word).split(",") if f.strip()]
    return max((zipf_frequency(f, "pt") for f in forms), default=0.0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--top", type=int, default=100)
    parser.add_argument("--out", type=Path, default=Path("output/word_data_pt_final.xlsx"))
    args = parser.parse_args()

    sheets = pd.read_excel(args.input, sheet_name=None)
    with pd.ExcelWriter(args.out, engine="openpyxl") as writer:
        for name, df in sheets.items():
            # a coluna "incerto" às vezes perde o cabeçalho na edição manual
            df = df.rename(columns={c: "incerto" for c in df.columns if str(c).startswith("Unnamed")})
            df["score"] = df["word"].map(score)
            top = df.sort_values("score", ascending=False, kind="stable").head(args.top)
            top.to_excel(writer, sheet_name=name, index=False)
            print(f"{name}: {len(top)} palavras (score {top['score'].min():.2f} a {top['score'].max():.2f})")

    print(f"Salvo em {args.out}")


if __name__ == "__main__":
    main()
