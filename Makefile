PYTHON := uv run python3
PYTHON_MODULE := $(PYTHON) -m src

# ----------------------------- RAG COMMANDS -----------------------------
MYPY := uv run mypy
MYPY_FLAGS_NORMAL := --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
MYPY_FLAGS_STRICT := --strict

FLAKE8 := uv run flake8

run:
	$(PYTHON_MODULE) config.json

.PHONY: run

# ----------------------------- CLEAN -----------------------------

.PHONY: clean
clean:
	find . -type d -name '__pycache__' -exec rm -rf {} +
	find . -type d -name '.mypy_cache' -exec rm -rf {} +
	rm -rf data
	rm -rf *.egg-info

# ----------------------------- LINT -----------------------------
.PHONY: lint lint-strict

lint:
	$(MYPY) -m src $(MYPY_FLAGS_NORMAL)
	$(FLAKE8) src

lint-strict:
	$(MYPY) -m src $(MYPY_FLAGS_STRICT)

.PHONY: install

install:
	uv sync


pdb:
	$(PYTHON) -m pdb -m src

.PHONY: pdb
