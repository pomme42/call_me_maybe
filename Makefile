run: install
	uv run python3 -m src

install:
	uv sync --cache-dir ~/goinfre/.cache

debug: install
	uv run python3 -m pdb -m src

clean:
	find ./ -depth -name "__pycache__" -exec rm -r "{}" \;
	find ./ -depth -name ".mypy_cache" -exec rm -r "{}" \;

lint: install
	uv run flake8 . --exclude .venv
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict: install
	uv run flake8 . --exclude .venv
	uv run mypy . --strict
