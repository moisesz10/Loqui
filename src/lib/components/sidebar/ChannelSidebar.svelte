<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import VoiceStatusBanner from '../voice/VoiceStatusBanner.svelte';
  import UserBar from './UserBar.svelte';
</script>

<nav class="channel-sidebar" aria-label="Canais do Servidor">
  <!-- Cabeçalho do Servidor -->
  <header class="server-header">
    <h2 class="server-title">{appState.activeServer?.name || 'Servidor'}</h2>
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
    >
      <polyline points="6 9 12 15 18 9" />
    </svg>
  </header>

  <!-- Lista de Canais -->
  <div class="channels-content">
    <!-- Seção de Canais de Texto -->
    <div class="category">
      <div class="category-header">
        <span class="category-title">Canais de Texto</span>
        <button
          class="add-channel-btn"
          onclick={() => appState.openCreateChannel('text')}
          title="Criar Canal de Texto"
          aria-label="Criar Canal de Texto"
        >
          <svg
            width="14"
            height="14"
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
      <div class="channel-group">
        {#each appState.activeServer?.channels.filter((c) => c.type === 'text') || [] as channel (channel.id)}
          <button
            class="channel-btn"
            class:active={channel.id === appState.activeChannelId}
            onclick={() => appState.selectChannel(channel)}
          >
            <span class="channel-icon">#</span>
            <span class="channel-name">{channel.name}</span>
          </button>
        {/each}
      </div>
    </div>

    <!-- Seção de Canais de Voz -->
    <div class="category">
      <div class="category-header">
        <span class="category-title">Canais de Voz</span>
        <button
          class="add-channel-btn"
          onclick={() => appState.openCreateChannel('voice')}
          title="Criar Canal de Voz"
          aria-label="Criar Canal de Voz"
        >
          <svg
            width="14"
            height="14"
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
      <div class="channel-group">
        {#each appState.activeServer?.channels.filter((c) => c.type === 'voice') || [] as channel (channel.id)}
          <button
            class="channel-btn voice"
            class:in-call={channel.id === appState.activeVoiceChannelId}
            onclick={() => appState.selectChannel(channel)}
          >
            <svg
              class="channel-icon-svg"
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
              <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
              <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
            </svg>
            <span class="channel-name">{channel.name}</span>
          </button>

          <!-- Se o usuário atual estiver neste canal de voz, mostra ele aqui -->
          {#if channel.id === appState.activeVoiceChannelId}
            <div class="connected-user-row">
              <div class="avatar-ring" class:speaking={appState.currentUser.isSpeaking}>
                <img src={appState.currentUser.avatarUrl} alt="Avatar" class="mini-avatar" />
              </div>
              <span class="user-name">{appState.currentUser.displayName}</span>
              {#if appState.currentUser.isMuted}
                <svg
                  width="14"
                  height="14"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="#ef4444"
                  stroke-width="2"
                >
                  <line x1="2" y1="2" x2="22" y2="22" />
                  <path d="M18.89 13.23A7.12 7.12 0 0 0 19 12v-2" />
                  <path d="M5 10v2a7 7 0 0 0 12 5" />
                  <line x1="12" y1="19" x2="12" y2="22" />
                  <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V5a3 3 0 0 0-5.94-.6" />
                </svg>
              {/if}
            </div>
          {/if}
        {/each}
      </div>
    </div>
  </div>

  <!-- Banner de Conexão de Voz & Rodapé de Usuário -->
  <VoiceStatusBanner />
  <UserBar />
</nav>

<style>
  .channel-sidebar {
    width: 240px;
    height: 100%;
    background-color: var(--bg-sidebar-channels, #1a1c23);
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
    user-select: none;
    border-right: 1px solid var(--border-subtle, #23272f);
    transition:
      background-color 0.2s ease,
      border-color 0.2s ease;
  }

  .server-header {
    height: 48px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #14161a;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
    color: #f3f4f6;
    cursor: pointer;
  }

  .server-title {
    font-size: 15px;
    font-weight: 700;
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .channels-content {
    flex: 1;
    overflow-y: auto;
    padding: 12px 8px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .category-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 8px 6px 8px;
  }

  .category-title {
    display: block;
    font-size: 11px;
    font-weight: 700;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .add-channel-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    cursor: pointer;
    padding: 2px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition:
      color 0.15s,
      background-color 0.15s;
  }

  .add-channel-btn:hover {
    color: #ffffff;
    background-color: #2b2e38;
  }

  .channel-group {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .channel-btn {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: #9ca3af;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
  }

  .channel-btn:hover {
    background-color: #262934;
    color: #e5e7eb;
  }

  .channel-btn.active {
    background-color: #2e3340;
    color: #ffffff;
    font-weight: 600;
  }

  .channel-btn.voice.in-call {
    color: #10b981;
    background-color: rgba(16, 185, 129, 0.1);
  }

  .channel-icon {
    font-size: 18px;
    color: #6b7280;
    width: 16px;
  }

  .channel-icon-svg {
    color: #6b7280;
    flex-shrink: 0;
  }

  .channel-btn.active .channel-icon {
    color: #ffffff;
  }

  .channel-btn.voice.in-call .channel-icon-svg {
    color: #10b981;
  }

  .channel-name {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .connected-user-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-left: 24px;
    padding: 4px 8px;
    border-radius: 4px;
  }

  .avatar-ring {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: box-shadow 0.15s;
  }

  .avatar-ring.speaking {
    box-shadow: 0 0 0 2px #10b981;
  }

  .mini-avatar {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    display: block;
  }

  .user-name {
    font-size: 13px;
    color: #d1d5db;
    flex: 1;
  }
</style>
