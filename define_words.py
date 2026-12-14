"""
Preenche as colunas `definition` e `sentences` de uma planilha filtrada
usando o dump do Wiktionary em português (pt.wiktionary, extraído pelo
wiktextract e publicado em kaikki.org).

Uso:
    venv/bin/python define_words.py "filtered/word_data_filtered_pt(1).xlsx"

A planilha de entrada nunca é sobrescrita: o resultado vai para
output/<nome>_definitions.xlsx, com todas as abas e colunas originais.
Células de `definition`/`sentences` que já tinham conteúdo são mantidas.
"""

import argparse
import gzip
import json
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

import pandas as pd

DUMP_URL = "https://kaikki.org/ptwiktionary/raw-wiktextract-data.jsonl.gz"
DUMP_PATH = Path("data/ptwiktionary.jsonl.gz")
OUTPUT_DIR = Path("output")

COLUMNS = ["word", "variantes", "definition", "sentences", "incerto"]

MAX_SENSES = 3
MAX_EXAMPLES = 2
SEP = " | "

POS_LABELS = {
    "noun": "subst.",
    "verb": "verbo",
    "adj": "adj.",
    "adv": "adv.",
    "pron": "pron.",
    "prep": "prep.",
    "conj": "conj.",
    "intj": "interj.",
    "num": "num.",
    "article": "art.",
    "name": "nome próprio",
}

# Prefere o sentido de substantivo quando a palavra tem várias classes
# (mesmo critério do prompt.txt para casos como "banco").
POS_PRIORITY = ["noun", "adj", "verb", "adv"]


def ensure_dump():
    if DUMP_PATH.exists():
        return
    DUMP_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Baixando {DUMP_URL} (~37 MB)...")
    urllib.request.urlretrieve(DUMP_URL, DUMP_PATH)


def load_entries(wanted):
    """Retorna {palavra: [entradas pt do wiktionary]} só para as palavras pedidas."""
    entries = defaultdict(list)
    with gzip.open(DUMP_PATH, "rt", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            if data.get("lang_code") != "pt":
                continue
            word = data.get("word", "").lower()
            if word in wanted:
                entries[word].append(data)
    return entries


def clean(text):
    text = re.sub(r"\s+", " ", text).strip()
    return text.strip(":;, ")


def is_form_of(sense):
    """Sentidos do tipo "plural de X", "feminino de X" não são definições."""
    return "form-of" in sense.get("tags", []) or "form_of" in sense


def ordered_entries(word_entries):
    def rank(entry):
        pos = entry.get("pos")
        return POS_PRIORITY.index(pos) if pos in POS_PRIORITY else len(POS_PRIORITY)

    return sorted(word_entries, key=rank)  # sort estável: mantém a ordem da página


def build_definition(word_entries):
    senses = []
    for entry in ordered_entries(word_entries):
        label = POS_LABELS.get(entry.get("pos"), entry.get("pos_title", ""))
        for sense in entry.get("senses", []):
            if not sense.get("glosses"):
                continue
            senses.append((label, sense))

    real = [
        (label, s)
        for label, s in senses
        if not is_form_of(s) and not s["glosses"][-1].lower().startswith("nome da letra")
    ]
    picked = (real or senses)[:MAX_SENSES]

    parts = []
    for i, (label, sense) in enumerate(picked, 1):
        gloss = clean(sense["glosses"][-1])
        parts.append(f"{i}. ({label}) {gloss}" if label else f"{i}. {gloss}")
    return SEP.join(parts)


def looks_like_example(example, text, word):
    """Descarta linhas de referência bibliográfica ("2023, Por Fulano, pag:?")
    que o wiktextract às vezes captura como exemplo."""
    if re.match(r"^\d{3,4}\b", text):
        return False
    if example.get("bold_text_offsets"):
        return True
    return word[: min(len(word), 4)] in text.lower()


def build_sentences(word_entries):
    """Prefere exemplos sem referência (frases simples) a citações literárias."""
    plain, quoted = [], []
    for entry in ordered_entries(word_entries):
        word = entry["word"].lower()
        for sense in entry.get("senses", []):
            for example in sense.get("examples", []):
                text = clean(example.get("text", "")).strip('"“” ')
                if not text or not looks_like_example(example, text, word):
                    continue
                (quoted if example.get("ref") else plain).append(text)
    return SEP.join((plain + quoted)[:MAX_EXAMPLES])


def read_sheet(path, sheet):
    df = pd.read_excel(path, sheet_name=sheet)
    if "word" not in df.columns:
        # algumas abas vieram sem cabeçalho: a primeira palavra virou o nome da coluna
        df = pd.read_excel(path, sheet_name=sheet, header=None)
        df = df.iloc[:, :1]
        df.columns = ["word"]
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA
    df["word"] = df["word"].astype(str).str.strip()
    for col in ("definition", "sentences"):
        df[col] = df[col].astype("object")
    return df


def candidates(word, variantes):
    """Formas a tentar, em ordem: a própria palavra, as partes de "escura,escuro",
    a coluna `variantes` e, para femininos em -a, o masculino em -o."""
    forms = [p.strip().lower() for p in str(word).split(",") if p.strip()]
    if not is_empty(variantes) and str(variantes).strip().lower() != "xxx":
        forms += [p.strip().lower() for p in str(variantes).split(",") if p.strip()]
    forms += [f[:-1] + "o" for f in list(forms) if f.endswith("a")]
    return list(dict.fromkeys(forms))


def lookup(entries, word, variantes):
    """Retorna (forma encontrada, entradas) ou (None, None)."""
    for form in candidates(word, variantes):
        if form in entries:
            return form, entries[form]
    return None, None


def is_empty(value):
    return pd.isna(value) or str(value).strip() == ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()

    ensure_dump()

    sheets = {
        name: read_sheet(args.input, name)
        for name in pd.ExcelFile(args.input).sheet_names
    }
    wanted = set()
    for df in sheets.values():
        for _, row in df.iterrows():
            wanted.update(candidates(row["word"], row["variantes"]))

    print(f"Lendo dump do Wiktionary para {len(wanted)} palavras...")
    entries = load_entries(wanted)

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / f"{args.input.stem}_definitions.xlsx"

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for name, df in sheets.items():
            missing = []
            for idx, row in df.iterrows():
                word = row["word"]
                form, word_entries = lookup(entries, word, row["variantes"])
                if not word_entries:
                    missing.append(word)
                    continue
                if is_empty(df.at[idx, "definition"]):
                    definition = build_definition(word_entries)
                    if definition and form != word.lower():
                        definition = f"[{form}] {definition}"
                    df.at[idx, "definition"] = definition or pd.NA
                if is_empty(df.at[idx, "sentences"]):
                    df.at[idx, "sentences"] = build_sentences(word_entries) or pd.NA

            other = [c for c in df.columns if c not in COLUMNS]
            df[COLUMNS + other].to_excel(writer, sheet_name=name, index=False)

            found = len(df) - len(missing)
            print(f"{name}: {found}/{len(df)} com definição")
            if missing:
                print(f"  sem entrada no Wiktionary: {', '.join(missing)}")

    print(f"\nSalvo em {out_path}")


if __name__ == "__main__":
    main()
