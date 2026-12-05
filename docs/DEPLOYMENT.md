# Loqui — Guia Completo de Deploy em Produção (VPS Ubuntu)

## 1. DNS Obrigatório
Configure os registros `A` apontando para o IP público da VPS (`<VPS_IP>`):
- `loqui.app` → `<VPS_IP>`
- `www.loqui.app` → `<VPS_IP>`
- `api.loqui.app` → `<VPS_IP>`
- `turn.loqui.app` → `<VPS_IP>` (sem proxy Cloudflare L7 — TURN exige tráfego UDP/TCP direto)

### Autenticação de E-mail (Resend)
No painel DNS do domínio `loqui.app`, configure os registros fornecidos pela Resend:
- **SPF:** `v=spf1 include:_spf.resend.com ~all`
- **DKIM:** chaves `TXT`/`CNAME` geradas pela Resend
- **DMARC:** `v=DMARC1; p=quarantine; rua=mailto:dmarc@loqui.app`

## 2. Provisionamento da VPS Ubuntu 24.04 e Firewall (UFW)
```bash
sudo apt-get update && sudo apt-get install -y docker.io docker-compose-v2 ufw
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 443/udp
# Coturn (STUN/TURN + range UDP relay)
sudo ufw allow 3478/tcp
sudo ufw allow 3478/udp
sudo ufw allow 5349/tcp
sudo ufw allow 5349/udp
sudo ufw allow 49152:49252/udp
sudo ufw enable
```
> **Isolamento:** PostgreSQL (`5432`), Redis (`6379`) e Backend (`8000`) **não** possuem portas expostas na internet; comunicam-se apenas nas redes Docker internas (`loqui_internal` e `loqui_edge`).

## 3. Configuração de Cloudflare R2 (Storage Externo)
1. Crie um bucket privado `loqui-uploads` no Cloudflare R2 (desative acesso público).
2. Gere uma API Token R2 com permissão **Object Read & Write** restrita ao bucket `loqui-uploads`.
3. Preencha `STORAGE_PROVIDER=s3`, `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` e `S3_REGION=auto` no `.env`.
4. Para migrar arquivos locais antigos: `aws s3 sync --endpoint-url "$S3_ENDPOINT_URL" backend/uploads/ s3://loqui-uploads/uploads/`.

## 4. Subindo a Infraestrutura
```bash
git clone https://github.com/moisesz10/Loqui.git /opt/loqui
cd /opt/loqui
cp .env.production.example .env
chmod 600 .env
# Edite .env com segredos fortes (openssl rand -hex 32)

# Build da SPA estática (servida pelo Caddy em /srv/loqui-web)
VITE_API_URL=https://api.loqui.app npm ci && npm run build

# Sobe PostgreSQL 16, Redis 7, Backend, Caddy (HTTPS automático), Coturn e Uptime Kuma
docker compose -f docker-compose.prod.yml up -d --build

# Aplica migrações Alembic usando o papel migrador separado
docker compose -f docker-compose.prod.yml run --rm \
  -e DATABASE_URL="postgresql+psycopg://loqui_migrator:SENHA_MIGRADOR@postgres:5432/loqui" \
  backend alembic upgrade head
```

## 5. Validação Pós-Deploy
- `curl -fsS https://api.loqui.app/health` → `{"status":"ok","service":"loqui-api","env":"prod"}`
- `curl -fsS https://api.loqui.app/ready` → `{"status":"ready","database":"ok","redis":"ok",...}`
- Teste WebRTC TURN entre redes distintas (Wi-Fi residencial ↔ 4G/5G) verificando candidatos `relay` em `chrome://webrtc-internals`.
- Acesse Uptime Kuma via túnel SSH (`ssh -L 3001:127.0.0.1:3001 user@vps`) e monitore `/health` e `/ready`.

## 6. Desktop Tauri — Assinatura Windows & SmartScreen
- O workflow [.github/workflows/release.yml](../.github/workflows/release.yml) gera `.exe`/`.msi` (Windows) e `.AppImage`/`.deb` (Linux) em **Draft GitHub Releases** ao publicar uma tag `v*`.
- Configure os GitHub Actions Secrets `TAURI_SIGNING_PRIVATE_KEY` e `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` (gerados com `npx tauri signer generate`) para assinatura do auto-updater.
- **Limitação SmartScreen:** Sem um certificado EV/OV de assinatura de código Windows (Authenticode), o Windows Defender SmartScreen pode exibir aviso "Windows protegeu o computador" nas primeiras instalações até o binário ganhar reputação ou receber certificado Authenticode.
