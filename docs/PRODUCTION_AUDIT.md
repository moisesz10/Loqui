# Loqui — Auditoria de Produção e Prontidão para Beta Público (Fase Zero)

**Branch:** `improvement/loqui-production-readiness`  
**Domínios planejados:** `loqui.app` (Web SPA) e `api.loqui.app` (API FastAPI + WebSocket)  
**Objetivo:** Transformar a base existente em uma Release Candidate real para Beta Público com infraestrutura reproduzível, e-mail transacional, TURN (Coturn), storage S3/R2, UI completa de MFA/recuperação de senha, backups testáveis, releases desktop e documentação operacional/LGPD.

---

## Inventário Auditado

- **Frontend:** Svelte 5 + SvelteKit 3.4.1 + TypeScript (`src/`), 0 vulnerabilidades `npm audit`, 6 testes Vitest.
- **Desktop:** Tauri 2 + Rust (`src-tauri/`), `cargo clippy` limpo, 2 testes Rust, capability restrita a `https://**`.
- **Backend:** Python 3.12 + FastAPI + SQLAlchemy 2.x + Alembic (`backend/`), Argon2id, JWT `iss`/`aud`/`jti`/`ver`, TOTP MFA, CSRF Double-Submit + Origin, Redis rate limiter, 0 vulnerabilidades `pip-audit`, 0 issues Bandit, 27 testes Pytest.
- **CI:** `.github/workflows/security-gate.yml` 100% verde (incluindo Gitleaks, Semgrep e Trivy).

---

## Classificação de Pendências (P0 / P1 / P2)

### P0 — Bloqueadores de Lançamento
1. **[P0-01] Infraestrutura de produção incompleta:** `docker-compose.prod.yml` possui Postgres, Redis e Backend, mas falta **Caddy** (reverse proxy com HTTPS automático para `loqui.app` e `api.loqui.app`), **Coturn** (servidor TURN/STUN para WebRTC) e isolamento estrito de rede interna (backend sem porta pública).
2. **[P0-02] E-mail transacional não integrado:** `password_reset_dispatcher` apenas registra no log; falta provedor real (Resend + adaptador SMTP/SES/Postmark), templates HTML/texto com identidade Loqui, retry/timeout e deduplicação.
3. **[P0-03] Storage de uploads apenas em disco local:** `backend/app/main.py` salva diretamente em `UPLOAD_DIR` local, incompatível com múltiplas réplicas e persistência externa (Cloudflare R2 / S3).
4. **[P0-04] Frontend de Segurança/MFA/Recuperação incompleto:**
   - `LoquiAuthView.svelte` não possui fluxo visual de **Esqueci minha senha** (solicitação + confirmação de token) nem campo condicional de **código MFA (TOTP)** no login.
   - `SettingsModal.svelte` (linhas 100–120) possui um stub local para troca de senha que não chama `POST /api/v1/auth/password/change` e não expõe ativação/QR Code/desativação de MFA (`/auth/mfa/*`).
5. **[P0-05] Backups automatizados não implementados:** faltam scripts `deploy/backup.sh` e `deploy/restore.sh` com retenção, envio para storage externo e procedimento validado de `pg_restore`.
6. **[P0-06] Releases Desktop (Windows `.exe`/`.msi` e Linux `.AppImage`/`.deb`) não automatizadas:** falta `.github/workflows/release.yml` com `tauri-action`, configuração de assinatura via GitHub Secrets e guia de SmartScreen/updater.

### P1 — Necessários para o Beta Público
7. **[P1-01] Observabilidade de produção:** falta integração opcional de **Sentry** (backend) e serviço **Uptime Kuma** no stack de produção.
8. **[P1-02] LGPD e exclusão de conta:** falta endpoint autenticado `DELETE /api/v1/auth/account` (com confirmação de senha + revogação total de sessões/uploads) e minutas jurídicas (`docs/TERMS_OF_SERVICE.md`, `docs/PRIVACY_POLICY.md`, `docs/DATA_DELETION.md`).
9. **[P1-03] Separação de pipelines CI vs Release:** criar `.github/workflows/ci.yml` dedicado (incluindo validação Docker Compose) e `.github/workflows/release.yml` acionado apenas por tag `v*` / aprovação manual.
10. **[P1-04] Documentação operacional completa:** `.env.production.example`, `docs/ENVIRONMENT_VARIABLES.md`, `docs/RELEASE_CHECKLIST.md`, `docs/BACKUPS.md`, `docs/VOICE_SCALABILITY.md` e atualização de `docs/DEPLOYMENT.md`.

### P2 — Melhorias Futuras (Pós-Beta)
11. **[P2-01] Migração WebRTC P2P → SFU (LiveKit):** necessária quando salas de voz superarem 6–8 participantes simultâneos.
12. **[P2-02] Certificado EV / OV para assinatura de código Windows:** elimina avisos do Windows SmartScreen (requer compra externa de certificado).
13. **[P2-03] Modularização incremental de `app-state.svelte.ts`:** dividir em stores menores de domínio/UI sem regressão visual.
