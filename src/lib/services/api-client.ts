/**
 * Loqui Backend API Client
 * Conecta o frontend SvelteKit/Tauri ao backend FastAPI real (Auth JWT + Refresh,
 * CSRF Double-Submit, Servidores, Convites, Mensagens, Comunidade, Voz ICE/TURN e Uploads).
 */

import { readCookie } from '../utils/cookies';
import { sanitizeMediaUrl } from '../utils/sanitize';

const DEFAULT_API_BASE =
  (typeof import.meta !== 'undefined' &&
    (import.meta as unknown as { env?: Record<string, string> }).env?.VITE_API_URL) ||
  'http://localhost:8000';

const STATE_CHANGING_METHODS = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);
const NO_REFRESH_PATHS = new Set([
  '/api/v1/auth/login',
  '/api/v1/auth/register',
  '/api/v1/auth/refresh',
  '/api/v1/auth/logout',
]);

export class ApiError extends Error {
  public readonly status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

export interface IceServerConfig {
  urls: string | string[];
  username?: string;
  credential?: string;
}

class LoquiApiClient {
  public readonly baseUrl: string = DEFAULT_API_BASE.replace(/\/$/, '');
  private accessToken: string | null = null;
  private refreshPromise: Promise<boolean> | null = null;

  setToken(token: string | null): void {
    this.accessToken = token;
  }

  getToken(): string | null {
    return this.accessToken;
  }

  getWsUrl(): string | null {
    if (!this.accessToken) return null;
    const wsBase = this.baseUrl.replace(/^http/, 'ws');
    return `${wsBase}/ws`;
  }

  resolveMediaUrl(url?: string): string | undefined {
    return sanitizeMediaUrl(url, this.baseUrl);
  }

  private async request<T>(path: string, init: RequestInit = {}, allowRefresh = true): Promise<T> {
    const headers: Record<string, string> = {
      ...(init.headers as Record<string, string>),
    };
    const method = (init.method || 'GET').toUpperCase();
    if (!(init.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }
    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }
    if (STATE_CHANGING_METHODS.has(method)) {
      const csrf = readCookie('loqui_csrf');
      if (csrf) {
        headers['X-CSRF-Token'] = csrf;
      }
    }

    let res: Response;
    try {
      res = await fetch(`${this.baseUrl}${path}`, {
        ...init,
        credentials: 'include',
        headers,
      });
    } catch {
      throw new ApiError('Não foi possível conectar ao servidor Loqui. Verifique sua conexão.', 0);
    }

    // Recuperação automática de sessão expirada via refresh token rotativo (uma única tentativa)
    if (res.status === 401 && allowRefresh && !NO_REFRESH_PATHS.has(path)) {
      const refreshed = await this.tryRefreshSession();
      if (refreshed) {
        return this.request<T>(path, init, false);
      }
    }

    if (!res.ok) {
      let detail = `Erro ${res.status}`;
      try {
        const err = await res.json();
        if (Array.isArray(err?.errors) && err.errors.length > 0) {
          const first = err.errors[0];
          const fieldLabels: Record<string, string> = {
            username: 'Usuário',
            displayName: 'Nome de exibição',
            email: 'E-mail',
            password: 'Senha',
            currentPassword: 'Senha atual',
            newPassword: 'Nova senha',
            totpCode: 'Código 2FA',
          };
          const rawMsg = String(first?.message || '').replace(/^Value error,\s*/i, '');
          const fieldName = fieldLabels[String(first?.field || '')] || String(first?.field || '');
          const translated = rawMsg
            .replace(/String should have at least (\d+) characters/i, 'deve ter pelo menos $1 caracteres')
            .replace(/String should have at most (\d+) characters/i, 'deve ter no máximo $1 caracteres')
            .replace(/Field required/i, 'é obrigatório');
          detail =
            fieldName && translated
              ? `${fieldName}: ${translated}`
              : translated || String(err?.detail || detail);
        } else if (err?.detail) {
          detail = String(err.detail);
        }
      } catch {}
      throw new ApiError(detail, res.status);
    }
    return (await res.json()) as T;
  }

  async tryRefreshSession(): Promise<boolean> {
    if (this.refreshPromise) return this.refreshPromise;
    this.refreshPromise = (async () => {
      try {
        const res = await this.request<{ accessToken: string; user: Record<string, unknown> }>(
          '/api/v1/auth/refresh',
          { method: 'POST' },
          false,
        );
        this.setToken(res.accessToken);
        return true;
      } catch {
        this.setToken(null);
        return false;
      } finally {
        this.refreshPromise = null;
      }
    })();
    return this.refreshPromise;
  }

  async checkHealth(): Promise<boolean> {
    try {
      const res = await fetch(`${this.baseUrl}/health`);
      return res.ok;
    } catch {
      return false;
    }
  }

