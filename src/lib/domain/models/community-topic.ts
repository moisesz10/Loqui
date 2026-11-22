import type { User } from './user';

export type CommunityTopicCategory = 'sugestao' | 'ideia' | 'feedback' | 'duvida';

export interface CommunityTopicReply {
  readonly id: string;
  readonly author: User;
  readonly content: string;
  readonly createdAt: string;
}

export interface CommunityTopic {
  readonly id: string;
  readonly channelId: string;
  readonly title: string;
  readonly content: string;
  readonly category: CommunityTopicCategory;
  readonly author: User;
  readonly createdAt: string;
  readonly upvotes: string[];
  readonly replies: CommunityTopicReply[];
  readonly pinned?: boolean;
}
