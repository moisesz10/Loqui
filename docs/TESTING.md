# Loqui — Engenharia de Testes e Benchmarks

## 1. Suítes de Testes Automatizados

### Backend (Pytest — 27 testes)
```bash
cd backend
ENV=test uv run pytest -v
```
Cobertura por arquivo:
- `tests/test_api.py`: fluxo principal de auth, servidores, convites, uploads, mensagens, comunidade e regressões de segurança.
- `tests/test_auth_security.py`: Argon2id, migração transparente de bcrypt, cookies `HttpOnly`/`Secure`/`SameSite`, rotação de refresh token + detecção de replay, tokens expirados/tipo trocado, logout, lockout de força bruta, rate limiting, recuperação/troca de senha e TOTP MFA.
- `tests/test_access_control.py`: IDOR cruzado entre contas (canais, DMs, mensagens, uploads, tópicos/respostas), RBAC, exposição mínima de dados e erros sanitizados.
- `tests/test_sqli_nosqli.py`: SQL Injection, operadores NoSQL, NUL byte e auditoria estática AST de SQL dinâmico.
- `tests/test_xss_csrf.py`: validação de `Origin`/`Referer`, Double-Submit CSRF, headers CSP/nosniff, bloqueio de SVG/HTML e varredura estática de sinks XSS no frontend.
- `tests/test_secrets_uploads_fs.py`: bloqueio de executáveis (`ELF`/`PE`/`#!`/`PHP`), dupla extensão, MIME, limite de tamanho, permissões `0700`/`0600`, ausência de segredos hardcoded e mascaramento de PII.
- `tests/test_production_readiness.py`: fluxo de integração de 12 etapas (incluindo WebSocket, sala de voz, ICE/TURN efêmero, queda, reconexão e revogação), `/ready`, limite de 16 KB no WebSocket, validação de `Settings(ENV="prod")` e resiliência do rate limiter quando Redis falha.

### Migrações Alembic
```bash
cd backend
TMP_DB=$(mktemp /tmp/loqui_test_XXXXXX.db)
uv run alembic -x db_url="sqlite:///$TMP_DB" upgrade head
uv run alembic -x db_url="sqlite:///$TMP_DB" downgrade base
uv run alembic -x db_url="sqlite:///$TMP_DB" upgrade head
rm -f "$TMP_DB"
```

### Frontend (Vitest + svelte-check)
```bash
npm run check
npm test
```

### Desktop Rust / Tauri
```bash
cd src-tauri
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test --lib
```

## 2. Análises Estáticas e Dependências
```bash
npm audit --audit-level=high
cd backend && uvx ruff check app tests alembic scripts
cd backend && uvx bandit -r app -ll
cd backend && uvx pip-audit --local -r <(uv export --no-hashes --no-dev)
```

## 3. Benchmark Reproduzível
```bash
cd backend && ENV=test uv run python scripts/benchmark.py
```
Mede p50, p95, p99 das rotas críticas e pico de memória RSS do processo.
