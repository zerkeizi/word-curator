import spacy, json

nlp = spacy.load("pt_core_news_sm", disable=["ner", "parser"])
w = "Brazil"
doc = nlp(w)

# for token in doc:
    # print(:i)
print(json.dumps(doc.to_json(), indent=2, ensure_ascii=False))