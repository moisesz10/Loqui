<script lang="ts">
  interface Props {
    badgeId: string;
    size?: number;
    unlocked?: boolean;
  }

  let { badgeId, size = 44, unlocked = true }: Props = $props();
</script>

<svg
  width={size}
  height={size}
  viewBox="0 0 64 64"
  fill="none"
  xmlns="http://www.w3.org/2000/svg"
  class="enamel-badge-svg"
  class:locked={!unlocked}
  aria-hidden="true"
>
  {#if badgeId === 'soc_first_friend'}
    <!-- Gema Octagonal Metálica (Prata Facetada) -->
    <defs>
      <linearGradient id="g-boulder" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#f1f5f9" />
        <stop offset="50%" stop-color="#94a3b8" />
        <stop offset="100%" stop-color="#475569" />
      </linearGradient>
    </defs>
    <polygon points="32,6 50,14 58,32 50,50 32,58 14,50 6,32 14,14" fill="url(#g-boulder)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="32,16 44,22 48,32 44,42 32,48 20,42 16,32 20,22" fill="#cbd5e1" stroke="#141024" stroke-width="2" stroke-linejoin="round" />
    <path d="M32 6V16M50 14L44 22M58 32H48M50 50L44 42M32 58V48M14 50L20 42M6 32H16M14 14L20 22" stroke="#141024" stroke-width="2" />
    <polygon points="22,22 32,17 38,23 26,29" fill="#ffffff" opacity="0.65" />

  {:else if badgeId === 'soc_squad_party'}
    <!-- Gota Cristalina Azul -->
    <defs>
      <linearGradient id="g-drop" x1="16" y1="8" x2="48" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#7dd3fc" />
        <stop offset="55%" stop-color="#38bdf8" />
        <stop offset="100%" stop-color="#0284c7" />
      </linearGradient>
    </defs>
    <path d="M32 6C32 6 52 28 52 40C52 51 43 58 32 58C21 58 12 51 12 40C12 28 32 6 32 6Z" fill="url(#g-drop)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <ellipse cx="26" cy="36" rx="5" ry="9" transform="rotate(-18 26 36)" fill="#e0f2fe" opacity="0.8" />
    <circle cx="38" cy="46" r="3" fill="#0369a1" opacity="0.45" />

  {:else if badgeId === 'soc_squad_leader'}
    <!-- Estrela Solar Dourada com Núcleo Âmbar -->
    <defs>
      <linearGradient id="g-sun" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#fef08a" />
        <stop offset="55%" stop-color="#facc15" />
        <stop offset="100%" stop-color="#ca8a04" />
      </linearGradient>
    </defs>
    <polygon points="32,4 39,14 52,12 50,25 60,32 50,39 52,52 39,50 32,60 25,50 12,52 14,39 4,32 14,25 12,12 25,14" fill="url(#g-sun)" stroke="#141024" stroke-width="2.4" stroke-linejoin="round" />
    <polygon points="32,18 44,24 44,40 32,46 20,40 20,24" fill="#fb923c" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="24,25 32,20 38,24 27,32" fill="#ffedd5" opacity="0.7" />

  {:else if badgeId === 'soc_social_legend'}
    <!-- Flor Prismática Arco-Íris -->
    <polygon points="32,6 39,18 25,18" fill="#ef4444" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="51,13 44,26 36,18" fill="#f97316" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="58,32 46,39 46,25" fill="#facc15" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="51,51 36,46 44,38" fill="#4ade80" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="32,58 25,46 39,46" fill="#22d3ee" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="13,51 20,38 28,46" fill="#3b82f6" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="6,32 18,25 18,39" fill="#a855f7" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="13,13 28,18 20,26" fill="#ec4899" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <circle cx="32" cy="32" r="11" fill="#e2e8f0" stroke="#141024" stroke-width="2.4" />
    <circle cx="32" cy="32" r="5" fill="#ffffff" stroke="#141024" stroke-width="1.8" />

  {:else if badgeId === 'game_first_game'}
    <!-- Coração Cristalino Magenta -->
    <defs>
      <linearGradient id="g-heart" x1="12" y1="10" x2="52" y2="54" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#f9a8d4" />
        <stop offset="45%" stop-color="#ec4899" />
        <stop offset="100%" stop-color="#a21caf" />
      </linearGradient>
    </defs>
    <path d="M32 56L12 34C6 26 9 12 20 10C26 9 30 14 32 18C34 14 38 9 44 10C55 12 58 26 52 34L32 56Z" fill="url(#g-heart)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <path d="M32 18V54" stroke="#fbcfe8" stroke-width="2" opacity="0.6" />
    <ellipse cx="21" cy="21" rx="4" ry="7" transform="rotate(-25 21 21)" fill="#ffffff" opacity="0.55" />

  {:else if badgeId === 'game_collection_5'}
    <!-- Medalhão Dourado Clássico -->
    <defs>
      <linearGradient id="g-coin" x1="10" y1="8" x2="54" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#fef08a" />
        <stop offset="50%" stop-color="#f59e0b" />
        <stop offset="100%" stop-color="#b45309" />
      </linearGradient>
    </defs>
    <circle cx="32" cy="32" r="25" fill="url(#g-coin)" stroke="#141024" stroke-width="2.6" />
    <circle cx="32" cy="32" r="15" fill="#fde047" stroke="#141024" stroke-width="2.2" />
    <path d="M22 20C26 16 32 15 37 17" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity="0.7" />

  {:else if badgeId === 'game_hardcore_15'}
    <!-- Brasão de Chama Rubi -->
    <defs>
      <linearGradient id="g-flame" x1="12" y1="8" x2="52" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#fb7185" />
        <stop offset="50%" stop-color="#e11d48" />
        <stop offset="100%" stop-color="#881337" />
      </linearGradient>
    </defs>
    <path d="M32 6C38 14 45 14 50 10C54 20 55 34 48 45C43 53 37 58 32 58C27 58 21 53 16 45C9 34 10 20 14 10C19 14 26 14 32 6Z" fill="url(#g-flame)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="32,24 41,38 32,49 23,38" fill="#fda4af" stroke="#141024" stroke-width="2" stroke-linejoin="round" />

  {:else if badgeId === 'game_master_30'}
    <!-- Broto Esmeralda Facetado -->
    <defs>
      <linearGradient id="g-leaf" x1="10" y1="54" x2="54" y2="10" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#bef264" />
        <stop offset="50%" stop-color="#22c55e" />
        <stop offset="100%" stop-color="#15803d" />
      </linearGradient>
    </defs>
    <path d="M12 52L24 40" stroke="#141024" stroke-width="6" stroke-linecap="round" />
    <path d="M12 52L24 40" stroke="#a3e635" stroke-width="3" stroke-linecap="round" />
    <path d="M22 42L30 22L48 10L54 16L42 34L22 42Z" fill="url(#g-leaf)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="38,18 47,12 50,16 42,24" fill="#dcfce7" opacity="0.7" />

  {:else if badgeId === 'voice_first_drop'}
    <!-- Escudo Prata Curvo -->
    <defs>
      <linearGradient id="g-wing-silver" x1="8" y1="10" x2="56" y2="54" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#e0f2fe" />
        <stop offset="50%" stop-color="#94a3b8" />
        <stop offset="100%" stop-color="#475569" />
      </linearGradient>
    </defs>
    <path d="M10 38C10 20 22 10 38 10L54 44L42 52L34 32L24 50L10 38Z" fill="url(#g-wing-silver)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <path d="M18 34C18 22 26 16 36 16" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity="0.75" />

  {:else if badgeId === 'voice_resident_call'}
    <!-- Losango Dourado Metálico -->
    <defs>
      <linearGradient id="g-diamond" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#f8fafc" />
        <stop offset="100%" stop-color="#94a3b8" />
      </linearGradient>
    </defs>
    <polygon points="32,6 58,32 32,58 6,32" fill="url(#g-diamond)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="32,16 48,32 32,48 16,32" fill="#facc15" stroke="#141024" stroke-width="2.2" stroke-linejoin="round" />
    <polygon points="32,18 40,26 28,34 20,26" fill="#fef9c3" opacity="0.75" />

  {:else if badgeId === 'voice_arena_veteran'}
    <!-- Raio Elétrico Dourado -->
    <defs>
      <linearGradient id="g-bolt" x1="16" y1="6" x2="46" y2="58" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#fef08a" />
        <stop offset="50%" stop-color="#facc15" />
        <stop offset="100%" stop-color="#ea580c" />
      </linearGradient>
    </defs>
    <polygon points="38,5 16,33 30,33 20,59 48,27 33,27" fill="url(#g-bolt)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="35,11 22,30 30,30" fill="#ffffff" opacity="0.55" />

  {:else if badgeId === 'voice_immortal_sound'}
    <!-- Cristal Hexagonal Glacial -->
    <defs>
      <linearGradient id="g-ice" x1="10" y1="6" x2="54" y2="58" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#e0f2fe" />
        <stop offset="50%" stop-color="#38bdf8" />
        <stop offset="100%" stop-color="#1e40af" />
      </linearGradient>
    </defs>
    <polygon points="32,5 54,18 54,46 32,59 10,46 10,18" fill="url(#g-ice)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="32,14 46,22 46,42 32,50 18,42 18,22" fill="#bae6fd" stroke="#141024" stroke-width="2" stroke-linejoin="round" />
    <path d="M32 14V50M18 22L46 42M46 22L18 42" stroke="#141024" stroke-width="2" />

  {:else if badgeId === 'msg_first_words'}
    <!-- Emblema Escarlate & Obsidiana -->
    <circle cx="32" cy="32" r="24" fill="#dc2626" stroke="#141024" stroke-width="2.6" />
    <path d="M10 24C16 14 24 8 32 8C40 8 48 14 54 24H10Z" fill="#1e1b2e" stroke="#141024" stroke-width="2.2" />
    <circle cx="32" cy="32" r="5" fill="#1e1b2e" />
    <circle cx="22" cy="43" r="4" fill="#1e1b2e" />
    <circle cx="42" cy="43" r="4" fill="#1e1b2e" />

  {:else if badgeId === 'msg_active_chatter'}
    <!-- Asa Turquesa -->
    <defs>
      <linearGradient id="g-feather" x1="10" y1="12" x2="54" y2="52" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#a7f3d0" />
        <stop offset="55%" stop-color="#2dd4bf" />
        <stop offset="100%" stop-color="#0f766e" />
      </linearGradient>
    </defs>
    <path d="M10 14H36C48 14 54 26 52 52C44 40 34 36 10 36V14Z" fill="url(#g-feather)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <path d="M10 21H26M10 28H24" stroke="#141024" stroke-width="2.4" stroke-linecap="round" />

  {:else if badgeId === 'msg_fast_typist'}
    <!-- Chama Dinâmica Rubi & Ouro -->
    <defs>
      <linearGradient id="g-heat" x1="12" y1="12" x2="52" y2="52" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#fb7185" />
        <stop offset="55%" stop-color="#ef4444" />
        <stop offset="100%" stop-color="#b91c1c" />
      </linearGradient>
    </defs>
    <path d="M48 10C40 16 32 20 26 26C16 36 14 48 22 54C30 60 44 50 42 36C42 30 50 20 48 10Z" fill="url(#g-heat)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <circle cx="26" cy="46" r="8" fill="#fde047" stroke="#141024" stroke-width="2.2" />

  {:else if badgeId === 'msg_chat_legend'}
    <!-- Tríade de Cristais Safira -->
    <defs>
      <linearGradient id="g-tri" x1="10" y1="8" x2="54" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#c7d2fe" />
        <stop offset="60%" stop-color="#818cf8" />
        <stop offset="100%" stop-color="#4338ca" />
      </linearGradient>
    </defs>
    <path d="M32 7L42 29C42 33 38 35 32 35C26 35 22 33 22 29L32 7Z" fill="url(#g-tri)" stroke="#141024" stroke-width="2.4" stroke-linejoin="round" />
    <path d="M19 30L29 51C29 55 25 57 19 57C13 57 9 55 9 51L19 30Z" fill="url(#g-tri)" stroke="#141024" stroke-width="2.4" stroke-linejoin="round" />
    <path d="M45 30L55 51C55 55 51 57 45 57C39 57 35 55 35 51L45 30Z" fill="url(#g-tri)" stroke="#141024" stroke-width="2.4" stroke-linejoin="round" />

  {:else if badgeId === 'srv_first_hub'}
    <!-- Escudo Octogonal Ametista & Prata -->
    <defs>
      <linearGradient id="g-oct" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#e2e8f0" />
        <stop offset="100%" stop-color="#64748b" />
      </linearGradient>
    </defs>
    <polygon points="21,8 43,8 56,21 56,43 43,56 21,56 8,43 8,21" fill="url(#g-oct)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="24,15 40,15 49,24 49,40 40,49 24,49 15,40 15,24" fill="#a5b4fc" stroke="#141024" stroke-width="2" stroke-linejoin="round" />
    <polygon points="20,24 28,17 40,17 20,36" fill="#ffffff" opacity="0.45" />

  {:else if badgeId === 'srv_community_explorer'}
    <!-- Três Anéis Orbitais Violeta -->
    <circle cx="32" cy="34" r="14" fill="#94a3b8" stroke="#141024" stroke-width="2.4" />
    <circle cx="20" cy="24" r="11" fill="#8b5cf6" stroke="#141024" stroke-width="2.4" />
    <circle cx="44" cy="24" r="11" fill="#a78bfa" stroke="#141024" stroke-width="2.4" />
    <circle cx="32" cy="45" r="11" fill="#7c3aed" stroke="#141024" stroke-width="2.4" />
    <circle cx="32" cy="33" r="5" fill="#e2e8f0" stroke="#141024" stroke-width="2" />

  {:else if badgeId === 'srv_global_citizen'}
    <!-- Espiral Dourada de Comando -->
    <defs>
      <linearGradient id="g-dynamo" x1="10" y1="10" x2="54" y2="54" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#fef08a" />
        <stop offset="55%" stop-color="#eab308" />
        <stop offset="100%" stop-color="#854d0e" />
      </linearGradient>
    </defs>
    <path d="M12 52L52 12" stroke="#141024" stroke-width="8" stroke-linecap="round" />
    <path d="M12 52L52 12" stroke="#facc15" stroke-width="4" stroke-linecap="round" />
    <circle cx="32" cy="32" r="20" fill="url(#g-dynamo)" stroke="#141024" stroke-width="2.6" />
    <circle cx="32" cy="32" r="12" fill="#fde047" stroke="#141024" stroke-width="2.2" />
    <circle cx="32" cy="32" r="5" fill="#ca8a04" stroke="#141024" stroke-width="2" />

  {:else if badgeId === 'srv_loqui_ambassador'}
    <!-- Estrela Lendária Obsidiana & Rubi -->
    <defs>
      <linearGradient id="g-legend" x1="12" y1="6" x2="52" y2="58" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#cbd5e1" />
        <stop offset="50%" stop-color="#64748b" />
        <stop offset="100%" stop-color="#1e293b" />
      </linearGradient>
    </defs>
    <polygon points="32,4 40,22 56,16 44,32 56,42 38,40 32,60 26,40 8,42 20,32 8,16 24,22" fill="url(#g-legend)" stroke="#141024" stroke-width="2.5" stroke-linejoin="round" />
    <circle cx="32" cy="32" r="7" fill="#ef4444" stroke="#141024" stroke-width="2.2" />
    <circle cx="30" cy="30" r="2.2" fill="#fecaca" />

  {:else}
    <!-- Emblema Padrão (Troféu / Insígnia Loqui) -->
    <defs>
      <linearGradient id="g-default" x1="10" y1="8" x2="54" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="#c4b5fd" />
        <stop offset="50%" stop-color="#8b5cf6" />
        <stop offset="100%" stop-color="#4c1d95" />
      </linearGradient>
    </defs>
    <polygon points="32,6 54,18 54,46 32,58 10,46 10,18" fill="url(#g-default)" stroke="#141024" stroke-width="2.6" stroke-linejoin="round" />
    <polygon points="32,16 37,27 49,28 40,36 42,48 32,42 22,48 24,36 15,28 27,27" fill="#fde047" stroke="#141024" stroke-width="2" stroke-linejoin="round" />
  {/if}
</svg>

<style>
  .enamel-badge-svg {
    display: block;
    flex-shrink: 0;
    filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.35));
    transition: transform 0.18s ease, filter 0.18s ease, opacity 0.18s ease;
  }

  .enamel-badge-svg.locked {
    filter: grayscale(0.7) brightness(0.75) drop-shadow(0 2px 4px rgba(0, 0, 0, 0.25));
    opacity: 0.72;
  }
</style>
