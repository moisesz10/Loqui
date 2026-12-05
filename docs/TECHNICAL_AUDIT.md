# Loqui — Auditoria Técnica Completa (Fase 1)

**Branch:** `improvement/loqui-production-readiness`  
**Base auditada:** commit `41ea85c`  
**Escopo:** Frontend (`src/`), Desktop Tauri/Rust (`src-tauri/`), Backend (`backend/`), Banco de Dados, Tempo Real (WebSocket/WebRTC), Infraestrutura (Docker/CI) e Documentação.

---

## Resumo Executivo

O Loqui já possui uma base sólida de segurança no backend (Argon2id, TOTP MFA, rotação de refresh tokens com detecção de reutilização, CSRF Double-Submit + Origin, CSP, anti-IDOR e 23 testes AppSec) e frontend em Svelte 5 + SvelteKit 3.4.1 com `0` vulnerabilidades no `npm audit` e `pip-audit`.

Contudo, a auditoria completa identificou **lacunas críticas e altas de engenharia de produção** que impedem considerar o produto pronto para lançamento comercial:

- **2 problemas CRÍTICOS** (fallback offline de autenticação/cadastro no frontend simulando sucesso em produção; WebSockets já abertos não encerrados após revogação de sessão e sem limite de tamanho/taxa).
- **5 problemas ALTOS** (ordem de carregamento do `.env` em `config.py`; ausência de migrações versionadas com Alembic; rate limiter apenas em memória sem Redis distribuído; estado falso de conexão WebRTC e ausência de credenciais TURN temporárias; herança de dados do `FOUNDER_USER` em novos usuários remotos).
- **6 problemas MÉDIOS** (consultas N+1 no SQLAlchemy; reconexão WebSocket sem `auth:ok`/deduplicação/refresh; Dockerfile single-stage sem `HEALTHCHECK` e sem `/ready`; ausência de testes unitários de frontend e teste de integração de 12 etapas; permissões amplas em `opener:default` no Tauri; documentação técnica incompleta).
- **2 problemas BAIXOS** (ausência de benchmark reproduzível de latência/memória; `app-state.svelte.ts` monolítico com mistura de responsabilidades).

---

## Matriz de Achados

### [CRÍTICO-01] Cadastro e login com fallback offline simulando sucesso mesmo em produção
- **Gravidade:** CRÍTICO
- **Arquivos afetados:** [src/lib/services/app-state.svelte.ts](../src/lib/services/app-state.svelte.ts) (linhas 493–633)
- **Evidências:**
  - `registerAccount()` captura erros de rede/servidor e, caso a mensagem não contenha 3 substrings específicas, cria um `newUser` local, chama `this.login(newUser)` e retorna `{ success: true }` inclusive quando `import.meta.env.PROD === true`.
  - `authenticateUser()` consulta `localStorage.getItem('loqui_registered_accounts')` com hash SHA-256 local.
  - Em ambos os fluxos, `...FOUNDER_USER` é mesclado ao usuário remoto, herdando badges, orbs e links do fundador.
- **Impacto:** Usuários em produção podem acreditar que criaram conta real quando o backend falhou, gerando perda total de dados, dessincronização e privilégios/atributos indevidos.
- **Solução recomendada:** Remover completamente fallback de autenticação simulada em produção; exigir confirmação real do backend no cadastro e login; retornar mensagens claras de erro de conexão/servidor; usar base neutra (`createDefaultUser`) em vez de `FOUNDER_USER`.
- **Critério de aceitação:** Falha no backend retorna `{ success: false, error }` sem autenticar usuário; nenhum dado de `FOUNDER_USER` vaza para contas novas; testes automatizados validam o comportamento.

### [CRÍTICO-02] WebSockets ativos não são encerrados após revogação de sessão e carecem de limites
- **Gravidade:** CRÍTICO
- **Arquivos afetados:** [backend/app/main.py](../backend/app/main.py) (linhas 1350–1422), [backend/app/realtime.py](../backend/app/realtime.py)
- **Evidências:**
  - `_revoke_all_user_sessions()` incrementa `token_version` e revoga refresh tokens, mas não fecha os sockets ativos em `hub.user_sockets[user_id]`.
  - O loop `ws.receive_json()` não impõe limite de tamanho do payload, não impõe rate limit por conexão, não revalida expiração (`exp`) ou `token_version` durante a sessão e não atribui `eventId` único aos eventos enviados.
