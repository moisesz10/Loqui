import type { Server } from '../domain/models/server';
import type { Channel } from '../domain/models/channel';
import type { ProfileLink, User, UserStatus } from '../domain/models/user';
import type { ChatMessage } from '../domain/models/message';
import { type AudioSettings, DEFAULT_AUDIO_SETTINGS } from '../domain/models/audio-settings';
import { achievementService } from './achievement-service.svelte';
import { soundService } from './sound-service';
import { persistenceService } from './persistence-service';
import { webrtcVoiceService } from './webrtc-voice-service';
import { botService } from './bot-service.svelte';

const FOUNDER_USER: User = {
  id: 'usr_founder',
  username: 'moises',
  displayName: 'Moisés',
  avatarUrl: '/loqui-logo.svg',
  status: 'online',
  role: 'founder',
  isAdmin: true,
  customStatus: '👑 Fundador & Arquiteto Loqui',
  bio: 'Fundador do Loqui. Criando o cliente de comunicação gamer mais rápido e puro do mundo.',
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
    name: '⚡ Loqui Alpha HQ',
    iconInitials: 'LQ',
    channels: [
      { id: 'ch_1', name: 'comunicados-oficiais', type: 'text', topic: 'Atualizações oficiais e novidades do ecossistema Loqui' },
      { id: 'ch_2', name: 'chat-geral', type: 'text', topic: 'Comunidade gamer e bate-papo' },
      { id: 'ch_3', name: 'setup-hardware', type: 'text', topic: 'Compartilhe seu setup, periféricos e calibração de áudio' },
      {
        id: 'ch_voice_jogos',
        name: 'Voz Tática CS2',
        type: 'voice',
        connectedUsers: [],
      },
      { id: 'ch_voice_lounge', name: 'Lounge Hi-Fi (Opus 384k)', type: 'voice', connectedUsers: [] },
    ],
    members: [FOUNDER_USER],
  },
];

export type ThemeMode = 'light' | 'ash' | 'dark' | 'midnight' | 'system';

class AppStateManager {
  currentTheme = $state<ThemeMode>('midnight');
  sameAsDeviceTheme = $state<boolean>(false);
  currentUser = $state<User>(FOUNDER_USER);
  servers = $state<Server[]>(INITIAL_SERVERS);
  activeServerId = $state<string>('srv_1');
  homeTab = $state<'friends' | 'speed' | 'shop' | 'quests' | 'dms'>('friends');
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
  >('account');
  isCreateChannelOpen = $state<boolean>(false);
  createChannelType = $state<'text' | 'voice'>('text');
  isCreateServerOpen = $state<boolean>(false);
  pingMs = $state<number>(14);
  selectedAppIconId = $state<string>('default');
  isAppIconDrawerOpen = $state<boolean>(false);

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

  // Modal de Calibração de Áudio & Mini Game Overlay
  isAudioCalibrationOpen = $state<boolean>(false);
  isGameOverlayPinned = $state<boolean>(false);

  constructor() {
    this.loadPersistedData();
    botService.bindAppSinks(
      (msg) => this.appendMessage(msg),
      (channelId) => this.clearChannelMessages(channelId),
    );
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
      this.servers = savedServers;
    }

    const savedMessages = persistenceService.loadMessages();
    if (savedMessages) {
      this.messages = { ...this.messages, ...savedMessages };
    }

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

  get currentChannelMessages(): ChatMessage[] {
    return this.messages[this.activeChannelId] || [];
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
    const firstTextChannel = this.activeServer?.channels.find((c) => c.type === 'text');
    if (firstTextChannel) {
      this.activeChannelId = firstTextChannel.id;
    }
  }

  selectHome(tab: 'friends' | 'speed' | 'shop' | 'quests' | 'dms' = 'friends'): void {
    this.activeServerId = 'home';
    this.homeTab = tab;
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
    persistenceService.saveUserProfile(user);
    if (typeof window !== 'undefined') {
      localStorage.setItem('loqui_auth_session', JSON.stringify(user));
    }
  }

  loginAsFounder(): void {
    this.login(FOUNDER_USER);
  }

  logout(): void {
    this.isAuthenticated = false;
    this.isAdminPanelOpen = false;
    if (typeof window !== 'undefined') {
      localStorage.removeItem('loqui_auth_session');
    }
  }

  authenticateUser(identifier: string, password: string): { success: boolean; error?: string } {
    const cleanId = identifier.trim().toLowerCase().replace(/^@/, '');

    // Conta Admin do Moisés pré-cadastrada
    if (
      (cleanId === 'moises' || cleanId === 'moises@loqui.gg' || cleanId === 'admin') &&
      (password === 'admin' || password === '123456' || password === 'moises')
    ) {
      this.login(FOUNDER_USER);
      return { success: true };
    }

    // Verifica contas criadas no dispositivo
    if (typeof window !== 'undefined') {
      try {
        const storedAccountsRaw = localStorage.getItem('loqui_registered_accounts');
        const accounts: Array<{ user: User; email: string; password: string }> = storedAccountsRaw
          ? JSON.parse(storedAccountsRaw)
          : [];
        const match = accounts.find(
          (a) =>
            (a.user.username.toLowerCase() === cleanId || a.email.toLowerCase() === cleanId) &&
            a.password === password
        );
        if (match) {
          this.login(match.user);
          return { success: true };
        }
      } catch {}
    }

    return {
      success: false,
      error: 'Usuário ou senha incorretos. Para acessar o Admin, use usuário "moises" e senha "admin".',
    };
  }

