import type { Server } from '../domain/models/server';
import type { Channel } from '../domain/models/channel';
import type { ProfileLink, User, UserStatus } from '../domain/models/user';
import type { ChatMessage } from '../domain/models/message';
import type { CommunityTopic } from '../domain/models/community-topic';
import { type AudioSettings, DEFAULT_AUDIO_SETTINGS } from '../domain/models/audio-settings';
import { achievementService } from './achievement-service.svelte';
import { soundService } from './sound-service';
import { persistenceService } from './persistence-service';
import { webrtcVoiceService } from './webrtc-voice-service';
import { apiClient } from './api-client';
import { realtimeService } from './realtime-service';
import { dmService } from './dm-service.svelte';

const FOUNDER_USER: User = {
  id: 'usr_founder',
  username: 'moises',
  displayName: 'Moisés',
  avatarUrl: '/loqui-logo.svg',
  status: 'online',
  role: 'founder',
  isAdmin: true,
  customStatus: 'Fundador do Loqui',
  bio: 'Fundador do Loqui. Comunicação instantânea, leve e sem distrações.',
  bannerColor: '#24113d',
  displayNameStyle: 'cyber-neon',
  orbs: 99999,
  zip: 999999,
  isMuted: false,
  isDeafened: false,
  isSpeaking: false,
  isSpeedSubscriber: true,
  speedTier: 'speed_pro',
  profileLinks: [
    {
      id: 'lnk_1',
      platform: 'steam',
      label: 'Moises_BR',
      url: 'https://steamcommunity.com/id/moises_br',
    },
    {
      id: 'lnk_2',
      platform: 'riot',
      label: 'Moises#BR1',
      url: 'https://tracker.gg/valorant/profile/riot/Moises%23BR1',
    },
  ],
  gamesLiked: [
    'Counter-Strike 2',
    'Valorant',
    'Cyberpunk 2077',
    'Elden Ring',
  ],
  badges: ['founder', 'admin', 'verified', 'speed-supporter', 'early-supporter'],
};

const INITIAL_SERVERS: Server[] = [
  {
    id: 'srv_1',
    name: 'Meu Servidor',
    iconInitials: 'MS',
    channels: [
      { id: 'ch_1', name: 'comunicados-oficiais', type: 'text', topic: 'Atualizações oficiais e novidades do ecossistema Loqui' },
      { id: 'ch_2', name: 'chat-geral', type: 'text', topic: 'Conversas e bate-papo livre' },
      {
        id: 'ch_voice_jogos',
        name: 'Sala de Voz',
        type: 'voice',
        connectedUsers: [],
      },
      { id: 'ch_voice_lounge', name: 'Lounge & Reunião', type: 'voice', connectedUsers: [] },
    ],
    members: [FOUNDER_USER],
  },
];

const INITIAL_COMMUNITY_TOPICS: CommunityTopic[] = [];

export interface FriendContact {
  readonly id: string;
  readonly name: string;
  readonly username: string;
  readonly avatar: string;
  readonly status: 'online' | 'idle' | 'offline';
  readonly activity: string;
}

export type ThemeMode = 'light' | 'ash' | 'dark' | 'midnight' | 'system';

class AppStateManager {
  currentTheme = $state<ThemeMode>('midnight');
  sameAsDeviceTheme = $state<boolean>(false);
  currentUser = $state<User>(FOUNDER_USER);
  servers = $state<Server[]>(INITIAL_SERVERS);
  activeServerId = $state<string>('home');
  homeTab = $state<'friends' | 'speed' | 'shop' | 'quests' | 'dms' | 'community'>('community');
  questsSubTab = $state<'all' | 'claimed' | 'achievements'>('all');
  activeChannelId = $state<string>('ch_1');
  activeVoiceChannelId = $state<string | null>(null);

  // Autenticação & Administração Master
  isAuthenticated = $state<boolean>(false);
  isAdminPanelOpen = $state<boolean>(false);
  globalBroadcastAlert = $state<string | null>(null);

  get isAdmin(): boolean {
    return this.currentUser.isAdmin === true || this.currentUser.role === 'founder' || this.currentUser.role === 'admin';
  }

  messages = $state<Record<string, ChatMessage[]>>({});
  communityTopics = $state<CommunityTopic[]>(INITIAL_COMMUNITY_TOPICS);
  friends = $state<FriendContact[]>([]);
  incomingFriendRequests = $state<FriendContact[]>([]);
  outgoingFriendRequests = $state<FriendContact[]>([]);
  dmConversations = $state<FriendContact[]>([]);
  activeDmUserId = $state<string | null>(null);

  audioSettings = $state<AudioSettings>(DEFAULT_AUDIO_SETTINGS);
  isSettingsOpen = $state<boolean>(false);
  activeSettingsTab = $state<
    | 'account'
    | 'security'
    | 'privacy'
    | 'voice'
    | 'appearance'
    | 'accessibility'
    | 'keybinds'
    | 'performance'
    | 'notifications'
    | 'messaging'
    | 'language'
    | 'registered-games'
    | 'activity-privacy'
    | 'connections'
    | 'moderation'
  >('account');
  isCreateChannelOpen = $state<boolean>(false);
  createChannelType = $state<'text' | 'voice'>('text');
  isCreateServerOpen = $state<boolean>(false);
  isDiscoverServersOpen = $state<boolean>(false);
  isServerSettingsOpen = $state<boolean>(false);
  viewingProfileUserId = $state<string | null>(null);
  pingMs = $state<number>(14);
  selectedAppIconId = $state<string>('default');

  // Estados dos Menus e Modais de Perfil & Badges
  isUserPopoutOpen = $state<boolean>(false);
  userPopoutSubmenu = $state<'none' | 'status' | 'orbs' | 'zip' | 'switch-accounts'>('none');
  isProfileEditorOpen = $state<boolean>(false);
  isBadgesModalOpen = $state<boolean>(false);
  selectedBadgeId = $state<string>('game-time');
  isViceCityThemeActive = $state<boolean>(false);

  // Estados de Edição de Canal (Edit Channel Modal - Imagens 2, 3, 4)
  isEditChannelOpen = $state<boolean>(false);
  editingChannelId = $state<string | null>(null);
  editingChannelTab = $state<'overview' | 'invites' | 'integrations'>('overview');

  // Modal de Convite de Amigos (Invite Friends Modal - Imagem 5)
  isInviteModalOpen = $state<boolean>(false);
  inviteTargetChannelId = $state<string | null>(null);

  // Chat de Texto no Canal de Voz ("E UM TEXTO DO LADO" - Imagem 6)
  isVoiceChatOpen = $state<boolean>(true);
  voiceRoomPeers = $state<Record<string, Array<{ userId: string; displayName: string; avatarUrl: string }>>>({});

  // Modal de Calibração de Áudio & Mini Game Overlay
  isAudioCalibrationOpen = $state<boolean>(false);
  isGameOverlayPinned = $state<boolean>(false);

  constructor() {
    this.captureInviteFromUrl();
    this.loadPersistedData();
    realtimeService.subscribe((event) => this.handleRealtimeEvent(event));
    void this.restoreRemoteSession();
  }

  private async restoreRemoteSession(): Promise<void> {
    if (typeof window === 'undefined') return;
    try {
      const refreshed = await apiClient.tryRefreshSession();
      if (!refreshed) return;
      const me = await apiClient.me();
      const remoteUser = this.createNeutralUser(me as Partial<User>);
      this.login(remoteUser);
      realtimeService.connect();
      await this.syncFromBackend();
    } catch {
      // Sem sessão remota ativa (usuário fará login normalmente)
    }
  }

