#!/usr/bin/env python3
"""POS-tag, score, and flag words from a Wordinario word-list sheet for filtering.

Reads one sheet (one word length) from sheets/word_data_<lang>.xlsx, adds
POS/lemma/score/keep columns, and writes the result to output/ for review.
Nothing is deleted from the source file.

Usage:
    venv/bin/python process_words.py en 05
    venv/bin/python process_words.py pt 10
"""

import argparse
from pathlib import Path

import pandas as pd
import spacy
from wordfreq import zipf_frequency

# Zipf score mínimo para considerar a palavra popular/reconhecível o
# suficiente. Abaixo disso, `keep` vira False mesmo que a palavra já esteja
# na forma base.
MIN_SCORE = 3.0

# Diretórios do projeto, calculados a partir da localização deste arquivo
# (assim o script funciona independente de onde você o chama).
ROOT = Path(__file__).parent
SHEETS_DIR = ROOT / "sheets"
OUTPUT_DIR = ROOT / "output"

# Configuração por idioma: onde está a planilha, como se chama a coluna de
# palavra, qual modelo do spaCy carregar, e quais frases-modelo usar para
# testar se a palavra também é um substantivo válido (ver has_valid_noun_reading).
LANGUAGES = {
    "en": {
        "file": SHEETS_DIR / "word_data_en.xlsx",
        "word_col": "word",
        "model": "en_core_web_sm",
        "noun_templates": ["the {word}"],
    },
    "pt": {
        "file": SHEETS_DIR / "word_data_pt.xlsx",
        "word_col": "word",
        "model": "pt_core_news_sm",
        "noun_templates": ["o {word}", "a {word}"],
    },
}


def has_valid_noun_reading(nlp, word, templates):
    """Re-tag the word inside a noun-biasing context (e.g. 'the word' / 'o word')
    to check whether it is a valid singular noun on its own, even if its
    out-of-context tag was something else (e.g. a conjugated verb like "banco").
    """
    # Insere a palavra numa frase curta que "força" uma leitura de substantivo
    # (ex: "the banco", "o banco") e roda o spaCy nessa frase inteira.
    for template in templates:
        doc = nlp(template.format(word=word))
        token = doc[-1]  # a palavra é sempre o último token da frase-modelo
        if token.text.lower() != word.lower():
            continue
        # Só conta como "leitura de substantivo válida" se, dentro dessa
        # frase, o spaCy marcou como NOUN e o lema bateu com a própria palavra
        # (ou seja, já está no singular, não é uma forma flexionada).
        if token.pos_ == "NOUN" and token.lemma_.lower() == word.lower():
            return True
    return False


def analyze_words(nlp, words, noun_templates, lang, min_score):
    rows = []
    # nlp.pipe roda o spaCy em lote (mais rápido que chamar nlp(word) uma por
    # uma) sobre cada palavra isolada, sem frase ao redor.
    for word, doc in zip(words, nlp.pipe(words)):
        token = doc[0]
        primary_pos = token.pos_      # classe gramatical "chutada" pelo spaCy, palavra isolada
        primary_lemma = token.lemma_  # forma canônica calculada pelo spaCy, palavra isolada

        # Se a palavra já é igual ao seu próprio lema, ela já está na forma
        # base (infinitivo para verbo, singular para substantivo) — mantém.
        is_base_form = primary_lemma.lower() == word.lower()
        ambiguous_pos = ""

        if primary_pos == "PROPN":
            # Nome próprio (pessoa, lugar, marca) — não serve para o jogo,
            # descarta mesmo que a palavra já esteja na forma base.
            pos_ok = False
            final_pos = primary_pos
        elif is_base_form:
            pos_ok = True
            final_pos = primary_pos
        elif has_valid_noun_reading(nlp, word, noun_templates):
            # A tag isolada pareceu uma forma flexionada (ex: verbo
            # conjugado), mas a palavra também é um substantivo válido em
            # outro contexto -> damos preferência ao substantivo e mantemos.
            pos_ok = True
            final_pos = "NOUN"
            ambiguous_pos = f"noun, {primary_pos.lower()}" if primary_pos != "NOUN" else ""
        else:
            # Nem é a própria forma base, nem se salvou como substantivo ->
            # provavelmente é plural ou verbo conjugado, descarta.
            pos_ok = False
            final_pos = primary_pos

        score = round(zipf_frequency(word, lang), 2)  # popularidade/reconhecibilidade (escala Zipf)
        score_ok = score > min_score

        rows.append(
            {
                "pos": final_pos,
                "pos_primary": primary_pos,
                "lemma": primary_lemma,
                "score": score,
                "keep": pos_ok and score_ok,
                "ambiguous_pos": ambiguous_pos,
            }
        )
    return rows


def main():
    # Lê os dois argumentos de linha de comando: idioma e comprimento da palavra.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lang", choices=sorted(LANGUAGES), help="language to process")
    parser.add_argument("length", help="word length, e.g. 3 or 05")
    parser.add_argument(
        "--min-score",
        type=float,
        default=MIN_SCORE,
        help=f"minimum wordfreq zipf score to keep a word (default: {MIN_SCORE})",
    )
    args = parser.parse_args()

    cfg = LANGUAGES[args.lang]
    sheet_name = f"len_{int(args.length):02d}"  # ex: 3 -> "len_03"
    word_col = cfg["word_col"]

    # Carrega só a aba correspondente ao comprimento pedido (não a planilha inteira).
    print(f"Loading {cfg['file'].name} sheet '{sheet_name}'...")
    df = pd.read_excel(cfg["file"], sheet_name=sheet_name)

    # Algumas planilhas têm células vazias soltas; descarta essas linhas antes
    # de processar para não quebrar o spaCy.
    blank_rows = df[word_col].isna().sum()
    if blank_rows:
        print(f"  skipping {blank_rows} blank row(s)")
        df = df.dropna(subset=[word_col]).reset_index(drop=True)
    words = df[word_col].astype(str).tolist()

    print(f"Loading spaCy model '{cfg['model']}'...")
    # Desliga NER e parser de dependências — não usamos nenhum dos dois aqui,
    # e desligar deixa o processamento bem mais rápido.
    nlp = spacy.load(cfg["model"], disable=["ner", "parser"])

    print(f"Analyzing {len(words)} words...")
    analysis = analyze_words(nlp, words, cfg["noun_templates"], args.lang, args.min_score)

    # Junta a coluna original da palavra com as novas colunas calculadas,
    # lado a lado (mesma ordem de linhas, por isso o reset_index acima importa).
    out_df = pd.concat([df, pd.DataFrame(analysis)], axis=1)

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / f"word_data_{args.lang}_{sheet_name}.csv"
    out_df.to_csv(out_path, index=False)

    # Resumo rápido no terminal, sem precisar abrir o CSV.
    kept = int(out_df["keep"].sum())
    ambiguous = int((out_df["ambiguous_pos"] != "").sum())
    score_pass = int((out_df["score"] > args.min_score).sum())
    print(f"Wrote {len(out_df)} rows to {out_path}")
    print(f"  score>{args.min_score}: {score_pass}/{len(out_df)}")
    print(f"  keep=True (score + POS): {kept} | keep=False: {len(out_df) - kept} | ambiguous: {ambiguous}")


if __name__ == "__main__":
    main()
