/**
 * Loqui Realtime WebSocket Client
 * Gerencia conexão persistente com autenticação verificada (auth:ok),
 * deduplicação de eventos por eventId, keepalive ping/pong, tratamento de 4401
 * e reconexão exponencial controlada.
 */

import { apiClient } from './api-client';

export type RealtimeListener = (event: Record<string, unknown>) => void;
export type RealtimeConnectionState = 'disconnected' | 'connecting' | 'connected' | 'unauthorized';

const MAX_SEEN_EVENTS = 500;
const PING_INTERVAL_MS = 25000;

export class RealtimeService {
  private ws: WebSocket | null = null;
  private listeners: Set<RealtimeListener> = new Set();
  private seenEventIds: Set<string> = new Set();
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private pingTimer: ReturnType<typeof setInterval> | null = null;
  private pongTimeoutTimer: ReturnType<typeof setTimeout> | null = null;
  private reconnectDelayMs = 1500;
  private shouldReconnect = false;
  private hasConnectedOnce = false;
  private pendingMessages: Record<string, unknown>[] = [];

  public isConnected = false;
  public connectionState: RealtimeConnectionState = 'disconnected';

  subscribe(listener: RealtimeListener): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  private emit(event: Record<string, unknown>): void {
    for (const listener of this.listeners) {
      try {
        listener(event);
      } catch (err) {
        console.error('[LOQUI REALTIME] Erro em listener de evento:', event.type, err);
      }
    }
  }

  /** Deduplicação idempotente por eventId para evitar mensagens duplicadas em reconexões */
  isDuplicateEvent(eventId: unknown): boolean {
    if (typeof eventId !== 'string' || !eventId) return false;
    if (this.seenEventIds.has(eventId)) return true;
    this.seenEventIds.add(eventId);
    if (this.seenEventIds.size > MAX_SEEN_EVENTS) {
      const oldest = this.seenEventIds.values().next().value;
      if (oldest) this.seenEventIds.delete(oldest);
    }
    return false;
  }

  connect(): void {
    if (typeof window === 'undefined') return;
    const wsUrl = apiClient.getWsUrl();
    if (!wsUrl) return;

    this.shouldReconnect = true;
    this.openSocket(wsUrl);
  }

  private startPing(): void {
    this.stopPing();
    this.pingTimer = setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN && this.isConnected) {
        this.send({ type: 'ping' });
        if (this.pongTimeoutTimer) clearTimeout(this.pongTimeoutTimer);
        this.pongTimeoutTimer = setTimeout(() => {
          // Conexão zumbi (sem pong em 10s): força reconexão limpa
          if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.close();
          }
        }, 10000);
      }
    }, PING_INTERVAL_MS);
  }

  private stopPing(): void {
    if (this.pingTimer) {
      clearInterval(this.pingTimer);
      this.pingTimer = null;
    }
    if (this.pongTimeoutTimer) {
      clearTimeout(this.pongTimeoutTimer);
      this.pongTimeoutTimer = null;
    }
  }

  private openSocket(wsUrl: string): void {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }

    this.connectionState = 'connecting';
    try {
      const socket = new WebSocket(wsUrl);
      this.ws = socket;

      socket.onopen = () => {
        const token = apiClient.getToken();
        if (!token) {
          socket.close();
          return;
        }
        // Envia JWT no primeiro frame JSON (nunca na URL do WebSocket)
        socket.send(JSON.stringify({ type: 'auth', token }));
      };

      socket.onmessage = (msgEvent) => {
        try {
          const data = JSON.parse(msgEvent.data) as Record<string, unknown>;
          if (data.type === 'pong') {
            if (this.pongTimeoutTimer) {
              clearTimeout(this.pongTimeoutTimer);
              this.pongTimeoutTimer = null;
            }
            return;
          }

          if (data.type === 'auth:ok') {
            const wasReconnect = this.hasConnectedOnce;
            this.hasConnectedOnce = true;
            this.isConnected = true;
            this.connectionState = 'connected';
            this.reconnectDelayMs = 1500;
            this.startPing();
            this.flushPendingMessages();
            if (wasReconnect) {
              this.emit({ type: 'realtime:reconnected' });
            }
            this.emit(data);
            return;
          }

          if (this.isDuplicateEvent(data.eventId)) return;
          this.emit(data);
        } catch {}
      };

      socket.onclose = (closeEvent) => {
        this.stopPing();
        this.isConnected = false;
        this.ws = null;

        if (closeEvent.code === 4401) {
          this.connectionState = 'unauthorized';
          if (this.shouldReconnect) {
            // Tenta renovar a sessão uma vez; se falhar, encerra reconexão e notifica revogação
            void apiClient.tryRefreshSession().then((refreshed) => {
              if (refreshed && this.shouldReconnect) {
                this.scheduleReconnect();
              } else {
                this.shouldReconnect = false;
                this.emit({ type: 'auth:revoked' });
              }
            });
          }
          return;
        }

        this.connectionState = 'disconnected';
        if (this.shouldReconnect) {
          this.scheduleReconnect();
        }
      };

      socket.onerror = () => {
        socket.close();
      };
    } catch {
      this.connectionState = 'disconnected';
      this.scheduleReconnect();
    }
  }

  private scheduleReconnect(): void {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.reconnectTimer = setTimeout(() => {
      const nextUrl = apiClient.getWsUrl();
      if (this.shouldReconnect && nextUrl) {
        this.reconnectDelayMs = Math.min(this.reconnectDelayMs * 1.8, 15000);
        this.openSocket(nextUrl);
      }
    }, this.reconnectDelayMs);
  }

  private flushPendingMessages(): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN || !this.isConnected) return;
    const queued = this.pendingMessages.splice(0, this.pendingMessages.length);
    for (const msg of queued) {
      try {
        this.ws.send(JSON.stringify(msg));
      } catch {}
    }
  }

  send(payload: Record<string, unknown>): boolean {
    if (this.ws && this.ws.readyState === WebSocket.OPEN && this.isConnected) {
      this.ws.send(JSON.stringify(payload));
      return true;
    }
    if (payload.type !== 'ping') {
      if (this.pendingMessages.length >= 50) {
        this.pendingMessages.shift();
      }
      this.pendingMessages.push(payload);
      if (!this.ws || this.ws.readyState === WebSocket.CLOSED) {
        this.connect();
      }
    }
    return false;
  }

  disconnect(): void {
    this.shouldReconnect = false;
    this.hasConnectedOnce = false;
    this.stopPing();
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.isConnected = false;
    this.connectionState = 'disconnected';
    this.seenEventIds.clear();
    this.pendingMessages = [];
  }
}

export const realtimeService = new RealtimeService();
