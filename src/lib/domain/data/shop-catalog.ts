// Catálogo e dados oficiais da Loja Loqui (Loqui Marketplace)
// 100% focado no ecossistema Loqui: Molduras, Efeitos de Perfil, Soundpacks e Resgate por Zip

export interface ShopItem {
  id: string;
  title: string;
  subtitle?: string;
  description: string;
  priceBrl?: number;
  priceZip?: number;
  discountPercent?: number;
  type: 'bundle' | 'avatar-frame' | 'profile-effect' | 'soundpack' | 'badge';
  category: 'featured' | 'speed' | 'studio' | 'esports' | 'soundpacks' | 'zip' | 'void';
  badgeLabel?: string;
  iconEmoji: string;
  colorAccent: string;
  previewGradient?: string;
  isSpeedExclusive?: boolean;
}

// 1. COLEÇÕES EM DESTAQUE (FEATURED BUNDLES)
export const LOQUI_FEATURED_BUNDLES: ShopItem[] = [
  {
    id: 'bundle_speed_cyber',
    title: 'Pacote Loqui Speed Cyberpunk',
    subtitle: 'Edição Especial 4 Peças',
    description:
      'Inclui a Moldura Speed Emerald Ring, Efeito de Perfil High-Voltage Lightning, Badge Cyberpunk e Nome Animado.',
    priceBrl: 34.9,
    priceZip: 4800,
    discountPercent: 35,
    type: 'bundle',
    category: 'featured',
    badgeLabel: 'DESTAQUE',
    iconEmoji: '⚡',
    colorAccent: '#10b981',
    previewGradient: 'linear-gradient(135deg, #064e3b 0%, #022c22 100%)',
  },
  {
    id: 'bundle_studio_hifi',
    title: 'Pacote Studio Hi-Fi Master',
    subtitle: 'Edição Especial 3 Peças',
    description:
      'Efeito de Equalizador de Áudio Reativo, Moldura Opus 384k e Soundpack Exclusivo de Frequência Sonora.',
    priceBrl: 29.9,
    priceZip: 4200,
    discountPercent: 25,
    type: 'bundle',
    category: 'featured',
    badgeLabel: 'ÁUDIO HD',
    iconEmoji: '🎧',
    colorAccent: '#38bdf8',
    previewGradient: 'linear-gradient(135deg, #0c4a6e 0%, #082f49 100%)',
  },
  {
    id: 'bundle_esports_pro',
    title: 'Pacote Global Elite Esports',
    subtitle: 'Edição Campeão 3 Peças',
    description:
      'Moldura Ouro 24K Global, Efeito de Faíscas de Arena Competitiva e Badge Verified Pro Gamer.',
    priceBrl: 32.9,
    priceZip: 4500,
    discountPercent: 30,
    type: 'bundle',
    category: 'featured',
    badgeLabel: 'ESPORTS',
    iconEmoji: '🏆',
    colorAccent: '#eab308',
    previewGradient: 'linear-gradient(135deg, #713f12 0%, #451a03 100%)',
  },
  {
    id: 'bundle_void_celestial',
    title: 'Pacote Singularity Void',
    subtitle: 'Edição Cósmica 4 Peças',
    description:
      'Moldura Singularidade Cósmica, Efeito Aurora Boreal Holográfica e Badge Viajante do Vazio.',
    priceBrl: 36.9,
    priceZip: 5200,
    discountPercent: 20,
    type: 'bundle',
    category: 'featured',
    badgeLabel: 'HOLOGRÁFICO',
    iconEmoji: '🌌',
    colorAccent: '#a855f7',
    previewGradient: 'linear-gradient(135deg, #581c87 0%, #3b0764 100%)',
  },
];

