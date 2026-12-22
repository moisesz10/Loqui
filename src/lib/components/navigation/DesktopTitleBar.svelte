<script lang="ts">
  import { onDestroy, onMount } from 'svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import { isTauriDesktop } from '../../services/desktop-bridge';

  let isDesktop = $state(false);
  let isMaximized = $state(false);
  let unlistenResize: (() => void) | null = null;

  async function syncMaximizedState() {
    try {
      const { getCurrentWindow } = await import('@tauri-apps/api/window');
      isMaximized = await getCurrentWindow().isMaximized();
    } catch {
      // Ignora fora do ambiente Tauri
    }
  }

  async function handleMinimize() {
    try {
      const { getCurrentWindow } = await import('@tauri-apps/api/window');
      await getCurrentWindow().minimize();
    } catch {
      // Ignora erro
    }
  }

  async function handleToggleMaximize() {
    try {
      const { getCurrentWindow } = await import('@tauri-apps/api/window');
      const win = getCurrentWindow();
      await win.toggleMaximize();
      isMaximized = await win.isMaximized();
    } catch {
      // Ignora erro
    }
  }

  async function handleClose() {
    try {
      const { getCurrentWindow } = await import('@tauri-apps/api/window');
      // Dispara CloseRequested no Rust -> minimiza para a bandeja mantendo a voz ativa
      await getCurrentWindow().close();
    } catch {
      // Ignora erro
    }
  }

  onMount(() => {
    isDesktop = isTauriDesktop();
    if (!isDesktop) return;

    void (async () => {
      try {
        const { getCurrentWindow } = await import('@tauri-apps/api/window');
        const win = getCurrentWindow();
        isMaximized = await win.isMaximized();
        unlistenResize = await win.onResized(() => {
          void syncMaximizedState();
        });
      } catch {
        // Ignora erro
      }
    })();
  });

  onDestroy(() => {
    unlistenResize?.();
    unlistenResize = null;
  });
</script>

{#if isDesktop}
  <header class="loqui-desktop-titlebar" data-tauri-drag-region aria-label="Barra da janela do Loqui">
    <!-- svelte-ignore a11y_no_static_element_interactions -->
    <div
      class="titlebar-drag-area"
      data-tauri-drag-region
      ondblclick={handleToggleMaximize}
    >
      <span class="titlebar-brand" data-tauri-drag-region>
        <LoquiLogo size={14} color="#ac91ff" glow={false} />
        <span class="titlebar-wordmark" data-tauri-drag-region>LOQUI</span>
      </span>
    </div>

    <div class="titlebar-controls" role="group" aria-label="Controles da janela">
      <button
        type="button"
        class="titlebar-btn"
        aria-label="Minimizar janela"
        title="Minimizar"
        onclick={handleMinimize}
      >
        <svg viewBox="0 0 12 12" width="11" height="11" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
          <line x1="2" y1="6" x2="10" y2="6" />
        </svg>
      </button>

      <button
        type="button"
        class="titlebar-btn"
        aria-label={isMaximized ? 'Restaurar janela' : 'Maximizar janela'}
        title={isMaximized ? 'Restaurar' : 'Maximizar'}
        onclick={handleToggleMaximize}
      >
        {#if isMaximized}
          <svg viewBox="0 0 12 12" width="11" height="11" fill="none" stroke="currentColor" stroke-width="1.25" aria-hidden="true">
            <rect x="2" y="3.5" width="6.5" height="6.5" rx="1" />
            <path d="M3.5 3.5V2.5a1 1 0 0 1 1-1H9.5a1 1 0 0 1 1 1V7.5a1 1 0 0 1-1 1H8.5" />
          </svg>
        {:else}
          <svg viewBox="0 0 12 12" width="11" height="11" fill="none" stroke="currentColor" stroke-width="1.25" aria-hidden="true">
            <rect x="2" y="2" width="8" height="8" rx="1.2" />
          </svg>
        {/if}
      </button>

      <button
        type="button"
        class="titlebar-btn titlebar-btn-close"
        aria-label="Fechar para a bandeja do sistema"
        title="Minimizar para a bandeja"
        onclick={handleClose}
      >
        <svg viewBox="0 0 12 12" width="11" height="11" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" aria-hidden="true">
          <line x1="2.5" y1="2.5" x2="9.5" y2="9.5" />
          <line x1="9.5" y1="2.5" x2="2.5" y2="9.5" />
        </svg>
      </button>
    </div>
  </header>
{/if}

<style>
  .loqui-desktop-titlebar {
    height: 32px;
    min-height: 32px;
    width: 100%;
    background: #080023;
    border-bottom: 1px solid rgba(172, 145, 255, 0.12);
    display: flex;
    align-items: center;
    justify-content: space-between;
    user-select: none;
    -webkit-user-select: none;
    position: relative;
    z-index: 9999;
    flex-shrink: 0;
  }

  .titlebar-drag-area {
    flex: 1;
    height: 100%;
    display: flex;
    align-items: center;
    padding-left: 12px;
    min-width: 0;
  }

  .titlebar-brand {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    pointer-events: none;
  }

  .titlebar-wordmark {
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.16em;
    color: rgba(241, 240, 247, 0.72);
  }

  .titlebar-controls {
    display: flex;
    align-items: stretch;
    height: 100%;
    flex-shrink: 0;
  }

  .titlebar-btn {
    width: 44px;
    height: 100%;
    border: none;
    background: transparent;
    color: rgba(241, 240, 247, 0.72);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition:
      background-color 140ms ease,
      color 140ms ease;
  }

  .titlebar-btn:hover {
    background: rgba(172, 145, 255, 0.14);
    color: #ffffff;
  }

  .titlebar-btn:focus-visible {
    outline: 2px solid var(--loqui-lime, #d9ff63);
    outline-offset: -2px;
  }

  .titlebar-btn-close:hover {
    background: #e5484d;
    color: #ffffff;
  }
</style>
