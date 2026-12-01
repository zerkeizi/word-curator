#!/usr/bin/env python3
"""Combine the per-length CSVs from output/ into a single xlsx.

Reads output/word_data_<lang>_len_XX.csv for lengths 3-10, keeps only the
rows with keep=True, and writes just the "word" column into a sheet per
length in output/word_data_<lang>_final.xlsx.

Usage:
    venv/bin/python build_final_sheet.py pt
"""

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
OUTPUT_DIR = ROOT / "output"

LENGTHS = range(3, 11)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lang", help="language prefix used in output/word_data_<lang>_len_XX.csv")
    args = parser.parse_args()

    out_path = OUTPUT_DIR / f"word_data_{args.lang}_final.xlsx"
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for length in LENGTHS:
            sheet_name = f"len_{length:02d}"
            csv_path = OUTPUT_DIR / f"word_data_{args.lang}_{sheet_name}.csv"
            if not csv_path.exists():
                print(f"  skipping {sheet_name}: {csv_path.name} not found")
                continue

            df = pd.read_csv(csv_path)
            # "keep" pode vir como bool ou string "True"/"False" dependendo do
            # parser; comparar como string cobre os dois casos.
            kept = df[df["keep"].astype(str) == "True"][["word"]]
            kept.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"  {sheet_name}: {len(kept)} words")

    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
