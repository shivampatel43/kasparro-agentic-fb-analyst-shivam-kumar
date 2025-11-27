.PHONY: install run test lint

install:
	pip install -r requirements.txt

run:
	python run.py "Analyze ROAS drop"

test:
	pytest || python -m pytest || echo "Install pytest to run tests"

lint:
	python -m compileall .
