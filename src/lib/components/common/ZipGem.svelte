<script lang="ts">
  interface Props {
    size?: number;
    glow?: boolean;
    class?: string;
  }

  let { size = 20, glow = true, class: className = '' }: Props = $props();
</script>

<svg
  width={size}
  height={size}
  viewBox="0 0 32 32"
  fill="none"
  xmlns="http://www.w3.org/2000/svg"
  class="zip-orchid-svg {className}"
  class:glowing={glow}
>
  <defs>
    <!-- Gradiente Faceta Central (Orchid Lavender -> Violet) -->
    <linearGradient id="gem-center" x1="16" y1="8" x2="16" y2="24" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#c4b5fd" />
      <stop offset="50%" stop-color="#8E6FFF" />
      <stop offset="100%" stop-color="#5e30ff" />
    </linearGradient>

    <!-- Gradiente Faceta Superior -->
    <linearGradient id="gem-top" x1="16" y1="2" x2="16" y2="8" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ededed" />
      <stop offset="100%" stop-color="#ac91ff" />
    </linearGradient>

    <!-- Gradiente Faceta Inferior -->
    <linearGradient id="gem-bottom" x1="16" y1="24" x2="16" y2="30" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#5e30ff" />
      <stop offset="100%" stop-color="#24113d" />
    </linearGradient>
  </defs>

  <!-- Contorno Geral Octogonal -->
  <polygon
    points="10,2 22,2 29,9 29,23 22,30 10,30 3,23 3,9"
    fill="#0d0a21"
    stroke="#ac91ff"
    stroke-width="1.2"
    stroke-linejoin="round"
  />

  <!-- Faceta Superior Trapézio -->
  <polygon points="10,2 22,2 20,8 12,8" fill="url(#gem-top)" />

  <!-- Faceta Inferior Trapézio -->
  <polygon points="12,24 20,24 22,30 10,30" fill="url(#gem-bottom)" />

  <!-- Faceta Lateral Esquerda -->
  <polygon points="3,9 10,2 12,8 8,16" fill="#7655dd" />
  <polygon points="3,9 8,16 3,23" fill="#582cdf" />
  <polygon points="3,23 8,16 12,24 10,30" fill="#352154" />

  <!-- Faceta Lateral Direita -->
  <polygon points="22,2 29,9 24,16 20,8" fill="#ac91ff" />
  <polygon points="29,9 29,23 24,16" fill="#8E6FFF" />
  <polygon points="29,23 22,30 20,24 24,16" fill="#5e30ff" />

  <!-- Mesa Central Facetada -->
  <polygon
    points="12,8 20,8 24,16 20,24 12,24 8,16"
    fill="url(#gem-center)"
    stroke="#ededed"
    stroke-width="0.7"
  />

  <!-- Brilho Diagonal -->
  <polygon points="14,10 18,10 15,22 13,22" fill="#ffffff" opacity="0.38" />

  <!-- Sparkle Lime (Orchid Accent) -->
  <path
    d="M21 7L21.8 8.8L23.6 9.6L21.8 10.4L21 12.2L20.2 10.4L18.4 9.6L20.2 8.8Z"
    fill="#ddff6f"
    opacity="0.95"
  />
</svg>

<style>
  .zip-orchid-svg {
    display: inline-block;
    vertical-align: middle;
    flex-shrink: 0;
    transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .zip-orchid-svg.glowing {
    filter: drop-shadow(0 0 7px rgba(172, 145, 255, 0.65));
  }
</style>
