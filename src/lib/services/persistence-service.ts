import type { User } from '../domain/models/user';
import type { Server } from '../domain/models/server';
import type { ChatMessage } from '../domain/models/message';
import type { AudioSettings } from '../domain/models/audio-settings';

const STORAGE_KEYS = {
  USER: 'loqui_user_profile',
  AUDIO: 'loqui_audio_settings',
  SERVERS: 'loqui_servers_v1',
  MESSAGES: 'loqui_messages_v1',
  THEME: 'loqui_theme_v1',
  CALIBRATION: 'loqui_audio_calibrated',
} as const;

export class PersistenceService {
  private isAvailable(): boolean {
    return typeof window !== 'undefined' && typeof localStorage !== 'undefined';
  }

  saveUserProfile(user: User): void {
    if (!this.isAvailable()) return;
    try {
      // Nunca persiste e-mail pessoal no localStorage (minimização de PII / LGPD)
      const { email: _omitEmail, ...safeProfile } = user;
      localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(safeProfile));
    } catch (e) {
      console.warn('[Persistence] Falha ao salvar perfil do usuário:', e);
    }
  }

  loadUserProfile(): Partial<User> | null {
    if (!this.isAvailable()) return null;
    try {
      const raw = localStorage.getItem(STORAGE_KEYS.USER);
      if (!raw) return null;
      return JSON.parse(raw);
    } catch {
      return null;
    }
  }

  saveAudioSettings(settings: AudioSettings): void {
    if (!this.isAvailable()) return;
    try {
      localStorage.setItem(STORAGE_KEYS.AUDIO, JSON.stringify(settings));
    } catch (e) {
      console.warn('[Persistence] Falha ao salvar configurações de áudio:', e);
    }
  }

  loadAudioSettings(): Partial<AudioSettings> | null {
    if (!this.isAvailable()) return null;
    try {
      const raw = localStorage.getItem(STORAGE_KEYS.AUDIO);
      if (!raw) return null;
      return JSON.parse(raw);
    } catch {
      return null;
    }
  }

  saveServers(servers: Server[]): void {
    if (!this.isAvailable()) return;
    try {
      localStorage.setItem(STORAGE_KEYS.SERVERS, JSON.stringify(servers));
    } catch (e) {
      console.warn('[Persistence] Falha ao salvar servidores:', e);
    }
  }

  loadServers(): Server[] | null {
    if (!this.isAvailable()) return null;
    try {
      const raw = localStorage.getItem(STORAGE_KEYS.SERVERS);
      if (!raw) return null;
      return JSON.parse(raw);
    } catch {
      return null;
    }
  }

  saveMessages(messages: Record<string, ChatMessage[]>): void {
    if (!this.isAvailable()) return;
    try {
      // Salva apenas as últimas 100 mensagens por canal para economizar espaço
      const trimmed: Record<string, ChatMessage[]> = {};
      for (const [chId, msgs] of Object.entries(messages)) {
        trimmed[chId] = msgs.slice(-100);
      }
      localStorage.setItem(STORAGE_KEYS.MESSAGES, JSON.stringify(trimmed));
    } catch (e) {
      console.warn('[Persistence] Falha ao salvar mensagens:', e);
    }
  }

  loadMessages(): Record<string, ChatMessage[]> | null {
    if (!this.isAvailable()) return null;
    try {
      const raw = localStorage.getItem(STORAGE_KEYS.MESSAGES);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      // Converter strings de data de volta para objetos Date
      for (const msgs of Object.values(parsed)) {
        if (Array.isArray(msgs)) {
          for (const m of msgs) {
            if (m.createdAt) m.createdAt = new Date(m.createdAt);
          }
        }
      }
      return parsed;
    } catch {
      return null;
    }
  }

  saveTheme(theme: string, sameAsDevice: boolean): void {
    if (!this.isAvailable()) return;
    try {
      localStorage.setItem(STORAGE_KEYS.THEME, JSON.stringify({ theme, sameAsDevice }));
    } catch {}
  }

  loadTheme(): { theme: string; sameAsDevice: boolean } | null {
    if (!this.isAvailable()) return null;
    try {
      const raw = localStorage.getItem(STORAGE_KEYS.THEME);
      if (!raw) return null;
      return JSON.parse(raw);
    } catch {
      return null;
    }
  }

  isAudioCalibrated(): boolean {
    if (!this.isAvailable()) return false;
    return localStorage.getItem(STORAGE_KEYS.CALIBRATION) === 'true';
  }

  setAudioCalibrated(calibrated: boolean): void {
    if (!this.isAvailable()) return;
    localStorage.setItem(STORAGE_KEYS.CALIBRATION, calibrated ? 'true' : 'false');
  }

  clearAllData(): void {
    if (!this.isAvailable()) return;
    try {
      for (const key of Object.values(STORAGE_KEYS)) {
        localStorage.removeItem(key);
      }
    } catch {}
  }
}

export const persistenceService = new PersistenceService();
