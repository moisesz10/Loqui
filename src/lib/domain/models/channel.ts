import type { User } from './user';

export type ChannelType = 'text' | 'voice';

export interface Channel {
  id: string;
  name: string;
  type: ChannelType;
  topic?: string;
  slowmode?: string;
  contentVisibility?: 'default' | 'spoiler' | 'age-restricted';
  hideAfterInactivity?: string;
  connectedUsers?: User[];
}