// 2. MOLDURAS DE AVATAR (AVATAR FRAMES)
export const LOQUI_AVATAR_FRAMES: ShopItem[] = [
  {
    id: 'frame_speed_emerald',
    title: 'Speed Emerald Glow Ring',
    description: 'Anel pulsante de neon verde esmeralda com brilho sincronizado.',
    priceBrl: 14.9,
    priceZip: 2100,
    type: 'avatar-frame',
    category: 'speed',
    iconEmoji: '🟢',
    colorAccent: '#10b981',
  },
  {
    id: 'frame_cyber_matrix',
    title: 'Cyber Matrix Glitch Ring',
    description: 'Efeito glitch cibernético com partículas de código binário.',
    priceBrl: 14.9,
    priceZip: 2100,
    type: 'avatar-frame',
    category: 'speed',
    iconEmoji: '🟩',
    colorAccent: '#22c55e',
  },
  {
    id: 'frame_gold_champion',
    title: 'Champion 24K Gold Frame',
    description: 'Moldura de ouro nobre polido para jogadores de alto desempenho.',
    priceBrl: 18.9,
    priceZip: 2600,
    type: 'avatar-frame',
    category: 'esports',
    iconEmoji: '👑',
    colorAccent: '#f59e0b',
  },
  {
    id: 'frame_soundwave_pulse',
    title: 'Soundwave Studio Pulse',
    description: 'Bordas que reagem ao som com espectro de frequências sonoras.',
    priceBrl: 14.9,
    priceZip: 2100,
    type: 'avatar-frame',
    category: 'studio',
    iconEmoji: '🎙️',
    colorAccent: '#06b6d4',
  },
  {
    id: 'frame_void_nebula',
    title: 'Cosmic Singularity Ring',
    description: 'Vórtice estelar com poeira cósmica em rotação contínua.',
    priceBrl: 16.9,
    priceZip: 2400,
    type: 'avatar-frame',
    category: 'void',
    iconEmoji: '🟣',
    colorAccent: '#9333ea',
  },
  {
    id: 'frame_tactical_crosshair',
    title: 'Tactical CS Crosshair',
    description: 'Miras táticas de precisão em 4 eixos para fãs de FPS.',
    priceBrl: 12.9,
    priceZip: 1800,
    type: 'avatar-frame',
    category: 'esports',
    iconEmoji: '🎯',
    colorAccent: '#ef4444',
  },
];

// 3. EFEITOS DE PERFIL (PROFILE EFFECTS)
export const LOQUI_PROFILE_EFFECTS: ShopItem[] = [
  {
    id: 'effect_lightning_speed',
    title: 'High-Voltage Speed Lightning ⚡',
    description: 'Arcos elétricos verdes cortando o banner do seu perfil.',
    priceBrl: 19.9,
    priceZip: 2800,
    type: 'profile-effect',
    category: 'speed',
    iconEmoji: '⚡',
    colorAccent: '#10b981',
  },
  {
    id: 'effect_audio_eq',
    title: 'Reactive Equalizer Spectrum 🎧',
    description: 'Barras de equalizador dinâmicas que dançam no fundo do seu perfil.',
    priceBrl: 19.9,
    priceZip: 2800,
    type: 'profile-effect',
    category: 'studio',
    iconEmoji: '📊',
    colorAccent: '#38bdf8',
  },
  {
    id: 'effect_hologram_matrix',
    title: 'Holographic Cyber Rain',
    description: 'Chuva de dados holográfica com iluminação volumétrica futurista.',
    priceBrl: 19.9,
    priceZip: 2800,
    type: 'profile-effect',
    category: 'speed',
    iconEmoji: '🌧️',
    colorAccent: '#06b6d4',
  },
  {
    id: 'effect_supernova_sparks',
    title: 'Arena Supernova Sparks',
    description: 'Faíscas incandescentes e brasas subindo pelo cartão de perfil.',
    priceBrl: 17.9,
    priceZip: 2500,
    type: 'profile-effect',
    category: 'esports',
    iconEmoji: '🔥',
    colorAccent: '#f97316',
  },
];

