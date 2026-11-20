import type { Achievement, AchievementCategory, PlayerStats } from '../domain/models/achievement';
import { appState } from './app-state.svelte';

class AchievementService {
  // Estatísticas atuais do jogador
  stats = $state<PlayerStats>({
    friendsCount: 3,
    gamesCount: 4,
    voiceMinutes: 45,
    messagesSent: 18,
    serversJoined: 3,
  });

  // Notificação ativa (Toast)
  activeToast = $state<{
    achievement: Achievement;
    id: string;
  } | null>(null);

  private toastTimeout: ReturnType<typeof setTimeout> | null = null;

  // Catálogo mestre de conquistas
  achievements = $state<Achievement[]>([
    // === SOCIAL & AMIGOS ===
    {
      id: 'soc_first_friend',
      category: 'social',
      title: 'Primeira Conexão',
      description: 'Adicione o seu primeiro amigo no Loqui.',
      icon: '🤝',
      tier: 'bronze',
      rewardZip: 25,
      targetValue: 1,
      currentValue: 3,
      unlocked: true,
      unlockedAt: '2026-11-19T10:00:00.000Z',
      claimed: true,
    },
    {
      id: 'soc_squad_party',
      category: 'social',
      title: 'Montando a Party',
      description: 'Tenha 5 amigos salvos na sua lista de contatos.',
      icon: '👥',
      tier: 'silver',
      rewardZip: 100,
      targetValue: 5,
      currentValue: 3,
      unlocked: false,
    },
    {
      id: 'soc_squad_leader',
      category: 'social',
      title: 'Líder de Esquadrão',
      description: 'Alcance a marca de 20 contatos na sua rede gamer.',
      icon: '👑',
      tier: 'gold',
      rewardZip: 300,
      targetValue: 20,
      currentValue: 3,
      unlocked: false,
    },
    {
      id: 'soc_social_legend',
      category: 'social',
      title: 'Lenda Social',
      description: 'Construa uma guilda de 50 contatos salvos.',
      icon: '💎',
      tier: 'emerald',
      rewardZip: 600,
      targetValue: 50,
      currentValue: 3,
      unlocked: false,
    },

    // === JOGOS & COLEÇÃO ===
    {
      id: 'game_first_game',
      category: 'games',
      title: 'Iniciando o Loadout',
      description: 'Adicione o primeiro jogo à sua coleção no perfil.',
      icon: '🎮',
      tier: 'bronze',
      rewardZip: 30,
      targetValue: 1,
      currentValue: 4,
      unlocked: true,
      unlockedAt: '2026-11-19T12:00:00.000Z',
      claimed: true,
    },
    {
      id: 'game_collection_5',
      category: 'games',
      title: 'Biblioteca Gamer',
      description: 'Tenha 5 títulos adicionados à sua Game Collection.',
      icon: '🕹️',
      tier: 'silver',
      rewardZip: 150,
      targetValue: 5,
      currentValue: 4,
      unlocked: false,
    },
    {
      id: 'game_hardcore_15',
      category: 'games',
      title: 'Colecionador Hardcore',
      description: 'Adicione 15 jogos à sua biblioteca de favoritos.',
      icon: '⚔️',
      tier: 'gold',
      rewardZip: 400,
      targetValue: 15,
      currentValue: 4,
      unlocked: false,
    },
    {
      id: 'game_master_30',
      category: 'games',
      title: 'Mestre dos Games',
      description: 'Complete 30 jogos registrados na sua coleção gamer.',
      icon: '🏆',
      tier: 'emerald',
      rewardZip: 800,
      targetValue: 30,
      currentValue: 4,
      unlocked: false,
    },

    // === TEMPO EM VOZ & HORAS ONLINE ===
    {
      id: 'voice_first_drop',
      category: 'voice',
      title: 'Alô, Testando!',
      description: 'Passe pelo menos 10 minutos conectado em uma Arena de Voz.',
      icon: '🎙️',
      tier: 'bronze',
      rewardZip: 20,
      targetValue: 10,
      currentValue: 45,
      unlocked: true,
      unlockedAt: '2026-11-19T14:30:00.000Z',
      claimed: true,
    },
    {
      id: 'voice_resident_call',
      category: 'voice',
      title: 'Residente da Call',
      description: 'Acumule 5 horas (300 minutos) de conversa em salas de voz.',
      icon: '🎧',
      tier: 'silver',
      rewardZip: 150,
      targetValue: 300,
      currentValue: 45,
      unlocked: false,
    },
    {
      id: 'voice_arena_veteran',
      category: 'voice',
      title: 'Veterano da Arena',
      description: 'Acumule 25 horas (1.500 minutos) em chamadas pelo Loqui.',
      icon: '⚡',
      tier: 'gold',
      rewardZip: 450,
      targetValue: 1500,
      currentValue: 45,
      unlocked: false,
    },
    {
      id: 'voice_immortal_sound',
      category: 'voice',
      title: 'Voz Imortal',
      description: 'Alcance a marca lendária de 100 horas em Arenas de Voz.',
      icon: '🌟',
      tier: 'emerald',
      rewardZip: 1000,
      targetValue: 6000,
      currentValue: 45,
      unlocked: false,
    },

    // === MENSAGENS TROCADAS ===
    {
      id: 'msg_first_words',
      category: 'messages',
      title: 'Primeiras Palavras',
      description: 'Envie 10 mensagens em qualquer canal de texto.',
      icon: '💬',
      tier: 'bronze',
      rewardZip: 20,
      targetValue: 10,
      currentValue: 18,
      unlocked: true,
      unlockedAt: '2026-11-19T15:00:00.000Z',
      claimed: true,
    },
    {
      id: 'msg_active_chatter',
      category: 'messages',
      title: 'Membro Ativo',
      description: 'Envie 100 mensagens compartilhando táticas e papo gamer.',
      icon: '⌨️',
      tier: 'silver',
      rewardZip: 100,
      targetValue: 100,
      currentValue: 18,
      unlocked: false,
    },
    {
      id: 'msg_fast_typist',
      category: 'messages',
      title: 'Digitador Veloz',
      description: 'Troque 500 mensagens através dos servidores do Loqui.',
      icon: '🔥',
      tier: 'gold',
      rewardZip: 250,
      targetValue: 500,
      currentValue: 18,
      unlocked: false,
    },
    {
      id: 'msg_chat_legend',
      category: 'messages',
      title: 'Lenda do Bate-Papo',
      description: 'Envie 2.000 mensagens e domine os canais de texto.',
      icon: '💫',
      tier: 'emerald',
      rewardZip: 700,
      targetValue: 2000,
      currentValue: 18,
      unlocked: false,
    },

    // === SERVIDORES ===
    {
      id: 'srv_first_hub',
      category: 'servers',
      title: 'Primeiro Hub',
      description: 'Participe do seu primeiro servidor de comunidade.',
      icon: '🧭',
      tier: 'bronze',
      rewardZip: 25,
      targetValue: 1,
      currentValue: 3,
      unlocked: true,
      unlockedAt: '2026-11-19T09:00:00.000Z',
      claimed: true,
    },
    {
      id: 'srv_community_explorer',
      category: 'servers',
      title: 'Explorador de Comunidades',
      description: 'Esteja presente em 5 servidores diferentes ao mesmo tempo.',
      icon: '🌍',
      tier: 'silver',
      rewardZip: 120,
      targetValue: 5,
      currentValue: 3,
      unlocked: false,
    },
    {
      id: 'srv_global_citizen',
      category: 'servers',
      title: 'Cidadão Global',
      description: 'Expanda seus horizontes participando de 10 servidores.',
      icon: '🛰️',
      tier: 'gold',
      rewardZip: 350,
      targetValue: 10,
      currentValue: 3,
      unlocked: false,
    },
    {
      id: 'srv_loqui_ambassador',
      category: 'servers',
      title: 'Embaixador Loqui',
      description: 'Faça parte de 20 comunidades ativas no Loqui.',
      icon: '🚀',
      tier: 'emerald',
      rewardZip: 750,
      targetValue: 20,
      currentValue: 3,
      unlocked: false,
    },
  ]);

