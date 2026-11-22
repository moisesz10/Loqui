import type { User } from './user';
import type { BotMessageEmbed } from './bot';

export interface ChatMessage {
  readonly id: string;
  readonly channelId: string;
  readonly author: User;
  readonly content: string;
  readonly createdAt: Date;
  readonly embed?: BotMessageEmbed;
}