  private captureInviteFromUrl(): void {
    if (typeof window === 'undefined') return;
    try {
      const url = new URL(window.location.href);
      const code = (url.searchParams.get('invite') || '').trim();
      if (code && /^[A-Za-z0-9_-]{4,32}$/.test(code)) {
        sessionStorage.setItem('loqui_pending_invite', code);
        url.searchParams.delete('invite');
        window.history.replaceState({}, '', url.pathname + url.search + url.hash);
      }
    } catch {
      // Ignora ambientes sem URL/sessionStorage
    }
  }

  private handleRealtimeEvent(event: Record<string, unknown>): void {
    const type = String(event.type || '');
    if (type === 'message:created' && event.message) {
      const raw = event.message as ChatMessage & { createdAt: string };
      const chId = raw.channelId;
      const existing = this.messages[chId] || [];
      if (!existing.some((m) => m.id === raw.id)) {
        const incomingMsg: ChatMessage = { ...raw, createdAt: new Date(raw.createdAt) };
        // Se já existe uma mensagem otimista local (msg_*) do mesmo autor/conteúdo, substitui no lugar para evitar duplicata
        const optimisticIdx =
          raw.author?.id === this.currentUser.id
            ? existing.findIndex(
                (m) =>
                  m.id.startsWith('msg_') &&
                  m.author?.id === this.currentUser.id &&
                  m.content === raw.content,
              )
            : -1;
        if (optimisticIdx >= 0) {
          this.messages[chId] = existing.map((m, idx) => (idx === optimisticIdx ? incomingMsg : m));
        } else {
          this.messages[chId] = [...existing, incomingMsg];
        }
      }
      // Se chegou uma DM de outro usuário, garante que a conversa apareça automaticamente na barra de DMs
      if (chId.startsWith('dm_') && raw.author && raw.author.id && raw.author.id !== this.currentUser.id) {
        const sender: FriendContact = {
          id: raw.author.id,
          name: raw.author.displayName || raw.author.username,
          username: raw.author.username,
          avatar: raw.author.avatarUrl || '/loqui-logo.svg',
          status: raw.author.status === 'offline' ? 'offline' : raw.author.status === 'idle' ? 'idle' : 'online',
          activity: raw.author.customStatus || 'No Loqui',
        };
        if (!this.dmConversations.some((d) => d.id === sender.id)) {
          this.dmConversations = [sender, ...this.dmConversations];
          if (typeof window !== 'undefined') {
            try {
              localStorage.setItem('loqui_dm_conversations', JSON.stringify(this.dmConversations));
            } catch {}
          }
        }
      }
    } else if (type === 'friend:request' && event.friend) {
      const reqUser = event.friend as FriendContact;
      if (reqUser.id && !this.incomingFriendRequests.some((r) => r.id === reqUser.id)) {
        this.incomingFriendRequests = [reqUser, ...this.incomingFriendRequests];
      }
    } else if (type === 'friend:accepted' && event.friend) {
      const accepted = event.friend as FriendContact;
      if (accepted.id) {
        this.incomingFriendRequests = this.incomingFriendRequests.filter((r) => r.id !== accepted.id);
        this.outgoingFriendRequests = this.outgoingFriendRequests.filter((r) => r.id !== accepted.id);
        if (!this.friends.some((f) => f.id === accepted.id)) {
          this.friends = [accepted, ...this.friends];
        }
      }
    } else if (type === 'friend:removed' && typeof event.friendId === 'string') {
      const fid = event.friendId;
      this.friends = this.friends.filter((f) => f.id !== fid);
      this.incomingFriendRequests = this.incomingFriendRequests.filter((r) => r.id !== fid);
      this.outgoingFriendRequests = this.outgoingFriendRequests.filter((r) => r.id !== fid);
    } else if (type === 'message:updated' && event.message) {
      const raw = event.message as ChatMessage & { createdAt: string };
      const chId = raw.channelId;
      this.messages[chId] = (this.messages[chId] || []).map((m) =>
        m.id === raw.id ? { ...m, content: raw.content, edited: true } : m,
      );
    } else if (type === 'message:deleted' && typeof event.channelId === 'string' && typeof event.messageId === 'string') {
      const chId = event.channelId;
      this.messages[chId] = (this.messages[chId] || []).filter((m) => m.id !== event.messageId);
    } else if (type === 'community:topic-created' && event.topic) {
      const topic = event.topic as CommunityTopic;
      if (!this.communityTopics.some((t) => t.id === topic.id)) {
        this.communityTopics = [topic, ...this.communityTopics];
      }
    } else if (type === 'community:topic-updated' && event.topic) {
      const topic = event.topic as CommunityTopic;
      this.communityTopics = this.communityTopics.map((t) => (t.id === topic.id ? topic : t));
    } else if (type === 'community:topic-deleted' && typeof event.topicId === 'string') {
      this.communityTopics = this.communityTopics.filter((t) => t.id !== event.topicId);
    } else if (type === 'channel:created' && typeof event.serverId === 'string' && event.channel) {
      const serverId = event.serverId;
      const channel = event.channel as Channel;
      this.servers = this.servers.map((srv) => {
        if (srv.id !== serverId) return srv;
        if (srv.channels.some((c) => c.id === channel.id)) return srv;
        return { ...srv, channels: [...srv.channels, channel] };
      });
      persistenceService.saveServers(this.servers);
    } else if (type === 'channel:updated' && typeof event.serverId === 'string' && event.channel) {
      const serverId = event.serverId;
      const channel = event.channel as Channel;
      this.servers = this.servers.map((srv) =>
        srv.id !== serverId
          ? srv
          : { ...srv, channels: srv.channels.map((c) => (c.id === channel.id ? { ...c, ...channel } : c)) },
      );
      persistenceService.saveServers(this.servers);
    } else if (type === 'channel:deleted' && typeof event.serverId === 'string' && typeof event.channelId === 'string') {
      const serverId = event.serverId;
      const channelId = event.channelId;
      this.servers = this.servers.map((srv) =>
        srv.id !== serverId ? srv : { ...srv, channels: srv.channels.filter((c) => c.id !== channelId) },
      );
      if (this.activeChannelId === channelId) {
        const activeSrv = this.activeServer;
        this.activeChannelId = activeSrv?.channels[0]?.id || '';
      }
      persistenceService.saveServers(this.servers);
    } else if (type === 'server:updated' && event.server) {
      const updated = this.normalizeRemoteServer(event.server as Server);
      this.servers = this.servers.map((srv) => (srv.id === updated.id ? updated : srv));
      persistenceService.saveServers(this.servers);
    } else if (type === 'server:deleted' && typeof event.serverId === 'string') {
      const deletedId = event.serverId;
      this.servers = this.servers.filter((srv) => srv.id !== deletedId);
      if (this.activeServerId === deletedId) {
        this.activeServerId = 'home';
        this.activeChannelId = '';
        this.isServerSettingsOpen = false;
      }
      persistenceService.saveServers(this.servers);
    } else if (
      (type === 'voice:room-peers' || type === 'voice:room-state') &&
      typeof event.channelId === 'string' &&
      Array.isArray(event.peers)
    ) {
      const chId = event.channelId;
      const normalized = (event.peers as Array<{ userId?: string; id?: string; displayName?: string; avatarUrl?: string }>)
        .map((p) => ({
          userId: String(p.userId || p.id || ''),
          displayName: String(p.displayName || 'Usuário'),
          avatarUrl: String(p.avatarUrl || '/loqui-logo.svg'),
        }))
        .filter((p) => p.userId && p.userId !== this.currentUser.id);
      this.voiceRoomPeers = { ...this.voiceRoomPeers, [chId]: normalized };
    } else if (type === 'voice:user-joined' && typeof event.channelId === 'string' && event.peer) {
      const chId = event.channelId;
      const raw = event.peer as { userId?: string; id?: string; displayName?: string; avatarUrl?: string };
      const uid = String(raw.userId || raw.id || '');
      if (uid && uid !== this.currentUser.id) {
        const current = this.voiceRoomPeers[chId] || [];
        const entry = {
          userId: uid,
          displayName: String(raw.displayName || 'Usuário'),
          avatarUrl: String(raw.avatarUrl || '/loqui-logo.svg'),
        };
        const updated = current.some((p) => p.userId === uid)
          ? current.map((p) => (p.userId === uid ? entry : p))
          : [...current, entry];
        this.voiceRoomPeers = { ...this.voiceRoomPeers, [chId]: updated };
      }
    } else if (type === 'voice:user-left' && typeof event.channelId === 'string' && typeof event.userId === 'string') {
      const chId = event.channelId;
      const uid = event.userId;
      const current = this.voiceRoomPeers[chId] || [];
      this.voiceRoomPeers = {
        ...this.voiceRoomPeers,
        [chId]: current.filter((p) => p.userId !== uid),
      };
    }
  }

