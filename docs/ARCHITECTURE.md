# Loqui — Arquitetura do Sistema

## Visão Geral

```
┌──────────────────────────────────────────────────────────┐
│ Cliente (Svelte 5 + SvelteKit 3 SPA / Tauri 2 Desktop)   │
│  ├─ api-client.ts       (HTTP + Cookies + CSRF + Refresh)│
│  ├─ realtime-service.ts (WebSocket + eventId dedup)      │
│  ├─ webrtc-voice-service.ts (Opus 48kHz + ICE/TURN)      │
│  └─ app-state.svelte.ts (Estado reativo + sincronização) │
└───────────────┬────────────────────────────┬─────────────┘
                │ HTTPS (REST + Cookies)     │ WSS (/ws)
┌───────────────▼────────────────────────────▼─────────────┐
│ Backend FastAPI (Python 3.12 + Uvicorn)                  │
│  ├─ Middlewares: TrustedHost, CORS, CSRF/Origin, CSP     │
│  ├─ Auth: Argon2id, JWT (iss/aud/ver/jti), TOTP MFA      │
│  ├─ Rate Limiter: Redis sliding window + safe fallback   │
│  ├─ RealtimeHub: salas de voz, presença, revogação WS    │
│  └─ SQLAlchemy 2.x (eager loading, Alembic migrations)   │
└───────────────┬────────────────────────────┬─────────────┘
                │                            │
        ┌───────▼───────┐            ┌───────▼───────┐
        │ PostgreSQL 16 │            │    Redis 7    │
        │ (loqui_app)   │            │ (Rate Limit)  │
        └───────────────┘            └───────────────┘
```

## Responsabilidades por Camada

### Frontend (`src/`)
- **Fonte oficial de dados:** O backend é a fonte oficial para usuários, servidores, canais, mensagens, amizades e tópicos da comunidade. `localStorage` armazena apenas preferências locais (tema, áudio, ícone) e cache não-sensível — **nunca credenciais ou tokens**.
- **Comunicação HTTP (`api-client.ts`):** Envia `credentials: 'include'`, `Authorization: Bearer` e `X-CSRF-Token` automaticamente em mutações, com recuperação transparente de sessão expirada via `/api/v1/auth/refresh`.
- **Tempo real (`realtime-service.ts`):** Autentica no primeiro frame JSON, só marca `connected` após `auth:ok`, deduplica eventos via `eventId`, faz keepalive `ping/pong` e trata revogação (`4401`).
- **Voz (`webrtc-voice-service.ts`):** Obtém STUN + credenciais TURN efêmeras via `/api/v1/voice/ice-servers`, mantém estados reais de conexão (`disconnected | connecting | connected | reconnecting | failed`) e libera tracks/AudioContext/peers no `leaveChannel()`.

### Desktop (`src-tauri/`)
- Shell nativo leve em Rust com `tauri-plugin-opener` restrito a `https://**` (menor privilégio) e CSP rígida no `tauri.conf.json`.

### Backend (`backend/app/`)
- `core/config.py`: Carregamento centralizado de `.env` com validação estrita por ambiente (`dev`, `test`, `prod`).
- `core/security.py`: Argon2id, migração bcrypt, JWT (`iss`/`aud`/`ver`/`type`/`jti`), TOTP RFC 6238 e credenciais TURN HMAC-SHA1.
- `core/rate_limit.py`: Janela deslizante atômica em Redis com fallback seguro (ou fail-closed `503`).
- `core/database.py`: Engine SQLAlchemy, `PRAGMA foreign_keys=ON` e permissão `0600` no SQLite local.
- `models.py` + `alembic/`: Schema relacional versionado com cascades, constraints únicas e índices compostos.
- `realtime.py`: Hub de WebSockets com encerramento imediato por revogação (`disconnect_user`) e sinalização WebRTC autorizada.
