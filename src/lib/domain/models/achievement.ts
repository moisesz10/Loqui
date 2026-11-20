export type AchievementCategory = 'social' | 'games' | 'voice' | 'messages' | 'servers';

export type AchievementTier = 'bronze' | 'silver' | 'gold' | 'emerald';

export interface Achievement {
  id: string;
  category: AchievementCategory;
  title: string;
  description: string;
  icon: string;
  tier: AchievementTier;
  rewardZip: number;
  targetValue: number;
  currentValue: number;
  unlocked: boolean;
  unlockedAt?: string;
  claimed?: boolean;
}

export interface PlayerStats {
  friendsCount: number;
  gamesCount: number;
  voiceMinutes: number;
  messagesSent: number;
  serversJoined: number;
}
