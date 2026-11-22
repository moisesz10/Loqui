// Catálogo Oficial do Loqui Armory & Marketplace
// 100% Identidade Visual Própria Loqui: Molduras, Efeitos de Perfil, Soundpacks e Resgate por Zip

export type ItemRarity = 'mythic' | 'legendary' | 'speed-exclusive' | 'studio-pro' | 'rare';

export interface BundleItemInclude {
  label: string;
  type: string;
  iconTag: string;
}

export interface ShopItem {
  id: string;
  title: string;
  subtitle?: string;
  description: string;
  priceBrl?: number;
  originalPriceBrl?: number;
  priceZip?: number;
  discountPercent?: number;
  type: 'bundle' | 'avatar-frame' | 'profile-effect' | 'soundpack' | 'badge';
  category: 'featured' | 'speed' | 'studio' | 'esports' | 'soundpacks' | 'zip' | 'void';
  rarity: ItemRarity;
  badgeLabel?: string;
  iconSvgId: string;
  colorAccent: string;
  secondaryColor?: string;
  previewGradient?: string;
  isSpeedExclusive?: boolean;
  bundleItemsCount?: number;
  soundSampleId?: 'tactical' | 'retro' | 'cyber' | 'hifi';
  includes?: BundleItemInclude[];
}

// 1. COLEÇÕES & BUNDLES EM DESTAQUE (SEASON 1: OPERATIVO ZERO)
export const LOQUI_FEATURED_BUNDLES: ShopItem[] = [
  {
    id: 'bundle_speed_cyber',
    title: 'Operativo Cyber Genesis',
    subtitle: 'Edição Mítica de Lançamento',
    description:
      'A coleção definitiva do Loqui Speed. Inclui a Aura Neon Emerald Ring, Efeito de Perfil High-Voltage Lightning, Insígnia Holográfica e Tipografia Animada Cyber.',
    priceBrl: 34.9,
    originalPriceBrl: 54.9,
    priceZip: 4800,
    discountPercent: 35,
    type: 'bundle',
    category: 'featured',
    rarity: 'mythic',
    badgeLabel: 'MÍTICO',
    iconSvgId: 'speed-bolt',
    colorAccent: '#ac91ff',
    secondaryColor: '#ddff6f',
    previewGradient: 'linear-gradient(135deg, rgba(172,145,255,0.28) 0%, rgba(221,255,111,0.12) 100%)',
    bundleItemsCount: 4,
    soundSampleId: 'cyber',
    includes: [
      { label: 'Aura Neon Ring', type: 'Moldura', iconTag: '🟢' },
      { label: 'High-Voltage 4K', type: 'Efeito', iconTag: '⚡' },
      { label: 'Neo-Tokyo SFX', type: 'Soundpack', iconTag: '🎧' },
      { label: 'Insígnia Mítica', type: 'Badge', iconTag: '🛡️' },
    ],
  },
  {
    id: 'bundle_studio_hifi',
    title: 'Loqui Studio Hi-Fi Master',
    subtitle: 'Edição Studio Audiófilo',
    description:
      'Dedicado aos amantes de áudio cristalino. Acompanha o Espectro Reativo Opus 384k, Moldura Soundwave Resonance e Soundpack de Frequência Sonora.',
    priceBrl: 29.9,
    originalPriceBrl: 39.9,
    priceZip: 4200,
    discountPercent: 25,
    type: 'bundle',
    category: 'featured',
    rarity: 'studio-pro',
    badgeLabel: 'STUDIO PRO',
    iconSvgId: 'studio-headset',
    colorAccent: '#38bdf8',
    secondaryColor: '#818cf8',
    previewGradient: 'linear-gradient(135deg, rgba(56,189,248,0.25) 0%, rgba(129,140,248,0.12) 100%)',
    bundleItemsCount: 3,
    soundSampleId: 'hifi',
    includes: [
      { label: 'Opus 384k Ring', type: 'Moldura', iconTag: '🔵' },
      { label: 'Espectro Reativo', type: 'Efeito', iconTag: '📊' },
      { label: 'Studio Master SFX', type: 'Soundpack', iconTag: '🎙️' },
    ],
  },
  {
    id: 'bundle_esports_pro',
    title: 'Global Champion 24K',
    subtitle: 'Edição Campeão Mundial',
    description:
      'Ostentação competitiva para os mestres de clutch. Moldura Ouro 24K fundido, Efeito de Faíscas de Arena e Emblema de Verificado Competitivo.',
    priceBrl: 32.9,
    originalPriceBrl: 47.9,
    priceZip: 4500,
    discountPercent: 30,
    type: 'bundle',
    category: 'featured',
    rarity: 'legendary',
    badgeLabel: 'LENDÁRIO',
    iconSvgId: 'trophy',
    colorAccent: '#f59e0b',
    secondaryColor: '#ea580c',
    previewGradient: 'linear-gradient(135deg, rgba(245,158,11,0.25) 0%, rgba(234,88,12,0.12) 100%)',
    bundleItemsCount: 3,
    soundSampleId: 'tactical',
    includes: [
      { label: 'Ouro 24K Imperial', type: 'Moldura', iconTag: '👑' },
      { label: 'Faíscas de Arena', type: 'Efeito', iconTag: '🔥' },
      { label: 'Verified Pro', type: 'Badge', iconTag: '🏆' },
    ],
  },
  {
    id: 'bundle_void_celestial',
    title: 'Vórtice Singularity Void',
    subtitle: 'Edição Cósmica Singular',
    description:
      'Inspirado na matéria escura e nos buracos negros. Moldura Singularidade Gravitacional, Efeito Aurora Cósmica e Distintivo Viajante das Estrelas.',
    priceBrl: 36.9,
    originalPriceBrl: 49.9,
    priceZip: 5200,
    discountPercent: 20,
    type: 'bundle',
    category: 'featured',
    rarity: 'mythic',
    badgeLabel: 'MÍTICO',
    iconSvgId: 'singularity',
    colorAccent: '#a855f7',
    secondaryColor: '#ec4899',
    previewGradient: 'linear-gradient(135deg, rgba(168,85,247,0.25) 0%, rgba(236,72,153,0.12) 100%)',
    bundleItemsCount: 4,
    soundSampleId: 'cyber',
    includes: [
      { label: 'Singularidade', type: 'Moldura', iconTag: '🟣' },
      { label: 'Aurora Boreal 4K', type: 'Efeito', iconTag: '🌌' },
      { label: 'Viajante Cósmico', type: 'Badge', iconTag: '✨' },
      { label: 'Dark Matter SFX', type: 'Soundpack', iconTag: '🪐' },
    ],
  },
];