- **Impacto:** Uma sessão revogada via logout, troca de senha ou detecção de replay continua recebendo mensagens privadas e sinalização WebRTC indefinidamente via WebSocket aberto; um cliente malicioso pode enviar frames gigantes (DoS de memória).
- **Solução recomendada:** Adicionar `hub.disconnect_user(user_id, code=4401)` acionado em logout, troca/reset de senha, desativação de MFA e detecção de replay; limitar tamanho máximo de frame WS (ex.: 16 KB), aplicar rate limit de mensagens WS, revalidar `exp`/`token_version` periodicamente e incluir `eventId` (UUID) em todos os eventos.
- **Critério de aceitação:** Teste automatizado comprova que após `POST /api/v1/auth/logout`, o WebSocket aberto recebe fechamento `4401` e não recebe novos eventos; frame acima do limite é rejeitado.

---

### [ALTO-01] Ordem de avaliação de `.env` em `config.py` quebra flags derivadas de `ENV`
- **Gravidade:** ALTO
- **Arquivos afetados:** [backend/app/core/config.py](../backend/app/core/config.py) (linhas 6–75)
- **Evidências:** `_IS_PROD = os.getenv("ENV", "dev") == "prod"` é avaliado no import do módulo, **antes** do `BaseSettings` carregar `.env`. Variáveis como `ENV=prod` definidas apenas no `.env` não ativavam `COOKIE_SECURE`, `CORS_ORIGINS` restrito, `ALLOWED_HOSTS` ou `DB_AUTO_CREATE=False`.
- **Impacto:** Risco de subir produção com CORS permissivo, cookies sem `Secure`, `ALLOWED_HOSTS=["*"]` e `DB_AUTO_CREATE=True`.
- **Solução recomendada:** Centralizar a derivação de padrões dependentes de `ENV` em um `@model_validator(mode="after")` dentro de `Settings`, validando explicitamente `dev`, `test` e `prod` após o carregamento do `.env`.
- **Critério de aceitação:** Testes unitários confirmam que `Settings(ENV="prod", SECRET_KEY=...)` e `.env` com `ENV=prod` aplicam todas as restrições de produção e bloqueiam configurações inseguras.

### [ALTO-02] Ausência de migrações versionadas com Alembic
- **Gravidade:** ALTO
- **Arquivos afetados:** [backend/pyproject.toml](../backend/pyproject.toml), [backend/app/main.py](../backend/app/main.py), [backend/app/models.py](../backend/app/models.py)
- **Evidências:** O schema depende de `Base.metadata.create_all()` e de um bloco `ALTER TABLE` manual em `main.py`. Não existe `alembic.ini` nem histórico de revisões.
- **Impacto:** Evoluções de schema em produção ficam frágeis, sem rollback controlado, sem histórico auditável e incompatíveis com o papel `loqui_migrator` separado.
- **Solução recomendada:** Adicionar `alembic` às dependências, configurar `backend/alembic.ini` e `backend/alembic/env.py` lendo `DATABASE_URL` de `Settings`, criar revisão inicial completa com índices e constraints, e testar `upgrade head` / `downgrade` em banco vazio e cópia de banco existente.
- **Critério de aceitação:** `alembic upgrade head` executa com sucesso em banco SQLite vazio e em cópia do banco atual sem perda de dados.

### [ALTO-03] Rate limiting somente em memória (não distribuído)
- **Gravidade:** ALTO
- **Arquivos afetados:** [backend/app/main.py](../backend/app/main.py) (linhas 116–235), [backend/app/core/config.py](../backend/app/core/config.py)
- **Evidências:** `_rate_hits` usa `defaultdict(deque)` na memória do processo Python.
- **Impacto:** Com múltiplas réplicas ou workers Uvicorn/Gunicorn, o limite é multiplicado pelo número de processos; reinícios zeram contadores.
- **Solução recomendada:** Criar `backend/app/core/rate_limit.py` com suporte nativo a **Redis** (`REDIS_URL`, janela deslizante atômica via pipeline/EXPIRE) e política segura em caso de falha do Redis (fallback ativo para limiter local estrito + log de alerta crítico, ou modo fail-closed configurável via `RATE_LIMIT_FAIL_CLOSED=true` em produção — nunca desativando proteções silenciosamente).
- **Critério de aceitação:** Testes validam backend em memória, backend Redis (simulado/real) e comportamento fail-safe/fail-closed quando Redis está indisponível.

