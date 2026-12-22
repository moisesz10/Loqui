export const DESKTOP_EVENT_TOGGLE_MUTE = 'loqui:shortcut-toggle-mute';
export const DESKTOP_EVENT_TOGGLE_DEAFEN = 'loqui:shortcut-toggle-deafen';

export interface DesktopShortcutHandlers {
  onToggleMute: () => void;
  onToggleDeafen: () => void;
}

export interface DesktopUpdateInfo {
  version: string;
  notes: string;
}

/**
 * Detecta se a aplicação está rodando dentro do shell nativo Tauri 2.
 * No navegador Web comum, retorna `false` com custo zero.
 */
export function isTauriDesktop(): boolean {
  return typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window;
}

/**
 * Envia uma notificação nativa do sistema operacional (Windows Toast / Linux libnotify)
 * via comando Rust. Retorna `false` fora do App Desktop.
 */
export async function sendDesktopNotification(title: string, body: string): Promise<boolean> {
  if (!isTauriDesktop()) return false;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    await invoke('send_desktop_notification', { title, body });
    return true;
  } catch (err) {
    console.warn('[Loqui Desktop] Falha ao disparar notificação nativa:', err);
    return false;
  }
}

/**
 * Restaura e foca a janela principal do Loqui (mesmo quando minimizada na bandeja).
 */
export async function focusDesktopWindow(): Promise<void> {
  if (!isTauriDesktop()) return;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    await invoke('focus_main_window');
  } catch {
    // Ignora erro fora do Tauri
  }
}

/**
 * Verifica se há uma nova versão assinada do Loqui Desktop disponível.
 */
export async function checkForDesktopUpdate(): Promise<DesktopUpdateInfo | null> {
  if (!isTauriDesktop()) return null;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    const result = await invoke<DesktopUpdateInfo | null>('check_for_desktop_update');
    return result && typeof result.version === 'string' ? result : null;
  } catch {
    return null;
  }
}

/**
 * Baixa, valida a assinatura criptográfica, instala a atualização e reinicia o App Desktop.
 */
export async function installDesktopUpdate(): Promise<boolean> {
  if (!isTauriDesktop()) return false;
  const { invoke } = await import('@tauri-apps/api/core');
  return invoke<boolean>('install_desktop_update');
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
