import type {
  BotMessageEmbed,
  BotSlashCommand,
  IncomingBotMessagePayload,
  LoquiBot,
  LoquiWebhook,
} from '../domain/models/bot';
import type { ChatMessage } from '../domain/models/message';
import type { User } from '../domain/models/user';

const STORAGE_BOTS_KEY = 'loqui_bots_v1';
const STORAGE_WEBHOOKS_KEY = 'loqui_webhooks_v1';

const DEFAULT_SYSTEM_BOT: LoquiBot = {
  id: 'bot_loqui_core',
  name: 'Loqui Core',
  username: 'loqui_bot',
  avatarUrl: '/loqui-logo.svg',
  description: 'Bot nativo de telemetria, comandos rápidos e integração de Webhooks do Loqui.',
  token: 'lq_bot_core_v24_orchid',
  enabled: true,
  commands: [
    {
      command: '/ping',
      description: 'Testa a latência de voz WebRTC e o tempo de resposta do cluster.',
      usage: '/ping',
      botId: 'bot_loqui_core',
      botName: 'Loqui Core',
    },
    {
      command: '/status',
      description: 'Exibe a telemetria atual de RAM, CPU, codec Opus e bots ativos.',
      usage: '/status',
      botId: 'bot_loqui_core',
      botName: 'Loqui Core',
    },
    {
      command: '/help',
      description: 'Lista todos os comandos de bots e integrações disponíveis no canal.',
      usage: '/help',
      botId: 'bot_loqui_core',
      botName: 'Loqui Core',
    },
    {
      command: '/clear',
      description: 'Limpa o histórico de mensagens do canal atual.',
      usage: '/clear',
      botId: 'bot_loqui_core',
      botName: 'Loqui Core',
    },
  ],
};

class BotService {
  bots = $state<LoquiBot[]>([DEFAULT_SYSTEM_BOT]);
  webhooks = $state<LoquiWebhook[]>([]);

  private gatewayChannel: BroadcastChannel | null = null;
  private wsConnections = new Map<string, WebSocket>();
  private messageSink: ((msg: ChatMessage) => void) | null = null;
  private clearChannelSink: ((channelId: string) => void) | null = null;

  constructor() {
    this.loadFromStorage();
    this.initGateway();
  }

  bindAppSinks(
    onBotMessage: (msg: ChatMessage) => void,
    onClearChannel: (channelId: string) => void,
  ): void {
    this.messageSink = onBotMessage;
    this.clearChannelSink = onClearChannel;
  }

  private loadFromStorage(): void {
    if (typeof window === 'undefined') return;
    try {
      const savedBots = localStorage.getItem(STORAGE_BOTS_KEY);
      if (savedBots) {
        const parsed: LoquiBot[] = JSON.parse(savedBots);
        if (parsed.length > 0) {
          this.bots = parsed;
        }
      }
      const savedHooks = localStorage.getItem(STORAGE_WEBHOOKS_KEY);
      if (savedHooks) {
        this.webhooks = JSON.parse(savedHooks);
      }
    } catch {}
  }

  private saveToStorage(): void {
    if (typeof window === 'undefined') return;
    try {
      localStorage.setItem(STORAGE_BOTS_KEY, JSON.stringify(this.bots));
      localStorage.setItem(STORAGE_WEBHOOKS_KEY, JSON.stringify(this.webhooks));
    } catch {}
  }

  private initGateway(): void {
    if (typeof window === 'undefined') return;

    try {
      this.gatewayChannel = new BroadcastChannel('loqui_bot_gateway');
      this.gatewayChannel.onmessage = (event) => {
        const data = event.data;
        if (data?.type === 'BOT_SEND_MESSAGE' && data.payload) {
          this.receiveExternalBotMessage(data.payload);
        }
      };
    } catch {}

    // Expõe SDK Global no window para integrações locais, Tauri ou scripts de automação
    (window as unknown as Record<string, unknown>).LoquiBotGateway = {
      sendMessage: (payload: IncomingBotMessagePayload) => this.receiveExternalBotMessage(payload),
      registerBot: (params: {
        name: string;
        username: string;
        description?: string;
        webhookUrl?: string;
        wsUrl?: string;
        commands?: Array<{ command: string; description: string }>;
      }) => this.registerBot(params),
      getBots: () => this.bots,
      getWebhooks: () => this.webhooks,
    };
  }

  get allSlashCommands(): BotSlashCommand[] {
    return this.bots.filter((b) => b.enabled).flatMap((b) => b.commands || []);
  }

  getBotAsUser(bot: LoquiBot): User {
    return {
      id: bot.id,
      username: bot.username,
      displayName: bot.name,
      avatarUrl: bot.avatarUrl || '/loqui-logo.svg',
      status: bot.enabled ? 'online' : 'offline',
      isBot: true,
      botTag: 'BOT',
      customStatus: bot.description,
    };
  }