  constructor() {
    this.loadFromStorage();
  }

  private loadFromStorage() {
    if (typeof localStorage === 'undefined') return;
    try {
      const savedStats = localStorage.getItem('loqui_player_stats');
      if (savedStats) {
        this.stats = { ...this.stats, ...JSON.parse(savedStats) };
      }
      const savedAch = localStorage.getItem('loqui_achievements');
      if (savedAch) {
        const parsed: Record<string, Partial<Achievement>> = JSON.parse(savedAch);
        for (const ach of this.achievements) {
          if (parsed[ach.id]) {
            ach.unlocked = parsed[ach.id].unlocked ?? ach.unlocked;
            ach.claimed = parsed[ach.id].claimed ?? ach.claimed;
            ach.currentValue = parsed[ach.id].currentValue ?? ach.currentValue;
            ach.unlockedAt = parsed[ach.id].unlockedAt ?? ach.unlockedAt;
          }
        }
      }
    } catch {
      // Ignora erro de storage local
    }
  }

  private saveToStorage() {
    if (typeof localStorage === 'undefined') return;
    try {
      localStorage.setItem('loqui_player_stats', JSON.stringify(this.stats));
      const achMap: Record<string, any> = {};
      for (const ach of this.achievements) {
        achMap[ach.id] = {
          unlocked: ach.unlocked,
          claimed: ach.claimed,
          currentValue: ach.currentValue,
          unlockedAt: ach.unlockedAt,
        };
      }
      localStorage.setItem('loqui_achievements', JSON.stringify(achMap));
    } catch {
      // Ignora erro de storage local
    }
  }

