export type UserStatus = 'online' | 'idle' | 'dnd' | 'offline' | 'invisible';

export type UserRole = 'founder' | 'admin' | 'moderator' | 'user';

export type SocialPlatform =
  | 'steam'
  | 'riot'
  | 'twitch'
  | 'youtube'
  | 'kick'
  | 'twitter'
  | 'instagram'
  | 'github'
  | 'custom';

export interface ProfileLink {
  readonly id: string;
  readonly platform: SocialPlatform;
  readonly label: string;
  readonly url: string;
}

export type SpeedTier = 'none' | 'speed' | 'speed_pro';

export interface User {
  readonly id: string;
  readonly username: string;
  readonly displayName: string;
  readonly email?: string;
  readonly avatarUrl: string;
  readonly status: UserStatus;
  readonly role?: UserRole;
  readonly serverRole?: 'owner' | 'moderator' | 'member';
  readonly createdAt?: string | null;
  readonly isAdmin?: boolean;
  readonly isBot?: boolean;
  readonly botTag?: string;
  readonly customStatus?: string;
  readonly bio?: string;
  readonly bannerColor?: string;
  readonly displayNameStyle?: string;
  readonly orbs?: number;
  readonly zip?: number;
  readonly isMuted?: boolean;
  readonly isDeafened?: boolean;
  readonly isSpeaking?: boolean;
  readonly isSpeedSubscriber?: boolean;
  readonly speedTier?: SpeedTier;
  readonly profileLinks?: ProfileLink[];
  readonly gamesLiked?: string[];
  readonly badges?: string[];
}
