export const DESKTOP_EVENT_TOGGLE_MUTE = 'loqui:shortcut-toggle-mute';
export const DESKTOP_EVENT_TOGGLE_DEAFEN = 'loqui:shortcut-toggle-deafen';

export interface DesktopShortcutHandlers {
  onToggleMute: () => void;
  onToggleDeafen: () => void;
}

/**
 * Detecta se a aplicação está rodando dentro do shell nativo Tauri 2.
 * No navegador Web comum, retorna `false` com custo zero.
 */
export function isTauriDesktop(): boolean {
  return typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window;
}

/**
 * Conecta os eventos emitidos pelo processo Rust (System Tray e Atalhos Globais)
 * às ações de voz do frontend Svelte 5. Retorna uma função de limpeza segura.
 */
export function initDesktopBridge(handlers: DesktopShortcutHandlers): () => void {
  if (!isTauriDesktop()) {
    return () => {};
  }

  let disposed = false;
  const unlisteners: Array<() => void> = [];

  void (async () => {
    try {
      const { listen } = await import('@tauri-apps/api/event');
      if (disposed) return;

      const unMute = await listen(DESKTOP_EVENT_TOGGLE_MUTE, () => {
        handlers.onToggleMute();
      });
      if (disposed) {
        unMute();
        return;
      }
      unlisteners.push(unMute);

      const unDeafen = await listen(DESKTOP_EVENT_TOGGLE_DEAFEN, () => {
        handlers.onToggleDeafen();
      });
      if (disposed) {
        unDeafen();
        return;
      }
      unlisteners.push(unDeafen);
    } catch (err) {
      console.warn('[Loqui Desktop] Falha ao inicializar ponte de atalhos nativos:', err);
    }
  })();

  return () => {
    disposed = true;
    while (unlisteners.length > 0) {
      const fn = unlisteners.pop();
      try {
        fn?.();
      } catch {
        // Ignora erro ao desconectar listener em teardown
      }
    }
  };
}