  // Desbloqueia conquista e toca áudio/toast
  private unlock(achievement: Achievement) {
    if (achievement.unlocked) return;

    achievement.unlocked = true;
    achievement.unlockedAt = new Date().toISOString();
    achievement.currentValue = achievement.targetValue;

    // Concede o saldo de Zips imediatamente
    if (appState.currentUser.zip !== undefined) {
      appState.updateProfile({
        zip: (appState.currentUser.zip || 0) + achievement.rewardZip,
      });
    }

    // Exibe Toast na tela
    this.showToast(achievement);

    // Toca efeito sonoro sintetizado em tempo real (sem dependência de assets externos)
    this.playAchievementChime();

    this.saveToStorage();
  }

  // Notificação visual estilo HUD gamer
  showToast(achievement: Achievement) {
    if (this.toastTimeout) {
      clearTimeout(this.toastTimeout);
    }
    this.activeToast = {
      achievement,
      id: `toast_${Date.now()}`,
    };
    this.toastTimeout = setTimeout(() => {
      this.activeToast = null;
    }, 6000);
  }

  dismissToast() {
    if (this.toastTimeout) clearTimeout(this.toastTimeout);
    this.activeToast = null;
  }

  // Som sintetizado Web Audio: Acorde triunfante em dó maior (C5 -> E5 -> G5 -> C6)
  private playAchievementChime() {
    if (typeof window === 'undefined') return;
    try {
      const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();

      const notes = [523.25, 659.25, 783.99, 1046.5]; // C5, E5, G5, C6
      const startTime = ctx.currentTime;

      notes.forEach((freq, index) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();

        osc.type = 'triangle';
        osc.frequency.setValueAtTime(freq, startTime + index * 0.08);

        gain.gain.setValueAtTime(0, startTime + index * 0.08);
        gain.gain.linearRampToValueAtTime(0.2, startTime + index * 0.08 + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.001, startTime + index * 0.08 + 0.5);

        osc.connect(gain);
        gain.connect(ctx.destination);

        osc.start(startTime + index * 0.08);
        osc.stop(startTime + index * 0.08 + 0.55);
      });
    } catch {
      // AudioContext bloqueado pelo navegador até interação
    }
  }

  // === RASTREADORES PÚBLICOS ===

  trackMessageSent() {
    this.stats.messagesSent += 1;
    for (const ach of this.achievements.filter((a) => a.category === 'messages')) {
      ach.currentValue = this.stats.messagesSent;
      if (!ach.unlocked && ach.currentValue >= ach.targetValue) {
        this.unlock(ach);
      }
    }
    this.saveToStorage();
  }

  trackFriendAdded(delta = 1) {
    this.stats.friendsCount += delta;
    for (const ach of this.achievements.filter((a) => a.category === 'social')) {
      ach.currentValue = this.stats.friendsCount;
      if (!ach.unlocked && ach.currentValue >= ach.targetValue) {
        this.unlock(ach);
      }
    }
    this.saveToStorage();
  }

  trackGameAdded(delta = 1) {
    this.stats.gamesCount += delta;
    for (const ach of this.achievements.filter((a) => a.category === 'games')) {
      ach.currentValue = this.stats.gamesCount;
      if (!ach.unlocked && ach.currentValue >= ach.targetValue) {
        this.unlock(ach);
      }
    }
    this.saveToStorage();
  }

  trackServerJoined(delta = 1) {
    this.stats.serversJoined += delta;
    for (const ach of this.achievements.filter((a) => a.category === 'servers')) {
      ach.currentValue = this.stats.serversJoined;
      if (!ach.unlocked && ach.currentValue >= ach.targetValue) {
        this.unlock(ach);
      }
    }
    this.saveToStorage();
  }

  trackVoiceMinutes(minutes = 1) {
    this.stats.voiceMinutes += minutes;
    for (const ach of this.achievements.filter((a) => a.category === 'voice')) {
      ach.currentValue = this.stats.voiceMinutes;
      if (!ach.unlocked && ach.currentValue >= ach.targetValue) {
        this.unlock(ach);
      }
    }
    this.saveToStorage();
  }

  // Resgate manual caso o usuário queira clicar no card
  claimReward(achId: string) {
    const ach = this.achievements.find((a) => a.id === achId);
    if (!ach || ach.claimed || !ach.unlocked) return;
    ach.claimed = true;
    this.saveToStorage();
  }

  // Estatísticas calculadas
  get totalUnlocked(): number {
    return this.achievements.filter((a) => a.unlocked).length;
  }

  get totalAchievements(): number {
    return this.achievements.length;
  }

  get totalZipEarned(): number {
    return this.achievements
      .filter((a) => a.unlocked)
      .reduce((sum, a) => sum + a.rewardZip, 0);
  }

  get progressPercentage(): number {
    if (this.totalAchievements === 0) return 0;
    return Math.round((this.totalUnlocked / this.totalAchievements) * 100);
  }
}

export const achievementService = new AchievementService();
