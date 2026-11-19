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
    if (!appState.currentUser.isSpeedSubscriber) {
      alert(
        '🎨 Ícones personalizados de aplicativo são exclusivos para assinantes do Loqui Speed ou Speed Pro! Assine para desbloquear todos os 21 temas de ícones.',
      );
      appState.setHomeTab('speed');
      return;
    }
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

  {#if !appState.currentUser.isSpeedSubscriber && icon.id !== 'default'}
    <div class="lock-indicator-badge" title="Requer Loqui Speed">
      <svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor" stroke="none">
        <path
          d="M19 11h-1V7c0-3.31-2.69-6-6-6S6 3.69 6 7v4H5c-1.1 0-2 .9-2 2v8c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2v-8c0-1.1-.9-2-2-2zm-9-4c0-1.66 1.34-3 3-3s3 1.34 3 3v4H10V7z"
        />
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

  .lock-indicator-badge {
    position: absolute;
    bottom: 4px;
    right: 4px;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.7);
    color: #fbbf24;
    display: flex;
    align-items: center;
    justify-content: center;
    backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 255, 255, 0.15);
  }

  /* Estilos especiais de textura */
  :global(.manga-burst) {
    background:
      radial-gradient(circle, #ffffff 30%, transparent 70%),
      repeating-conic-gradient(from 0deg, #000 0deg 10deg, #fff 10deg 20deg) !important;
  }
</style>
