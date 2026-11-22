<script lang="ts">
  import LoquiLogo from './LoquiLogo.svelte';
  import { appState } from '../../services/app-state.svelte';
  import type { AppIconDefinition } from '../../domain/models/app-icons';

  interface Props {
    icon: AppIconDefinition;
    size?: number;
    isSelected?: boolean;
    onselect?: (id: string) => void;
  }

  let { icon, size = 68, isSelected = false, onselect }: Props = $props();

  function handleClick() {
    appState.setAppIcon(icon.id);
    if (onselect) {
      onselect(icon.id);
    }
  }
</script>

<button
  class="app-icon-squircle {icon.extraClass || ''}"
  class:selected={isSelected}
  style="{icon.bgStyle}; width: {size}px; height: {size}px;"
  onclick={handleClick}
  title="{icon.name} {!appState.currentUser.isSpeedSubscriber ? '(Exclusivo Loqui Speed)' : ''}"
  aria-label={icon.name}
>
  <div class="logo-inner">
    <LoquiLogo
      size={Math.round(size * 0.58)}
      color={icon.logoColor || '#ffffff'}
      glow={icon.glow || false}
    />
  </div>

  {#if isSelected}
    <div class="selected-check-badge">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="3">
        <polyline points="20 6 9 17 4 12" />
      </svg>
    </div>
  {/if}
</button>

<style>
  .app-icon-squircle {
    position: relative;
    border-radius: 16px;
    border: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0;
    transition: all 0.18s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    overflow: hidden;
  }

  .app-icon-squircle:hover {
    transform: translateY(-2px) scale(1.04);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4);
  }

  .app-icon-squircle.selected {
    box-shadow:
      0 0 0 3px #5865f2,
      0 6px 16px rgba(88, 101, 242, 0.4);
  }

  .logo-inner {
    display: flex;
    align-items: center;
    justify-content: center;
    pointer-events: none;
  }

  .selected-check-badge {
    position: absolute;
    top: 4px;
    right: 4px;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: #5865f2;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid #111214;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.4);
  }

  /* Estilos especiais de textura */
  :global(.manga-burst) {
    background:
      radial-gradient(circle, #ffffff 30%, transparent 70%),
      repeating-conic-gradient(from 0deg, #000 0deg 10deg, #fff 10deg 20deg) !important;
  }
</style>