  getVoicePeers(channelId?: string | null): Array<{ userId: string; displayName: string; avatarUrl: string }> {
    if (!channelId) return [];
    return (this.voiceRoomPeers[channelId] || []).filter((p) => p.userId !== this.currentUser.id);
  }

  private async syncFromBackend(): Promise<void> {
    if (!this.isAuthenticated) return;
    try {
      const [remoteServers, remoteTopics, remoteFriends, remoteRequests, remoteDms] = await Promise.all([
        apiClient.listServers(),
        apiClient.listTopics(),
        apiClient.listFriends().catch(() => []),
        apiClient.listFriendRequests().catch(() => ({ incoming: [], outgoing: [] })),
        apiClient.listDmConversations().catch(() => []),
      ]);
      if (Array.isArray(remoteServers)) {
        this.servers = (remoteServers as unknown as Server[]).map((s) => this.normalizeRemoteServer(s));
        persistenceService.saveServers(this.servers);
        const hydratedPeers: Record<string, Array<{ userId: string; displayName: string; avatarUrl: string }>> = {};
        for (const srv of this.servers) {
          for (const ch of srv.channels || []) {
            if (ch.type === 'voice' && Array.isArray(ch.connectedUsers) && ch.connectedUsers.length > 0) {
              hydratedPeers[ch.id] = (
                ch.connectedUsers as unknown as Array<{ userId?: string; id?: string; displayName?: string; avatarUrl?: string }>
              )
                .map((p) => ({
                  userId: String(p.userId || p.id || ''),
                  displayName: String(p.displayName || 'Usuário'),
                  avatarUrl: String(p.avatarUrl || '/loqui-logo.svg'),
                }))
                .filter((p) => p.userId && p.userId !== this.currentUser.id);
            }
          }
        }
        this.voiceRoomPeers = { ...this.voiceRoomPeers, ...hydratedPeers };
      }
      if (Array.isArray(remoteTopics)) {
        this.communityTopics = remoteTopics as unknown as CommunityTopic[];
      }
      if (Array.isArray(remoteFriends)) {
        this.friends = remoteFriends as unknown as FriendContact[];
        if (typeof window !== 'undefined') {
          try {
            localStorage.setItem('loqui_friends_list', JSON.stringify(this.friends));
          } catch {}
        }
      }
      if (remoteRequests && Array.isArray(remoteRequests.incoming) && Array.isArray(remoteRequests.outgoing)) {
        this.incomingFriendRequests = remoteRequests.incoming as unknown as FriendContact[];
        this.outgoingFriendRequests = remoteRequests.outgoing as unknown as FriendContact[];
      }
      if (Array.isArray(remoteDms)) {
        const realDms = remoteDms as unknown as FriendContact[];
        const merged = [...realDms];
        for (const existing of this.dmConversations) {
          if (!existing.id.startsWith('fr_') && !merged.some((d) => d.id === existing.id)) {
            merged.push(existing);
          }
        }
        this.dmConversations = merged;
        if (typeof window !== 'undefined') {
          try {
            localStorage.setItem('loqui_dm_conversations', JSON.stringify(this.dmConversations));
          } catch {}
        }
      }
      if (typeof window !== 'undefined') {
        const pendingInvite = sessionStorage.getItem('loqui_pending_invite');
        if (pendingInvite) {
          sessionStorage.removeItem('loqui_pending_invite');
          try {
            await this.joinServerByInvite(pendingInvite);
          } catch {
            // Convite expirado ou inválido: mantém sessão normal
          }
        }
      }
    } catch {
      // Mantém estado local se o backend estiver indisponível
    }
  }

  private loadPersistedData(): void {
    const savedUser = persistenceService.loadUserProfile();
    if (savedUser) {
      this.currentUser = { ...FOUNDER_USER, ...savedUser };
    }

    const savedAudio = persistenceService.loadAudioSettings();
    if (savedAudio) {
      this.audioSettings = { ...DEFAULT_AUDIO_SETTINGS, ...savedAudio };
    }

    const savedServers = persistenceService.loadServers();
    if (savedServers && savedServers.length > 0) {
      this.servers = savedServers.map((srv) => {
        const isOldDefaultName =
          srv.id === 'srv_1' &&
          (srv.name === 'Comunidade' ||
            srv.name === 'Comunidade Loqui' ||
            srv.name === 'Loqui HQ' ||
            srv.name === 'Loqui Alpha HQ' ||
            srv.name === 'Loqui');
        return {
          ...srv,
          name: isOldDefaultName ? 'Meu Servidor' : srv.name,
          iconInitials: isOldDefaultName ? 'MS' : srv.iconInitials,
          channels: srv.channels
            .filter(
              (ch) =>
                ch.name !== 'setup-hardware' &&
                ch.name !== 'projetos-e-ideias' &&
                ch.id !== 'ch_forum_sugestoes' &&
                ch.id !== 'ch_forum_topicos' &&
                ch.name !== 'sugestoes-e-ideias' &&
                ch.name !== 'topicos-da-comunidade'
            )
            .map((ch) => {
              if (ch.name === 'Voz Tática CS2') return { ...ch, name: 'Sala de Voz' };
              if (ch.name.includes('Lounge')) return { ...ch, name: 'Lounge & Reunião' };
              return ch;
            }),
        };
      });
    }

    if (typeof window !== 'undefined') {
      try {
        const savedTopics = localStorage.getItem('loqui_community_topics');
        if (savedTopics) {
          const parsed = JSON.parse(savedTopics);
          if (Array.isArray(parsed)) {
            this.communityTopics = parsed.filter((t) => t.id !== 'top_welcome_1');
          }
        }
      } catch {}
    }

    if (typeof window !== 'undefined') {
      try {
        const savedFriends = localStorage.getItem('loqui_friends_list');
        if (savedFriends) {
          const parsedFriends = JSON.parse(savedFriends) as FriendContact[];
          if (Array.isArray(parsedFriends)) {
            this.friends = parsedFriends.filter((f) => f && f.id && !String(f.id).startsWith('fr_'));
          }
        }
        const savedDms = localStorage.getItem('loqui_dm_conversations');
        if (savedDms) {
          const parsedDms = JSON.parse(savedDms) as FriendContact[];
          if (Array.isArray(parsedDms)) {
            this.dmConversations = parsedDms.filter((d) => d && d.id && !String(d.id).startsWith('fr_'));
          }
        }
      } catch {}
    }

    // Histórico oficial de mensagens vem exclusivamente do PostgreSQL (não restaura mensagens antigas do localStorage)

    const savedTheme = persistenceService.loadTheme();
    if (savedTheme) {
      this.currentTheme = (savedTheme.theme as ThemeMode) || 'midnight';
      this.sameAsDeviceTheme = !!savedTheme.sameAsDevice;
    }

    if (typeof window !== 'undefined') {
      try {
        const savedIcon = localStorage.getItem('loqui_selected_app_icon');
        if (savedIcon) {
          this.selectedAppIconId = savedIcon;
        }
      } catch {}
    }
  }