// 2. MOLDURAS DE AVATAR (AVATAR AURA FRAMES)
export const LOQUI_AVATAR_FRAMES: ShopItem[] = [
  {
    id: 'frame_speed_emerald',
    title: 'Speed Emerald Pulse',
    subtitle: 'Aura Neon Sincronizada',
    description: 'Anel de plasma verde esmeralda com ondas dinâmicas sincronizadas com o status da voz.',
    priceBrl: 14.9,
    priceZip: 2100,
    type: 'avatar-frame',
    category: 'speed',
    rarity: 'speed-exclusive',
    badgeLabel: 'SPEED',
    iconSvgId: 'emerald-ring',
    colorAccent: '#8E6FFF',
    isSpeedExclusive: true,
  },
  {
    id: 'frame_cyber_matrix',
    title: 'Matrix Glitch Grid',
    subtitle: 'Projeção Ciberpunk',
    description: 'Bordas holográficas em rotação com micropartículas de código e pulso de laser verde.',
    priceBrl: 14.9,
    priceZip: 2100,
    type: 'avatar-frame',
    category: 'speed',
    rarity: 'rare',
    badgeLabel: 'RARO',
    iconSvgId: 'glitch-ring',
    colorAccent: '#22c55e',
  },
  {
    id: 'frame_gold_champion',
    title: 'Crown Imperial 24K',
    subtitle: 'Ouro Polido Lapidado',
    description: 'Moldura de prestígio em liga de ouro nobre com reflexos de iluminação especular em tempo real.',
    priceBrl: 18.9,
    priceZip: 2600,
    type: 'avatar-frame',
    category: 'esports',
    rarity: 'legendary',
    badgeLabel: 'LENDÁRIO',
    iconSvgId: 'crown-gold',
    colorAccent: '#f59e0b',
  },
  {
    id: 'frame_soundwave_pulse',
    title: 'Studio Opus Spectrum',
    subtitle: 'Reativo a Áudio Hi-Fi',
    description: 'Anel concêntrico de equalização sonora que responde sutilmente aos decibéis da sala.',
    priceBrl: 14.9,
    priceZip: 2100,
    type: 'avatar-frame',
    category: 'studio',
    rarity: 'studio-pro',
    badgeLabel: 'STUDIO PRO',
    iconSvgId: 'soundwave',
    colorAccent: '#06b6d4',
  },
  {
    id: 'frame_void_nebula',
    title: 'Vórtice de Matéria Escura',
    subtitle: 'Singularidade Gravitacional',
    description: 'Horizonte de eventos cósmico com poeira interestelar violeta em rotação perene.',
    priceBrl: 16.9,
    priceZip: 2400,
    type: 'avatar-frame',
    category: 'void',
    rarity: 'mythic',
    badgeLabel: 'MÍTICO',
    iconSvgId: 'cosmic-vortex',
    colorAccent: '#9333ea',
  },
  {
    id: 'frame_tactical_crosshair',
    title: 'Retículo Tático Precision',
    subtitle: 'Calibração de Clutch',
    description: 'Mira holográfica tática em quatro eixos angulares com laser vermelho esportivo.',
    priceBrl: 12.9,
    priceZip: 1800,
    type: 'avatar-frame',
    category: 'esports',
    rarity: 'rare',
    badgeLabel: 'RARO',
    iconSvgId: 'crosshair',
    colorAccent: '#ef4444',
  },
];

