export interface BotEmbedField {
  readonly name: string;
  readonly value: string;
  readonly inline?: boolean;
}

export interface BotMessageEmbed {
  readonly title?: string;
  readonly description?: string;
  readonly color?: string;
  readonly fields?: BotEmbedField[];
  readonly footer?: string;
  readonly badge?: string;
}

export interface BotSlashCommand {
  readonly command: string; // Ex: "/ping"
  readonly description: string;
  readonly usage?: string;
  readonly botId: string;
  readonly botName: string;
}

export interface LoquiBot {
  readonly id: string;
  readonly name: string;
  readonly username: string;
  readonly avatarUrl: string;
  readonly description: string;
  readonly token: string;
  readonly webhookUrl?: string;
  readonly wsUrl?: string;
  readonly enabled: boolean;
  readonly commands: BotSlashCommand[];
}

export interface LoquiWebhook {
  readonly id: string;
  readonly name: string;
  readonly channelId: string;
  readonly token: string;
  readonly createdAt: string;
}

export interface IncomingBotMessagePayload {
  readonly botId?: string;
  readonly webhookToken?: string;
  readonly channelId?: string;
  readonly content: string;
  readonly embed?: BotMessageEmbed;
}