// 4. SOUNDPACKS GAMER PARA VOZ (VOICE CUES)
export const LOQUI_SOUNDPACKS: ShopItem[] = [
  {
    id: 'sound_tactical_cs',
    title: 'Soundpack Tático Militar & CS',
    description:
      'Sons de rádio militar de alta definição para entrar, sair, mutar e alertas de chamada.',
    priceBrl: 12.9,
    priceZip: 1600,
    type: 'soundpack',
    category: 'soundpacks',
    badgeLabel: 'POPULAR',
    iconEmoji: '📻',
    colorAccent: '#84cc16',
  },
  {
    id: 'sound_retro_arcade',
    title: 'Soundpack 8-Bit Retrô Arcade',
    description:
      'Chiptunes e bips clássicos de jogos dos anos 90 totalmente sintetizados.',
    priceBrl: 9.9,
    priceZip: 1200,
    type: 'soundpack',
    category: 'soundpacks',
    iconEmoji: '👾',
    colorAccent: '#f43f5e',
  },
  {
    id: 'sound_cyber_future',
    title: 'Soundpack Cyberpunk Neo-Tokyo',
    description:
      'Sons sintéticos de sintetizador analógico e interfaces de ficção científica.',
    priceBrl: 12.9,
    priceZip: 1600,
    type: 'soundpack',
    category: 'soundpacks',
    iconEmoji: '🤖',
    colorAccent: '#06b6d4',
  },
];

// 5. RESGATE EXCLUSIVO COM ZIP (ZIP REWARDS SHOP)
// Adquiridos exclusivamente com pontos de Quests do Loqui
export const LOQUI_ZIP_REWARDS: ShopItem[] = [
  {
    id: 'zip_reward_speed_3d',
    title: '3 Dias de Loqui Speed (Voucher)',
    description: 'Desbloqueie todos os recursos Speed Pro sem gastar dinheiro real.',
    priceZip: 1400,
    type: 'bundle',
    category: 'zip',
    badgeLabel: 'VOUCHER SPEED',
    iconEmoji: '⚡',
    colorAccent: '#10b981',
  },
  {
    id: 'zip_reward_speed_7d',
    title: '7 Dias de Loqui Speed (Voucher)',
    description: 'Uma semana inteira de áudio 384k Studio e vantagens completas.',
    priceZip: 2800,
    type: 'bundle',
    category: 'zip',
    badgeLabel: 'MAIS VENDIDO',
    iconEmoji: '🚀',
    colorAccent: '#10b981',
  },
  {
    id: 'zip_reward_badge_hunter',
    title: 'Badge Prestígio: Quest Hunter',
    description: 'Emblema dourado de caçador de missões para fixar no perfil.',
    priceZip: 450,
    type: 'badge',
    category: 'zip',
    iconEmoji: '🎯',
    colorAccent: '#f59e0b',
  },
  {
    id: 'zip_reward_badge_pioneer',
    title: 'Badge Prestígio: Early Adopter',
    description: 'Distintivo comemorativo de usuário pioneiro do Loqui.',
    priceZip: 800,
    type: 'badge',
    category: 'zip',
    iconEmoji: '🛡️',
    colorAccent: '#3b82f6',
  },
  {
    id: 'zip_reward_frame_apprentice',
    title: 'Moldura Esmeralda Zip Apprentice',
    description: 'Moldura animada exclusiva conquistada cumprindo desafios da comunidade.',
    priceZip: 1800,
    type: 'avatar-frame',
    category: 'zip',
    iconEmoji: '💎',
    colorAccent: '#10b981',
  },
  {
    id: 'zip_reward_effect_mist',
    title: 'Efeito de Perfil Névoa Esmeralda',
    description: 'Fumaça e partículas verdes flutuando no seu cartão de perfil.',
    priceZip: 2400,
    type: 'profile-effect',
    category: 'zip',
    iconEmoji: '🌫️',
    colorAccent: '#059669',
  },
];
