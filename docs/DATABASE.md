# Loqui — Banco de Dados, Migrações e Backup

## Modelo Relacional
O banco é gerenciado via **SQLAlchemy 2.x** e versionado com **Alembic** (`backend/alembic/`).

Principais tabelas:
- `users`: contas, hash Argon2id, `token_version`, lockout (`failed_login_attempts`, `locked_until`) e MFA (`mfa_enabled`, `mfa_secret`).
- `refresh_sessions`: controle de `jti`, expiração e rotação (`revoked`, `replaced_by_jti`).
- `password_reset_tokens`: tokens de recuperação (apenas `token_hash` SHA-256, `expires_at`, `used`).
- `uploads`: registro de propriedade (`filename`, `owner_id`) para autorização anti-IDOR.
- `servers`, `server_members`, `invites`, `channels`: estrutura multi-servidor com `UniqueConstraint("server_id", "user_id")` e `ON DELETE CASCADE`.
- `messages`: índice composto `ix_messages_channel_created (channel_id, created_at)` para paginação rápida.
- `friendships`, `community_topics`, `topic_upvotes`, `topic_replies`.

## Privilégios Mínimos (PostgreSQL)
Execute [backend/db/init_least_privilege.sql](../backend/db/init_least_privilege.sql) como admin na criação do banco passando as senhas via variáveis do `psql` (nunca grave senhas no arquivo):

```bash
psql -U postgres -d loqui \
  -v migrator_password="'SENHA_MIGRADOR'" \
  -v app_password="'SENHA_APP'" \
  -f backend/db/init_least_privilege.sql
```

- **`loqui_migrator`:** usado apenas para executar `alembic upgrade head` (DDL).
- **`loqui_app`:** usado pela API em runtime (`DATABASE_URL`), com acesso **apenas DML** (`SELECT, INSERT, UPDATE, DELETE`), sem `CREATE/ALTER/DROP/TRUNCATE`.

## Executando Migrações (Alembic)
```bash
cd backend
# Aplicar migrações até a versão mais recente
DATABASE_URL="postgresql+psycopg://loqui_migrator:SENHA@host:5432/loqui" uv run alembic upgrade head

# Reverter última revisão (rollback)
DATABASE_URL="postgresql+psycopg://loqui_migrator:SENHA@host:5432/loqui" uv run alembic downgrade -1
```

## Backup e Recuperação (PostgreSQL)
### Backup diário (formato custom comprimido)
```bash
pg_dump --format=custom --no-owner --file="loqui_$(date +%Y%m%d_%H%M).dump" "$ADMIN_DATABASE_URL"
chmod 600 loqui_*.dump
```
### Restauração e verificação
```bash
pg_restore --clean --if-exists --no-owner --dbname="$ADMIN_DATABASE_URL" loqui_YYYYMMDD_HHMM.dump
```
Armazene backups fora do servidor web, criptografados em repouso, com testes periódicos de restauração em ambiente isolado.
