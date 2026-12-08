.PHONY: format lint test check

format:
	cd backend && uvx ruff format app tests alembic
	npx prettier --write "src/**/*.{ts,svelte,css}" "*.json"

lint:
	cd backend && uvx ruff check app tests alembic
	npm run check

test:
	cd backend && ENV=test uv run pytest -v
	npm test

check: lint test
