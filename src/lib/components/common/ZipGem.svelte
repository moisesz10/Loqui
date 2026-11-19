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
  class="zip-emerald-svg {className}"
  class:glowing={glow}
>
  <defs>
    <!-- Gradiente Faceta Central -->
    <linearGradient id="gem-center" x1="16" y1="8" x2="16" y2="24" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6ee7b7" />
      <stop offset="50%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#047857" />
    </linearGradient>

    <!-- Gradiente Faceta Superior -->
    <linearGradient id="gem-top" x1="16" y1="2" x2="16" y2="8" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#a7f3d0" />
      <stop offset="100%" stop-color="#34d399" />
    </linearGradient>

    <!-- Gradiente Faceta Inferior -->
    <linearGradient id="gem-bottom" x1="16" y1="24" x2="16" y2="30" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#047857" />
      <stop offset="100%" stop-color="#064e3b" />
    </linearGradient>

    <!-- Gradiente Lateral Esquerdo -->
    <linearGradient id="gem-left" x1="4" y1="16" x2="10" y2="16" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#059669" />
      <stop offset="100%" stop-color="#10b981" />
    </linearGradient>

    <!-- Gradiente Lateral Direito -->
    <linearGradient id="gem-right" x1="22" y1="16" x2="28" y2="16" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#059669" />
    </linearGradient>
  </defs>

  <!-- Contorno Geral da Esmeralda (Octógono Esmeralda Clássico) -->
  <polygon
    points="10,2 22,2 29,9 29,23 22,30 10,30 3,23 3,9"
    fill="#022c22"
    stroke="#34d399"
    stroke-width="1.2"
    stroke-linejoin="round"
  />

  <!-- Faceta Superior Trapézio -->
  <polygon points="10,2 22,2 20,8 12,8" fill="url(#gem-top)" />

  <!-- Faceta Inferior Trapézio -->
  <polygon points="12,24 20,24 22,30 10,30" fill="url(#gem-bottom)" />

  <!-- Faceta Lateral Esquerda -->
  <polygon points="3,9 10,2 12,8 8,16" fill="#059669" />
  <polygon points="3,9 8,16 3,23" fill="#047857" />
  <polygon points="3,23 8,16 12,24 10,30" fill="#064e3b" />

  <!-- Faceta Lateral Direita -->
  <polygon points="22,2 29,9 24,16 20,8" fill="#34d399" />
  <polygon points="29,9 29,23 24,16" fill="#10b981" />
  <polygon points="29,23 22,30 20,24 24,16" fill="#047857" />

  <!-- Mesa Central Facetada (Tampo Plano Brilhante) -->
  <polygon
    points="12,8 20,8 24,16 20,24 12,24 8,16"
    fill="url(#gem-center)"
    stroke="#a7f3d0"
    stroke-width="0.7"
  />

  <!-- Brilho / Reflexo Diagonal de Luz (Highlight) -->
  <polygon points="14,10 18,10 15,22 13,22" fill="#ffffff" opacity="0.35" />

  <!-- Pequeno Sparkle (Estrela de Reflexo no Canto Superior Direito) -->
  <path
    d="M21 7L21.8 8.8L23.6 9.6L21.8 10.4L21 12.2L20.2 10.4L18.4 9.6L20.2 8.8Z"
    fill="#ffffff"
    opacity="0.85"
  />
</svg>

<style>
  .zip-emerald-svg {
    display: inline-block;
    vertical-align: middle;
    filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.4));
    transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  }

  .zip-emerald-svg.glowing {
    filter: drop-shadow(0 0 6px rgba(52, 211, 153, 0.65));
  }

  .zip-emerald-svg:hover {
    transform: scale(1.1) rotate(4deg);
  }
</style>
