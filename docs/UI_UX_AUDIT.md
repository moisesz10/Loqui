# Loqui — Auditoria Visual e de UX (UI/UX Audit)

**Branch:** `improvement/loqui-premium-ui`  
**Stack Frontend:** Svelte 5 + SvelteKit 3.4.1 + TypeScript + CSS Design Tokens (`src/lib/styles/design-system.css`)  
**Escopo:** Tela de autenticação (Login, Cadastro, Recuperação/Redefinição de senha, MFA TOTP), Design System global, acessibilidade, responsividade e telas internas (`SettingsModal`, layout principal).

---

## 1. Diagnóstico Inicial (Estado ANTES)

### Problemas Encontrados na Auditoria Visual e de Código
1. **Overflow horizontal e vertical indevido na tela de login (Desktop `1366×768` e Mobile `390×844`):**
   - **Causa raiz:** `.orb-1` (`top: -140px; left: -100px`) e `.orb-2` (`bottom: -140px; right: -100px`) estavam posicionados como filhos diretos de `.loqui-auth-screen` (`overflow-y: auto`), forçando o navegador a calcular `overflow-x: auto` e exibir barras horizontal (~93% desktop / ~78% mobile) e vertical (~85%) desnecessárias.
   - **Também no layout raiz (`+page.svelte`):** `width: 100vw; height: 100vh;` causava risco de overflow horizontal em sistemas com scrollbar clássica.
2. **Identidade ausente no mobile (`<= 820px`):**
   - Ao ocultar `.auth-brand-showcase` no mobile, nenhum logotipo ou marca `LOQUI` permanecia visível na tela de autenticação.
3. **Quebra de linha desconfortável em `390×844`:**
   - `"Manter sessão conectada"` e `"Esqueci minha senha"` quebravam em duas linhas na linha de metadados do login.
4. **Ausência de tokens centralizados e acessibilidade global:**
   - Cores, sombras, raios, espaçamentos e foco `:focus-visible` estavam espalhados em componentes isolados, sem suporte global a `@media (prefers-reduced-motion: reduce)`.
5. **Zona de Perigo (LGPD) em `SettingsModal.svelte`:**
   - O botão "Excluir Minha Conta" utilizava o mesmo estilo roxo primário (`.btn-primary-orchid`) das ações comuns, sem diferenciação semântica de ação destrutiva.

---

## 2. Comparação Visual (ANTES × DEPOIS — Validado em Navegador Real)

| Critério | ANTES (`1366×768` / `390×844`) | DEPOIS (`1366×768` / `390×844`) |
|---|---|---|
| Barra horizontal / vertical na tela de login | Presente em desktop e mobile | **Eliminada (zero overflow)** em desktop e mobile |
| Marca LOQUI no mobile (`390×844`) | Ausente | **Header compacto LOQUI** com logo squircle visível |
| Linha `"Manter sessão conectada"` + `"Esqueci minha senha"` | Quebrava em 2 linhas no mobile | **Alinhada em linha única** sem quebra forçada |
| Proporções do card de autenticação | `max-width: 900px`, painel esquerdo vazio abaixo do título | `max-width: 960px`, subtítulo + 3 destaques sutis + borda gradiente refinada |
| Fluxos interativos (Login, Cadastro, Esqueci minha senha) | Sem spinner de carregamento unificado | **Transições suaves, spinner de loading, `role="alert"` e 0 erros no console** |
| Zona de perigo (LGPD) em Configurações | Botão roxo primário igual ao de salvar | **Card semântico vermelho** (`.danger-zone-card` + `.btn-danger-orchid`) |