// 3. EFEITOS DE PERFIL (PROFILE MOTION FX)
export const LOQUI_PROFILE_EFFECTS: ShopItem[] = [
  {
    id: 'effect_lightning_speed',
    title: 'Relâmpagos High-Voltage',
    subtitle: 'Descarga Elétrica Neon',
    description: 'Descargas elétricas esmeralda de alta voltagem percorrendo a borda superior do banner.',
    priceBrl: 19.9,
    priceZip: 2800,
    type: 'profile-effect',
    category: 'speed',
    rarity: 'speed-exclusive',
    badgeLabel: 'SPEED FX',
    iconSvgId: 'lightning-effect',
    colorAccent: '#8E6FFF',
    isSpeedExclusive: true,
  },
  {
    id: 'effect_audio_eq',
    title: 'Equalizador Analógico 384k',
    subtitle: 'Espectro Sonoro Fluido',
    description: 'Barras de frequências dinâmicas no rodapé do perfil simulando um console de masterização.',
    priceBrl: 19.9,
    priceZip: 2800,
    type: 'profile-effect',
    category: 'studio',
    rarity: 'studio-pro',
    badgeLabel: 'STUDIO FX',
    iconSvgId: 'equalizer-effect',
    colorAccent: '#38bdf8',
  },
  {
    id: 'effect_hologram_matrix',
    title: 'Cascata de Dados Holográfica',
    subtitle: 'Chuva Cyberpunk',
    description: 'Feixes de luz e fragmentos quânticos caindo em camadas translúcidas no perfil.',
    priceBrl: 19.9,
    priceZip: 2800,
    type: 'profile-effect',
    category: 'speed',
    rarity: 'rare',
    badgeLabel: 'RARO',
    iconSvgId: 'cyber-rain',
    colorAccent: '#06b6d4',
  },
  {
    id: 'effect_supernova_sparks',
    title: 'Supernova Arena Sparks',
    subtitle: 'Brasas de Vitória',
    description: 'Partículas de combustão douradas e brasas de vitória que sobem em fluxo volumétrico.',
    priceBrl: 17.9,
    priceZip: 2500,
    type: 'profile-effect',
    category: 'esports',
    rarity: 'legendary',
    badgeLabel: 'LENDÁRIO',
    iconSvgId: 'supernova',
    colorAccent: '#f97316',
  },
];

