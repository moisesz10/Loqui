# Loqui — Referência de Variáveis de Ambiente

Todas as variáveis de produção devem ser injetadas via ambiente ou arquivo `.env` com `chmod 600` (nunca versionado no Git). Consulte o template [.env.production.example](../.env.production.example).

| Variável | Finalidade | Obrigatória (Prod) | Exemplo Seguro | Ambiente |
|---|---|---|---|---|
| `ENV` | Define modo de operação (`dev`, `test`, `prod`) | Sim | `prod` | Todos |
| `DEBUG` | Habilita/desabilita debug (bloqueado se `true` em `prod`) | Sim (`false`) | `false` | Todos |
| `SECRET_KEY` | Chave HMAC-SHA256 de assinatura dos JWTs (`>= 32` chars) | Sim | `<openssl rand -hex 32>` | Prod |
| `DATABASE_URL` | URI SQLAlchemy (PostgreSQL com usuário `loqui_app` em prod) | Sim | `postgresql+psycopg://loqui_app:***@postgres:5432/loqui` | Todos |
| `DB_AUTO_CREATE` | Cria tabelas no startup (`false` em prod; use Alembic) | Sim (`false`) | `false` | Prod |
| `REDIS_URL` | URI Redis para rate limiting distribuído | Recomendada | `redis://:***@redis:6379/0` | Prod |
| `RATE_LIMIT_FAIL_CLOSED` | Retorna `503` se Redis ficar indisponível | Recomendada | `true` | Prod |
| `ALLOWED_HOSTS` | Lista JSON de hosts aceitos (`TrustedHostMiddleware`) | Sim | `["api.loqui.app","loqui.app"]` | Prod |
| `CORS_ORIGINS` | Lista JSON de origens permitidas no CORS/CSRF | Sim | `["https://loqui.app","tauri://localhost"]` | Prod |
| `COOKIE_SECURE` | Flag `Secure` nos cookies de sessão e CSRF | Sim (`true`) | `true` | Prod |
| `COOKIE_SAMESITE` | Política `SameSite` (`lax`, `strict`, `none`) | Sim | `lax` | Prod |
| `FRONTEND_URL` | URL pública usada nos links de recuperação de senha | Sim | `https://loqui.app` | Prod |
| `EMAIL_PROVIDER` | Adaptador de e-mail (`resend`, `smtp`, `log`) | Sim | `resend` | Prod |
| `RESEND_API_KEY` | Chave da API Resend (quando `EMAIL_PROVIDER=resend`) | Condicional | `re_***` | Prod |
| `EMAIL_FROM` | Remetente autenticado (SPF/DKIM/DMARC) | Sim | `Loqui <no-reply@loqui.app>` | Prod |
| `STORAGE_PROVIDER` | Adaptador de mídia (`local` em dev/test, `s3` em prod) | Sim | `s3` | Prod |
| `S3_ENDPOINT_URL` | Endpoint S3 / Cloudflare R2 | Condicional | `https://<ID>.r2.cloudflarestorage.com` | Prod |
| `S3_BUCKET` | Nome do bucket privado de uploads | Condicional | `loqui-uploads` | Prod |
| `S3_ACCESS_KEY_ID` | Access Key do R2/S3 (escopo restrito ao bucket) | Condicional | `<R2_ACCESS_KEY>` | Prod |
| `S3_SECRET_ACCESS_KEY` | Secret Key do R2/S3 | Condicional | `<R2_SECRET_KEY>` | Prod |
| `S3_REGION` | Região (`auto` para Cloudflare R2) | Condicional | `auto` | Prod |
| `TURN_URLS` | Lista JSON de URLs TURN/TURNS do Coturn | Recomendada | `["turn:turn.loqui.app:3478","turns:turn.loqui.app:5349"]` | Prod |
| `TURN_SECRET` | Segredo compartilhado HMAC-SHA1 com Coturn (nunca no frontend) | Condicional | `<openssl rand -hex 32>` | Prod |
| `TURN_TTL_SECONDS` | Tempo de vida (segundos) das credenciais TURN temporárias | Não | `3600` | Prod |
| `SENTRY_DSN` | DSN opcional para rastreamento de erros sem PII | Não | `https://***@o0.ingest.sentry.io/0` | Prod |
