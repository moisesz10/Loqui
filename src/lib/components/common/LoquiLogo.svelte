<script lang="ts">
  interface Props {
    size?: number;
    color?: string;
    glow?: boolean;
  }

  let { size = 28, color = 'currentColor', glow = false }: Props = $props();
</script>

<svg
  width={size}
  height={size}
  viewBox="0 0 48 48"
  fill="none"
  xmlns="http://www.w3.org/2000/svg"
  class="loqui-logo-svg"
  class:glowing={glow}
>
  <defs>
    <linearGradient id="loqui-grad" x1="4" y1="4" x2="44" y2="44" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ac91ff" />
      <stop offset="50%" stop-color="#8E6FFF" />
      <stop offset="100%" stop-color="#5e30ff" />
    </linearGradient>
    <filter id="neon-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <!-- Headband Arc (Arco superior do Headset) -->
  <path
    d="M10 24C10 14.5 16.5 8 24 8C31.5 8 38 14.5 38 24"
    stroke="url(#loqui-grad)"
    stroke-width="4.5"
    stroke-linecap="round"
  />

  <!-- Top Headband Cushion Accent -->
  <path
    d="M16 11.5C18.2 10.2 21 9.5 24 9.5C27 9.5 29.8 10.2 32 11.5"
    stroke="#ededed"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-opacity="0.88"
  />

  <!-- Left Earcup -->
  <rect x="6" y="21" width="8" height="15" rx="4" fill="url(#loqui-grad)" />
  <rect x="8" y="23" width="4" height="11" rx="2" fill="#080023" />

  <!-- Right Earcup -->
  <rect x="34" y="21" width="8" height="15" rx="4" fill="url(#loqui-grad)" />
  <rect x="36" y="23" width="4" height="11" rx="2" fill="#080023" />

  <!-- Boom Microphone -->
  <path
    d="M10 33C10 39 16 42 22 41.5"
    stroke="url(#loqui-grad)"
    stroke-width="3"
    stroke-linecap="round"
  />

  <!-- Microphone Capsule (Orchid Electric Lime) -->
  <rect x="22" y="39.5" width="7" height="4.5" rx="2.25" fill="#ddff6f" />

  <!-- Sound wave dot -->
  <circle cx="31" cy="41.75" r="1.25" fill="#ddff6f" />
</svg>

<style>
  .loqui-logo-svg {
    display: inline-block;
    vertical-align: middle;
    filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.35));
    transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  }

  .loqui-logo-svg.glowing {
    filter: drop-shadow(0 0 10px rgba(172, 145, 255, 0.65));
  }
</style>
