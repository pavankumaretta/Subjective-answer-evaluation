.PHONY: install install-dev generate train train-bert run test lint docker-build docker-run clean

install:
	python -m pip install -r requirements.txt

install-dev:
	python -m pip install -r requirements-dev.txt

generate:
	python scripts/generate_dataset.py --rows 10000

train:
	python scripts/train.py

train-bert:
	python scripts/train.py --enable-bert

run:
	python run.py

test:
	pytest --cov=app --cov-report=term-missing

lint:
	ruff check .

docker-build:
	docker build -t subjective-answer-evaluator:latest .

docker-run:
	docker run --rm -p 8000:8000 -e ENABLE_BERT=false subjective-answer-evaluator:latest

clean:
	rm -f data/*.csv models/*.joblib models/*.json reports/*.json
