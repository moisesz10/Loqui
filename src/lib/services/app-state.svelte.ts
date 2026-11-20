import type { Server } from '../domain/models/server';
import type { Channel } from '../domain/models/channel';
import type { ProfileLink, User, UserStatus } from '../domain/models/user';
import type { ChatMessage } from '../domain/models/message';
import { type AudioSettings, DEFAULT_AUDIO_SETTINGS } from '../domain/models/audio-settings';

const INITIAL_USER: User = {
  id: 'usr_me',
  username: 'cherny8599',
  displayName: 'Moisés',
  avatarUrl: 'https://api.dicebear.com/7.x/bottts/svg?seed=cherny8599',
  status: 'dnd',
  customStatus: 'Hit a high score in...',
  bio: 'Describe yourself in a haiku',
  bannerColor: '#000000',
  displayNameStyle: 'Grand Theft Auto',
  orbs: 0,
  zip: 0,
  isMuted: false,
  isDeafened: false,
  isSpeaking: false,
  isSpeedSubscriber: false,
  speedTier: 'none',
  profileLinks: [
    {
      id: 'lnk_1',
      platform: 'steam',
      label: 'honey dick',
      url: 'https://steamcommunity.com/id/cherny8599',
    },
  ],
  gamesLiked: [
    'Elden Ring',
    'PUBG: BATTLEGROUNDS',
    'Tom Clancy’s Rainbow Six Siege',
    'Call of Duty: Modern Warfare III',
  ],
  badges: ['game-time', 'game-variety', 'streaming', 'account-age', 'legacy-username', 'quests'],
};

const INITIAL_SERVERS: Server[] = [
  {
    id: 'srv_1',
    name: 'CS2 & Valorant Squad',
    iconInitials: 'CS',
    channels: [
      { id: 'ch_1', name: 'geral', type: 'text', topic: 'Conversas gerais e memes' },
      { id: 'ch_2', name: 'táticas-ranked', type: 'text', topic: 'Lineups e estratégias' },
      { id: 'ch_3', name: '🔊 Sala 1 - Competitivo', type: 'voice', connectedUsers: [] },
      { id: 'ch_4', name: '🔊 Sala 2 - Casual / Duo', type: 'voice', connectedUsers: [] },
    ],
    members: [
      INITIAL_USER,
      {
        id: 'usr_2',
        username: 'fallen_fan',
        displayName: 'FallenFan',
        avatarUrl: 'https://api.dicebear.com/7.x/bottts/svg?seed=fallen',
        status: 'online',
        isMuted: false,
        isDeafened: false,
        isSpeaking: false,
      },
      {
        id: 'usr_3',
        username: 'shadow_ninja',
        displayName: 'ShadowNinja',
        avatarUrl: 'https://api.dicebear.com/7.x/bottts/svg?seed=ninja',
        status: 'idle',
        isMuted: true,
        isDeafened: false,
        isSpeaking: false,
      },
    ],
  },
  {
    id: 'srv_2',
    name: 'Loqui Devs & Community',
    iconInitials: 'LQ',
    channels: [
      {
        id: 'ch_5',
        name: 'anúncios',
        type: 'text',
        topic: 'Atualizações de desempenho e notas da versão',
      },
      { id: 'ch_6', name: 'bate-papo', type: 'text', topic: 'Canal da comunidade' },
      { id: 'ch_7', name: '🔊 Lounge', type: 'voice', connectedUsers: [] },
    ],
    members: [INITIAL_USER],
  },
];

export type ThemeMode = 'light' | 'ash' | 'dark' | 'midnight' | 'system';

class AppStateManager {
  currentTheme = $state<ThemeMode>('midnight');
  sameAsDeviceTheme = $state<boolean>(false);
  currentUser = $state<User>(INITIAL_USER);
  servers = $state<Server[]>(INITIAL_SERVERS);
  activeServerId = $state<string>('home');
  homeTab = $state<'friends' | 'speed' | 'shop' | 'quests'>('speed');
  activeChannelId = $state<string>('ch_1');
  activeVoiceChannelId = $state<string | null>(null);

