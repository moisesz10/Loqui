/**
 * Loqui Direct Messages (DM) Service — Svelte 5 Reactive Store
 *
 * 100% integrado à API REST (/api/v1/dm/*) e ao WebSocket em tempo real (/ws):
 * - Conversas 1:1 sem duplicidade, ordenadas por atividade recente, arquivamento, silenciamento e ocultação local
 * - Mensagens paginadas por cursor, reply, edição, exclusão, reações e recibos (sending/sent/delivered/read)
 * - Upload de anexos multimídia com barra de progresso real (XHR)
 * - Indicador de digitação (dm:typing), presença online/idle/offline, bloqueios, denúncias e privacidade
 * - Notificações in-app + Push/Notification API respeitando silenciamento, bloqueio e deduplicação
 */

import { readCookie } from '../utils/cookies';
import { apiClient } from './api-client';
import { isTauriDesktop, sendDesktopNotification } from './desktop-bridge';
import { realtimeService } from './realtime-service';
import { soundService } from './sound-service';

export interface DmUser {
  id: string;
  username: string;
  displayName: string;
  avatarUrl: string;
  status: 'online' | 'idle' | 'offline';
  lastSeenAt?: string | null;
  customStatus?: string;
  bio?: string;
  bannerColor?: string;
}

export interface DmAttachment {
  id: string;
  filename: string;
  originalName: string;
  mimeType: string;
  fileSize: number;
  kind: 'image' | 'video' | 'document';
  url: string;
}

export interface DmReaction {
  emoji: string;
  count: number;
  userIds: string[];
}

export interface DmReplyPreview {
  id: string;
  senderId: string;
  senderName: string;
  content: string;
  deleted: boolean;
}

export interface DmMessage {
  id: string;
  conversationId: string;
  senderId: string;
  sender?: DmUser | null;
  content: string;
  deleted: boolean;
  edited: boolean;
  editedAt?: string | null;
  replyToId?: string | null;
  replyTo?: DmReplyPreview | null;
  attachments: DmAttachment[];
  reactions: DmReaction[];
  receiptStatus: 'sending' | 'sent' | 'delivered' | 'read' | 'failed';
  createdAt: string;
}

export interface DmConversation {
  id: string;
  partner: DmUser;
  lastMessageAt: string;
  lastMessagePreview: string;
  unreadCount: number;
  archived: boolean;
  muted: boolean;
  blockedByMe: boolean;
  blockedByPartner: boolean;
  lastReadMessageId?: string | null;
}

export interface DmPrivacySettings {
  allowDmsFrom: 'everyone' | 'friends_only' | 'none';
  readReceiptsEnabled: boolean;
}

export interface DmInAppNotification {
  id: string;
  conversationId: string;
  senderName: string;
  senderAvatar: string;
  preview: string;
}

export interface DmAdminReport {
  id: string;
  conversationId?: string | null;
  reason: string;
  createdAt: string;
  reporter: { id: string; username: string; displayName: string };
  reportedUser: { id: string; username: string; displayName: string };
}

class DmService {
  conversations = $state<DmConversation[]>([]);
  archivedConversations = $state<DmConversation[]>([]);
  activeConversationId = $state<string | null>(null);
  messagesByConversation = $state<Record<string, DmMessage[]>>({});
  hasMoreByConversation = $state<Record<string, boolean>>({});
  nextCursorByConversation = $state<Record<string, string | null>>({});
  typingByConversation = $state<Record<string, { userId: string; displayName: string } | null>>({});
  privacy = $state<DmPrivacySettings>({ allowDmsFrom: 'everyone', readReceiptsEnabled: true });
  blockedUsers = $state<DmUser[]>([]);
  adminReports = $state<DmAdminReport[]>([]);

  isLoadingConversations = $state(false);
  isLoadingMessages = $state(false);
  isLoadingOlder = $state(false);
  errorBanner = $state('');
  inAppNotification = $state<DmInAppNotification | null>(null);

