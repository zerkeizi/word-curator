# Word Curator

Ferramenta para filtrar e classificar listas de palavras para o **Wordinario**
(jogo de palavras com mecânica de deslocar letras no alfabeto). Contexto
completo do objetivo original está em `prompt.txt`.

## Escopo atual

**Foco apenas em português (pt) por enquanto.** O script ainda aceita `en`
como argumento (o código não foi removido), mas não está sendo testado nem
usado no momento — só rode com `pt`.

## Estrutura

- `sheets/word_data_pt.xlsx`, `sheets/word_data_en.xlsx` — planilhas fonte,
  uma aba por comprimento de palavra (`len_03` a `len_10`), coluna única
  `word`. Nunca são sobrescritas pelo script.
- `process_words.py` — script principal. Lê uma aba por vez, faz POS tagging
  e lematização com spaCy, calcula score de popularidade com `wordfreq`, e
  decide se a palavra deve ser mantida (forma base) ou descartada
  (plural/verbo conjugado).
- `output/` — CSVs gerados pelo script, um por idioma+comprimento. Arquivo
  de revisão intermediário — nada é filtrado/apagado de verdade ainda, é
  só a análise para você revisar antes de decidir o corte final.
- `define_words.py` — preenche `definition` e `sentences` de uma planilha
  filtrada (ex: `filtered/word_data_filtered_pt.xlsx`) com definições do
  Wiktionary em português (dump do wiktextract em kaikki.org, baixado
  automaticamente para `data/`, fora do git). Gera
  `output/<nome>_definitions.xlsx` sem tocar na planilha original. Usa no
  máximo 3 sentidos (substantivo primeiro), ignora "plural/feminino de X" e
  tenta fallbacks (`ele,ela` → `ele`, coluna `variantes`, `-a` → `-o`);
  quando usa um fallback, a definição começa com `[forma usada]`.
- `Makefile` — atalhos de comando (equivalente ao `scripts` do
  `package.json`).
- `venv/` — ambiente virtual local. Instalado via `venv/bin/pip`, não
  `pip --user` (o sistema é Debian "externally managed", bloqueia instalação
  global sem `--break-system-packages`).

## Como rodar

```bash
make run LANG=pt LEN=3      # roda a aba len_03 do português
make run LANG=pt LEN=10     # roda a aba len_10
make define FILE=filtered/word_data_filtered_pt.xlsx   # busca definições
make install                 # reinstala requirements.txt no venv
make download-models         # baixa os modelos spaCy (en_core_web_sm, pt_core_news_sm)
```

`LEN` vai de 3 a 10.

## Colunas do output

- `pos` — classe gramatical final decidida pelo script (pode diferir de
  `pos_primary` nos casos "resgatados" via `ambiguous_pos`).
- `pos_primary` — classe gramatical que o spaCy deu para a palavra isolada
  (sem frase ao redor), antes de qualquer correção.
- `lemma` — forma canônica calculada pelo spaCy para a palavra isolada.
- `score` — Zipf score do `wordfreq` (popularidade/reconhecibilidade).
- `keep` — `True`/`False`: se a palavra já está na forma base
  (`word == lemma`) ou foi resgatada como substantivo válido via contexto.
- `ambiguous_pos` — preenchida só quando a palavra falhou no teste de forma
  base isolada, mas passou no teste de contexto como substantivo (ex:
  `"noun, verb"`). Guarda as duas classes possíveis, sem descartar a
  palavra — dá preferência ao substantivo, como pedido no `prompt.txt` para
  casos como "banco".

## Problema conhecido (não resolvido)

A heurística de "resgate por contexto" (`has_valid_noun_reading`, que testa
a palavra em frases como `"o {word}"` / `"a {word}"`) tem falsos positivos:
o spaCy tende a aceitar quase qualquer palavra como substantivo quando
forçada nesse contexto, mesmo quando não faz sentido. Isso foi confirmado
claramente em inglês (`ran`, `saw`, `ate`, `sat`, `won` sendo erroneamente
mantidos como "substantivo ambíguo") e em menor grau também aparece em
português (ex: `"senha"` marcado como ambíguo sem necessidade real). Como o
foco agora é só `pt`, ainda não foi corrigido — mas pode gerar falsos
"keep=True" que merecem revisão manual antes do filtro final. Ideia
descartada por falta de alternativa melhor no momento: usar um léxico real
(tipo WordNet) em vez de re-taggear com frase-modelo — funciona bem para
inglês, mas não há equivalente pronto e confiável para português sem setup
extra.

## Próximos passos sugeridos

1. Rodar `make run LANG=pt LEN=X` para cada comprimento (3 a 10) e revisar
   os CSVs em `output/`.
2. Decidir como lidar com os falsos positivos de `ambiguous_pos` antes de
   aplicar o filtro final (remover linhas com `keep=False`).
3. Só depois disso considerar reativar o suporte a inglês.