  messages = $state<Record<string, ChatMessage[]>>({
    ch_1: [
      {
        id: 'msg_1',
        channelId: 'ch_1',
        author: {
          id: 'usr_2',
          username: 'fallen_fan',
          displayName: 'FallenFan',
          avatarUrl: 'https://api.dicebear.com/7.x/bottts/svg?seed=fallen',
          status: 'online',
          isMuted: false,
          isDeafened: false,
          isSpeaking: false,
        },
        content:
          'Galera, testando esse novo app! O FPS no jogo subiu muito em comparação com o Discord aberto.',
        createdAt: new Date(Date.now() - 1000 * 60 * 15),
      },
      {
        id: 'msg_2',
        channelId: 'ch_1',
        author: INITIAL_USER,
        content:
          'Exatamente! Ele usa Rust + Svelte com Tauri. Menos de 50MB de RAM e 0% de uso de CPU.',
        createdAt: new Date(Date.now() - 1000 * 60 * 5),
      },
    ],
  });

  audioSettings = $state<AudioSettings>(DEFAULT_AUDIO_SETTINGS);
  isSettingsOpen = $state<boolean>(false);
  activeSettingsTab = $state<
    | 'account'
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
    | 'developer'
  >('voice');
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

  selectServer(serverId: string): void {
    this.activeServerId = serverId;
    const firstTextChannel = this.activeServer?.channels.find((c) => c.type === 'text');
    if (firstTextChannel) {
      this.activeChannelId = firstTextChannel.id;
    }
  }

  selectHome(tab: 'friends' | 'speed' | 'shop' | 'quests' = 'speed'): void {
    this.activeServerId = 'home';
    this.homeTab = tab;
  }

  setHomeTab(tab: 'friends' | 'speed' | 'shop' | 'quests'): void {
    this.homeTab = tab;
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
  }

  toggleAppIconDrawer(open?: boolean): void {
    this.isAppIconDrawerOpen = open !== undefined ? open : !this.isAppIconDrawerOpen;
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
    if (channel.type === 'text') {
      this.activeChannelId = channel.id;
    } else if (channel.type === 'voice') {
      this.joinVoiceChannel(channel.id);
    }
  }

  joinVoiceChannel(channelId: string): void {
    if (this.activeVoiceChannelId === channelId) return;
    this.activeVoiceChannelId = channelId;
  }

  leaveVoiceChannel(): void {
    this.activeVoiceChannelId = null;
  }

  toggleMute(): void {
    this.currentUser = {
      ...this.currentUser,
      isMuted: !this.currentUser.isMuted,
      isSpeaking: false,
    };
  }

  toggleDeafen(): void {
    const nextDeafened = !this.currentUser.isDeafened;
    this.currentUser = {
      ...this.currentUser,
      isDeafened: nextDeafened,
      isMuted: nextDeafened ? true : this.currentUser.isMuted,
      isSpeaking: false,
    };
  }

  setSpeaking(speaking: boolean): void {
    if (this.currentUser.isMuted && speaking) return;
    this.currentUser = {
      ...this.currentUser,
      isSpeaking: speaking,
    };
  }

  sendMessage(content: string): void {
    const trimmed = content.trim();
    if (!trimmed) return;

    const newMessage: ChatMessage = {
      id: `msg_${Date.now()}`,
      channelId: this.activeChannelId,
      author: this.currentUser,
      content: trimmed,
      createdAt: new Date(),
    };

    if (!this.messages[this.activeChannelId]) {
      this.messages[this.activeChannelId] = [];
    }
    this.messages[this.activeChannelId] = [...this.messages[this.activeChannelId], newMessage];
  }

  openSettings(
    tab:
      | 'account'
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
      | 'developer' = 'voice',
  ): void {
    this.activeSettingsTab = tab;
    this.isSettingsOpen = true;
  }

  setSettingsTab(
    tab:
      | 'account'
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
      | 'developer',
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
    this.currentUser = {
      ...this.currentUser,
      ...updates,
    };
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
    this.selectServer(newServer.id);
    this.closeCreateServer();
  }

  updateAudioSettings(settings: Partial<AudioSettings>): void {
    this.audioSettings = {
      ...this.audioSettings,
      ...settings,
    };
  }

  setTheme(theme: ThemeMode): void {
    this.currentTheme = theme;
    this.applyTheme();
  }

  toggleSameAsDeviceTheme(): void {
    this.sameAsDeviceTheme = !this.sameAsDeviceTheme;
    this.applyTheme();
  }

  applyTheme(): void {
    if (typeof document === 'undefined') return;
    const themeToApply = this.sameAsDeviceTheme ? 'system' : this.currentTheme;
    document.documentElement.setAttribute('data-theme', themeToApply);
  }
}

export const appState = new AppStateManager();
