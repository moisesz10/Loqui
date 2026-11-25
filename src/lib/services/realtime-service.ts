/**
 * Loqui Realtime WebSocket Client
 * Gerencia conexão persistente com reconexão automática para chat em tempo real,
 * presença online, atualizações da Comunidade e sinalização WebRTC entre dispositivos.
 */

import { apiClient } from './api-client';

export type RealtimeListener = (event: Record<string, unknown>) => void;

class RealtimeService {
  private ws: WebSocket | null = null;
  private listeners: Set<RealtimeListener> = new Set();
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private reconnectDelayMs = 1500;
  private shouldReconnect = false;
  public isConnected = false;

  subscribe(listener: RealtimeListener): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  connect(): void {
    if (typeof window === 'undefined') return;
    const wsUrl = apiClient.getWsUrl();
    if (!wsUrl) return;

    this.shouldReconnect = true;
    this.openSocket(wsUrl);
  }

  private openSocket(wsUrl: string): void {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }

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
        this.isConnected = true;
        this.reconnectDelayMs = 1500;
      };

      socket.onmessage = (msgEvent) => {
        try {
          const data = JSON.parse(msgEvent.data) as Record<string, unknown>;
          for (const listener of this.listeners) {
            listener(data);
          }
        } catch {}
      };

      socket.onclose = () => {
        this.isConnected = false;
        this.ws = null;
        if (this.shouldReconnect) {
          this.scheduleReconnect();
        }
      };

      socket.onerror = () => {
        socket.close();
      };
    } catch {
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

  send(payload: Record<string, unknown>): boolean {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(payload));
      return true;
    }
    return false;
  }

  disconnect(): void {
    this.shouldReconnect = false;
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.isConnected = false;
  }
}

export const realtimeService = new RealtimeService();
