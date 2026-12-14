import { describe, expect, it, vi } from 'vitest';
import {
  DESKTOP_EVENT_TOGGLE_DEAFEN,
  DESKTOP_EVENT_TOGGLE_MUTE,
  initDesktopBridge,
  isTauriDesktop,
} from './desktop-bridge';

describe('desktop-bridge', () => {
  it('returns false for isTauriDesktop in standard web/node test environment', () => {
    expect(isTauriDesktop()).toBe(false);
  });

  it('returns a safe no-op cleanup function outside Tauri', () => {
    const onToggleMute = vi.fn();
    const onToggleDeafen = vi.fn();

    const cleanup = initDesktopBridge({ onToggleMute, onToggleDeafen });
    expect(typeof cleanup).toBe('function');
    expect(() => cleanup()).not.toThrow();
    expect(onToggleMute).not.toHaveBeenCalled();
    expect(onToggleDeafen).not.toHaveBeenCalled();
  });

  it('uses distinct namespaced Tauri event names matching Rust backend', () => {
    expect(DESKTOP_EVENT_TOGGLE_MUTE).toBe('loqui:shortcut-toggle-mute');
    expect(DESKTOP_EVENT_TOGGLE_DEAFEN).toBe('loqui:shortcut-toggle-deafen');
  });
});
