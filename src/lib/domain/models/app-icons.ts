export interface AppIconDefinition {
  readonly id: string;
  readonly name: string;
  readonly bgStyle: string;
  readonly logoColor?: string;
  readonly glow?: boolean;
  readonly extraClass?: string;
  readonly isLimited?: boolean;
}

export const APP_ICONS: AppIconDefinition[] = [
  // Linha 1
  {
    id: 'default',
    name: 'Padrão (Loqui Original)',
    bgStyle: 'background: linear-gradient(135deg, #683de8 0%, #8b28e0 48%, #4752e8 100%);',
    logoColor: '#ffffff',
  },
  {
    id: 'dark',
    name: 'Dark Pitch',
    bgStyle: 'background: #000000;',
    logoColor: '#ffffff',
  },
  {
    id: 'manga',
    name: 'Manga Speed',
    bgStyle: 'background: radial-gradient(circle, #ffffff 40%, #000000 100%);',
    logoColor: '#000000',
    extraClass: 'manga-burst',
  },

  // Linha 2
  {
    id: 'matte',
    name: 'Matte Slate',
    bgStyle:
      'background: linear-gradient(145deg, #2b2d31, #1e1f22); box-shadow: inset 0 2px 4px rgba(0,0,0,0.4);',
    logoColor: '#949ba4',
  },
  {
    id: 'clean-white',
    name: 'Clean Snow',
    bgStyle: 'background: #ffffff; border: 1px solid rgba(0,0,0,0.1);',
    logoColor: '#313338',
  },
  {
    id: 'pastel-sunset',
    name: 'Pastel Sunset',
    bgStyle: 'background: linear-gradient(135deg, #67e8f9 0%, #f472b6 100%);',
    logoColor: '#ffffff',
  },

  // Linha 3
  {
    id: 'pirate-wood',
    name: 'Woodland Plank',
    bgStyle:
      'background: repeating-linear-gradient(0deg, #78350f, #78350f 8px, #92400e 8px, #92400e 16px);',
    logoColor: '#ffffff',
  },
  {
    id: 'camo',
    name: 'Tactical Camo',
    bgStyle:
      'background: radial-gradient(circle at 30% 30%, #4d7c0f 25%, #3f6212 50%, #713f12 75%, #1c1917 100%);',
    logoColor: '#ffffff',
  },
  {
    id: 'synthwave',
    name: '80s Synthwave',
    bgStyle: 'background: linear-gradient(180deg, #581c87 0%, #be185d 60%, #fbbf24 100%);',
    logoColor: '#ffffff',
    glow: true,
  },

  // Linha 4
  {
    id: 'galaxy',
    name: 'Space Nebula',
    bgStyle: 'background: radial-gradient(circle, #38bdf8 0%, #1e1b4b 60%, #09090b 100%);',
    logoColor: '#ffffff',
    glow: true,
  },
  {
    id: 'cotton-candy',
    name: 'Cotton Candy Pastel',
    bgStyle: 'background: linear-gradient(135deg, #bae6fd 0%, #fbcfe8 100%);',
    logoColor: '#ffffff',
  },
  {
    id: 'sakura',
    name: 'Cherry Blossom',
    bgStyle: 'background: linear-gradient(135deg, #e0f2fe 0%, #f472b6 100%);',
    logoColor: '#ffffff',
  },

  // Linha 5
  {
    id: 'holographic',
    name: 'Holographic',
    bgStyle:
      'background: linear-gradient(135deg, #a7f3d0 0%, #fbcfe8 35%, #bae6fd 70%, #fde047 100%);',
    logoColor: '#ffffff',
  },
  {
    id: 'gamer-neon',
    name: 'Neon Gamer',
    bgStyle: 'background: #090a0f; border: 2px solid #22c55e;',
    logoColor: '#22c55e',
    glow: true,
  },
  {
    id: 'cyber-circuit',
    name: 'Cyber Circuit',
    bgStyle: 'background: radial-gradient(circle, #047857 0%, #064e3b 70%, #022c22 100%);',
    logoColor: '#34d399',
    glow: true,
  },

  // Linha 6
  {
    id: 'trippy',
    name: 'Hypnotic Waves',
    bgStyle: 'background: repeating-radial-gradient(circle, #000 0, #000 4px, #fff 4px, #fff 8px);',
    logoColor: '#22c55e',
    glow: true,
  },
  {
    id: 'sunset-clouds',
    name: 'Peach Clouds',
    bgStyle: 'background: linear-gradient(135deg, #fda4af 0%, #fed7aa 100%);',
    logoColor: '#ffffff',
  },
  {
    id: 'fire',
    name: 'Inferno Flames',
    bgStyle: 'background: linear-gradient(180deg, #dc2626 0%, #ea580c 60%, #facc15 100%);',
    logoColor: '#ffffff',
    glow: true,
  },

  // Linha 7
  {
    id: 'classic-white',
    name: 'Inverted White',
    bgStyle: 'background: #ffffff; border: 2px solid #10b981;',
    logoColor: '#10b981',
  },
  {
    id: 'midnight-stars',
    name: 'Starry Sky',
    bgStyle: 'background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);',
    logoColor: '#38bdf8',
    glow: true,
  },
  {
    id: 'solar-flare',
    name: 'Solar Flare',
    bgStyle: 'background: linear-gradient(135deg, #f97316 0%, #eab308 100%);',
    logoColor: '#ffffff',
  },

  // Linha 8
  {
    id: 'pride-dark',
    name: 'Dark Pride',
    bgStyle: 'background: #111214; border: 2px solid #ec4899;',
    logoColor: '#f43f5e',
    glow: true,
  },
  {
    id: 'pride',
    name: 'Pride Rainbow',
    bgStyle:
      'background: linear-gradient(180deg, #ef4444 0%, #f97316 20%, #eab308 40%, #10b981 60%, #3b82f6 80%, #8b5cf6 100%);',
    logoColor: '#ffffff',
  },
  {
    id: 'vice-city',
    name: 'GTA VI Vice City',
    bgStyle: 'background: linear-gradient(135deg, #d946ef 0%, #06b6d4 100%);',
    logoColor: '#ffffff',
    glow: true,
    isLimited: true,
  },
];
