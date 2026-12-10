run: install
	uv run python3 -m src

install:
	uv sync

debug: install
	uv run python3 -m pdb -m src

clean:
	find ./ -depth -name "__pycache__" -exec rm -r "{}" \;
	find ./ -depth -name ".mypy_cache" -exec rm -r "{}" \;

lint: install
	uv run flake8 . --exclude .venv,llm_sdk
	MYPYPATH=llm_sdk uv run mypy src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs --follow-imports silent

lint-strict: install
	uv run flake8 . --exclude .venv,llm_sdk
	MYPYPATH=llm_sdk uv run mypy src --strict --follow-imports silent

test:
	uv run python3 src/tester.py