  private currentUserId = '';
  private currentDisplayName = 'Usuário';
  private typingTimeouts: Map<string, ReturnType<typeof setTimeout>> = new Map();
  private notifiedMessageIds: Set<string> = new Set();
  private lastTypingSentAt = 0;
  private initialized = false;

  constructor() {
    if (typeof window !== 'undefined') {
      realtimeService.subscribe((event) => this.handleRealtimeEvent(event));
      const onResume = () => {
        if (document.visibilityState === 'visible' && this.currentUserId) {
          if (!realtimeService.isConnected && apiClient.getToken()) {
            realtimeService.connect();
          }
          void this.syncActiveState();
        }
      };
      window.addEventListener('focus', onResume);
      document.addEventListener('visibilitychange', onResume);
    }
  }

  /** Sincroniza silenciosamente conversas e mensagens da conversa ativa sem piscar a UI. */
  async syncActiveState(): Promise<void> {
    if (!this.currentUserId) return;
    try {
      const list = await this.apiRequest<DmConversation[]>('/api/v1/dm/conversations?archived=false');
      this.conversations = list;
      this.initialized = true;
      if (this.activeConversationId) {
        const convId = this.activeConversationId;
        const data = await this.apiRequest<{
          messages: DmMessage[];
          hasMore: boolean;
          nextCursor: string | null;
        }>(`/api/v1/dm/conversations/${encodeURIComponent(convId)}/messages?limit=30`);
        const current = this.messagesByConversation[convId] || [];
        // Preserva eventuais mensagens locais em estado 'sending' ou 'failed'
        const pendingLocal = current.filter(
          (m) => m.id.startsWith('temp_') && (m.receiptStatus === 'sending' || m.receiptStatus === 'failed'),
        );
        this.messagesByConversation = {
          ...this.messagesByConversation,
          [convId]: this.dedupeMessages([...data.messages, ...pendingLocal]),
        };
        this.hasMoreByConversation = { ...this.hasMoreByConversation, [convId]: data.hasMore };
        this.nextCursorByConversation = { ...this.nextCursorByConversation, [convId]: data.nextCursor };
      }
    } catch {
      // Silencioso no sync em segundo plano
    }
  }

  setCurrentUser(userId: string, displayName: string): void {
    this.currentUserId = userId;
    this.currentDisplayName = displayName || 'Usuário';
  }

  reset(): void {
    this.conversations = [];
    this.archivedConversations = [];
    this.activeConversationId = null;
    this.messagesByConversation = {};
    this.hasMoreByConversation = {};
    this.nextCursorByConversation = {};
    this.typingByConversation = {};
    this.blockedUsers = [];
    this.adminReports = [];
    this.errorBanner = '';
    this.inAppNotification = null;
    this.currentUserId = '';
    this.initialized = false;
    this.notifiedMessageIds.clear();
  }

  get activeConversation(): DmConversation | undefined {
    if (!this.activeConversationId) return undefined;
    return (
      this.conversations.find((c) => c.id === this.activeConversationId) ||
      this.archivedConversations.find((c) => c.id === this.activeConversationId)
    );
  }

  get activeMessages(): DmMessage[] {
    if (!this.activeConversationId) return [];
    return this.messagesByConversation[this.activeConversationId] || [];
  }

  get totalUnreadCount(): number {
    return this.conversations.reduce((sum, c) => sum + (c.muted ? 0 : c.unreadCount || 0), 0);
  }

  private async apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
    const baseUrl = apiClient.baseUrl;
    const headers: Record<string, string> = { ...(init.headers as Record<string, string>) };
    const method = (init.method || 'GET').toUpperCase();
    if (!(init.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }
    const token = apiClient.getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;
    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
      const csrf = readCookie('loqui_csrf');
      if (csrf) headers['X-CSRF-Token'] = csrf;
    }

