<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';
  import LoquiAppIcon from '../common/LoquiAppIcon.svelte';

  function handleSelectIcon(iconId: string) {
    appState.setAppIcon(iconId);
  }

  function handleUnlock() {
    appState.setHomeTab('speed');
    const el = document.getElementById('plans-cards-section');
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  }

  function handleExitPreview() {
    appState.toggleAppIconDrawer(false);
  }
</script>

{#if appState.isAppIconDrawerOpen}
  <!-- Backdrop sutil para fechar ao clicar fora no mobile/telas menores -->
  <div
    class="drawer-backdrop"
    onclick={handleExitPreview}
    role="presentation"
  ></div>

  <!-- Painel Lateral de Ícones do Aplicativo (Conforme Captura 4) -->
  <aside class="app-icons-drawer" aria-label="Seletor de Ícones do Aplicativo">
    <div class="drawer-header">
      <h2 class="drawer-title">Change the Loqui in-app icon, only with Speed.</h2>
      <button class="close-icon-btn" onclick={handleExitPreview} title="Fechar">✕</button>
    </div>

    <!-- Grid de 24 Ícones (3 Colunas) -->
    <div class="icons-scrollable-area">
      <div class="icons-grid-3col">
        {#each APP_ICONS as icon (icon.id)}
          <div class="icon-item-wrap">
            <LoquiAppIcon
              {icon}
              size={58}
              isSelected={appState.selectedAppIconId === icon.id}
              onselect={handleSelectIcon}
            />
          </div>
        {/each}
      </div>

      <!-- Seção: Limited Time App Icons (Vice City / Rockstar Games) -->
      <div class="limited-time-section">
        <h3 class="limited-title">Limited Time App Icons</h3>
        <p class="limited-desc">
          Created by Rockstar Games, this theme is available to everyone through December 13 and to Speed members (excluding Speed Basic) through February 20.
          <button class="learn-more-btn" onclick={() => appState.toggleViceCityTheme()}>Learn more</button>
        </p>

        <!-- Preview Card Vice City -->
        <button type="button" class="limited-preview-card" onclick={() => appState.setAppIcon('vice-city')}>
          <div class="vc-card-thumb">
            <span class="vc-palm">🌴</span>
            <span class="vc-tag">VICE CITY</span>
          </div>
          <div class="vc-card-meta">
            <span class="vc-name">Neon Vice City Icon</span>
            <span class="vc-status">Limited Edition</span>
          </div>
        </button>
      </div>
    </div>

    <!-- Barra de Ações Inferior Fixa -->
    <div class="drawer-bottom-actions">
      <button
        class="unlock-speed-btn"
        onclick={handleUnlock}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
          <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
        </svg>
        <span>{appState.currentUser.isSpeedSubscriber ? 'Speed Active' : 'Unlock with Speed'}</span>
      </button>

      <button class="exit-preview-btn" onclick={handleExitPreview}>
        Exit Preview
      </button>
    </div>
  </aside>
{/if}

<style>
  .drawer-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.4);
    z-index: 990;
    backdrop-filter: blur(2px);
  }

  .app-icons-drawer {
    position: fixed;
    top: 0;
    left: 72px; /* Logo ao lado da ServerSidebar (72px) */
    bottom: 0;
    width: 320px;
    background: #1e1f22;
    border-right: 1px solid #111214;
    z-index: 995;
    display: flex;
    flex-direction: column;
    box-shadow: 12px 0 32px rgba(0, 0, 0, 0.6);
    animation: drawerSlideIn 0.22s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes drawerSlideIn {
    from {
      transform: translateX(-40px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }

  .drawer-header {
    padding: 16px 16px 12px;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  }

  .drawer-title {
    font-size: 13px;
    font-weight: 700;
    color: #dbdee1;
    line-height: 1.4;
    margin: 0;
  }

  .close-icon-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 16px;
    cursor: pointer;
    padding: 2px 6px;
    border-radius: 4px;
    transition: color 0.15s;
  }

  .close-icon-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  .icons-scrollable-area {
    flex: 1;
    overflow-y: auto;
    padding: 16px 14px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .icons-scrollable-area::-webkit-scrollbar {
    width: 6px;
  }

  .icons-scrollable-area::-webkit-scrollbar-thumb {
    background: #111214;
    border-radius: 3px;
  }

  .icons-grid-3col {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    justify-items: center;
  }

  .icon-item-wrap {
    display: flex;
    justify-content: center;
    align-items: center;
  }

  /* Seção Limited Time */
  .limited-time-section {
    background: rgba(0, 0, 0, 0.25);
    border-radius: 8px;
    padding: 12px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .limited-title {
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #f43f5e;
    margin: 0 0 6px;
  }

  .limited-desc {
    font-size: 11px;
    color: #949ba4;
    line-height: 1.4;
    margin: 0 0 10px;
  }

  .learn-more-btn {
    background: none;
    border: none;
    color: #00a8fc;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    padding: 0;
    text-decoration: underline;
  }

  .limited-preview-card {
    display: flex;
    align-items: center;
    gap: 10px;
    background: linear-gradient(135deg, rgba(217, 70, 239, 0.15), rgba(6, 182, 212, 0.15));
    border: 1px solid rgba(217, 70, 239, 0.3);
    border-radius: 8px;
    padding: 8px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .limited-preview-card:hover {
    border-color: #d946ef;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(217, 70, 239, 0.25);
  }

  .vc-card-thumb {
    width: 38px;
    height: 38px;
    border-radius: 8px;
    background: linear-gradient(135deg, #d946ef, #06b6d4);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .vc-palm {
    font-size: 16px;
  }

  .vc-tag {
    font-size: 6px;
    font-weight: 900;
    color: #ffffff;
    letter-spacing: 0.05em;
  }

  .vc-card-meta {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .vc-name {
    font-size: 12px;
    font-weight: 700;
    color: #ffffff;
  }

  .vc-status {
    font-size: 10px;
    color: #a855f7;
    font-weight: 600;
  }

  /* Ações Inferiores */
  .drawer-bottom-actions {
    padding: 12px 14px 16px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    background: #18191c;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .unlock-speed-btn {
    width: 100%;
    padding: 10px;
    background: linear-gradient(135deg, #8E6FFF, #5e30ff);
    color: #ffffff;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(172, 145, 255, 0.3);
    transition: all 0.15s ease;
  }

  .unlock-speed-btn:hover {
    background: linear-gradient(135deg, #5e30ff, #582cdf);
    box-shadow: 0 4px 12px rgba(172, 145, 255, 0.5);
  }

  .exit-preview-btn {
    width: 100%;
    padding: 8px;
    background: #2b2d31;
    color: #dbdee1;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s;
  }

  .exit-preview-btn:hover {
    background: #35373c;
    color: #ffffff;
  }
</style>
