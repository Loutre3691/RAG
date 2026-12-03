PYTHON = python3
UV = uv
SRC = src

run:
	uv run $(PYTHON) -m $(SRC)

install:
	uv sync

debug:
	@uv run $(PYTHON) -m pdb -m $(SRC)

clean:
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -name "*.pyc" -delete
	@rm -rf .mypy_cache .venv
	@echo "all is clear"

lint:
	@uv run $(PYTHON) -m flake8 . --exclude=.venv
	@uv run $(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
								--disallow-untyped-defs --check-untyped-defs --exclude=.venv

lint-strict:
	@uv run $(PYTHON) -m flake8 . --exclude=.venv
	@uv run $(PYTHON) -m mypy . --strict --exclude=.venv

.PHONY: run install debug clean lint lint-strict 