  openAudioCalibration(): void {
    this.isAudioCalibrationOpen = true;
  }

  closeAudioCalibration(): void {
    this.isAudioCalibrationOpen = false;
  }

  toggleGameOverlayPin(): void {
    this.isGameOverlayPinned = !this.isGameOverlayPinned;
  }

  get activeServer(): Server | undefined {
    return this.servers.find((s) => s.id === this.activeServerId);
  }

  get activeChannel(): Channel | undefined {
    return this.activeServer?.channels.find((c) => c.id === this.activeChannelId);
  }

  get activeDmUser(): FriendContact | undefined {
    if (!this.activeDmUserId) return undefined;
    return (
      this.dmConversations.find((f) => f.id === this.activeDmUserId) ||
      this.friends.find((f) => f.id === this.activeDmUserId)
    );
  }

  getDmChannelId(otherUserId: string): string {
    const pair = [this.currentUser.id, otherUserId].sort();
    return `dm_${pair[0]}_${pair[1]}`;
  }

  get currentChannelMessages(): ChatMessage[] {
    const targetId =
      this.activeServerId === 'home' && this.homeTab === 'dms' && this.activeDmUserId
        ? this.getDmChannelId(this.activeDmUserId)
        : this.activeChannelId;
    return this.messages[targetId] || [];
  }

  async addFriend(rawInput: string): Promise<{ contact: FriendContact; status: 'accepted' | 'pending' }> {
    const clean = rawInput.trim().replace(/^@/, '').toLowerCase();
    if (!clean) {
      throw new Error('Informe o nome de usuário do amigo.');
    }
    const res = await apiClient.addFriend(clean);
    const contact: FriendContact = {
      id: String(res.id || ''),
      name: String(res.name || clean),
      username: String(res.username || clean),
      avatar: String(res.avatar || '/loqui-logo.svg'),
      status: (res.status as FriendContact['status']) || 'offline',
      activity: String(res.activity || 'No Loqui'),
    };
    const status = res.friendshipStatus === 'accepted' ? 'accepted' : 'pending';
    if (status === 'accepted') {
      this.incomingFriendRequests = this.incomingFriendRequests.filter((r) => r.id !== contact.id);
      this.outgoingFriendRequests = this.outgoingFriendRequests.filter((r) => r.id !== contact.id);
      if (!this.friends.some((f) => f.id === contact.id)) {
        this.friends = [contact, ...this.friends];
      }
      achievementService.trackFriendAdded();
    } else if (!this.outgoingFriendRequests.some((r) => r.id === contact.id)) {
      this.outgoingFriendRequests = [contact, ...this.outgoingFriendRequests];
    }
    return { contact, status };
  }

  async acceptFriendRequest(friendId: string): Promise<FriendContact> {
    const res = await apiClient.acceptFriend(friendId);
    const accepted: FriendContact = {
      id: String(res.id || friendId),
      name: String(res.name || 'Usuário'),
      username: String(res.username || ''),
      avatar: String(res.avatar || '/loqui-logo.svg'),
      status: (res.status as FriendContact['status']) || 'online',
      activity: String(res.activity || 'No Loqui'),
    };
    this.incomingFriendRequests = this.incomingFriendRequests.filter((r) => r.id !== accepted.id);
    this.outgoingFriendRequests = this.outgoingFriendRequests.filter((r) => r.id !== accepted.id);
    if (!this.friends.some((f) => f.id === accepted.id)) {
      this.friends = [accepted, ...this.friends];
    }
    achievementService.trackFriendAdded();
    return accepted;
  }

  async removeFriend(friendId: string): Promise<void> {
    this.friends = this.friends.filter((f) => f.id !== friendId);
    this.incomingFriendRequests = this.incomingFriendRequests.filter((r) => r.id !== friendId);
    this.outgoingFriendRequests = this.outgoingFriendRequests.filter((r) => r.id !== friendId);
    try {
      await apiClient.removeFriend(friendId);
    } catch {}
  }

  async loadChannelHistory(channelId: string): Promise<void> {
    if (!this.isAuthenticated || !channelId) return;
    try {
      const remote = await apiClient.listMessages(channelId);
      if (Array.isArray(remote)) {
        const mapped = (remote as unknown as Array<ChatMessage & { createdAt: string }>).map((m) => ({
          ...m,
          createdAt: new Date(m.createdAt),
        }));
        this.messages = { ...this.messages, [channelId]: mapped };
      }
    } catch {
      // Mantém histórico atual caso offline
    }
  }

  openDirectMessage(friend: FriendContact): void {
    if (!this.dmConversations.some((d) => d.id === friend.id)) {
      this.dmConversations = [friend, ...this.dmConversations];
      if (typeof window !== 'undefined') {
        try {
          localStorage.setItem('loqui_dm_conversations', JSON.stringify(this.dmConversations));
        } catch {}
      }
    }
    this.activeServerId = 'home';
    this.homeTab = 'dms';
    this.activeDmUserId = friend.id;
    dmService.setCurrentUser(this.currentUser.id, this.currentUser.displayName);
    void dmService
      .openConversationWithUser({ targetUserId: friend.id, username: friend.username })
      .catch((err) => {
        dmService.errorBanner =
          err instanceof Error ? err.message : 'Não foi possível iniciar a conversa direta.';
      });
  }

  closeDirectMessage(friendId: string): void {
    this.dmConversations = this.dmConversations.filter((d) => d.id !== friendId);
    if (typeof window !== 'undefined') {
      try {
        localStorage.setItem('loqui_dm_conversations', JSON.stringify(this.dmConversations));
      } catch {}
    }
    if (this.activeDmUserId === friendId) {
      this.activeDmUserId = this.dmConversations[0]?.id || null;
    }
  }

  get activeVoiceChannel(): Channel | undefined {
    if (!this.activeVoiceChannelId) return undefined;
    for (const server of this.servers) {
      const found = server.channels.find((c) => c.id === this.activeVoiceChannelId);
      if (found) return found;
    }
    return undefined;
  }

  get editingChannel(): Channel | undefined {
    if (!this.editingChannelId) return undefined;
    for (const server of this.servers) {
      const found = server.channels.find((c) => c.id === this.editingChannelId);
      if (found) return found;
    }
    return undefined;
  }

  selectServer(serverId: string): void {
    this.activeServerId = serverId;
    const firstChannel = this.activeServer?.channels.find((c) => c.type === 'text');
    if (firstChannel) {
      this.activeChannelId = firstChannel.id;
      void this.loadChannelHistory(firstChannel.id);
    }
  }

  selectHome(tab: 'friends' | 'speed' | 'shop' | 'quests' | 'dms' | 'community' = 'friends'): void {
    this.activeServerId = 'home';
    this.homeTab = tab;
    if (tab === 'dms') {
      if (!this.activeDmUserId && this.dmConversations.length > 0) {
        this.activeDmUserId = this.dmConversations[0].id;
      }
      if (this.activeDmUserId) {
        void this.loadChannelHistory(this.getDmChannelId(this.activeDmUserId));
      }
    }
  }

  openAdminPanel(): void {
    this.isAdminPanelOpen = true;
  }