    const res = await fetch(`${baseUrl}${path}`, {
      ...init,
      credentials: 'include',
      headers,
    });
    if (res.status === 401) {
      const refreshed = await apiClient.tryRefreshSession();
      if (refreshed) {
        const retryToken = apiClient.getToken();
        if (retryToken) headers['Authorization'] = `Bearer ${retryToken}`;
        const retry = await fetch(`${baseUrl}${path}`, { ...init, credentials: 'include', headers });
        if (retry.ok) return (await retry.json()) as T;
        const errBody = await retry.json().catch(() => ({}));
        throw new Error(String(errBody?.detail || `Erro ${retry.status}`));
      }
    }
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(String(errBody?.detail || `Erro ${res.status}`));
    }
    return (await res.json()) as T;
  }

  resolveAttachmentUrl(url: string): string {
    if (!url) return '';
    if (url.startsWith('http://') || url.startsWith('https://')) return url;
    return `${apiClient.baseUrl}${url.startsWith('/') ? url : `/${url}`}`;
  }

  async loadConversations(searchQuery = '', archived = false): Promise<void> {
    this.isLoadingConversations = true;
    this.errorBanner = '';
    try {
      const params = new URLSearchParams();
      if (searchQuery.trim()) params.set('q', searchQuery.trim());
      params.set('archived', String(archived));
      const list = await this.apiRequest<DmConversation[]>(`/api/v1/dm/conversations?${params.toString()}`);
      if (archived) {
        this.archivedConversations = list;
      } else {
        this.conversations = list;
      }
      this.initialized = true;
    } catch (err) {
      this.errorBanner = err instanceof Error ? err.message : 'Não foi possível carregar conversas.';
    } finally {
      this.isLoadingConversations = false;
    }
  }

  async ensureLoaded(): Promise<void> {
    if (!this.initialized) {
      await Promise.all([this.loadConversations('', false), this.loadPrivacy(), this.loadBlocks()]);
    }
  }

  async openConversationWithUser(target: { targetUserId?: string; username?: string }): Promise<DmConversation> {
    this.errorBanner = '';
    const conv = await this.apiRequest<DmConversation>('/api/v1/dm/conversations', {
      method: 'POST',
      body: JSON.stringify(target),
    });
    this.upsertConversation(conv);
    await this.selectConversation(conv.id);
    return conv;
  }

  async selectConversation(conversationId: string): Promise<void> {
    this.activeConversationId = conversationId;
    this.errorBanner = '';
    if (
      !this.conversations.some((c) => c.id === conversationId) &&
      !this.archivedConversations.some((c) => c.id === conversationId)
    ) {
      await this.loadConversations('', false);
    }
    await this.loadMessages(conversationId);
    void this.markAsRead(conversationId);
  }

  async loadMessages(conversationId: string): Promise<void> {
    this.isLoadingMessages = true;
    try {
      const data = await this.apiRequest<{
        messages: DmMessage[];
        hasMore: boolean;
        nextCursor: string | null;
      }>(`/api/v1/dm/conversations/${encodeURIComponent(conversationId)}/messages?limit=30`);
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [conversationId]: this.dedupeMessages(data.messages),
      };
      this.hasMoreByConversation = { ...this.hasMoreByConversation, [conversationId]: data.hasMore };
      this.nextCursorByConversation = { ...this.nextCursorByConversation, [conversationId]: data.nextCursor };
    } catch (err) {
      this.errorBanner = err instanceof Error ? err.message : 'Erro ao carregar histórico de mensagens.';
    } finally {
      this.isLoadingMessages = false;
    }
  }

  async loadOlderMessages(conversationId: string): Promise<void> {
    const cursor = this.nextCursorByConversation[conversationId];
    if (!cursor || this.isLoadingOlder) return;
    this.isLoadingOlder = true;
    try {
      const data = await this.apiRequest<{
        messages: DmMessage[];
        hasMore: boolean;
        nextCursor: string | null;
      }>(
        `/api/v1/dm/conversations/${encodeURIComponent(conversationId)}/messages?before=${encodeURIComponent(cursor)}&limit=30`,
      );
      const current = this.messagesByConversation[conversationId] || [];
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [conversationId]: this.dedupeMessages([...data.messages, ...current]),
      };
      this.hasMoreByConversation = { ...this.hasMoreByConversation, [conversationId]: data.hasMore };
      this.nextCursorByConversation = { ...this.nextCursorByConversation, [conversationId]: data.nextCursor };
    } finally {
      this.isLoadingOlder = false;
    }
  }

  async sendMessage(
    conversationId: string,
    content: string,
    options?: { replyToId?: string | null; attachments?: DmAttachment[]; clientMessageId?: string },
  ): Promise<DmMessage | null> {
    const trimmed = content.trim();
    const attachments = options?.attachments || [];
    if (!trimmed && attachments.length === 0) return null;

    const clientMessageId =
      options?.clientMessageId || `temp_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`;
    const prev = this.messagesByConversation[conversationId] || [];
    const existingOpt = prev.find((m) => m.id === clientMessageId);
    if (existingOpt) {
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [conversationId]: prev.map((m) => (m.id === clientMessageId ? { ...m, receiptStatus: 'sending' } : m)),
      };
    } else {
      const optimistic: DmMessage = {
        id: clientMessageId,
        conversationId,
        senderId: this.currentUserId,
        content: trimmed,
        deleted: false,
        edited: false,
        replyToId: options?.replyToId || null,
        attachments,
        reactions: [],
        receiptStatus: 'sending',
        createdAt: new Date().toISOString(),
      };
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [conversationId]: [...prev, optimistic],
      };
    }

    try {
      const saved = await this.apiRequest<DmMessage>(
        `/api/v1/dm/conversations/${encodeURIComponent(conversationId)}/messages`,
        {
          method: 'POST',
          headers: { 'Idempotency-Key': clientMessageId },
          body: JSON.stringify({
            content: trimmed,
            replyToId: options?.replyToId || null,
            attachmentIds: attachments.map((a) => a.id),
            clientMessageId,
          }),
        },
      );
      this.reconcileSentMessage(conversationId, clientMessageId, saved);
      this.bumpConversationPreview(conversationId, saved);
      soundService.playMessage();
      return saved;
    } catch (err) {
      const list = this.messagesByConversation[conversationId] || [];
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [conversationId]: list.map((m) => (m.id === clientMessageId ? { ...m, receiptStatus: 'failed' } : m)),
      };
      this.errorBanner = err instanceof Error ? err.message : 'Falha ao enviar mensagem.';
      return null;
    }
  }

  async retryFailedMessage(conversationId: string, failedMsg: DmMessage): Promise<void> {
    await this.sendMessage(conversationId, failedMsg.content, {
      replyToId: failedMsg.replyToId || null,
      attachments: failedMsg.attachments,
      clientMessageId: failedMsg.id,
    });
  }

  uploadAttachment(file: File, onProgress?: (pct: number) => void): Promise<DmAttachment> {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      const baseUrl = apiClient.baseUrl;
      xhr.open('POST', `${baseUrl}/api/v1/dm/attachments`, true);
      xhr.withCredentials = true;

      const token = apiClient.getToken();
      if (token) xhr.setRequestHeader('Authorization', `Bearer ${token}`);
      const csrf = readCookie('loqui_csrf');
      if (csrf) xhr.setRequestHeader('X-CSRF-Token', csrf);

      xhr.upload.onprogress = (ev) => {
        if (ev.lengthComputable && onProgress) {
          onProgress(Math.round((ev.loaded / ev.total) * 100));
        }
      };

      xhr.onload = () => {
        try {
          const parsed = JSON.parse(xhr.responseText || '{}');
          if (xhr.status >= 200 && xhr.status < 300) {
            resolve(parsed as DmAttachment);
          } else {
            reject(new Error(String(parsed?.detail || `Erro no upload (${xhr.status})`)));
          }
        } catch {
          reject(new Error(`Erro no upload (${xhr.status})`));
        }
      };

      xhr.onerror = () => reject(new Error('Falha de rede durante o upload do anexo.'));

      const form = new FormData();
      form.append('file', file);
      xhr.send(form);
    });
  }

  async editMessage(conversationId: string, messageId: string, content: string): Promise<void> {
    const trimmed = content.trim();
    if (!trimmed) return;
    const updated = await this.apiRequest<DmMessage>(`/api/v1/dm/messages/${encodeURIComponent(messageId)}`, {
      method: 'PATCH',
      body: JSON.stringify({ content: trimmed }),
    });
    const list = this.messagesByConversation[conversationId] || [];
    this.messagesByConversation = {
      ...this.messagesByConversation,
      [conversationId]: list.map((m) => (m.id === messageId ? updated : m)),
    };
  }

  async deleteMessage(conversationId: string, messageId: string): Promise<void> {
    await this.apiRequest<{ deleted: boolean }>(`/api/v1/dm/messages/${encodeURIComponent(messageId)}`, {
      method: 'DELETE',
    });
    const list = this.messagesByConversation[conversationId] || [];
    this.messagesByConversation = {
      ...this.messagesByConversation,
      [conversationId]: list.map((m) =>
        m.id === messageId ? { ...m, deleted: true, content: '', attachments: [], reactions: [] } : m,
      ),
    };
  }

  async toggleReaction(conversationId: string, messageId: string, emoji: string): Promise<void> {
    const res = await this.apiRequest<{ messageId: string; reactions: DmReaction[] }>(
      `/api/v1/dm/messages/${encodeURIComponent(messageId)}/reactions`,
      {
        method: 'POST',
        body: JSON.stringify({ emoji }),
      },
    );
    const list = this.messagesByConversation[conversationId] || [];
    this.messagesByConversation = {
      ...this.messagesByConversation,
      [conversationId]: list.map((m) => (m.id === messageId ? { ...m, reactions: res.reactions } : m)),
    };
  }

  async markAsRead(conversationId: string): Promise<void> {
    const msgs = this.messagesByConversation[conversationId] || [];
    const lastId = msgs.length > 0 ? msgs[msgs.length - 1].id : undefined;
    try {
      await this.apiRequest(`/api/v1/dm/conversations/${encodeURIComponent(conversationId)}/read`, {
        method: 'POST',
        body: JSON.stringify({ lastMessageId: lastId && !lastId.startsWith('temp_') ? lastId : null }),
      });
      this.conversations = this.conversations.map((c) =>
        c.id === conversationId ? { ...c, unreadCount: 0 } : c,
      );
    } catch {}
  }

  async updateConversationSettings(
    conversationId: string,
    patch: { archived?: boolean; muted?: boolean },
  ): Promise<void> {
    const updated = await this.apiRequest<DmConversation>(
      `/api/v1/dm/conversations/${encodeURIComponent(conversationId)}/settings`,
      {
        method: 'PATCH',
        body: JSON.stringify(patch),
      },
    );
    this.conversations = this.conversations.filter((c) => c.id !== conversationId);
    this.archivedConversations = this.archivedConversations.filter((c) => c.id !== conversationId);
    if (updated.archived) {
      this.archivedConversations = [updated, ...this.archivedConversations];
      if (this.activeConversationId === conversationId) this.activeConversationId = null;
    } else {
      this.upsertConversation(updated);
    }
  }

  async hideConversation(conversationId: string): Promise<void> {
    await this.apiRequest(`/api/v1/dm/conversations/${encodeURIComponent(conversationId)}`, {
      method: 'DELETE',
    });
    this.conversations = this.conversations.filter((c) => c.id !== conversationId);
    this.archivedConversations = this.archivedConversations.filter((c) => c.id !== conversationId);
    if (this.activeConversationId === conversationId) {
      this.activeConversationId = null;
    }
  }

  async blockUser(targetUserId: string): Promise<void> {
    await this.apiRequest(`/api/v1/dm/blocks/${encodeURIComponent(targetUserId)}`, { method: 'POST' });
    this.applyBlockState(targetUserId, true, true);
    await this.loadBlocks();
  }

  async unblockUser(targetUserId: string): Promise<void> {
    await this.apiRequest(`/api/v1/dm/blocks/${encodeURIComponent(targetUserId)}`, { method: 'DELETE' });
    this.applyBlockState(targetUserId, false, true);
    await this.loadBlocks();
  }

  async loadBlocks(): Promise<void> {
    try {
      this.blockedUsers = await this.apiRequest<DmUser[]>('/api/v1/dm/blocks');
    } catch {}
  }

  async reportUser(reportedUserId: string, reason: string, conversationId?: string | null): Promise<void> {
    await this.apiRequest('/api/v1/dm/reports', {
      method: 'POST',
      body: JSON.stringify({ reportedUserId, conversationId: conversationId || null, reason }),
    });
  }

  async loadAdminReports(): Promise<void> {
    try {
      this.adminReports = await this.apiRequest<DmAdminReport[]>('/api/v1/dm/admin/reports');
    } catch {
      this.adminReports = [];
    }
  }

  async resolveAdminReport(reportId: string): Promise<void> {
    await this.apiRequest(`/api/v1/dm/admin/reports/${encodeURIComponent(reportId)}`, {
      method: 'DELETE',
    });
    this.adminReports = this.adminReports.filter((r) => r.id !== reportId);
  }

  async loadPrivacy(): Promise<void> {
    try {
      this.privacy = await this.apiRequest<DmPrivacySettings>('/api/v1/dm/privacy');
    } catch {}
  }

  async updatePrivacy(patch: Partial<DmPrivacySettings>): Promise<void> {
    this.privacy = await this.apiRequest<DmPrivacySettings>('/api/v1/dm/privacy', {
      method: 'PATCH',
      body: JSON.stringify(patch),
    });
  }

  sendTyping(conversationId: string, isTyping = true): void {
    const now = Date.now();
    if (isTyping && now - this.lastTypingSentAt < 2000) return;
    this.lastTypingSentAt = now;
    realtimeService.send({
      type: 'dm:typing',
      conversationId,
      displayName: this.currentDisplayName,
      isTyping,
    });
  }

  requestNotificationPermission(): void {
    if (typeof window !== 'undefined' && 'Notification' in window && Notification.permission === 'default') {
      void Notification.requestPermission().catch(() => {});
    }
  }

  dismissInAppNotification(): void {
    this.inAppNotification = null;
  }

  private dedupeMessages(list: DmMessage[]): DmMessage[] {
    const seen = new Set<string>();
    const out: DmMessage[] = [];
    for (const m of list) {
      if (!seen.has(m.id)) {
        seen.add(m.id);
        out.push(m);
      }
    }
    return out;
  }

  private reconcileSentMessage(conversationId: string, tempId: string, saved: DmMessage): void {
    const list = this.messagesByConversation[conversationId] || [];
    const alreadyHasSaved = list.some((m) => m.id === saved.id);
    const updated = alreadyHasSaved
      ? list.filter((m) => m.id !== tempId).map((m) => (m.id === saved.id ? saved : m))
      : list.map((m) => (m.id === tempId ? saved : m));
    this.messagesByConversation = {
      ...this.messagesByConversation,
      [conversationId]: this.dedupeMessages(updated),
    };
  }

  private upsertConversation(conv: DmConversation): void {
    const rest = this.conversations.filter((c) => c.id !== conv.id);
    this.conversations = [conv, ...rest].sort(
      (a, b) => new Date(b.lastMessageAt).getTime() - new Date(a.lastMessageAt).getTime(),
    );
  }

  private bumpConversationPreview(conversationId: string, msg: DmMessage): void {
    const preview = msg.content
      ? msg.content.slice(0, 140)
      : msg.attachments[0]
        ? `📎 ${msg.attachments[0].originalName}`
        : '';
    const existing = this.conversations.find((c) => c.id === conversationId);
    if (!existing) return;
    const isFromOther = msg.senderId !== this.currentUserId;
    const isViewing = this.activeConversationId === conversationId && typeof document !== 'undefined' && !document.hidden;
    const updated: DmConversation = {
      ...existing,
      lastMessageAt: msg.createdAt,
      lastMessagePreview: preview,
      unreadCount: isFromOther && !isViewing ? (existing.unreadCount || 0) + 1 : existing.unreadCount,
    };
    this.upsertConversation(updated);
  }

  private applyBlockState(partnerId: string, blocked: boolean, byMe: boolean): void {
    const patchList = (list: DmConversation[]) =>
      list.map((c) =>
        c.partner.id === partnerId
          ? {
              ...c,
              blockedByMe: byMe ? blocked : c.blockedByMe,
              blockedByPartner: !byMe ? blocked : c.blockedByPartner,
            }
          : c,
      );
    this.conversations = patchList(this.conversations);
    this.archivedConversations = patchList(this.archivedConversations);
  }

  private triggerNotification(conv: DmConversation | undefined, msg: DmMessage): void {
    if (msg.senderId === this.currentUserId) return;
    if (this.notifiedMessageIds.has(msg.id)) return;
    if (conv?.muted || conv?.blockedByMe || conv?.blockedByPartner) return;

    this.notifiedMessageIds.add(msg.id);
    if (this.notifiedMessageIds.size > 300) {
      const oldest = this.notifiedMessageIds.values().next().value;
      if (oldest) this.notifiedMessageIds.delete(oldest);
    }

    const senderName = msg.sender?.displayName || conv?.partner.displayName || 'Nova mensagem';
    const senderAvatar = msg.sender?.avatarUrl || conv?.partner.avatarUrl || '/loqui-logo.svg';
    const preview = msg.content || (msg.attachments[0] ? `📎 ${msg.attachments[0].originalName}` : 'Nova mensagem');

    const isViewingSameChat =
      this.activeConversationId === msg.conversationId &&
      typeof document !== 'undefined' &&
      !document.hidden;
    if (isViewingSameChat) return;

    soundService.playMessage();
    this.inAppNotification = {
      id: msg.id,
      conversationId: msg.conversationId,
      senderName,
      senderAvatar,
      preview: preview.slice(0, 120),
    };
    setTimeout(() => {
      if (this.inAppNotification?.id === msg.id) {
        this.inAppNotification = null;
      }
    }, 5000);

    if (typeof window !== 'undefined' && (document.hidden || !document.hasFocus())) {
      if (isTauriDesktop()) {
        void sendDesktopNotification(senderName, preview.slice(0, 140));
      } else if ('Notification' in window && Notification.permission === 'granted') {
        try {
          const notif = new Notification(senderName, {
            body: preview.slice(0, 120),
            icon: senderAvatar,
            tag: `loqui-dm-${msg.id}`,
          });
          notif.onclick = () => {
            window.focus();
          };
        } catch {}
      }
    }
  }

  private handleRealtimeEvent(event: Record<string, unknown>): void {
    const type = String(event.type || '');

    if ((type === 'realtime:reconnected' || type === 'auth:ok') && this.currentUserId) {
      void this.syncActiveState();
      return;
    }

    if (type === 'dm:message-created' && event.message && typeof event.conversationId === 'string') {
      const convId = event.conversationId;
      const incoming = event.message as DmMessage;
      const existing = this.messagesByConversation[convId] || [];

      if (!existing.some((m) => m.id === incoming.id)) {
        const optIdx =
          incoming.senderId === this.currentUserId
            ? existing.findIndex(
                (m) =>
                  m.id.startsWith('temp_') &&
                  m.senderId === this.currentUserId &&
                  m.content === incoming.content,
              )
            : -1;
        const nextList =
          optIdx >= 0
            ? existing.map((m, i) => (i === optIdx ? incoming : m))
            : [...existing, incoming];
        this.messagesByConversation = {
          ...this.messagesByConversation,
          [convId]: this.dedupeMessages(nextList),
        };
      }

      const conv = this.conversations.find((c) => c.id === convId);
      if (conv) {
        this.bumpConversationPreview(convId, incoming);
      } else {
        void this.loadConversations('', false);
      }

      if (incoming.senderId !== this.currentUserId) {
        if (this.activeConversationId === convId && typeof document !== 'undefined' && !document.hidden) {
          void this.markAsRead(convId);
        } else {
          this.triggerNotification(conv, incoming);
        }
      }
      return;
    }

    if (type === 'dm:message-updated' && event.message && typeof event.conversationId === 'string') {
      const convId = event.conversationId;
      const updated = event.message as DmMessage;
      const list = this.messagesByConversation[convId] || [];
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [convId]: list.map((m) => (m.id === updated.id ? updated : m)),
      };
      return;
    }

    if (type === 'dm:message-deleted' && typeof event.conversationId === 'string' && typeof event.messageId === 'string') {
      const convId = event.conversationId;
      const msgId = event.messageId;
      const list = this.messagesByConversation[convId] || [];
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [convId]: list.map((m) =>
          m.id === msgId ? { ...m, deleted: true, content: '', attachments: [], reactions: [] } : m,
        ),
      };
      return;
    }

    if (
      type === 'dm:reaction-updated' &&
      typeof event.conversationId === 'string' &&
      typeof event.messageId === 'string' &&
      Array.isArray(event.reactions)
    ) {
      const convId = event.conversationId;
      const msgId = event.messageId;
      const list = this.messagesByConversation[convId] || [];
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [convId]: list.map((m) => (m.id === msgId ? { ...m, reactions: event.reactions as DmReaction[] } : m)),
      };
      return;
    }

    if (type === 'dm:read-receipt' && typeof event.conversationId === 'string' && Array.isArray(event.messageIds)) {
      const convId = event.conversationId;
      const readSet = new Set((event.messageIds as string[]).map(String));
      const list = this.messagesByConversation[convId] || [];
      this.messagesByConversation = {
        ...this.messagesByConversation,
        [convId]: list.map((m) => (readSet.has(m.id) ? { ...m, receiptStatus: 'read' } : m)),
      };
      return;
    }

    if (type === 'dm:typing' && typeof event.conversationId === 'string' && typeof event.userId === 'string') {
      const convId = event.conversationId;
      const uid = event.userId;
      if (uid === this.currentUserId) return;
      const prevTimer = this.typingTimeouts.get(convId);
      if (prevTimer) clearTimeout(prevTimer);

      if (event.isTyping === false) {
        this.typingByConversation = { ...this.typingByConversation, [convId]: null };
        return;
      }
      this.typingByConversation = {
        ...this.typingByConversation,
        [convId]: { userId: uid, displayName: String(event.displayName || 'Usuário') },
      };
      const timer = setTimeout(() => {
        this.typingByConversation = { ...this.typingByConversation, [convId]: null };
        this.typingTimeouts.delete(convId);
      }, 3500);
      this.typingTimeouts.set(convId, timer);
      return;
    }

    if (type === 'dm:block-updated' && typeof event.blockerId === 'string' && typeof event.blockedId === 'string') {
      const blocked = Boolean(event.blocked);
      if (event.blockerId === this.currentUserId) {
        this.applyBlockState(event.blockedId, blocked, true);
      } else if (event.blockedId === this.currentUserId) {
        this.applyBlockState(event.blockerId, blocked, false);
      }
      return;
    }

    if (type === 'presence:update' && typeof event.userId === 'string' && typeof event.status === 'string') {
      const uid = event.userId;
      const nextStatus = (event.status === 'online' || event.status === 'idle' ? event.status : 'offline') as
        | 'online'
        | 'idle'
        | 'offline';
      const patch = (list: DmConversation[]) =>
        list.map((c) => (c.partner.id === uid ? { ...c, partner: { ...c.partner, status: nextStatus } } : c));
      this.conversations = patch(this.conversations);
      this.archivedConversations = patch(this.archivedConversations);
    }
  }
}

export const dmService = new DmService();