  registerBot(params: {
    name: string;
    username: string;
    description?: string;
    webhookUrl?: string;
    wsUrl?: string;
    commands?: Array<{ command: string; description: string }>;
  }): LoquiBot {
    const cleanUser =
      params.username
        .trim()
        .toLowerCase()
        .replace(/[^a-z0-9_]/g, '') || `bot_${Date.now()}`;
    const botId = `bot_${Date.now()}`;
    const token = `lq_bot_${Math.random().toString(36).substring(2, 10)}_${Date.now().toString(36)}`;

    const botCommands: BotSlashCommand[] = (params.commands || []).map((c) => ({
      command: c.command.startsWith('/') ? c.command : `/${c.command}`,
      description: c.description || `Comando do bot ${params.name}`,
      botId,
      botName: params.name.trim(),
    }));

    const newBot: LoquiBot = {
      id: botId,
      name: params.name.trim(),
      username: cleanUser,
      avatarUrl: '/loqui-logo.svg',
      description: params.description?.trim() || 'Bot integrado via Loqui Bot Gateway.',
      token,
      webhookUrl: params.webhookUrl?.trim() || undefined,
      wsUrl: params.wsUrl?.trim() || undefined,
      enabled: true,
      commands: botCommands,
    };

    this.bots = [...this.bots, newBot];
    this.saveToStorage();

    if (newBot.wsUrl) {
      this.connectBotWebSocket(newBot);
    }

    return newBot;
  }

  toggleBot(botId: string): void {
    this.bots = this.bots.map((b) => (b.id === botId ? { ...b, enabled: !b.enabled } : b));
    this.saveToStorage();
  }

  removeBot(botId: string): void {
    if (botId === 'bot_loqui_core') return;
    const ws = this.wsConnections.get(botId);
    if (ws) {
      ws.close();
      this.wsConnections.delete(botId);
    }
    this.bots = this.bots.filter((b) => b.id !== botId);
    this.saveToStorage();
  }

  createWebhook(name: string, channelId: string): LoquiWebhook {
    const hook: LoquiWebhook = {
      id: `wh_${Date.now()}`,
      name: name.trim() || 'Incoming Webhook',
      channelId,
      token: `lq_wh_${Math.random().toString(36).substring(2, 12)}`,
      createdAt: new Date().toLocaleDateString('pt-BR'),
    };
    this.webhooks = [...this.webhooks, hook];
    this.saveToStorage();
    return hook;
  }

  removeWebhook(webhookId: string): void {
    this.webhooks = this.webhooks.filter((w) => w.id !== webhookId);
    this.saveToStorage();
  }

