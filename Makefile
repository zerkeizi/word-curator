PYTHON := venv/bin/python

# uso: make run LANG=en LEN=3
# LANG = en | pt
# LEN = 3 - 10
run:
	$(PYTHON) process_words.py $(LANG) $(LEN)

# uso: make final LANG=pt
final:
	$(PYTHON) build_final_sheet.py $(LANG)

# uso: make define FILE=filtered/word_data_filtered_pt.xlsx
FILE ?= filtered/word_data_filtered_pt.xlsx
define:
	$(PYTHON) define_words.py "$(FILE)"

# uso: make top IN=output/word_data_filtered_pt_definitions.xlsx N=100
IN ?= output/word_data_filtered_pt_definitions.xlsx
N ?= 100
top:
	$(PYTHON) build_top_sheet.py "$(IN)" --top $(N)

install:
	$(PYTHON) -m pip install -r requirements.txt

download-models:
	$(PYTHON) -m spacy download en_core_web_sm
	$(PYTHON) -m spacy download pt_core_news_sm

# uso: make export            (pt e en)
#      make export LANGS=pt
#      make export START_ID=100
LANGS ?= pt en
START_ID ?= 1
export:
	$(PYTHON) export_json.py $(LANGS) --start-id $(START_ID)
