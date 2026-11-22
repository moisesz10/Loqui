<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  let currentAppIcon = $derived(
    APP_ICONS.find((i) => i.id === appState.selectedAppIconId) || APP_ICONS[0],
  );
</script>

<aside class="server-sidebar" aria-label="Lista de Servidores">
  <div class="logo-wrapper">
    <button
      class="server-pill"
      class:active={appState.activeServerId === 'home'}
      onclick={() => appState.selectHome('speed')}
      title="Mensagens Diretas e Loqui Speed ({currentAppIcon.name})"
    >
      <div class="indicator"></div>
      <div class="app-icon {currentAppIcon.extraClass || ''}" style={currentAppIcon.bgStyle}>
        <LoquiLogo
          size={28}
          color={currentAppIcon.logoColor || '#ffffff'}
          glow={currentAppIcon.glow || false}
        />
      </div>
    </button>
  </div>

  <div class="divider"></div>

  <div class="servers-scroll">
    {#each appState.servers as server (server.id)}
      <button
        class="server-pill"
        class:active={server.id === appState.activeServerId}
        onclick={() => appState.selectServer(server.id)}
        title={server.name}
      >
        <div class="indicator"></div>
        <div class="server-avatar">
          {server.iconInitials}
        </div>
      </button>
    {/each}

    <button
      class="add-server-btn"
      title="Adicionar Servidor"
      onclick={() => appState.openCreateServer()}
      aria-label="Criar novo servidor"
    >
      <svg
        width="20"
        height="20"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2.5"
      >
        <line x1="12" y1="5" x2="12" y2="19" />
        <line x1="5" y1="12" x2="19" y2="12" />
      </svg>
    </button>
  </div>
</aside>

<style>
  .server-sidebar {
    width: 72px;
    height: 100%;
    background: #080023;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px 0;
    user-select: none;
    flex-shrink: 0;
    transition: background-color 0.2s ease;
  }

  .logo-wrapper {
    margin-bottom: 8px;
  }

  .app-icon {
    width: 48px;
    height: 48px;
    background: linear-gradient(135deg, #0d0a21, #080023);
    border: 1.5px solid rgba(142, 111, 255, 0.25);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.6);
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .server-pill:hover .app-icon,
  .server-pill.active .app-icon {
    background: linear-gradient(135deg, #0f171e, #06090d);
    border-color: #8E6FFF;
    box-shadow: 0 0 20px rgba(142, 111, 255, 0.45);
    border-radius: 14px;
    transform: scale(1.04);
  }

  .divider {
    width: 32px;
    height: 2px;
    background: linear-gradient(90deg, transparent, rgba(142, 111, 255, 0.3), transparent);
    border-radius: 1px;
    margin: 4px 0 10px 0;
  }

  .servers-scroll {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    width: 100%;
    overflow-y: auto;
  }

  .server-pill {
    position: relative;
    background: transparent;
    border: none;
    padding: 0;
    cursor: pointer;
    display: flex;
    align-items: center;
    width: 100%;
    justify-content: center;
  }

  .indicator {
    position: absolute;
    left: 0;
    width: 4px;
    height: 8px;
    background-color: #ffffff;
    border-radius: 0 4px 4px 0;
    transition: all 0.2s ease;
    opacity: 0;
  }

  .server-pill:hover .indicator {
    opacity: 1;
    height: 20px;
    background-color: #8E6FFF;
    box-shadow: 0 0 10px rgba(142, 111, 255, 0.6);
  }

  .server-pill.active .indicator {
    opacity: 1;
    height: 40px;
    background-color: #8E6FFF;
    box-shadow: 0 0 14px rgba(142, 111, 255, 0.8);
  }

  .server-avatar {
    width: 48px;
    height: 48px;
    background: #080023;
    color: #dbdee1;
    border-radius: 24px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 15px;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .server-pill:hover .server-avatar {
    border-radius: 14px;
    background: #181d26;
    color: #ffffff;
    border-color: rgba(142, 111, 255, 0.4);
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4);
  }

  .server-pill.active .server-avatar {
    border-radius: 14px;
    background: linear-gradient(135deg, #8E6FFF, #5e30ff);
    color: #ffffff;
    border-color: #8E6FFF;
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.4);
  }

  .add-server-btn {
    width: 48px;
    height: 48px;
    background: #0f1217;
    color: #8E6FFF;
    border: 1px dashed rgba(142, 111, 255, 0.3);
    border-radius: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;
    margin-top: 4px;
  }

  .add-server-btn:hover {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #080023;
    border-radius: 14px;
    border-style: solid;
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.5);
  }
</style>
