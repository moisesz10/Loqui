# Contributing to Loqui

See the root [CONTRIBUTING.md](../CONTRIBUTING.md) for the complete contributor guide, local setup instructions, and required pre-PR checklist.

## Quick Pre-PR Checklist

- [ ] `npm run check`, `npm test`, and `npm run format:check` pass with 0 errors
- [ ] `npm audit --audit-level=high` reports 0 vulnerabilities
- [ ] `cd backend && uvx ruff check app tests alembic scripts` passes with 0 errors
- [ ] `cd backend && uvx bandit -r app -ll` reports 0 issues
- [ ] `cd backend && ENV=test uv run pytest -v` passes 100%
- [ ] `cd src-tauri && cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test --lib` pass
- [ ] Documentation updated if new routes, environment variables, or permissions were added
