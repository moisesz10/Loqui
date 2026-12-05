# Loqui — UI/UX Changelog (`improvement/loqui-premium-ui`)

## Refinamentos Implementados

### Design System e Layout Global
- **Criado:** [src/lib/styles/design-system.css](../src/lib/styles/design-system.css) com paleta Orchid Indigo, escala tipográfica, espaçamentos, raios, sombras, foco acessível `:focus-visible`, spinner `.loqui-spinner` e suporte a `prefers-reduced-motion`.
- **Modificado:** [src/routes/+page.svelte](../src/routes/+page.svelte) importando o Design System central e substituindo `100vw`/`100vh` por `100%`/`100dvh` para evitar overflow horizontal.

### Tela de Autenticação (`LoquiAuthView.svelte`)
- **Overflow corrigido na causa raiz:** iluminação ambiente (`.orb-1`, `.orb-2`, `.orb-3`) isolada em `.auth-ambient-backdrop` (`position: fixed; overflow: hidden`) com `overflow-x: clip` no container raiz — **zero barra horizontal ou vertical** em desktop (`1366×768`) e mobile (`390×844`).
- **Proporções e hierarquia:** card refinado (`max-width: 960px`, `backdrop-filter`, borda gradiente sutil), subtítulo e 3 destaques no painel esquerdo, títulos/subtítulos contextuais para os 4 modos (`login`, `register`, `forgot`, `reset`).
- **Mobile dedicado (`<= 860px` / `<= 520px`):** header compacto com logo squircle LOQUI visível no mobile, grid de campos colapsando para 1 coluna em telas pequenas, alinhamento limpo de `"Manter sessão conectada"` + `"Esqueci minha senha"` e áreas de toque `>= 42–48px`.
- **Acessibilidade e microinterações:** `role="alert"`/`role="status"`, spinner de carregamento nos botões de envio, entrada suave `loquiFadeUp` e foco visível por teclado.

### Configurações de Segurança (`SettingsModal.svelte`)
- **Zona de Perigo LGPD:** separação semântica da exclusão de conta (`.danger-zone-card` e `.btn-danger-orchid`) distinguindo claramente ações destrutivas das ações primárias.