  closeAdminPanel(): void {
    this.isAdminPanelOpen = false;
  }

  setGlobalBroadcast(alert: string | null): void {
    this.globalBroadcastAlert = alert;
  }

  login(user: User): void {
    this.currentUser = user;
    this.isAuthenticated = true;
    dmService.setCurrentUser(user.id, user.displayName);
    persistenceService.saveUserProfile(user);
    if (typeof window !== 'undefined') {
      const { email: _omitEmail, ...safeSessionUser } = user;
      localStorage.setItem('loqui_auth_session', JSON.stringify(safeSessionUser));
    }
    void dmService.ensureLoaded();
  }

  loginAsFounder(): void {
    this.login(FOUNDER_USER);
  }

  logout(): void {
    if (apiClient.getToken() || this.isAuthenticated) {
      void apiClient.logout().catch(() => {});
    }
    this.isAuthenticated = false;
    this.isAdminPanelOpen = false;
    this.servers = [];
    this.friends = [];
    this.incomingFriendRequests = [];
    this.outgoingFriendRequests = [];
    this.dmConversations = [];
    this.activeDmUserId = null;
    this.messages = {};
    this.activeServerId = 'home';
    this.activeChannelId = '';
    persistenceService.clearAllData();
    realtimeService.disconnect();
    dmService.reset();
    apiClient.setToken(null);
    if (typeof window !== 'undefined') {
      localStorage.removeItem('loqui_auth_session');
      localStorage.removeItem('loqui_friends_list');
      localStorage.removeItem('loqui_dm_conversations');
      localStorage.removeItem('loqui_community_topics');
    }
  }

