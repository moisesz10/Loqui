import type { Channel } from './channel';
import type { User } from './user';

export interface Server {
  readonly id: string;
  readonly name: string;
  readonly iconInitials: string;
  readonly iconUrl?: string;
  readonly ownerId?: string;
  readonly channels: Channel[];
  readonly members: User[];
}
