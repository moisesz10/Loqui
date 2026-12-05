# Loqui — Guia de Deploy e Operação

## 1. Pré-requisitos de Produção
- Docker e Docker Compose v2
- Reverse proxy com TLS/HTTPS (Caddy, Nginx ou Traefik)
- PostgreSQL 16 (provisionado com [init_least_privilege.sql](../backend/db/init_least_privilege.sql))
- Redis 7 (rate limiting distribuído)
- Servidor TURN (`coturn`) com segredo compartilhado `use-auth-secret` para chamadas WebRTC entre redes distintas

## 2. Variáveis Obrigatórias em Produção
Consulte [backend/.env.example](../backend/.env.example). Em `ENV=prod`, a API **recusa iniciar** (*fail-closed*) se:
- `SECRET_KEY` estiver ausente, menor que 32 caracteres ou contiver placeholder;
- `DEBUG=true`;
- `ALLOWED_HOSTS` contiver `*`;
- `CORS_ORIGINS` contiver `http://localhost`, `http://127.0.0.1` ou `*`;
- `COOKIE_SAMESITE=none` sem `COOKIE_SECURE=true`.

## 3. Subindo a Stack com Docker Compose
```bash
# 1. Defina as variáveis no ambiente ou arquivo .env protegido (chmod 600)
export POSTGRES_PASSWORD="..."
export SECRET_KEY="$(openssl rand -hex 32)"
export DATABASE_URL="postgresql+psycopg://loqui_app:SENHA@postgres:5432/loqui"

# 2. Suba PostgreSQL + Redis + Backend (multi-stage, não-root, com HEALTHCHECK)
docker compose -f docker-compose.prod.yml up -d --build

# 3. Execute migrações usando o papel migrador separado
docker compose -f docker-compose.prod.yml run --rm \
  -e DATABASE_URL="postgresql+psycopg://loqui_migrator:SENHA@postgres:5432/loqui" \
  backend alembic upgrade head
```

## 4. Health Checks e Readiness
- **Liveness:** `GET /health` → `200 {"status": "ok", "service": "loqui-api"}`
- **Readiness:** `GET /ready` → `200` com verificação ativa do banco (`SELECT 1`), status do Redis e telemetria do `RealtimeHub` (`503` se indisponível).

## 5. Rollback Seguro
1. Mantenha a tag da imagem Docker anterior registrada.
2. Caso uma migração precise ser revertida, execute `alembic downgrade -1` **antes** de voltar a imagem anterior do backend.
3. Valide `/health` e `/ready` após o rollback.

## 6. Build do Frontend Web e Desktop
```bash
# Web SPA estático (build/)
VITE_API_URL=https://api.loqui.app npm ci && npm run build

# Desktop Tauri 2 (Linux/Windows)
npm run tauri build
```