### [ALTO-04] Estado falso de conexão WebRTC e ausência de credenciais TURN temporárias
- **Gravidade:** ALTO
- **Arquivos afetados:** [src/lib/services/webrtc-voice-service.ts](../src/lib/services/webrtc-voice-service.ts) (linhas 73–129, 232–276), [backend/app/main.py](../backend/app/main.py)
- **Evidências:**
  - Quando `getUserMedia` falha (permissão negada ou dispositivo ausente), o `catch` define `this.isConnected = true` e retorna `true` ("fallback mock").
  - `RTCPeerConnection` usa apenas STUN público do Google; sem TURN, chamadas entre redes atrás de NAT simétrico falham silenciosamente.
  - Não monitora `connectionstatechange` / `iceconnectionstatechange` nem expõe estado real (`disconnected | connecting | connected | failed`) ou erro amigável ao usuário.
- **Impacto:** Usuário vê "Conectado" quando ninguém o ouve; falhas em redes corporativas/4G sem TURN; vazamento de recursos em reconexões.
- **Solução recomendada:** Remover o falso `this.isConnected = true` no `catch`; implementar máquina de estados real (`connectionState`, `lastError`), `setDeafen()`, limpeza completa de tracks/peers, reconexão ICE controlada e endpoint autenticado `GET /api/v1/voice/ice-servers` gerando credenciais TURN efêmeras via HMAC-SHA1 (padrão coturn REST) sem expor segredos permanentes no frontend.
- **Critério de aceitação:** Negação de microfone retorna `false` com `connectionState = 'failed'` e mensagem clara; endpoint `/api/v1/voice/ice-servers` retorna credenciais efêmeras quando `TURN_SECRET` está configurado e exige autenticação.

### [ALTO-05] Vazamento de atributos do `FOUNDER_USER` em novos usuários
- **Gravidade:** ALTO
- **Arquivos afetados:** [src/lib/services/app-state.svelte.ts](../src/lib/services/app-state.svelte.ts) (linhas 500–506, 568–574)
- **Evidências:** `const remoteUser: User = { ...FOUNDER_USER, ...(res.user as Partial<User>) }` copia `badges: ['founder', 'admin', ...]`, `orbs: 99999`, `isSpeedSubscriber: true` para qualquer usuário comum logado.
- **Impacto:** UI exibe qualquer usuário comum com badges de fundador/admin e saldos falsos.
- **Solução recomendada:** Criar `createNeutralUser(partial)` sem privilégios ou saldos do fundador.
- **Critério de aceitação:** Usuário recém-registrado tem `role: 'user'`, `isAdmin: false`, `badges: []`, `orbs: 0`.

---

### [MÉDIO-01] Consultas N+1 no SQLAlchemy e ausência de índices compostos
- **Gravidade:** MÉDIO
- **Arquivos afetados:** [backend/app/main.py](../backend/app/main.py), [backend/app/models.py](../backend/app/models.py)
- **Evidências:** `list_servers()`, `list_messages()`, `list_friends()` e `list_topics()` acessam relacionamentos (`author`, `members.user`, `channels`, `upvotes`, `replies.author`) sem `selectinload`/`joinedload`. `MessageModel` não possui índice composto `(channel_id, created_at)`.
- **Impacto:** Degradação linear/quadrática de latência conforme o volume de mensagens e servidores cresce.
- **Solução recomendada:** Adicionar `selectinload`/`joinedload` nas rotas de listagem e índice composto `(channel_id, created_at)` no modelo e na migração Alembic.
- **Critério de aceitação:** Queries de listagem executam com eager loading e índice composto verificado na migração.

### [MÉDIO-02] Cliente WebSocket marca conectado antes de `auth:ok` e não deduplica eventos
- **Gravidade:** MÉDIO
- **Arquivos afetados:** [src/lib/services/realtime-service.ts](../src/lib/services/realtime-service.ts)
- **Evidências:** `this.isConnected = true` ocorre no `onopen` antes do servidor confirmar `auth:ok`; fechamento `4401` agenda reconexão infinita sem tentar refresh ou encerrar; sem deduplicação por `eventId`.
- **Impacto:** Mensagens duplicadas após reconexão e loop de reconexão com token revogado.
- **Solução recomendada:** Só marcar conectado após `auth:ok`, tratar código `4401` tentando refresh de sessão uma vez (ou desconectando), deduplicar eventos por `eventId` com conjunto limitado (LRU) e emitir callback de ressincronização ao reconectar.
- **Critério de aceitação:** Testes unitários validam estado de conexão, deduplicação por `eventId` e tratamento de `4401`.

