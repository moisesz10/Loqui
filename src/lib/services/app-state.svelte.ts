import type { Server } from '../domain/models/server';
import type { Channel } from '../domain/models/channel';
import type { User } from '../domain/models/user';
import type { ChatMessage } from '../domain/models/message';
import { type AudioSettings, DEFAULT_AUDIO_SETTINGS } from '../domain/models/audio-settings';

const INITIAL_USER: User = {
  id: 'usr_me',
  username: 'gamer_pro',
  displayName: 'Gamer Pro',
  avatarUrl: 'https://api.dicebear.com/7.x/bottts/svg?seed=gamer_pro',
  status: 'online',
  isMuted: false,
  isDeafened: false,
  isSpeaking: false,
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

class AppStateManager {
  currentUser = $state<User>(INITIAL_USER);
  servers = $state<Server[]>(INITIAL_SERVERS);
  activeServerId = $state<string>('srv_1');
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
  pingMs = $state<number>(14);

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

  openSettings(): void {
    this.isSettingsOpen = true;
  }

  closeSettings(): void {
    this.isSettingsOpen = false;
  }

  updateAudioSettings(settings: Partial<AudioSettings>): void {
    this.audioSettings = {
      ...this.audioSettings,
      ...settings,
    };
  }
}

export const appState = new AppStateManager();
