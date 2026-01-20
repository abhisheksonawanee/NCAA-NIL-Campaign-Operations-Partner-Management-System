init:
	python -m src.init_db

seed:
	python -m src.seed_data --seed 42

app:
	streamlit run app/main.py

test:
	pytest