  private async hashOfflinePassword(password: string): Promise<string> {
    if (typeof crypto !== 'undefined' && crypto.subtle) {
      const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`loqui:${password}`));
      return Array.from(new Uint8Array(buf))
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
    }
    return '';
  }

  private normalizeRemoteServer(srv: Server): Server {
    return {
      ...srv,
      members: (srv.members || []).map((m) => ({
        ...m,
        avatarUrl: apiClient.resolveMediaUrl(m.avatarUrl) || '/loqui-logo.svg',
      })),
    };
  }

  private createNeutralUser(remote: Partial<User>): User {
    return {
      id: remote.id || '',
      username: remote.username || '',
      displayName: remote.displayName || remote.username || 'Usuário',
      email: remote.email || '',
      avatarUrl: apiClient.resolveMediaUrl(remote.avatarUrl) || '/loqui-logo.svg',
      status: remote.status || 'online',
      role: remote.role || 'user',
      isAdmin: remote.isAdmin === true || remote.role === 'founder' || remote.role === 'admin',
      customStatus: remote.customStatus || '',
      bio: remote.bio || '',
      bannerColor: remote.bannerColor || '#24113d',
      displayNameStyle: remote.displayNameStyle || 'default',
      orbs: remote.orbs ?? 0,
      zip: remote.zip ?? 0,
      isMuted: false,
      isDeafened: false,
      isSpeaking: false,
      isSpeedSubscriber: Boolean(remote.isSpeedSubscriber),
      speedTier: remote.speedTier || 'none',
      profileLinks: remote.profileLinks || [],
      gamesLiked: remote.gamesLiked || [],
      badges: remote.badges || [],
    };
  }

  async authenticateUser(
    identifier: string,
    password: string,
    totpCode?: string,
  ): Promise<{ success: boolean; error?: string }> {
    const cleanId = identifier.trim().toLowerCase().replace(/^@/, '');
    if (!cleanId || !password) {
      return { success: false, error: 'Informe usuário/e-mail e senha.' };
    }

    // Autenticação obrigatoriamente confirmada pelo backend (sem fallback simulado em localStorage)
    try {
      const res = await apiClient.login(cleanId, password, totpCode);
      apiClient.setToken(res.accessToken);
      const remoteUser = this.createNeutralUser(res.user as Partial<User>);
      this.login(remoteUser);
      realtimeService.connect();
      void this.syncFromBackend();
      return { success: true };
    } catch (err) {
      const msg =
        err instanceof Error && err.message
          ? err.message
          : 'Não foi possível autenticar. Verifique suas credenciais ou a conexão com o servidor.';
      return { success: false, error: msg };
    }
  }

  async registerAccount(params: {
    username: string;
    displayName: string;
    email: string;
    password?: string;
    playStyle: string;
  }): Promise<{ success: boolean; error?: string }> {
    const cleanUsername = params.username.toLowerCase().replace(/[^a-z0-9_]/g, '');
    if (cleanUsername.length < 2) {
      return { success: false, error: 'O nome de usuário deve ter pelo menos 2 caracteres válidos.' };
    }
    if (!params.password || params.password.length < 8) {
      return { success: false, error: 'A senha deve ter pelo menos 8 caracteres (letras e números).' };
    }

    // Cadastro remoto obrigatoriamente confirmado pelo backend (nunca simula cadastro local)
    try {
      const res = await apiClient.register({
        username: cleanUsername,
        displayName: params.displayName || cleanUsername,
        email: params.email,
        password: params.password,
      });
      apiClient.setToken(res.accessToken);
      const remoteUser = this.createNeutralUser({
        ...(res.user as Partial<User>),
        customStatus: params.playStyle || (res.user as Partial<User>).customStatus || '',
      });
      this.login(remoteUser);
      realtimeService.connect();
      void this.syncFromBackend();
      return { success: true };
    } catch (err) {
      const msg =
        err instanceof Error && err.message
          ? err.message
          : 'Não foi possível concluir o cadastro no servidor. Verifique sua conexão e tente novamente.';
      return { success: false, error: msg };
    }
  }

  addZipToCurrent(amount: number): void {
    const current = this.currentUser.zip || 0;
    this.updateProfile({ zip: current + amount });
    persistenceService.saveUserProfile(this.currentUser);
  }

  addOrbsToCurrent(amount: number): void {
    const current = this.currentUser.orbs || 0;
    this.updateProfile({ orbs: current + amount });
    persistenceService.saveUserProfile(this.currentUser);
  }

  setHomeTab(tab: 'friends' | 'speed' | 'shop' | 'quests' | 'dms' | 'community'): void {
    this.homeTab = tab;
  }

  setQuestsSubTab(tab: 'all' | 'claimed' | 'achievements'): void {
    this.questsSubTab = tab;
  }

  setSpeedTier(tier: 'none' | 'speed' | 'speed_pro'): void {
    this.currentUser = {
      ...this.currentUser,
      speedTier: tier,
      isSpeedSubscriber: tier !== 'none',
    };
  }

  toggleSpeedSubscription(tier: 'speed' | 'speed_pro' = 'speed_pro'): void {
    if (this.currentUser.speedTier === tier) {
      this.setSpeedTier('none');
    } else {
      this.setSpeedTier(tier);
    }
  }

  setAppIcon(iconId: string): void {
    this.selectedAppIconId = iconId;
    if (typeof window !== 'undefined') {
      try {
        localStorage.setItem('loqui_selected_app_icon', iconId);
      } catch {}
    }
  }

  openEditChannel(channelId: string, tab: 'overview' | 'invites' | 'integrations' = 'overview'): void {
    this.editingChannelId = channelId;
    this.editingChannelTab = tab;
    this.isEditChannelOpen = true;
  }

  closeEditChannel(): void {
    this.isEditChannelOpen = false;
    this.editingChannelId = null;
  }

  setEditingChannelTab(tab: 'overview' | 'invites' | 'integrations'): void {
    this.editingChannelTab = tab;
  }

  openPublicProfile(userId: string): void {
    if (!userId) return;
    this.viewingProfileUserId = userId;
  }

  closePublicProfile(): void {
    this.viewingProfileUserId = null;
  }

  openServerSettings(): void {
    if (this.activeServerId !== 'home' && this.activeServer) {
      this.isServerSettingsOpen = true;
    }
  }

  closeServerSettings(): void {
    this.isServerSettingsOpen = false;
  }

  async updateServerDetails(serverId: string, payload: { name?: string; iconInitials?: string }): Promise<void> {
    const updated = this.normalizeRemoteServer((await apiClient.updateServer(serverId, payload)) as unknown as Server);
    this.servers = this.servers.map((srv) => (srv.id === serverId ? updated : srv));
    persistenceService.saveServers(this.servers);
  }

  async deleteActiveServer(serverId: string): Promise<void> {
    await apiClient.deleteServer(serverId);
    this.servers = this.servers.filter((srv) => srv.id !== serverId);
    if (this.activeServerId === serverId) {
      this.activeServerId = 'home';
      this.activeChannelId = '';
    }
    this.isServerSettingsOpen = false;
    persistenceService.saveServers(this.servers);
  }

  async leaveActiveServer(serverId: string): Promise<void> {
    await apiClient.leaveServer(serverId);
    this.servers = this.servers.filter((srv) => srv.id !== serverId);
    if (this.activeServerId === serverId) {
      this.activeServerId = 'home';
      this.activeChannelId = '';
    }
    this.isServerSettingsOpen = false;
    persistenceService.saveServers(this.servers);
  }

  async setServerMemberRole(serverId: string, memberId: string, role: 'moderator' | 'member'): Promise<void> {
    const updated = this.normalizeRemoteServer(
      (await apiClient.updateServerMemberRole(serverId, memberId, role)) as unknown as Server,
    );
    this.servers = this.servers.map((srv) => (srv.id === serverId ? updated : srv));
    persistenceService.saveServers(this.servers);
  }

  async kickMemberFromServer(serverId: string, memberId: string): Promise<void> {
    const updated = this.normalizeRemoteServer(
      (await apiClient.kickServerMember(serverId, memberId)) as unknown as Server,
    );
    this.servers = this.servers.map((srv) => (srv.id === serverId ? updated : srv));
    persistenceService.saveServers(this.servers);
  }

  async updateChannel(channelId: string, updates: Partial<Channel>): Promise<void> {
    if (apiClient.getToken()) {
      await apiClient.updateChannel(channelId, {
        name: updates.name,
        topic: updates.topic,
      });
    }
    this.servers = this.servers.map((srv) => ({
      ...srv,
      channels: srv.channels.map((ch) => (ch.id === channelId ? { ...ch, ...updates } : ch)),
    }));
    persistenceService.saveServers(this.servers);
  }

  async deleteChannel(channelId: string): Promise<void> {
    if (apiClient.getToken()) {
      await apiClient.deleteChannel(channelId);
    }
    this.servers = this.servers.map((srv) => ({
      ...srv,
      channels: srv.channels.filter((ch) => ch.id !== channelId),
    }));
    persistenceService.saveServers(this.servers);
    if (this.activeChannelId === channelId) {
      const activeSrv = this.activeServer;
      if (activeSrv && activeSrv.channels.length > 0) {
        this.activeChannelId = activeSrv.channels[0].id;
      }
    }
    if (this.activeVoiceChannelId === channelId) {
      this.activeVoiceChannelId = null;
    }
    this.closeEditChannel();
  }

  openInviteModal(channelId?: string): void {
    this.inviteTargetChannelId = channelId || this.activeChannelId;
    this.isInviteModalOpen = true;
  }

  closeInviteModal(): void {
    this.isInviteModalOpen = false;
    this.inviteTargetChannelId = null;
  }

  toggleVoiceChat(open?: boolean): void {
    this.isVoiceChatOpen = open !== undefined ? open : !this.isVoiceChatOpen;
  }

  addProfileLink(link: Omit<ProfileLink, 'id'>): { success: boolean; reason?: string } {
    const currentLinks = this.currentUser.profileLinks || [];
    const maxAllowed = this.currentUser.speedTier === 'speed_pro' ? 6 : 3;

    if (currentLinks.length >= maxAllowed) {
      return {
        success: false,
        reason:
          this.currentUser.speedTier === 'speed_pro'
            ? 'Você atingiu o limite máximo de 6 links do Loqui Speed Pro.'
            : 'Você atingiu o limite de 3 links. Assine o Loqui Speed Pro para liberar até 6 links no seu perfil!',
      };
    }

    const newLink: ProfileLink = {
      id: `lnk_${Date.now()}`,
      ...link,
    };

    this.currentUser = {
      ...this.currentUser,
      profileLinks: [...currentLinks, newLink],
    };

    return { success: true };
  }

  removeProfileLink(id: string): void {
    this.currentUser = {
      ...this.currentUser,
      profileLinks: (this.currentUser.profileLinks || []).filter((l) => l.id !== id),
    };
  }

  selectChannel(channel: Channel): void {
    this.activeChannelId = channel.id;
    if (channel.type === 'voice') {
      this.joinVoiceChannel(channel.id);
      this.isVoiceChatOpen = true;
    } else {
      void this.loadChannelHistory(channel.id);
    }
  }

  async joinVoiceChannel(channelId: string): Promise<boolean> {
    if (this.activeVoiceChannelId === channelId && webrtcVoiceService.isConnected) return true;
    const channelName =
      this.servers.flatMap((s) => s.channels).find((c) => c.id === channelId)?.name || 'Voz';

    const ok = await webrtcVoiceService.joinChannel(
      channelId,
      channelName,
      this.currentUser.id,
      this.currentUser.displayName,
    );
    if (!ok) {
      this.activeVoiceChannelId = null;
      this.isVoiceChatOpen = false;
      this.globalBroadcastAlert =
        webrtcVoiceService.lastError || 'Não foi possível conectar ao canal de voz.';
      return false;
    }

    this.activeVoiceChannelId = channelId;
    soundService.playJoinVoice();
    return true;
  }

  leaveVoiceChannel(): void {
    this.activeVoiceChannelId = null;
    this.isVoiceChatOpen = false;
    soundService.playLeaveVoice();
    webrtcVoiceService.leaveChannel();

    // Se estiver visualizando o canal de voz, volta para o canal de texto do servidor (ex: geral)
    if (this.activeChannel?.type === 'voice') {
      const currentServer =
        this.activeServer ||
        this.servers.find((s) => s.channels.some((c) => c.id === this.activeChannelId));
      const textChannel = currentServer?.channels.find((c) => c.type === 'text');
      if (textChannel) {
        this.activeChannelId = textChannel.id;
      }
    }
  }

  toggleMute(): void {
    const nextMuted = !this.currentUser.isMuted;
    this.currentUser = {
      ...this.currentUser,
      isMuted: nextMuted,
      isSpeaking: false,
    };
    webrtcVoiceService.setMute(nextMuted);
    if (nextMuted) {
      soundService.playMute();
    } else {
      soundService.playUnmute();
    }
  }

  toggleDeafen(): void {
    const nextDeafened = !this.currentUser.isDeafened;
    this.currentUser = {
      ...this.currentUser,
      isDeafened: nextDeafened,
      isMuted: nextDeafened ? true : this.currentUser.isMuted,
      isSpeaking: false,
    };
    if (nextDeafened) {
      soundService.playDeafen();
    } else {
      soundService.playUnmute();
    }
  }

  setSpeaking(speaking: boolean): void {
    const next = this.currentUser.isMuted ? false : speaking;
    if (this.currentUser.isSpeaking === next) return;
    this.currentUser = {
      ...this.currentUser,
      isSpeaking: next,
    };
  }

  appendMessage(msg: ChatMessage): void {
    const chId = msg.channelId || this.activeChannelId;
    const current = this.messages[chId] || [];
    if (current.some((m) => m.id === msg.id)) return;
    this.messages[chId] = [...current, msg];
    persistenceService.saveMessages(this.messages);
  }

  clearChannelMessages(channelId: string): void {
    this.messages[channelId] = [];
    persistenceService.saveMessages(this.messages);
  }

  sendMessage(content: string, imageUrl?: string): void {
    const trimmed = content.trim();
    if (!trimmed && !imageUrl) return;

    const targetChannelId =
      this.activeServerId === 'home' && this.homeTab === 'dms' && this.activeDmUserId
        ? this.getDmChannelId(this.activeDmUserId)
        : this.activeChannelId;

    if (trimmed.toLowerCase() === '/clear') {
      this.clearChannelMessages(targetChannelId);
      return;
    }

    const newMessage: ChatMessage = {
      id: `msg_${Date.now()}`,
      channelId: targetChannelId,
      author: this.currentUser,
      content: trimmed,
      imageUrl,
      createdAt: new Date(),
    };

    this.appendMessage(newMessage);
    soundService.playMessage();
    achievementService.trackMessageSent();

    if (this.isAuthenticated) {
      void apiClient
        .sendMessage(targetChannelId, trimmed, imageUrl)
        .then((remote) => {
          const remoteId = String(remote.id || '');
          if (remoteId && remoteId !== newMessage.id) {
            const list = this.messages[targetChannelId] || [];
            const alreadyHasRemote = list.some((m) => m.id === remoteId);
            this.messages[targetChannelId] = alreadyHasRemote
              ? list.filter((m) => m.id !== newMessage.id)
              : list.map((m) => (m.id === newMessage.id ? { ...m, id: remoteId } : m));
          }
        })
        .catch((err) => {
          // Não finge que a mensagem foi entregue: remove o otimista falho e informa o erro
          this.messages[targetChannelId] = (this.messages[targetChannelId] || []).filter(
            (m) => m.id !== newMessage.id,
          );
          this.globalBroadcastAlert =
            err instanceof Error ? err.message : 'Falha ao enviar mensagem ao servidor.';
        });
    }
  }

  editMessage(channelId: string, messageId: string, newContent: string): void {
    const trimmed = newContent.trim();
    if (!trimmed) return;
    const list = this.messages[channelId] || [];
    this.messages[channelId] = list.map((m) =>
      m.id === messageId ? { ...m, content: trimmed, edited: true } : m,
    );
    persistenceService.saveMessages(this.messages);
    if (apiClient.getToken()) {
      void apiClient.editMessage(messageId, trimmed).catch(() => {});
    }
  }

  deleteMessage(channelId: string, messageId: string): void {
    const list = this.messages[channelId] || [];
    this.messages[channelId] = list.filter((m) => m.id !== messageId);
    persistenceService.saveMessages(this.messages);
    if (apiClient.getToken()) {
      void apiClient.deleteMessage(messageId).catch(() => {});
    }
  }

  openSettings(
    tab:
      | 'account'
      | 'security'
      | 'privacy'
      | 'voice'
      | 'appearance'
      | 'accessibility'
      | 'keybinds'
      | 'performance'
      | 'notifications'
      | 'messaging'
      | 'language'
      | 'registered-games'
      | 'activity-privacy'
      | 'connections'
      | 'moderation' = 'account',
  ): void {
    this.activeSettingsTab = tab;
    this.isSettingsOpen = true;
  }

  setSettingsTab(
    tab:
      | 'account'
      | 'security'
      | 'privacy'
      | 'voice'
      | 'appearance'
      | 'accessibility'
      | 'keybinds'
      | 'performance'
      | 'notifications'
      | 'messaging'
      | 'language'
      | 'registered-games'
      | 'activity-privacy'
      | 'connections'
      | 'moderation',
  ): void {
    this.activeSettingsTab = tab;
  }

  closeSettings(): void {
    this.isSettingsOpen = false;
  }

  toggleUserPopout(open?: boolean): void {
    this.isUserPopoutOpen = open ?? !this.isUserPopoutOpen;
    if (!this.isUserPopoutOpen) {
      this.userPopoutSubmenu = 'none';
    }
  }

  setUserPopoutSubmenu(submenu: 'none' | 'status' | 'orbs' | 'zip' | 'switch-accounts'): void {
    this.userPopoutSubmenu = submenu;
  }

  toggleViceCityTheme(): void {
    this.isViceCityThemeActive = !this.isViceCityThemeActive;
    if (typeof document !== 'undefined') {
      if (this.isViceCityThemeActive) {
        document.documentElement.setAttribute('data-theme', 'vice-city');
      } else {
        this.applyTheme();
      }
    }
  }

  setUserStatus(status: UserStatus): void {
    this.currentUser = {
      ...this.currentUser,
      status,
    };
    this.userPopoutSubmenu = 'none';
  }

  openProfileEditor(): void {
    this.isUserPopoutOpen = false;
    this.isProfileEditorOpen = true;
  }

  closeProfileEditor(): void {
    this.isProfileEditorOpen = false;
  }

  openBadgesModal(badgeId: string = 'game-time'): void {
    this.selectedBadgeId = badgeId;
    this.isUserPopoutOpen = false;
    this.isBadgesModalOpen = true;
  }

  closeBadgesModal(): void {
    this.isBadgesModalOpen = false;
  }

  updateProfile(updates: Partial<User>): void {
    if (updates.gamesLiked && updates.gamesLiked.length > (this.currentUser.gamesLiked?.length || 0)) {
      achievementService.trackGameAdded(updates.gamesLiked.length - (this.currentUser.gamesLiked?.length || 0));
    }
    this.currentUser = {
      ...this.currentUser,
      ...updates,
    };
    this.servers = this.servers.map((srv) => ({
      ...srv,
      members: srv.members.map((m) => (m.id === this.currentUser.id ? { ...m, ...this.currentUser } : m)),
    }));
    persistenceService.saveUserProfile(this.currentUser);
    persistenceService.saveServers(this.servers);
    if (typeof window !== 'undefined') {
      try {
        const { email: _omitEmail, ...safeSessionUser } = this.currentUser;
        localStorage.setItem('loqui_auth_session', JSON.stringify(safeSessionUser));
      } catch {}
    }
    if (apiClient.getToken()) {
      void apiClient.updateProfile(updates).catch(() => {});
    }
  }

  createCommunityTopic(params: {
    title: string;
    content: string;
    tag?: string;
  }): CommunityTopic | null {
    const title = params.title.trim();
    const content = params.content.trim();
    const tag = params.tag?.trim();
    if (!title || !content) return null;

    const newTopic: CommunityTopic = {
      id: `top_${Date.now()}`,
      title,
      content,
      tag: tag || undefined,
      author: this.currentUser,
      createdAt: 'Agora mesmo',
      upvotes: [this.currentUser.id],
      replies: [],
    };

    this.communityTopics = [newTopic, ...this.communityTopics];
    this.saveCommunityTopics();
    soundService.playMessage();

    if (apiClient.getToken()) {
      void apiClient
        .createTopic({ title, content, tag: tag || undefined })
        .then((remote) => {
          const remoteTopic = remote as unknown as CommunityTopic;
          this.communityTopics = this.communityTopics.map((t) =>
            t.id === newTopic.id ? remoteTopic : t,
          );
          this.saveCommunityTopics();
        })
        .catch(() => {});
    }

    return newTopic;
  }

  toggleTopicUpvote(topicId: string): void {
    const userId = this.currentUser.id;
    this.communityTopics = this.communityTopics.map((t) => {
      if (t.id !== topicId) return t;
      const hasVoted = t.upvotes.includes(userId);
      const nextVotes = hasVoted
        ? t.upvotes.filter((id) => id !== userId)
        : [...t.upvotes, userId];
      return { ...t, upvotes: nextVotes };
    });
    this.saveCommunityTopics();
    if (apiClient.getToken()) {
      void apiClient.toggleTopicUpvote(topicId).catch(() => {});
    }
  }

  addTopicReply(topicId: string, content: string): void {
    const trimmed = content.trim();
    if (!trimmed) return;
    this.communityTopics = this.communityTopics.map((t) => {
      if (t.id !== topicId) return t;
      return {
        ...t,
        replies: [
          ...t.replies,
          {
            id: `rep_${Date.now()}`,
            author: this.currentUser,
            content: trimmed,
            createdAt: 'Agora mesmo',
          },
        ],
      };
    });
    this.saveCommunityTopics();
    soundService.playMessage();
    if (apiClient.getToken()) {
      void apiClient.addTopicReply(topicId, trimmed).catch(() => {});
    }
  }

  editCommunityTopic(
    topicId: string,
    updates: { title: string; content: string; tag?: string },
  ): void {
    const title = updates.title.trim();
    const content = updates.content.trim();
    const tag = updates.tag?.trim();
    if (!title || !content) return;
    this.communityTopics = this.communityTopics.map((t) =>
      t.id === topicId ? { ...t, title, content, tag: tag || undefined } : t,
    );
    this.saveCommunityTopics();
    if (apiClient.getToken()) {
      void apiClient.editTopic(topicId, { title, content, tag: tag || undefined }).catch(() => {});
    }
  }

  deleteTopicReply(topicId: string, replyId: string): void {
    this.communityTopics = this.communityTopics.map((t) =>
      t.id === topicId
        ? { ...t, replies: t.replies.filter((r) => r.id !== replyId) }
        : t,
    );
    this.saveCommunityTopics();
    if (apiClient.getToken()) {
      void apiClient.deleteTopicReply(topicId, replyId).catch(() => {});
    }
  }

  deleteCommunityTopic(topicId: string): void {
    this.communityTopics = this.communityTopics.filter((t) => t.id !== topicId);
    this.saveCommunityTopics();
    if (apiClient.getToken()) {
      void apiClient.deleteTopic(topicId).catch(() => {});
    }
  }

  private saveCommunityTopics(): void {
    if (typeof window !== 'undefined') {
      try {
        localStorage.setItem('loqui_community_topics', JSON.stringify(this.communityTopics));
      } catch {}
    }
  }

  openCreateChannel(type: 'text' | 'voice' = 'text'): void {
    this.createChannelType = type;
    this.isCreateChannelOpen = true;
  }

  closeCreateChannel(): void {
    this.isCreateChannelOpen = false;
  }

  async createChannel(name: string, type: 'text' | 'voice', topic?: string): Promise<Channel> {
    const trimmed = name.trim();
    if (!trimmed) {
      throw new Error('Informe o nome do canal.');
    }
    if (!this.activeServerId || this.activeServerId === 'home') {
      throw new Error('Selecione um servidor antes de criar um canal.');
    }

    const formattedName =
      type === 'text'
        ? trimmed
            .toLowerCase()
            .replace(/\s+/g, '-')
            .replace(/[^a-z0-9_-]/g, '')
        : trimmed.replace(/^🔊\s*/, '').trim();

    if (!formattedName) {
      throw new Error('Nome de canal inválido.');
    }

    const cleanTopic = topic?.trim() || (type === 'text' ? 'Novo canal de texto' : 'Canal de voz');
    const created = (await apiClient.createChannel(
      this.activeServerId,
      formattedName,
      type,
      cleanTopic,
    )) as unknown as Channel;

    this.servers = this.servers.map((server) => {
      if (server.id !== this.activeServerId) return server;
      if (server.channels.some((c) => c.id === created.id)) return server;
      return {
        ...server,
        channels: [...server.channels, created],
      };
    });

    persistenceService.saveServers(this.servers);

    if (type === 'text') {
      this.activeChannelId = created.id;
    }
    this.closeCreateChannel();
    return created;
  }

  openCreateServer(): void {
    this.isCreateServerOpen = true;
  }

  closeCreateServer(): void {
    this.isCreateServerOpen = false;
  }

  openDiscoverServers(): void {
    this.isDiscoverServersOpen = true;
  }

  closeDiscoverServers(): void {
    this.isDiscoverServersOpen = false;
  }

  private upsertServer(srv: Server): void {
    const exists = this.servers.some((s) => s.id === srv.id);
    this.servers = exists ? this.servers.map((s) => (s.id === srv.id ? srv : s)) : [...this.servers, srv];
    persistenceService.saveServers(this.servers);
    const hydrated: Record<string, Array<{ userId: string; displayName: string; avatarUrl: string }>> = {};
    for (const ch of srv.channels || []) {
      if (ch.type === 'voice' && Array.isArray(ch.connectedUsers)) {
        hydrated[ch.id] = (
          ch.connectedUsers as unknown as Array<{ userId?: string; id?: string; displayName?: string; avatarUrl?: string }>
        )
          .map((p) => ({
            userId: String(p.userId || p.id || ''),
            displayName: String(p.displayName || 'Usuário'),
            avatarUrl: String(p.avatarUrl || '/loqui-logo.svg'),
          }))
          .filter((p) => p.userId && p.userId !== this.currentUser.id);
      }
    }
    if (Object.keys(hydrated).length > 0) {
      this.voiceRoomPeers = { ...this.voiceRoomPeers, ...hydrated };
    }
  }

  async joinServerById(serverId: string): Promise<Server> {
    const joined = (await apiClient.joinServer(serverId)) as unknown as Server;
    this.upsertServer(joined);
    this.selectServer(joined.id);
    this.closeDiscoverServers();
    achievementService.trackServerJoined();
    return joined;
  }

  async joinServerByInvite(code: string): Promise<Server> {
    const cleanCode = code.trim().split('/').pop() || code.trim();
    const joined = (await apiClient.joinInvite(cleanCode)) as unknown as Server;
    this.upsertServer(joined);
    this.selectServer(joined.id);
    this.closeDiscoverServers();
    achievementService.trackServerJoined();
    return joined;
  }

  async createServer(name: string): Promise<Server> {
    const trimmed = name.trim();
    if (!trimmed) {
      throw new Error('Informe o nome do servidor.');
    }

    const remote = await apiClient.createServer(trimmed);
    const created = remote as unknown as Server;
    this.upsertServer(created);
    this.selectServer(created.id);
    this.closeCreateServer();
    achievementService.trackServerJoined();
    return created;
  }

  updateAudioSettings(settings: Partial<AudioSettings>): void {
    this.audioSettings = {
      ...this.audioSettings,
      ...settings,
    };
    persistenceService.saveAudioSettings(this.audioSettings);
  }

  setTheme(theme: ThemeMode): void {
    this.currentTheme = theme;
    this.applyTheme();
    persistenceService.saveTheme(this.currentTheme, this.sameAsDeviceTheme);
  }

  toggleSameAsDeviceTheme(): void {
    this.sameAsDeviceTheme = !this.sameAsDeviceTheme;
    this.applyTheme();
    persistenceService.saveTheme(this.currentTheme, this.sameAsDeviceTheme);
  }

  applyTheme(): void {
    if (typeof document === 'undefined') return;
    const themeToApply = this.sameAsDeviceTheme ? 'system' : this.currentTheme;
    document.documentElement.setAttribute('data-theme', themeToApply);
  }
}

export const appState = new AppStateManager();
