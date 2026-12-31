# Loqui

**Loqui** é uma plataforma desktop e web de comunicação em tempo real voltada para gamers, construída com **Svelte 5 + SvelteKit 3 + Tauri 2 (Rust)** no cliente e **Python + FastAPI + SQLAlchemy + Alembic + PostgreSQL/SQLite + Redis** no backend.

## Principais Recursos
- **Autenticação segura:** Argon2id, JWT com `iss`/`aud`/`jti`/`token_version`, Refresh Token Rotation com detecção de reutilização, TOTP MFA (RFC 6238), recuperação de senha anti-enumeração e lockout progressivo.
- **Tempo real:** WebSockets autenticados por frame inicial (sem token na URL), deduplicação por `eventId`, revalidação periódica de sessão, encerramento imediato em revogação e limite de payload/taxa.
- **Voz WebRTC:** Pipeline Opus 48kHz, estados reais de conexão, credenciais TURN efêmeras (HMAC-SHA1) via `/api/v1/voice/ice-servers`, Mute e Deafen.
- **Servidores, Canais, DMs e Comunidade:** RBAC (`owner`/`moderator`/`member`), convites reais, anti-IDOR em canais/DMs/uploads e fórum da comunidade com paginação.
- **Desktop Multiplataforma:** Tauri 2 (Linux/Windows) com capabilities de menor privilégio e CSP restritiva.

## Requisitos
- **Frontend:** Node.js `>= 22.17` (recomendado Node 24)
- **Backend:** Python `>= 3.11` + [`uv`](https://docs.astral.sh/uv/)
- **Desktop (opcional):** Rust stable + dependências WebKitGTK (Linux) ou WebView2 (Windows)
- **Produção:** PostgreSQL 16 + Redis 7 + Docker

## Execução Local (Desenvolvimento)

### 1. Backend
```bash
cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
```

### 2. Frontend
```bash
npm ci
VITE_API_URL=http://localhost:8090 npm run dev -- --port 5173
```
Acesse `http://localhost:5173/` (documentação interativa da API em `http://localhost:8090/docs`).

## Documentação Técnica
- [Auditoria Técnica Completa](docs/TECHNICAL_AUDIT.md)
- [Arquitetura do Sistema](docs/ARCHITECTURE.md)
- [Segurança e AppSec](docs/SECURITY.md)
- [Banco de Dados e Migrações](docs/DATABASE.md)
- [Testes e Benchmarks](docs/TESTING.md)
- [Deploy e Operação](docs/DEPLOYMENT.md)
- [Guia de Contribuição](docs/CONTRIBUTING.md)
- [Changelog](docs/CHANGELOG.md)

## Licença
Distribuído sob a licença **MIT**. Veja [LICENSE](LICENSE) para mais detalhes.