  registerAccount(params: {
    username: string;
    displayName: string;
    email: string;
    password?: string;
    playStyle: string;
  }): void {
    const newUser: User = {
      id: `usr_${Date.now()}`,
      username: params.username.toLowerCase().replace(/[^a-z0-9_]/g, ''),
      displayName: params.displayName || params.username,
      avatarUrl: '/loqui-logo.svg',
      status: 'online',
      role: 'user',
      isAdmin: false,
      customStatus: `${params.playStyle}`,
      bio: '',
      bannerColor: '#0d0a21',
      displayNameStyle: 'cyber-neon',
      orbs: 0,
      zip: 0,
      isMuted: false,
      isDeafened: false,
      isSpeaking: false,
      isSpeedSubscriber: false,
      speedTier: 'none',
      profileLinks: [],
      gamesLiked: [],
      badges: [],
    };

    if (typeof window !== 'undefined' && params.password) {
      try {
        const storedAccountsRaw = localStorage.getItem('loqui_registered_accounts');
        const accounts: Array<{ user: User; email: string; password: string }> = storedAccountsRaw
          ? JSON.parse(storedAccountsRaw)
          : [];
        accounts.push({
          user: newUser,
          email: params.email,
          password: params.password,
        });
        localStorage.setItem('loqui_registered_accounts', JSON.stringify(accounts));
      } catch {}
    }

    this.login(newUser);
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

  setHomeTab(tab: 'friends' | 'speed' | 'shop' | 'quests' | 'dms'): void {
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

  toggleAppIconDrawer(open?: boolean): void {
    this.isAppIconDrawerOpen = open !== undefined ? open : !this.isAppIconDrawerOpen;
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

  updateChannel(channelId: string, updates: Partial<Channel>): void {
    this.servers = this.servers.map((srv) => ({
      ...srv,
      channels: srv.channels.map((ch) => (ch.id === channelId ? { ...ch, ...updates } : ch)),
    }));
    persistenceService.saveServers(this.servers);
  }

  deleteChannel(channelId: string): void {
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
    }
  }

  joinVoiceChannel(channelId: string): void {
    if (this.activeVoiceChannelId === channelId) return;
    this.activeVoiceChannelId = channelId;
    soundService.playJoinVoice();

    // Inicia conexão real de WebRTC com Opus 384k
    const channelName = this.activeVoiceChannel?.name || 'Voz';
    webrtcVoiceService.joinChannel(channelId, channelName, this.currentUser.id, this.currentUser.displayName);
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
    if (!this.messages[chId]) {
      this.messages[chId] = [];
    }
    this.messages[chId] = [...this.messages[chId], msg];
    persistenceService.saveMessages(this.messages);
  }

  clearChannelMessages(channelId: string): void {
    this.messages[channelId] = [];
    persistenceService.saveMessages(this.messages);
  }

  sendMessage(content: string): void {
    const trimmed = content.trim();
    if (!trimmed) return;

    if (trimmed.toLowerCase() === '/clear') {
      this.clearChannelMessages(this.activeChannelId);
      return;
    }

    const newMessage: ChatMessage = {
      id: `msg_${Date.now()}`,
      channelId: this.activeChannelId,
      author: this.currentUser,
      content: trimmed,
      createdAt: new Date(),
    };

    this.appendMessage(newMessage);
    soundService.playMessage();
    achievementService.trackMessageSent();
    botService.processOutgoingMessage(trimmed, this.activeChannelId, this.currentUser);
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
      | 'connections' = 'account',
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
      | 'connections',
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
        localStorage.setItem('loqui_auth_session', JSON.stringify(this.currentUser));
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

  createChannel(name: string, type: 'text' | 'voice', topic?: string): void {
    const trimmed = name.trim();
    if (!trimmed) return;

    const formattedName =
      type === 'text'
        ? trimmed
            .toLowerCase()
            .replace(/\s+/g, '-')
            .replace(/[^a-z0-9_-]/g, '')
        : `🔊 ${trimmed.replace(/^🔊\s*/, '')}`;

    if (!formattedName) return;

    const newChannel: Channel = {
      id: `ch_${Date.now()}`,
      name: formattedName,
      type,
      topic: topic?.trim() || (type === 'text' ? 'Novo canal de texto' : 'Canal de voz'),
      connectedUsers: [],
    };

    this.servers = this.servers.map((server) => {
      if (server.id === this.activeServerId) {
        return {
          ...server,
          channels: [...server.channels, newChannel],
        };
      }
      return server;
    });

    persistenceService.saveServers(this.servers);

    if (type === 'text') {
      this.activeChannelId = newChannel.id;
    }
    this.closeCreateChannel();
  }

  openCreateServer(): void {
    this.isCreateServerOpen = true;
  }

  closeCreateServer(): void {
    this.isCreateServerOpen = false;
  }

  createServer(name: string): void {
    const trimmed = name.trim();
    if (!trimmed) return;

    const initials =
      trimmed
        .split(' ')
        .map((w) => w[0])
        .slice(0, 2)
        .join('')
        .toUpperCase() || trimmed.substring(0, 2).toUpperCase();

    const timestamp = Date.now();
    const newServer: Server = {
      id: `srv_${timestamp}`,
      name: trimmed,
      iconInitials: initials,
      channels: [
        { id: `ch_${timestamp}_1`, name: 'geral', type: 'text', topic: 'Canal principal' },
        { id: `ch_${timestamp}_2`, name: '🔊 Voz Geral', type: 'voice', connectedUsers: [] },
      ],
      members: [this.currentUser],
    };

    this.servers = [...this.servers, newServer];
    persistenceService.saveServers(this.servers);
    this.selectServer(newServer.id);
    this.closeCreateServer();
    achievementService.trackServerJoined();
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