// 4. SOUNDPACKS DE VOZ SINTETIZADOS (LOQUI ENGINE SFX)
export const LOQUI_SOUNDPACKS: ShopItem[] = [
  {
    id: 'sound_tactical_cs',
    title: 'Operações Especiais & Rádio Tático',
    subtitle: 'Opus Ultra Low-Latency',
    description:
      'Sons de intercom militar cristalinos: cliques secos de rádio, bips de conexão e alertas táticos de clutch.',
    priceBrl: 12.9,
    priceZip: 1600,
    type: 'soundpack',
    category: 'soundpacks',
    rarity: 'rare',
    badgeLabel: 'MAIS USADO',
    iconSvgId: 'tactical-radio',
    colorAccent: '#84cc16',
    soundSampleId: 'tactical',
  },
  {
    id: 'sound_retro_arcade',
    title: 'Chiptune Retro Arcade 90s',
    subtitle: 'Onda Quadrada Pura 8-Bit',
    description:
      'Arpeggios e bips icônicos da era dos arcades. Perfeito para nostálgicos e entusiastas de pixel art.',
    priceBrl: 9.9,
    priceZip: 1200,
    type: 'soundpack',
    category: 'soundpacks',
    rarity: 'rare',
    badgeLabel: 'CLÁSSICO',
    iconSvgId: 'retro-arcade',
    colorAccent: '#f43f5e',
    soundSampleId: 'retro',
  },
  {
    id: 'sound_cyber_future',
    title: 'Cyberpunk HUD Neo-Tokyo',
    subtitle: 'Sintetizador Analógico Modular',
    description:
      'Swipes sci-fi ressonantes e confirmações suaves de inteligência artificial de última geração.',
    priceBrl: 12.9,
    priceZip: 1600,
    type: 'soundpack',
    category: 'soundpacks',
    rarity: 'speed-exclusive',
    badgeLabel: 'SPEED SOUND',
    iconSvgId: 'cyber-future',
    colorAccent: '#06b6d4',
    soundSampleId: 'cyber',
  },
];

// 5. COFRE DE RECOMPENSAS ZIP (RESGATE 100% GRÁTIS COM QUESTS)
export const LOQUI_ZIP_REWARDS: ShopItem[] = [
  {
    id: 'zip_reward_speed_3d',
    title: 'Passe Loqui Speed (3 Dias)',
    subtitle: 'Voucher de Acesso Completo',
    description: 'Experimente todo o poder do Speed Pro: áudio 384k, efeitos 4K e rota IA sem pagar nada.',
    priceZip: 1400,
    type: 'bundle',
    category: 'zip',
    rarity: 'speed-exclusive',
    badgeLabel: 'RESGATE 100% GRÁTIS',
    iconSvgId: 'voucher',
    colorAccent: '#8E6FFF',
  },
  {
    id: 'zip_reward_speed_7d',
    title: 'Passe Loqui Speed (7 Dias)',
    subtitle: 'Voucher Semanal Pro',
    description: 'Uma semana inteira de vantagens de alta fidelidade e canal com taxa de amostragem de estúdio.',
    priceZip: 2800,
    type: 'bundle',
    category: 'zip',
    rarity: 'speed-exclusive',
    badgeLabel: 'MAIOR VALOR',
    iconSvgId: 'voucher',
    colorAccent: '#8E6FFF',
  },
  {
    id: 'zip_reward_badge_hunter',
    title: 'Insígnia: Mestre das Missões',
    subtitle: 'Distintivo de Honra Fixável',
    description: 'Emblema metálico de caçador de quests para exibir na vitrine de conquistas do seu perfil.',
    priceZip: 450,
    type: 'badge',
    category: 'zip',
    rarity: 'legendary',
    badgeLabel: 'DISTINTIVO',
    iconSvgId: 'badge-hunter',
    colorAccent: '#f59e0b',
  },
  {
    id: 'zip_reward_badge_pioneer',
    title: 'Insígnia: Fundador Pioneiro',
    subtitle: 'Exclusivo Primeira Geração',
    description: 'Distintivo comemorativo concedido apenas aos membros que exploram o ecossistema inicial.',
    priceZip: 800,
    type: 'badge',
    category: 'zip',
    rarity: 'rare',
    badgeLabel: 'PIONEIRO',
    iconSvgId: 'badge-pioneer',
    colorAccent: '#3b82f6',
  },
  {
    id: 'zip_reward_frame_apprentice',
    title: 'Aura Esmeralda Zip Apprentice',
    subtitle: 'Moldura de Mestria',
    description: 'Moldura animada obtida exclusivamente por merecimento e horas de jogo no Loqui.',
    priceZip: 1800,
    type: 'avatar-frame',
    category: 'zip',
    rarity: 'rare',
    badgeLabel: 'MERECIMENTO',
    iconSvgId: 'emerald-ring',
    colorAccent: '#8E6FFF',
  },
  {
    id: 'zip_reward_effect_mist',
    title: 'Névoa Quântica Esmeralda',
    subtitle: 'Efeito Volumétrico',
    description: 'Fluido de partículas sutis que flutuam ao redor do seu avatar no perfil e nos chats.',
    priceZip: 2400,
    type: 'profile-effect',
    category: 'zip',
    rarity: 'speed-exclusive',
    badgeLabel: 'RESGATÁVEL',
    iconSvgId: 'lightning-effect',
    colorAccent: '#5e30ff',
  },
];
