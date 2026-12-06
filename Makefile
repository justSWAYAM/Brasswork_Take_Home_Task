PYTHON ?= python3

.PHONY: install offline pipeline app run eval test check-secrets verify-data

install:
	$(PYTHON) -m pip install -r requirements.txt

offline:
	$(PYTHON) -m src.pipeline --input data --output output_offline --offline

pipeline:
	$(PYTHON) -m src.pipeline --input data --output output

app:
	$(PYTHON) -m src.app --output output

run:
	sh scripts/setup_and_run.sh

eval:
	$(PYTHON) -m src.eval --data data --output output

test:
	$(PYTHON) -m pytest -q

check-secrets:
	sh scripts/check_secrets.sh

verify-data:
	$(PYTHON) -m pytest -q tests/test_data_untouched.py