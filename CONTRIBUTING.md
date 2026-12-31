# Contributing to Loqui

Thank you for your interest in contributing to **Loqui**! This guide covers setting up your local environment, running quality checks, and opening a clean Pull Request.

## Prerequisites

- **Node.js** `>= 22.17` (Node 24 recommended) and `npm`
- **Python** `>= 3.12` and [`uv`](https://docs.astral.sh/uv/)
- **Rust** (`stable`) — only required if you modify `src-tauri/`

## Workflow

1. Create a branch from `main` (e.g., `feat/push-to-talk`, `fix/audio-mute`, `security/...`).
2. Never commit secrets, real `.env` files, `.db`/`.sqlite` databases, logs, or files under `backend/uploads/`.
3. Database schema changes **must** include a versioned Alembic migration (`backend/alembic/versions/`) with both `upgrade()` and `downgrade()`.

## Running Locally

```bash
# 1. Install frontend dependencies
npm install

# 2. Start the FastAPI backend (in a separate terminal)
cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000

# 3. Start the Web frontend (Vite)
npm run dev
```

To run the native Desktop app (Tauri 2):

```bash
npm run tauri dev
```

## Required Checks Before Opening a PR

Make sure all checks pass locally before submitting your Pull Request:

```bash
# Frontend
npm run check
npm test
npm run format:check
npm audit --audit-level=high

# Backend (inside backend/)
ENV=test uv run pytest -v
uvx ruff check app tests alembic scripts
uvx bandit -r app -ll

# Desktop Rust (inside src-tauri/)
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test --lib
```

## Commit & Pull Request Guidelines

- Follow **Conventional Commits** (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`).
- Keep each PR focused on a single clear change and fill out the Pull Request template.
- Update relevant documentation whenever you add new routes, environment variables, or permissions.

## Questions or Ideas

Open an [Issue](https://github.com/moisesz10/Loqui/issues) or reach out at **contato.loquichat@gmail.com**.
