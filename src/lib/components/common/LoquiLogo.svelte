<script lang="ts">
  interface Props {
    size?: number;
    color?: string;
    glow?: boolean;
  }

  let { size = 28, color = '#ffffff', glow = false }: Props = $props();
</script>

<svg
  width={size}
  height={size}
  viewBox="0 0 100 100"
  fill="none"
  xmlns="http://www.w3.org/2000/svg"
  class="loqui-logo-svg"
  class:glowing={glow}
>
  <!-- Arco Superior do Headset -->
  <path
    d="M 21 48.5 A 29 29 0 0 1 79 48.5"
    stroke={color}
    stroke-width="6.5"
    stroke-linecap="round"
    fill="none"
  />

  <!-- Concha Esquerda (Earcup Esquerdo) -->
  <path
    d="M 19 41 H 22.5 C 23.6 41 24.25 41.7 24.25 42.8 V 62.2 C 24.25 63.3 23.6 64 22.5 64 H 19 C 14.3 64 10.5 60.2 10.5 55.5 V 49.5 C 10.5 44.8 14.3 41 19 41 Z"
    fill={color}
  />

  <!-- Concha Direita (Earcup Direito) -->
  <path
    d="M 81 41 H 77.5 C 76.4 41 75.75 41.7 75.75 42.8 V 62.2 C 75.75 63.3 76.4 64 77.5 64 H 81 C 85.7 64 89.5 60.2 89.5 55.5 V 49.5 C 89.5 44.8 85.7 41 81 41 Z"
    fill={color}
  />

  <!-- Haste Curva do Microfone (Saindo do lado direito para o centro inferior) -->
  <path
    d="M 79 58 A 30.5 30.5 0 0 1 54 81"
    stroke={color}
    stroke-width="6.2"
    stroke-linecap="round"
    fill="none"
  />

  <!-- Cápsula do Microfone -->
  <rect x="44.8" y="76.2" width="14.6" height="9.4" rx="4.7" fill={color} />

  <!-- Balão de Fala Central (Círculo Sólido + Cauda Inferior Esquerda) -->
  <circle cx="50" cy="48.5" r="21.5" fill={color} />
  <polygon points="31.5,58.5 28,72 41,67.5" fill={color} />
</svg>

<style>
  .loqui-logo-svg {
    display: inline-block;
    vertical-align: middle;
    transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  }

  .loqui-logo-svg.glowing {
    filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.22));
  }
</style>
