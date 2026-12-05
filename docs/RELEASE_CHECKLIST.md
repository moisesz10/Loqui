# Loqui — Checklist de Release e Go-Live (Beta Público)

## 1. Código e Qualidade (Automatizado no CI)
- [x] `npm audit --audit-level=high` = 0 vulnerabilidades
- [x] `npm run check`, `npm test` (Vitest) e `npm run build` verdes
- [x] `ruff`, `bandit`, `pip-audit`, `alembic` e `pytest` (30/30) verdes
- [x] `cargo fmt --check`, `cargo clippy -- -D warnings` e `cargo test` verdes
- [x] Gitleaks, Semgrep e Trivy verdes no GitHub Actions

## 2. Infraestrutura Externa (Obrigatório antes de abrir o Beta Público)
- [ ] VPS Ubuntu 24.04 provisionada com Docker Engine + UFW (`80/tcp`, `443/tcp+udp`, `3478/tcp+udp`, `5349/tcp+udp`, `49152:49252/udp`)
- [ ] DNS configurado: `A` para `loqui.app`, `www.loqui.app`, `api.loqui.app` e `turn.loqui.app`
- [ ] `.env` de produção criado com `chmod 600` a partir de `.env.production.example`
- [ ] `init_least_privilege.sql` executado e `alembic upgrade head` rodado com papel `loqui_migrator`
- [ ] Resend configurado com domínio verificado (**SPF, DKIM e DMARC**) e e-mail de reset testado ponta a ponta
- [ ] Cloudflare R2 criado (bucket privado) e upload/download autenticado validado
- [ ] Coturn testado entre duas redes distintas (ex.: Wi-Fi residencial ↔ 4G/5G)
- [ ] Backup diário agendado via cron e **teste real de `pg_restore`** concluído
- [ ] Uptime Kuma monitorando `https://api.loqui.app/health` e `https://api.loqui.app/ready`
- [ ] Segredos `TAURI_SIGNING_PRIVATE_KEY` e `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` configurados no GitHub Actions para release desktop
- [ ] Revisão jurídica das minutas `docs/TERMS_OF_SERVICE.md` e `docs/PRIVACY_POLICY.md`
