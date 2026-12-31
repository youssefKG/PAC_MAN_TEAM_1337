CONFIG ?= config.json
FLAKE8 := uv run --with flake8 flake8 . --exclude=.venv,__pycache__
MYPY   := uv run --with mypy mypy .

.PHONY: install run debug clean lint lint-strict

install:
	uv sync

run:
	uv run python pac-man.py $(CONFIG)

debug:
	uv run python -m pdb pac-man.py $(CONFIG)

clean:
	find . -path ./.venv -prune -o -type d \( -name __pycache__ \
		-o -name .mypy_cache -o -name .pytest_cache \) -exec rm -rf {} +

lint:
	$(FLAKE8)
	$(MYPY) --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	$(FLAKE8)
	$(MYPY) --strict
