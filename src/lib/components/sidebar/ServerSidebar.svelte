<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
</script>

<aside class="server-sidebar" aria-label="Lista de Servidores">
  <div class="logo-wrapper">
    <button
      class="server-pill"
      class:active={appState.activeServerId === 'home'}
      onclick={() => appState.selectHome('loqui-pro')}
      title="Mensagens Diretas e Loqui Pro"
    >
      <div class="indicator"></div>
      <div class="app-icon">
        <svg
          width="24"
          height="24"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
          <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
          <line x1="12" y1="19" x2="12" y2="22" />
        </svg>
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
    background-color: var(--bg-sidebar-servers, #121316);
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
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #ffffff;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
  }

  .divider {
    width: 32px;
    height: 2px;
    background-color: #27272a;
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
  }

  .server-pill.active .indicator {
    opacity: 1;
    height: 40px;
    background-color: #10b981;
  }

  .server-avatar {
    width: 48px;
    height: 48px;
    background-color: #1f2127;
    color: #d1d5db;
    border-radius: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 15px;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  }

  .server-pill:hover .server-avatar {
    background-color: #2d3139;
    border-radius: 16px;
    color: #ffffff;
  }

  .server-pill.active .server-avatar {
    background-color: #10b981;
    color: #ffffff;
    border-radius: 16px;
  }

  .add-server-btn {
    width: 48px;
    height: 48px;
    background-color: #1f2127;
    color: #10b981;
    border: 1px dashed #374151;
    border-radius: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .add-server-btn:hover {
    background-color: #10b981;
    color: #ffffff;
    border-style: solid;
    border-color: #10b981;
    border-radius: 16px;
  }
</style>
