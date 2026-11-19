import type { User } from './user';

export type ChannelType = 'text' | 'voice';

export interface Channel {
  readonly id: string;
  readonly name: string;
  readonly type: ChannelType;
  readonly topic?: string;
  readonly connectedUsers?: User[];
}