### [MÉDIO-03] Dockerfile single-stage sem `HEALTHCHECK` e ausência de endpoint `/ready`
- **Gravidade:** MÉDIO
- **Arquivos afetados:** [backend/Dockerfile](../backend/Dockerfile), [backend/app/main.py](../backend/app/main.py)
- **Evidências:** Imagem única compila dependências no mesmo estágio de runtime; sem `HEALTHCHECK`; sem `GET /ready` validando conectividade real com o banco (e Redis).
- **Impacto:** Imagem maior, superfície de ataque desnecessária e orquestradores sem probe real de prontidão.
- **Solução recomendada:** Refatorar para multi-stage Docker build + `HEALTHCHECK`, criar `docker-compose.prod.yml` com PostgreSQL + Redis + Backend, e adicionar `GET /ready`.
- **Critério de aceitação:** `/ready` retorna `200` com DB saudável e `503` se DB falhar; Dockerfile multi-stage validado.

### [MÉDIO-04] Ausência de testes unitários no frontend e teste E2E/integração do fluxo completo
- **Gravidade:** MÉDIO
- **Arquivos afetados:** [package.json](../package.json), `src/`, `backend/tests/`
- **Evidências:** Não há runner de testes frontend (`vitest`) nem teste de integração cobrindo as 12 etapas (cadastro → login → servidor → canal → convite → aceite → mensagens → sala de voz → desconexão → reconexão → logout → rejeição de sessão revogada).
- **Impacto:** Regressões no frontend e em fluxos ponta-a-ponta passam despercebidas.
- **Solução recomendada:** Configurar `vitest` no frontend com testes reais dos serviços críticos e criar `backend/tests/test_integration_flow.py` validando o fluxo completo de 12 etapas.
- **Critério de aceitação:** `npm test` e `pytest` aprovados e integrados ao CI.

### [MÉDIO-05] Permissões genéricas em Tauri (`opener:default`) e ausência de testes Rust
- **Gravidade:** MÉDIO
- **Arquivos afetados:** [src-tauri/capabilities/default.json](../src-tauri/capabilities/default.json), [src-tauri/src/lib.rs](../src-tauri/src/lib.rs)
- **Evidências:** `opener:default` permite abrir esquemas amplos; `lib.rs` não possui validação nem testes unitários.
- **Impacto:** Risco de abuso de abertura de arquivos/esquemas locais caso um link malicioso alcance o opener.
- **Solução recomendada:** Restringir escopo do plugin `opener` apenas a URLs `https://` seguras, validar comandos IPC em `lib.rs`, adicionar testes Rust e validar com `cargo fmt --check`, `cargo clippy` e `cargo test`.
- **Critério de aceitação:** Capabilities restritas a HTTPS, `cargo clippy` e `cargo test` passando sem avisos.

### [MÉDIO-06] Documentação técnica fragmentada / ausente
- **Gravidade:** MÉDIO
- **Arquivos afetados:** [README.md](../README.md), `docs/`
- **Evidências:** Não existem `docs/ARCHITECTURE.md`, `docs/SECURITY.md`, `docs/DEPLOYMENT.md`, `docs/DATABASE.md`, `docs/TESTING.md`, `docs/CONTRIBUTING.md` nem `docs/CHANGELOG.md`.
- **Impacto:** Onboarding lento e risco operacional em deploy, backup e resposta a incidentes.
- **Solução recomendada:** Criar toda a suíte documental refletindo fielmente o código real.
- **Critério de aceitação:** Todos os documentos criados e coerentes com o código implementado.

---

### [BAIXO-01] Ausência de benchmarks reproduzíveis de desempenho
- **Gravidade:** BAIXO
- **Arquivos afetados:** `backend/scripts/`
- **Evidências:** Nenhuma medição reproduzível de latência de API, throughput de mensagens e uso de memória.
- **Solução recomendada:** Criar `backend/scripts/benchmark.py` reproduzível e registrar medições reais.
- **Critério de aceitação:** Script executável gerando métricas reais documentadas no relatório final.

### [BAIXO-02] `app-state.svelte.ts` concentra estado de autenticação, voz, UI e sincronização
- **Gravidade:** BAIXO
- **Arquivos afetados:** [src/lib/services/app-state.svelte.ts](../src/lib/services/app-state.svelte.ts)
- **Evidências:** Arquivo com 1.282 linhas misturando defaults de usuário, autenticação, sincronização e lógica de interface.
- **Solução recomendada:** Extrair fábrica neutra de usuário e helpers de sessão/sincronização sem quebrar a API pública de `appState`.
- **Critério de aceitação:** `svelte-check` e testes frontend passando sem regressões.