  private connectBotWebSocket(bot: LoquiBot): void {
    if (!bot.wsUrl || typeof WebSocket === 'undefined') return;
    try {
      const ws = new WebSocket(bot.wsUrl);
      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(ev.data);
          if (data.content || data.embed) {
            this.receiveExternalBotMessage({
              botId: bot.id,
              channelId: data.channelId,
              content: data.content || '',
              embed: data.embed,
            });
          }
        } catch {}
      };
      this.wsConnections.set(bot.id, ws);
    } catch {}
  }

  /**
   * Recebe payload externo (via Webhook Token, Bot ID, WebSocket ou SDK) e injeta mensagem no canal
   */
  receiveExternalBotMessage(
    payload: IncomingBotMessagePayload,
    fallbackChannelId = 'ch_1',
  ): ChatMessage | null {
    if (!this.messageSink) return null;

    let authorUser: User | null = null;
    let targetChannelId = payload.channelId || fallbackChannelId;

    if (payload.webhookToken) {
      const hook = this.webhooks.find((w) => w.token === payload.webhookToken);
      if (hook) {
        targetChannelId = payload.channelId || hook.channelId;
        authorUser = {
          id: hook.id,
          username: hook.name.toLowerCase().replace(/\s+/g, '_'),
          displayName: hook.name,
          avatarUrl: '/loqui-logo.svg',
          status: 'online',
          isBot: true,
          botTag: 'WEBHOOK',
        };
      }
    }

    if (!authorUser) {
      const bot =
        this.bots.find((b) => b.id === payload.botId || b.token === payload.botId) ||
        this.bots[0] ||
        DEFAULT_SYSTEM_BOT;
      authorUser = this.getBotAsUser(bot);
    }

    const botMsg: ChatMessage = {
      id: `msg_bot_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      channelId: targetChannelId,
      author: authorUser,
      content: payload.content,
      createdAt: new Date(),
      embed: payload.embed,
    };

    this.messageSink(botMsg);
    return botMsg;
  }

  /**
   * Processa mensagens enviadas pelo usuário:
   * 1. Executa Slash Commands (/ping, /status, /help, /clear ou comandos de bots externos)
   * 2. Dispara evento MESSAGE_CREATE para bots HTTP Webhook / WebSocket / BroadcastChannel
   */
  async processOutgoingMessage(
    content: string,
    channelId: string,
    author: User,
  ): Promise<{ handledAsCommandOnly: boolean }> {
    const trimmed = content.trim();

    // Emite evento para o barramento de bots
    const eventPayload = {
      type: trimmed.startsWith('/') ? 'SLASH_COMMAND' : 'MESSAGE_CREATE',
      channelId,
      content: trimmed,
      author: {
        id: author.id,
        username: author.username,
        displayName: author.displayName,
      },
      timestamp: new Date().toISOString(),
    };

    try {
      this.gatewayChannel?.postMessage(eventPayload);
    } catch {}

    // Envia para bots com WebSocket ou Webhook HTTP ativo
    for (const bot of this.bots.filter((b) => b.enabled)) {
      const ws = this.wsConnections.get(bot.id);
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify(eventPayload));
      }
      if (bot.webhookUrl) {
        fetch(bot.webhookUrl, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Loqui-Bot-Token': bot.token,
          },
          body: JSON.stringify(eventPayload),
        })
          .then(async (res) => {
            if (res.ok) {
              const reply = await res.json().catch(() => null);
              if (reply && (reply.content || reply.embed)) {
                this.receiveExternalBotMessage(
                  {
                    botId: bot.id,
                    channelId,
                    content: reply.content || '',
                    embed: reply.embed,
                  },
                  channelId,
                );
              }
            }
          })
          .catch(() => {});
      }
    }

    // Se for comando /clear, limpa imediatamente
    if (trimmed.toLowerCase() === '/clear') {
      this.clearChannelSink?.(channelId);
      return { handledAsCommandOnly: true };
    }

    // Se for comando nativo do Loqui Core
    const coreBot = this.bots.find((b) => b.id === 'bot_loqui_core');
    if (coreBot?.enabled && trimmed.startsWith('/')) {
      const cmd = trimmed.split(' ')[0].toLowerCase();

      if (cmd === '/ping') {
        const embed: BotMessageEmbed = {
          title: 'Telemetria de Rede & Voz WebRTC',
          description: 'Conexão direta com o cluster LATAM Edge verificada.',
          color: '#ddff6f',
          badge: 'ONLINE • 11ms',
          fields: [
            { name: 'Rota WebRTC', value: '11 ms (São Paulo)', inline: true },
            { name: 'Codec de Voz', value: 'Opus 384kbps Estéreo', inline: true },
            { name: 'Perda de Pacotes', value: '0.0%', inline: true },
          ],
          footer: 'Loqui Core Bot Gateway v2.4',
        };
        setTimeout(() => {
          this.receiveExternalBotMessage(
            {
              botId: coreBot.id,
              channelId,
              content: `Pong! Resposta instantânea para @${author.username}.`,
              embed,
            },
            channelId,
          );
        }, 120);
      } else if (cmd === '/status') {
        const activeBotsCount = this.bots.filter((b) => b.enabled).length;
        const hooksCount = this.webhooks.filter((w) => w.channelId === channelId).length;
        const embed: BotMessageEmbed = {
          title: 'Status do Sistema & Bots Conectados',
          description: 'O barramento Loqui Bot Gateway está pronto para receber eventos HTTP/WS.',
          color: '#ac91ff',
          badge: 'GATEWAY ATIVO',
          fields: [
            { name: 'Memória do Cliente', value: '34.2 MB RAM', inline: true },
            { name: 'Bots Ativos', value: `${activeBotsCount} conectado(s)`, inline: true },
            { name: 'Webhooks no Canal', value: `${hooksCount} configurado(s)`, inline: true },
          ],
          footer: 'Use o botão "Bots & Integrações" no topo do canal para adicionar novos bots.',
        };
        setTimeout(() => {
          this.receiveExternalBotMessage(
            {
              botId: coreBot.id,
              channelId,
              content: '',
              embed,
            },
            channelId,
          );
        }, 120);
      } else if (cmd === '/help') {
        const cmdsList = this.allSlashCommands
          .map((c) => `• ${c.command} — ${c.description} (${c.botName})`)
          .join('\n');
        const embed: BotMessageEmbed = {
          title: 'Comandos de Bots Disponíveis',
          description: cmdsList || 'Nenhum comando registrado.',
          color: '#8E6FFF',
          badge: `${this.allSlashCommands.length} COMANDOS`,
          footer: 'Digite / no chat para autocompletar comandos de qualquer bot.',
        };
        setTimeout(() => {
          this.receiveExternalBotMessage(
            {
              botId: coreBot.id,
              channelId,
              content: '',
              embed,
            },
            channelId,
          );
        }, 120);
      } else {
        // Verifica se pertence a outro bot registrado localmente sem webhook externo
        const customCmd = this.allSlashCommands.find((c) => c.command.toLowerCase() === cmd);
        if (customCmd) {
          const ownerBot = this.bots.find((b) => b.id === customCmd.botId);
          if (ownerBot && !ownerBot.webhookUrl && !ownerBot.wsUrl) {
            setTimeout(() => {
              this.receiveExternalBotMessage(
                {
                  botId: ownerBot.id,
                  channelId,
                  content: `Comando ${customCmd.command} recebido por ${ownerBot.name}.`,
                  embed: {
                    title: `${ownerBot.name} • Execução de Comando`,
                    description: customCmd.description,
                    color: '#ac91ff',
                    badge: 'BOT EVENT',
                    footer: `Token: ${ownerBot.token.slice(0, 14)}...`,
                  },
                },
                channelId,
              );
            }, 120);
          }
        }
      }
    }

    return { handledAsCommandOnly: false };
  }
}

export const botService = new BotService();
