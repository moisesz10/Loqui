# Loqui — Design System (Orchid Indigo)

Fonte única de verdade em [src/lib/styles/design-system.css](../src/lib/styles/design-system.css), importada no layout raiz [src/routes/+page.svelte](../src/routes/+page.svelte) preservando integralmente a identidade visual própria do Loqui.

---

## 1. Paleta de Cores

| Token | Valor | Uso |
|---|---|---|
| `--loqui-bg-void` | `#080023` | Fundo principal (dark void) |
| `--loqui-bg-deep` | `#0b0529` | Superfície de cards principais |
| `--loqui-bg-surface` | `#0f0a2b` | Barras, switchers e painéis secundários |
| `--loqui-bg-elevated` | `#16103a` | Modais e superfícies elevadas |
| `--loqui-primary` | `#6c46e8` | Cor primária da marca (Orchid Purple) |
| `--loqui-primary-hover` | `#7c58f5` | Hover de ações primárias |
| `--loqui-primary-active` | `#542cd4` | Estado ativo/pressionado |
| `--loqui-lavender` | `#ac91ff` | Acentos, links, foco `:focus-visible` |
| `--loqui-lime` | `#ddff6f` | Destaque editorial de marca e sucesso |
| `--loqui-danger` | `#ff6b72` | Erros de validação e ações destrutivas (LGPD) |
| `--loqui-text-primary` | `#f1f0f7` | Títulos e texto principal (alto contraste) |
| `--loqui-text-secondary` | `#babcd8` | Labels e texto de apoio |
| `--loqui-text-muted` | `#9391ad` | Subtítulos e metadados |

## 2. Tipografia
- **Sans:** `'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`
- **Mono:** `'JetBrains Mono', 'Inconsolata', ui-monospace, monospace`
- **Escala:** `--loqui-text-xs` (`0.72rem`), `--loqui-text-sm` (`0.82rem`), `--loqui-text-base` (`0.9rem`), `--loqui-text-lg` (`1.125rem`), `--loqui-text-xl` (`1.5rem`), `--loqui-text-2xl` (`2rem`).

## 3. Espaçamento, Raios e Sombras
- **Espaçamento:** múltiplos de 4px (`--loqui-space-1` = `4px` até `--loqui-space-12` = `48px`).
- **Raios:** `8px` (`sm`), `12px` (`md`, inputs e alertas), `18px` (`lg`), `24px` (`xl`, cards), `9999px` (`pill`, botões e switchers).
- **Sombras:** `--loqui-shadow-card`, `--loqui-shadow-cta`, `--loqui-shadow-cta-hover`, `--loqui-shadow-focus`.

## 4. Estados Interativos e Acessibilidade
- Todos os botões e inputs padronizados implementam **Default, Hover, Focus (`:focus-visible`), Active, Disabled, Loading (`.loqui-spinner`), Error e Success**.
- Alertas utilizam `role="alert"` / `aria-live="assertive"` (erro) e `role="status"` / `aria-live="polite"` (sucesso).
- Respeito integral a `@media (prefers-reduced-motion: reduce)`.
