# Loqui

[![CI](https://github.com/moisesz10/Loqui/actions/workflows/ci.yml/badge.svg)](https://github.com/moisesz10/Loqui/actions/workflows/ci.yml)
[![Security Gate](https://github.com/moisesz10/Loqui/actions/workflows/security-gate.yml/badge.svg)](https://github.com/moisesz10/Loqui/actions/workflows/security-gate.yml)
[![Latest Release](https://img.shields.io/github/v/release/moisesz10/Loqui)](https://github.com/moisesz10/Loqui/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Svelte 5](https://img.shields.io/badge/Svelte-5-FF3E00?logo=svelte&logoColor=white)](https://svelte.dev/)
[![Tauri 2](https://img.shields.io/badge/Tauri-2-FFC131?logo=tauri&logoColor=black)](https://v2.tauri.app/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

**Loqui** is an ultra-lightweight desktop and web real-time voice and chat platform built for gamers, powered by **Svelte 5 + SvelteKit 3 + Tauri 2 (Rust)** on the client and **Python + FastAPI + SQLAlchemy + Alembic + PostgreSQL/SQLite + Redis** on the backend.

- **Web App:** [loquichat.com.br](https://loquichat.com.br)
- **Desktop Downloads (Windows & Linux):** [GitHub Releases](https://github.com/moisesz10/Loqui/releases/latest)

## Key Features

- **Hardened Authentication:** Argon2id password hashing, JWT with `iss`/`aud`/`jti`/`token_version`, Refresh Token Rotation with replay detection, TOTP MFA (RFC 6238), anti-enumeration password recovery, and progressive account lockout.
- **Real-Time Messaging:** WebSockets authenticated via initial frame (no tokens in URLs), `eventId` deduplication, periodic session revalidation, immediate disconnect on revocation, and strict payload/rate limits.
- **WebRTC Voice:** 48 kHz Opus audio pipeline, real connection state tracking, ephemeral HMAC-SHA1 TURN credentials via `/api/v1/voice/ice-servers`, Mute, and Deafen.
- **Servers, Channels, Direct Messages & Community:** RBAC (`owner`/`moderator`/`member`), real invite links, anti-IDOR protection across channels/DMs/uploads, and a paginated community forum.
- **Native Desktop App (Tauri 2):** Custom dark frameless title bar, System Tray background mode, global in-game shortcuts (`Ctrl+Shift+M` / `Ctrl+Shift+D`), native OS notifications, signed Auto-Updater, least-privilege capabilities, and strict CSP.

## Prerequisites

- **Frontend:** Node.js `>= 22.17` (Node 24 recommended)
- **Backend:** Python `>= 3.12` + [`uv`](https://docs.astral.sh/uv/)
- **Desktop (optional):** Rust (`stable`) + WebKitGTK dependencies (Linux) or WebView2 (Windows)
- **Production:** PostgreSQL 16 + Redis 7 + Docker

## Local Development

### 1. Backend

```bash
cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Frontend (Web)

```bash
npm ci
VITE_API_URL=http://localhost:8000 npm run dev
```

Open `http://127.0.0.1:1420/` (interactive API docs available at `http://localhost:8000/docs`).

### 3. Desktop App (Tauri 2)

```bash
npm run tauri dev
```

## Documentation

- [Contributing Guide](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Changelog](docs/CHANGELOG.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [AppSec & Security](docs/SECURITY.md)
- [Database & Migrations](docs/DATABASE.md)
- [Testing & Benchmarks](docs/TESTING.md)
- [Deployment & Operations](docs/DEPLOYMENT.md)
- [Full Technical Audit](docs/TECHNICAL_AUDIT.md)

## Contributing

Contributions are welcome! Check out the open [`good first issue`s](https://github.com/moisesz10/Loqui/labels/good%20first%20issue) and read our [Contributing Guide](CONTRIBUTING.md) before opening a Pull Request.

## License

Distributed under the **MIT** License. See [LICENSE](LICENSE) for details.
