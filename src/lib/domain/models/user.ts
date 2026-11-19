export type UserStatus = 'online' | 'idle' | 'dnd' | 'offline';

export type SocialPlatform =
  'steam' | 'twitch' | 'youtube' | 'kick' | 'twitter' | 'instagram' | 'github' | 'custom';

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
  readonly avatarUrl: string;
  readonly status: UserStatus;
  readonly isMuted: boolean;
  readonly isDeafened: boolean;
  readonly isSpeaking: boolean;
  readonly isSpeedSubscriber?: boolean;
  readonly speedTier?: SpeedTier;
  readonly profileLinks?: ProfileLink[];
}
