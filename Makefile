.PHONY: tudo data db check test sample dicionario app

tudo: data db check test sample dicionario

data:
	python -m src.generate.generate

db:
	python -m src.etl.load

check:
	python -m src.etl.checks

test:
	pytest -v

sample:
	python -m src.etl.source

dicionario:
	python -m src.etl.dicionario

app:
	streamlit run app/streamlit_app.py
