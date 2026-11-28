/**
 * Loqui Backend API Client
 * Conecta o frontend SvelteKit/Tauri ao backend FastAPI real (Auth JWT, Servidores,
 * Convites, Mensagens, Comunidade e Upload de Mídia).
 */

const DEFAULT_API_BASE =
  (typeof import.meta !== 'undefined' &&
    (import.meta as unknown as { env?: Record<string, string> }).env?.VITE_API_URL) ||
  'http://localhost:8000';

class LoquiApiClient {
  public readonly baseUrl: string = DEFAULT_API_BASE.replace(/\/$/, '');
  private accessToken: string | null = null;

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
    if (!url) return undefined;
    if (url.startsWith('data:') || url.startsWith('http://') || url.startsWith('https://')) {
      return url;
    }
    if (url.startsWith('/api/v1/uploads/')) {
      return `${this.baseUrl}${url}`;
    }
    return url;
  }

  private async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = {
      ...(init.headers as Record<string, string>),
    };
    if (!(init.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }
    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    const res = await fetch(`${this.baseUrl}${path}`, {
      ...init,
      credentials: 'include',
      headers,
    });

    if (!res.ok) {
      let detail = `Erro ${res.status}`;
      try {
        const err = await res.json();
        if (err?.detail) detail = String(err.detail);
      } catch {}
      throw new Error(detail);
    }
    return (await res.json()) as T;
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

  login(identifier: string, password: string) {
    return this.request<{ accessToken: string; user: Record<string, unknown> }>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ identifier, password }),
    });
  }

  me() {
    return this.request<Record<string, unknown>>('/api/v1/auth/me');
  }

  logout() {
    return this.request<{ loggedOut: boolean }>('/api/v1/auth/logout', { method: 'POST' });
  }

  updateProfile(updates: Record<string, unknown>) {
    return this.request<Record<string, unknown>>('/api/v1/auth/profile', {
      method: 'PATCH',
      body: JSON.stringify(updates),
    });
  }

  // Servers & Invites
  listServers() {
    return this.request<Array<Record<string, unknown>>>('/api/v1/servers');
  }

  createServer(name: string) {
    return this.request<Record<string, unknown>>('/api/v1/servers', {
      method: 'POST',
      body: JSON.stringify({ name }),
    });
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
