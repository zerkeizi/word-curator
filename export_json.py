"""Exporta as planilhas top100 para JSON, no formato de output/final/README.md.

Gera output/final/<lang>/<NN>.json, um arquivo por aba (len_03 -> 03.json).
Colunas usadas: word, definition, sentences, success (itens separados por ';').
variantes, score e pode melhorar ficam de fora.

uso: venv/bin/python export_json.py [pt en ...] [--start-id N]
  --start-id N  o primeiro id de cada arquivo passa a ser N (padrão: 1)
"""
import argparse
import json
from pathlib import Path

import openpyxl

ROOT = Path(__file__).parent
SRC = ROOT / "output" / "top100" / "word_data_{lang}_top_100.xlsx"
DEST = ROOT / "output" / "final"


def split_items(value):
    if value is None:
        return []
    return [item.strip() for item in str(value).split(";") if item.strip()]


def export(lang, start_id=1):
    src = Path(str(SRC).format(lang=lang))
    wb = openpyxl.load_workbook(src, read_only=True)
    out_dir = DEST / lang
    out_dir.mkdir(parents=True, exist_ok=True)
    for ws in wb.worksheets:
        if not ws.title.startswith("len_"):
            continue
        rows = ws.iter_rows(values_only=True)
        header = [str(h).strip() if h else "" for h in next(rows)]
        col = {name: header.index(name) for name in ("word", "definition", "sentences", "success")}
        entries = []
        for row in rows:
            word = row[col["word"]]
            if not word or not str(word).strip():
                continue
            entries.append({
                "id": start_id + len(entries),
                "value": str(word).strip(),
                "metadata": [{
                    "definitions": split_items(row[col["definition"]]),
                    "sentences": split_items(row[col["sentences"]]),
                    "success": split_items(row[col["success"]]),
                }],
            })
        out = out_dir / f"{ws.title.removeprefix('len_')}.json"
        out.write_text(json.dumps(entries, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
        print(f"{out.relative_to(ROOT)}: {len(entries)} palavras")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Exporta as planilhas top100 para JSON.")
    parser.add_argument("langs", nargs="*", default=["pt", "en"])
    parser.add_argument("--start-id", type=int, default=1, help="primeiro id de cada arquivo (padrão: 1)")
    args = parser.parse_args()
    for lang in args.langs:
        export(lang, args.start_id)
