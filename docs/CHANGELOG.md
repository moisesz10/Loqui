# Changelog — Loqui

## [0.1.3] — 2026-12-31

### Desktop & Distribuição

- Unificadas as releases oficiais, links de download e endpoint do Auto-Updater (`latest.json`) diretamente no repositório público `moisesz10/Loqui`.
- Mantido o repositório legado `moisesz10/loqui-releases` intacto com ponte de atualização da `v0.1.3` para migração transparente dos usuários da `v0.1.2`.
- Endurecida a política CSP do cliente Desktop (`src-tauri/tauri.conf.json`) para restringir conexões e mídia apenas aos domínios oficiais do Loqui.
- Atualizadas dependências npm e Python (`uv.lock`) com 0 vulnerabilidades conhecidas.

## [0.2.0-rc.1] — Em preparação (`improvement/loqui-production-readiness`)

### Segurança e Autenticação

- Removido fallback offline simulado de cadastro e login no frontend; toda autenticação exige confirmação real do backend.
- Corrigido vazamento de atributos de `FOUNDER_USER` em contas novas via fábrica neutra `createNeutralUser()`.
- Adicionada validação de `iss` e `aud` no JWT e encerramento imediato de WebSockets ativos (`hub.disconnect_user(..., code=4401)`) ao fazer logout, reset/troca de senha, desativação de MFA ou detecção de replay de refresh token.
- Adicionado limite de tamanho (16 KB), rate limiting por usuário, keepalive `ping/pong`, `eventId` único e revalidação periódica de sessão no endpoint `/ws`.
- Restringida capability do Tauri (`opener:allow-open-url` apenas `https://**`) e adicionados testes unitários Rust.

### Banco de Dados, Infraestrutura e Desempenho

- Corrigida ordem de avaliação de `.env` em `Settings` via `@model_validator(mode="after")` com bloqueio fail-closed de configurações inseguras em `ENV=prod`.
- Adicionado **Alembic** com migração inicial versionada (`20261205_0001`), índice composto `ix_messages_channel_created` e validação em banco vazio e cópia de banco existente.
- Implementado rate limiter distribuído em **Redis** (`backend/app/core/rate_limit.py`) com política segura de fallback/fail-closed.
- Eliminadas consultas N+1 com `selectinload`/`joinedload` em servidores, mensagens, amizades e comunidade.
- Adicionado endpoint `GET /ready` (readiness probe) e `GET /api/v1/voice/ice-servers` (credenciais TURN efêmeras HMAC-SHA1).
- Refatorado `backend/Dockerfile` para multi-stage com `HEALTHCHECK` e adicionado `docker-compose.prod.yml`.

### WebRTC, Testes e Documentação

- Corrigido estado falso de conexão no `WebRTCVoiceService` quando o microfone falha/é negado; adicionados `connectionState`, `lastError` e `setDeafen()`.
- Adicionado **Vitest** no frontend (6 testes), teste de integração de 12 etapas no backend (27 testes totais), testes Rust (2 testes), pipeline CI completo e suíte documental em `docs/`.

## [0.1.0] — Base Inicial

- MVP funcional com Svelte 5, SvelteKit 3.4.1, Tauri 2, FastAPI, SQLAlchemy, Argon2id, TOTP MFA, CSRF/CSP e 23 testes AppSec.
