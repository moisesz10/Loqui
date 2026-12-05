# Loqui — Arquitetura de Segurança (AppSec)

## 1. Autenticação e Gestão de Sessões
- **Hash de senhas:** Argon2id (`argon2-cffi`, `memory=64 MiB`, `time=3`, `parallelism=2`, sem truncamento em 72 bytes). Hashes `bcrypt` legados são migrados de forma transparente para Argon2id no próximo login.
- **JWT:** Access token de curta duração (60 min) e Refresh token (7 dias) com validação obrigatória de `sub`, `exp`, `ver`, `type`, `jti`, `iss` (`loqui-api`) e `aud` (`loqui-client`).
- **Rotação e detecção de replay:** Cada `/api/v1/auth/refresh` invalida o `jti` anterior em `refresh_sessions`. Reutilizar um refresh token já rotacionado revoga **toda a família de sessões** (`token_version++`, todos os refresh tokens e WebSockets ativos fechados com `4401`).
- **MFA (2FA TOTP):** RFC 6238 (6 dígitos, 30s) com `/auth/mfa/setup`, `/auth/mfa/enable`, `/auth/mfa/disable` e exigência de `totpCode` no login quando ativo. `mfa_secret` nunca é exposto pela API.
- **Recuperação de senha:** Resposta genérica anti-enumeração, token opaco de 256 bits persistido apenas como hash SHA-256 com TTL de 15 min, uso único e revogação imediata de sessões após confirmação.
- **Proteção contra força bruta:** Lockout persistente de 15 min após 5 tentativas inválidas (`429`) + rate limiting distribuído por IP e conta.

## 2. Autorização, RBAC e Anti-IDOR
- Toda rota protegida valida posse ou vínculo no servidor (`_ensure_channel_access`, `_can_access_upload`).
- **RBAC de servidores:** Criação de canais e geração de convites restritas a `owner` e `moderator`.
- **Uploads privados (`UploadModel`):** Download em `GET /api/v1/uploads/{filename}` autorizado apenas ao dono do arquivo, avatares ou participantes autorizados do canal/DM onde a imagem foi anexada (`403` nos demais casos).
- **Exposição mínima:** `_serialize_user(..., include_private=False)` nunca expõe `email`, `password_hash`, `mfa_secret`, `mfaEnabled` ou `token_version` de terceiros.

## 3. Proteções HTTP, XSS, CSRF e Uploads
- **CSRF:** Middleware `csrf_and_origin_guard` valida `Origin`/`Referer` em todas as mutações (`POST`/`PUT`/`PATCH`/`DELETE`) e exige Double-Submit Cookie (`loqui_csrf` + `X-CSRF-Token`) em mutações autenticadas por cookie.
- **Cookies:** `HttpOnly=True`, `SameSite=lax`, `Secure=True` em `ENV=prod`, `Path=/api/v1/auth` no refresh cookie.
- **CSP e Headers:** `Content-Security-Policy` na API (`default-src 'none'`), no Web (`src/app.html`) e no Desktop (`src-tauri/tauri.conf.json`), somados a `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer` e HSTS em produção.
- **Uploads:** Limite de 10 MB, validação de extensão única, MIME ↔ extensão, *magic bytes*, bloqueio de assinaturas executáveis (`ELF`, `PE/MZ`, `#!`, `<?php`, `<script`, `<svg`), diretório `0700` e arquivos `0600` (sem bit de execução).

## 4. WebSocket e WebRTC
- Autenticação via primeiro frame JSON (nunca na URL), limite de 16 KB por frame (`1009`), rate limit por usuário, revalidação periódica de `token_version`/`exp` e encerramento imediato em revogação (`4401`).
- Credenciais TURN efêmeras geradas no servidor via HMAC-SHA1 (`/api/v1/voice/ice-servers`); nenhum segredo TURN permanente é enviado ao cliente.

## 5. Desktop Tauri 2
- Capability [default.json](../src-tauri/capabilities/default.json) restrita a `core:default` e `opener:allow-open-url` somente para `https://**`.
