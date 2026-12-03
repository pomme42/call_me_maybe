FLAKE8_EXCLUDE=--exclude .venv,llm_sdk
MYPY_EXCLUDE=--exclude llm_sdk

run: install
	uv run python3 -m src

install:
	uv sync

debug: install
	TODO

clean:
	find ./ -depth -name "__pycache__" -exec rm -r "{}" \;
	find ./ -depth -name ".mypy_cache" -exec rm -r "{}" \;

lint: install
	uv run flake8 . $(FLAKE8_EXCLUDE)
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs $(MYPY_EXCLUDE)

lint-strict: install
	uv run flake8 . $(FLAKE8_EXCLUDE)
	uv run mypy . --strict $(MYPY_EXCLUDE)
