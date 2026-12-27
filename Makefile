.PHONY: data db test app

data:
	python -m src.generate.generate

db:
	python -m src.etl.load

test:
	pytest -v

app:
	streamlit run app/streamlit_app.py
