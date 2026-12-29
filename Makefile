.PHONY: help check format lint test

help:
	@echo "Targets: check format lint test"

check:
	python --version
	git --version
	terraform version
	aws --version

format:
	ruff format .

lint:
	ruff check .

test:
	pytest -q
