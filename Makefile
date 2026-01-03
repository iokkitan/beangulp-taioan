PYTHON ?= python3

.PHONY: help install install-dev test lint format clean build

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install package in development mode
	@if [ -z "$$VIRTUAL_ENV" ]; then echo "Error: Virtual environment not active. Please run 'source .venv/bin/activate' first."; exit 1; fi
	$(PYTHON) -m pip install -e .

install-dev:  ## Install package with development dependencies
	@if [ -z "$$VIRTUAL_ENV" ]; then echo "Error: Virtual environment not active. Please run 'source .venv/bin/activate' first."; exit 1; fi
	$(PYTHON) -m pip install -e ".[dev]"
	$(PYTHON) -m pip install -r requirements-dev.txt

test:  ## Run tests with pytest
	$(PYTHON) -m pytest

test-cov:  ## Run tests with coverage report
	$(PYTHON) -m pytest --cov=beangulp_taioan --cov-report=html --cov-report=term

lint:  ## Run linters (ruff, mypy)
	$(PYTHON) -m ruff check src/ tests/
	$(PYTHON) -m mypy src/

format:  ## Format code with black and ruff
	$(PYTHON) -m black src/ tests/ examples/
	$(PYTHON) -m ruff check --fix src/ tests/

check: format lint test ## Run all checks (format, lint, test)

clean:  ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf examples/sample_output
	rm -rf htmlcov/
	rm -rf output/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete

build:  ## Build distribution packages
	$(PYTHON) -m build

upload-test:  ## Upload to TestPyPI
	$(PYTHON) -m twine upload --repository testpypi dist/*

upload:  ## Upload to PyPI
	$(PYTHON) -m twine upload dist/*

run-example:  ## Run example import
	$(PYTHON) examples/import_example.py extract examples/sample_data/

run-example-dir:  ## Run example import and save to directory
	$(PYTHON) examples/import_to_dir.py examples/sample_data/ examples/sample_output

setup-venv:  ## Create virtual environment
	$(PYTHON) -m venv .venv
	@echo "Virtual environment created. Activate with: source .venv/bin/activate"

init: setup-venv install-dev  ## Initialize development environment
	@echo "Development environment ready!"