  // Auth
  register(payload: { username: string; displayName: string; email: string; password: string }) {
    return this.request<{ accessToken: string; user: Record<string, unknown> }>('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  login(identifier: string, password: string, totpCode?: string) {
    const body: Record<string, string> = { identifier, password };
    if (totpCode) body.totpCode = totpCode;
    return this.request<{ accessToken: string; user: Record<string, unknown> }>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  me() {
    return this.request<Record<string, unknown>>('/api/v1/auth/me');
  }

  logout() {
    return this.request<{ loggedOut: boolean }>('/api/v1/auth/logout', { method: 'POST' });
  }

  requestPasswordReset(email: string) {
    return this.request<{ message: string }>('/api/v1/auth/password-reset/request', {
      method: 'POST',
      body: JSON.stringify({ email }),
    });
  }

  confirmPasswordReset(token: string, newPassword: string) {
    return this.request<{ passwordReset: boolean }>('/api/v1/auth/password-reset/confirm', {
      method: 'POST',
      body: JSON.stringify({ token, newPassword }),
    });
  }

  changePassword(currentPassword: string, newPassword: string) {
    return this.request<{ passwordChanged: boolean; accessToken: string }>('/api/v1/auth/password/change', {
      method: 'POST',
      body: JSON.stringify({ currentPassword, newPassword }),
    });
  }

  mfaSetup() {
    return this.request<{ secret: string; otpauthUri: string }>('/api/v1/auth/mfa/setup', {
      method: 'POST',
    });
  }

  mfaEnable(code: string) {
    return this.request<{ mfaEnabled: boolean }>('/api/v1/auth/mfa/enable', {
      method: 'POST',
      body: JSON.stringify({ code }),
    });
  }

  mfaDisable(password: string, code: string) {
    return this.request<{ mfaEnabled: boolean; accessToken: string }>('/api/v1/auth/mfa/disable', {
      method: 'POST',
      body: JSON.stringify({ password, code }),
    });
  }

  deleteAccount(password: string) {
    return this.request<{ deleted: boolean }>('/api/v1/auth/account', {
      method: 'DELETE',
      body: JSON.stringify({ password }),
    });
  }

  updateProfile(updates: Record<string, unknown>) {
    return this.request<Record<string, unknown>>('/api/v1/auth/profile', {
      method: 'PATCH',
      body: JSON.stringify(updates),
    });
  }

  // Voice ICE/TURN temporary credentials
  getVoiceIceServers() {
    return this.request<{ iceServers: IceServerConfig[]; turnConfigured: boolean; ttl: number }>(
      '/api/v1/voice/ice-servers',
    );
  }

  // Servers & Invites
  listServers() {
    return this.request<Array<Record<string, unknown>>>('/api/v1/servers');
  }

  discoverServers(query = '') {
    const qs = query.trim() ? `?q=${encodeURIComponent(query.trim())}` : '';
    return this.request<
      Array<{
        id: string;
        name: string;
        iconInitials: string;
        memberCount: number;
        channelCount: number;
        isMember: boolean;
      }>
    >(`/api/v1/servers/discover${qs}`);
  }

  joinServer(serverId: string) {
    return this.request<Record<string, unknown>>(`/api/v1/servers/${serverId}/join`, {
      method: 'POST',
    });
  }

  createServer(name: string) {
    return this.request<Record<string, unknown>>('/api/v1/servers', {
      method: 'POST',
      body: JSON.stringify({ name }),
    });
  }

  createChannel(serverId: string, name: string, type: 'text' | 'voice', topic = '') {
    return this.request<Record<string, unknown>>(`/api/v1/servers/${serverId}/channels`, {
      method: 'POST',
      body: JSON.stringify({ name, type, topic }),
    });
  }

  getPublicUserProfile(userId: string) {
    return this.request<{
      id: string;
      username: string;
      displayName: string;
      avatarUrl: string;
      status: 'online' | 'idle' | 'dnd' | 'offline';
      customStatus: string;
      bio: string;
      bannerColor: string;
      role: string;
      isAdmin: boolean;
      createdAt?: string | null;
      mutualServersCount: number;
      friendshipStatus: 'none' | 'accepted' | 'outgoing' | 'incoming';
    }>(`/api/v1/users/${encodeURIComponent(userId)}`);
  }

  updateServer(serverId: string, payload: { name?: string; iconInitials?: string }) {
    return this.request<Record<string, unknown>>(`/api/v1/servers/${encodeURIComponent(serverId)}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  }

  deleteServer(serverId: string) {
    return this.request<{ deleted: boolean; serverId: string }>(`/api/v1/servers/${encodeURIComponent(serverId)}`, {
      method: 'DELETE',
    });
  }

  leaveServer(serverId: string) {
    return this.request<{ left: boolean; serverId: string }>(
      `/api/v1/servers/${encodeURIComponent(serverId)}/leave`,
      { method: 'POST' },
    );
  }

  updateServerMemberRole(serverId: string, memberId: string, role: 'moderator' | 'member') {
    return this.request<Record<string, unknown>>(
      `/api/v1/servers/${encodeURIComponent(serverId)}/members/${encodeURIComponent(memberId)}`,
      { method: 'PATCH', body: JSON.stringify({ role }) },
    );
  }

  kickServerMember(serverId: string, memberId: string) {
    return this.request<Record<string, unknown>>(
      `/api/v1/servers/${encodeURIComponent(serverId)}/members/${encodeURIComponent(memberId)}`,
      { method: 'DELETE' },
    );
  }

  updateChannel(channelId: string, payload: { name?: string; topic?: string }) {
    return this.request<Record<string, unknown>>(`/api/v1/channels/${encodeURIComponent(channelId)}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  }

  deleteChannel(channelId: string) {
    return this.request<{ deleted: boolean; serverId: string; channelId: string }>(
      `/api/v1/channels/${encodeURIComponent(channelId)}`,
      { method: 'DELETE' },
    );
  }

  createInvite(serverId: string) {
    return this.request<{ code: string; serverId: string }>(`/api/v1/servers/${serverId}/invites`, {
      method: 'POST',
    });
  }

  joinInvite(code: string) {
    return this.request<Record<string, unknown>>(`/api/v1/invites/${encodeURIComponent(code)}/join`, {
      method: 'POST',
    });
  }

  // Uploads
  async uploadImage(file: File): Promise<string> {
    const form = new FormData();
    form.append('file', file);
    const res = await this.request<{ url: string }>('/api/v1/uploads', {
      method: 'POST',
      body: form,
    });
    return this.resolveMediaUrl(res.url) || res.url;
  }

  // Friends & Direct Messages
  listFriends() {
    return this.request<Array<Record<string, unknown>>>('/api/v1/friends');
  }

  listFriendRequests() {
    return this.request<{
      incoming: Array<Record<string, unknown>>;
      outgoing: Array<Record<string, unknown>>;
    }>('/api/v1/friends/requests');
  }

  addFriend(username: string) {
    return this.request<Record<string, unknown>>('/api/v1/friends', {
      method: 'POST',
      body: JSON.stringify({ username }),
    });
  }

  acceptFriend(friendId: string) {
    return this.request<Record<string, unknown>>(`/api/v1/friends/${encodeURIComponent(friendId)}/accept`, {
      method: 'POST',
    });
  }

  removeFriend(friendId: string) {
    return this.request<{ removed: boolean }>(`/api/v1/friends/${encodeURIComponent(friendId)}`, {
      method: 'DELETE',
    });
  }

  listDmConversations() {
    return this.request<Array<Record<string, unknown>>>('/api/v1/dms');
  }

  // Messages
  listMessages(channelId: string) {
    return this.request<Array<Record<string, unknown>>>(`/api/v1/channels/${encodeURIComponent(channelId)}/messages`);
  }

  sendMessage(channelId: string, content: string, imageUrl?: string) {
    return this.request<Record<string, unknown>>(`/api/v1/channels/${encodeURIComponent(channelId)}/messages`, {
      method: 'POST',
      body: JSON.stringify({ content, imageUrl }),
    });
  }

  editMessage(messageId: string, content: string) {
    return this.request<Record<string, unknown>>(`/api/v1/messages/${encodeURIComponent(messageId)}`, {
      method: 'PATCH',
      body: JSON.stringify({ content }),
    });
  }

  deleteMessage(messageId: string) {
    return this.request<{ deleted: boolean }>(`/api/v1/messages/${encodeURIComponent(messageId)}`, {
      method: 'DELETE',
    });
  }

  // Community Topics
  listTopics() {
    return this.request<Array<Record<string, unknown>>>('/api/v1/community/topics');
  }

  createTopic(payload: { title: string; content: string; tag?: string }) {
    return this.request<Record<string, unknown>>('/api/v1/community/topics', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  toggleTopicUpvote(topicId: string) {
    return this.request<Record<string, unknown>>(`/api/v1/community/topics/${encodeURIComponent(topicId)}/upvote`, {
      method: 'POST',
    });
  }

  addTopicReply(topicId: string, content: string) {
    return this.request<Record<string, unknown>>(`/api/v1/community/topics/${encodeURIComponent(topicId)}/replies`, {
      method: 'POST',
      body: JSON.stringify({ content }),
    });
  }

  editTopic(topicId: string, payload: { title: string; content: string; tag?: string }) {
    return this.request<Record<string, unknown>>(`/api/v1/community/topics/${encodeURIComponent(topicId)}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  }

  deleteTopicReply(topicId: string, replyId: string) {
    return this.request<{ deleted: boolean }>(
      `/api/v1/community/topics/${encodeURIComponent(topicId)}/replies/${encodeURIComponent(replyId)}`,
      { method: 'DELETE' },
    );
  }

  deleteTopic(topicId: string) {
    return this.request<{ deleted: boolean }>(`/api/v1/community/topics/${encodeURIComponent(topicId)}`, {
      method: 'DELETE',
    });
  }
}

export const apiClient = new LoquiApiClient();
