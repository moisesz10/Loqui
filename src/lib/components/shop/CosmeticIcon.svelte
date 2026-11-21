<script lang="ts">
  interface Props {
    id: string;
    size?: number;
    colorAccent?: string;
    glow?: boolean;
    animated?: boolean;
  }

  let {
    id,
    size = 48,
    colorAccent = '#10b981',
    glow = true,
    animated = false,
  }: Props = $props();
</script>

<div
  class="cosmetic-icon-wrapper"
  class:animated
  style="--accent: {colorAccent}; width: {size}px; height: {size}px;"
>
  {#if glow}
    <div class="icon-ambient-glow"></div>
  {/if}

  <svg
    viewBox="0 0 48 48"
    width={size}
    height={size}
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    class="cosmetic-svg"
  >
    {#if id === 'speed-bolt'}
      <!-- Raio Speed Mítico -->
      <path
        d="M26 4L10 26H24L20 44L38 20H24L26 4Z"
        fill="url(#grad-bolt-{id})"
        stroke={colorAccent}
        stroke-width="1.5"
        stroke-linejoin="round"
      />
      <circle cx="24" cy="24" r="21" stroke={colorAccent} stroke-width="1.5" stroke-dasharray="4 3" opacity="0.4" />
      <defs>
        <linearGradient id="grad-bolt-{id}" x1="10" y1="4" x2="38" y2="44" gradientUnits="userSpaceOnUse">
          <stop stop-color="#10b981" />
          <stop offset="1" stop-color="#06b6d4" />
        </linearGradient>
      </defs>

    {:else if id === 'studio-headset'}
      <!-- Headset Studio Hi-Fi -->
      <path
        d="M10 24C10 16.268 16.268 10 24 10C31.732 10 38 16.268 38 24"
        stroke={colorAccent}
        stroke-width="3"
        stroke-linecap="round"
      />
      <rect x="7" y="22" width="7" height="14" rx="3.5" fill={colorAccent} fill-opacity="0.25" stroke={colorAccent} stroke-width="2" />
      <rect x="34" y="22" width="7" height="14" rx="3.5" fill={colorAccent} fill-opacity="0.25" stroke={colorAccent} stroke-width="2" />
      <path d="M14 34C14 38 18 40 24 40" stroke={colorAccent} stroke-width="2" stroke-linecap="round" />
      <circle cx="24" cy="40" r="2.5" fill={colorAccent} />

    {:else if id === 'trophy'}
      <!-- Troféu 24K Champion -->
      <path
        d="M16 10H32V22C32 26.4183 28.4183 30 24 30C19.5817 30 16 26.4183 16 22V10Z"
        fill="url(#grad-gold-{id})"
        stroke={colorAccent}
        stroke-width="2"
      />
      <path d="M16 14H10C8.89543 14 8 14.8954 8 16V18C8 21.3137 10.6863 24 14 24H16" stroke={colorAccent} stroke-width="2" />
      <path d="M32 14H38C39.1046 14 40 14.8954 40 16V18C40 21.3137 37.3137 24 34 24H32" stroke={colorAccent} stroke-width="2" />
      <path d="M24 30V38M18 38H30" stroke={colorAccent} stroke-width="2.5" stroke-linecap="round" />
      <defs>
        <linearGradient id="grad-gold-{id}" x1="16" y1="10" x2="32" y2="30" gradientUnits="userSpaceOnUse">
          <stop stop-color="#fbbf24" />
          <stop offset="1" stop-color="#d97706" />
        </linearGradient>
      </defs>

    {:else if id === 'singularity' || id === 'cosmic-vortex'}
      <!-- Vórtice Cósmico Singularity -->
      <circle cx="24" cy="24" r="7" fill="#0f0728" stroke={colorAccent} stroke-width="2.5" />
      <ellipse cx="24" cy="24" rx="19" ry="8" stroke={colorAccent} stroke-width="1.8" transform="rotate(-25 24 24)" opacity="0.85" />
      <ellipse cx="24" cy="24" rx="19" ry="8" stroke="#ec4899" stroke-width="1.8" transform="rotate(35 24 24)" opacity="0.6" />
      <circle cx="16" cy="18" r="1.5" fill="#fff" />
      <circle cx="33" cy="29" r="1.5" fill="#fff" />

    {:else if id === 'emerald-ring'}
      <!-- Aura Ring Esmeralda -->
      <circle cx="24" cy="24" r="17" stroke={colorAccent} stroke-width="3" stroke-linecap="round" />
      <circle cx="24" cy="24" r="21" stroke={colorAccent} stroke-width="1.5" stroke-dasharray="3 4" opacity="0.6" />
      <circle cx="36" cy="12" r="3" fill="#34d399" />
      <circle cx="12" cy="36" r="2" fill="#34d399" />

    {:else if id === 'glitch-ring'}
      <!-- Matrix Glitch Ring -->
      <rect x="8" y="8" width="32" height="32" rx="10" stroke={colorAccent} stroke-width="2" stroke-dasharray="8 4" />
      <path d="M14 20H34M10 28H30" stroke={colorAccent} stroke-width="1.5" opacity="0.75" />
      <rect x="18" y="16" width="12" height="16" fill={colorAccent} fill-opacity="0.15" />

    {:else if id === 'crown-gold'}
      <!-- Coroa 24K Gold -->
      <path
        d="M8 34L12 16L20 26L24 12L28 26L36 16L40 34H8Z"
        fill="url(#grad-crown-{id})"
        stroke={colorAccent}
        stroke-width="2"
        stroke-linejoin="round"
      />
      <circle cx="12" cy="14" r="2" fill="#fef08a" />
      <circle cx="24" cy="10" r="2.5" fill="#fef08a" />
      <circle cx="36" cy="14" r="2" fill="#fef08a" />
      <rect x="8" y="34" width="32" height="4" rx="2" fill={colorAccent} />
      <defs>
        <linearGradient id="grad-crown-{id}" x1="8" y1="12" x2="40" y2="34" gradientUnits="userSpaceOnUse">
          <stop stop-color="#f59e0b" />
          <stop offset="1" stop-color="#b45309" />
        </linearGradient>
      </defs>

    {:else if id === 'soundwave'}
      <!-- Espectro Soundwave -->
      <path d="M8 24V24M14 18V30M20 12V36M24 8V40M28 14V34M34 18V30M40 24V24" stroke={colorAccent} stroke-width="3" stroke-linecap="round" />
      <circle cx="24" cy="24" r="21" stroke={colorAccent} stroke-width="1" stroke-dasharray="2 3" opacity="0.3" />

    {:else if id === 'crosshair'}
      <!-- Mira Tática FPS -->
      <circle cx="24" cy="24" r="16" stroke={colorAccent} stroke-width="2" />
      <circle cx="24" cy="24" r="4" stroke={colorAccent} stroke-width="1.5" />
      <path d="M24 4V12M24 36V44M4 24H12M36 24H44" stroke={colorAccent} stroke-width="2.5" stroke-linecap="round" />

    {:else if id === 'lightning-effect'}
      <!-- Efeito Raios de Perfil -->
      <path d="M22 6L14 24H24L20 42L34 20H24L28 6H22Z" fill={colorAccent} fill-opacity="0.2" stroke={colorAccent} stroke-width="2" />
      <path d="M12 10L6 18H12L8 28L18 16H12L14 10H12Z" fill={colorAccent} opacity="0.6" />
      <path d="M36 20L30 28H36L32 38L42 26H36L38 20H36Z" fill={colorAccent} opacity="0.6" />

    {:else if id === 'equalizer-effect'}
      <!-- Equalizador Reativo -->
      <rect x="6" y="24" width="5" height="16" rx="2.5" fill={colorAccent} />
      <rect x="14" y="14" width="5" height="26" rx="2.5" fill={colorAccent} />
      <rect x="22" y="8" width="5" height="32" rx="2.5" fill={colorAccent} />
      <rect x="30" y="18" width="5" height="22" rx="2.5" fill={colorAccent} />
      <rect x="38" y="26" width="5" height="14" rx="2.5" fill={colorAccent} />

    {:else if id === 'cyber-rain'}
      <!-- Cascata Cyber Rain -->
      <path d="M12 6V22M12 30V38M20 10V34M28 4V18M28 26V42M36 12V32" stroke={colorAccent} stroke-width="2.5" stroke-linecap="round" stroke-dasharray="4 6" />

    {:else if id === 'supernova'}
      <!-- Faíscas Supernova -->
      <circle cx="24" cy="24" r="6" fill={colorAccent} />
      <path d="M24 4V14M24 34V44M4 24H14M34 24H44M10 10L17 17M31 31L38 38M38 10L31 17M17 31L10 38" stroke={colorAccent} stroke-width="2" stroke-linecap="round" />

    {:else if id === 'tactical-radio'}
      <!-- Rádio Tático -->
      <rect x="14" y="14" width="20" height="26" rx="4" fill="#18201a" stroke={colorAccent} stroke-width="2" />
      <path d="M18 6V14" stroke={colorAccent} stroke-width="3" stroke-linecap="round" />
      <circle cx="24" cy="24" r="5" stroke={colorAccent} stroke-width="2" />
      <path d="M18 34H30" stroke={colorAccent} stroke-width="2" stroke-linecap="round" />

    {:else if id === 'retro-arcade'}
      <!-- Joystick Retrô Arcade -->
      <rect x="8" y="14" width="32" height="22" rx="5" fill="#20111a" stroke={colorAccent} stroke-width="2" />
      <path d="M16 22V28M13 25H19" stroke={colorAccent} stroke-width="2" stroke-linecap="round" />
      <circle cx="31" cy="23" r="2.5" fill={colorAccent} />
      <circle cx="35" cy="27" r="2.5" fill="#f43f5e" />

    {:else if id === 'cyber-future'}
      <!-- Onda Sonora Hi-Tech Future -->
      <circle cx="24" cy="24" r="18" stroke={colorAccent} stroke-width="1.5" stroke-dasharray="6 3" />
      <path d="M14 24C16 16 20 16 22 24C24 32 28 32 30 24C32 16 34 20 36 24" stroke={colorAccent} stroke-width="2.5" stroke-linecap="round" />

    {:else if id === 'voucher'}
      <!-- Voucher / Passe de Acesso -->
      <rect x="8" y="12" width="32" height="24" rx="4" fill="url(#grad-voucher-{id})" stroke={colorAccent} stroke-width="2" />
      <path d="M18 12V36" stroke="#09130f" stroke-width="2" stroke-dasharray="2 3" />
      <path d="M26 18L23 24H27L24 30" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
      <defs>
        <linearGradient id="grad-voucher-{id}" x1="8" y1="12" x2="40" y2="36" gradientUnits="userSpaceOnUse">
          <stop stop-color="#10b981" />
          <stop offset="1" stop-color="#047857" />
        </linearGradient>
      </defs>

    {:else if id === 'badge-hunter'}
      <!-- Distintivo Caçador de Quests -->
      <polygon points="24,6 38,14 38,30 24,42 10,30 10,14" fill="#291a05" stroke={colorAccent} stroke-width="2.5" />
      <path d="M24 14L28 22H20L24 14Z" fill={colorAccent} />
      <circle cx="24" cy="28" r="3" fill="#fef08a" />

    {:else}
      <!-- Insígnia Pioneiro Default -->
      <polygon points="24,6 38,14 38,30 24,42 10,30 10,14" fill="#0f1929" stroke={colorAccent} stroke-width="2.5" />
      <circle cx="24" cy="24" r="7" stroke={colorAccent} stroke-width="2" />
      <circle cx="24" cy="24" r="3" fill="#93c5fd" />
    {/if}
  </svg>
</div>

<style>
  .cosmetic-icon-wrapper {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 12px;
    background: radial-gradient(circle at center, rgba(255, 255, 255, 0.04) 0%, transparent 75%);
    flex-shrink: 0;
  }

  .icon-ambient-glow {
    position: absolute;
    inset: -4px;
    border-radius: 16px;
    background: radial-gradient(circle, var(--accent) 0%, transparent 70%);
    opacity: 0.22;
    filter: blur(8px);
    pointer-events: none;
    transition: opacity 0.3s ease;
  }

  .cosmetic-icon-wrapper:hover .icon-ambient-glow {
    opacity: 0.45;
  }

  .cosmetic-svg {
    display: block;
    filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.5));
    transition: transform 0.25s ease;
  }

  .cosmetic-icon-wrapper:hover .cosmetic-svg {
    transform: scale(1.08);
  }

  .animated .cosmetic-svg {
    animation: floatIcon 3.5s ease-in-out infinite alternate;
  }

  @keyframes floatIcon {
    0% {
      transform: translateY(0px) rotate(0deg);
    }
    100% {
      transform: translateY(-3px) rotate(1.5deg);
    }
  }
</style>
