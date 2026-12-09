<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import VoiceStatusBanner from '../voice/VoiceStatusBanner.svelte';
  import UserBar from './UserBar.svelte';

  let isServerMenuOpen = $state(false);
</script>

<nav class="channel-sidebar" aria-label="Canais do Servidor">
  {#if appState.activeServerId === 'home'}
    <!-- LISTA DE MENSAGENS DIRETAS (DMs) -->
    <div class="channels-content home-nav-content">
      <!-- Seção: Mensagens Diretas (DMs) -->
      <div class="category dm-category">
        <div class="category-header">
          <span class="category-title">// MENSAGENS DIRETAS</span>
          <button
            class="add-channel-btn"
            title="Nova Mensagem Direta"
            aria-label="Criar Mensagem Direta"
            onclick={() => appState.setHomeTab('friends')}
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
          {#if appState.dmConversations.length === 0}
            <div class="empty-dms-box">
              <span class="empty-dms-text">Nenhuma mensagem direta recente.</span>
            </div>
          {:else}
            {#each appState.dmConversations as dm (dm.id)}
              <div
                class="channel-item-wrap"
                class:active={appState.homeTab === 'dms' && appState.activeDmUserId === dm.id}
              >
                <button
                  type="button"
                  class="channel-btn dm-item-btn"
                  class:active={appState.homeTab === 'dms' && appState.activeDmUserId === dm.id}
                  onclick={() => appState.openDirectMessage(dm)}
                >
                  <div class="dm-avatar-wrap">
                    <img src={dm.avatar} alt={dm.name} class="dm-avatar-mini" />
                    <span class="dm-status-pip {dm.status}"></span>
                  </div>
                  <span class="channel-name">{dm.name}</span>
                </button>

                <div class="channel-actions-hover">
                  <button
                    type="button"
                    class="chan-action-btn"
                    title="Fechar conversa"
                    aria-label="Fechar conversa com {dm.name}"
                    onclick={(e) => {
                      e.stopPropagation();
                      appState.closeDirectMessage(dm.id);
                    }}
                  >
                    ✕
                  </button>
                </div>
              </div>
            {/each}
          {/if}
        </div>
      </div>
    </div>
  {:else}
    <!-- Cabeçalho do Servidor (com menu real de Convite & Canais) -->
    <div class="server-header-wrap">
      <button
        type="button"
        class="server-header"
        onclick={() => (isServerMenuOpen = !isServerMenuOpen)}
        aria-expanded={isServerMenuOpen}
      >
        <h2 class="server-title">{appState.activeServer?.name || 'Servidor'}</h2>
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          style="transform: rotate({isServerMenuOpen ? '180deg' : '0deg'}); transition: transform 0.15s;"
        >
          <polyline points="6 9 12 15 18 9" />
        </svg>
      </button>

      {#if isServerMenuOpen}
        <div
          class="server-menu-backdrop"
          onclick={() => (isServerMenuOpen = false)}
          role="presentation"
        ></div>
        <div class="server-header-menu" role="menu">
          <button
            type="button"
            class="server-menu-item primary"
            onclick={() => {
              isServerMenuOpen = false;
              appState.openInviteModal();
            }}
          >
            <span>🔗 Convidar Amigos (Link)</span>
          </button>
          <button
            type="button"
            class="server-menu-item"
            onclick={() => {
              isServerMenuOpen = false;
              appState.openServerSettings();
            }}
          >
            <span>⚙️ Configurações &amp; Membros</span>
          </button>
          <button
            type="button"
            class="server-menu-item"
            onclick={() => {
              isServerMenuOpen = false;
              appState.openCreateChannel('text');
            }}
          >
            <span># Criar Canal de Texto</span>
          </button>
          <button
            type="button"
            class="server-menu-item"
            onclick={() => {
              isServerMenuOpen = false;
              appState.openCreateChannel('voice');
            }}
          >
            <span>🔊 Criar Sala de Voz</span>
          </button>
        </div>
      {/if}
    </div>

    <!-- Lista de Canais -->
    <div class="channels-content">
      <!-- Seção de Canais de Texto -->
      <div class="category">
        <div class="category-header">
          <span class="category-title">// CANAIS DE TEXTO</span>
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
            <div class="channel-item-wrap" class:active={channel.id === appState.activeChannelId}>
              <button
                type="button"
                class="channel-btn"
                class:active={channel.id === appState.activeChannelId}
                onclick={() => appState.selectChannel(channel)}
              >
                <span class="channel-icon">#</span>
                <span class="channel-name">{channel.name}</span>
              </button>

              <div class="channel-actions-hover">
                <!-- Convidar Amigos -->
                <button
                  type="button"
                  class="chan-action-btn"
                  title="Criar Convite"
                  aria-label="Criar Convite para #{channel.name}"
                  onclick={(e) => {
                    e.stopPropagation();
                    appState.openInviteModal(channel.id);
                  }}
                >
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                    <circle cx="8.5" cy="7" r="4" />
                    <line x1="20" y1="8" x2="20" y2="14" />
                    <line x1="23" y1="11" x2="17" y2="11" />
                  </svg>
                </button>

                <!-- Editar Canal (Gear) -->
                <button
                  type="button"
                  class="chan-action-btn"
                  title="Editar Canal"
                  aria-label="Editar Canal #{channel.name}"
                  onclick={(e) => {
                    e.stopPropagation();
                    appState.openEditChannel(channel.id);
                  }}
                >
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="3" />
                    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
                  </svg>
                </button>
              </div>
            </div>
          {/each}
        </div>
      </div>

      <!-- Seção de Canais de Voz -->
      <div class="category">
        <div class="category-header">
          <span class="category-title">// CANAIS DE VOZ</span>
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
            <div class="channel-item-wrap voice-item-wrap" class:in-call={channel.id === appState.activeVoiceChannelId}>
              <button
                type="button"
                class="channel-btn voice"
                class:in-call={channel.id === appState.activeVoiceChannelId}
                onclick={() => {
                  if (channel.id === appState.activeVoiceChannelId) {
                    appState.leaveVoiceChannel();
                  } else {
                    appState.selectChannel(channel);
                    appState.toggleVoiceChat(true);
                  }
                }}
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
                {#if channel.name === 'Jogos'}
                  <span class="voice-channel-time">18:38</span>
                {/if}
              </button>

              <!-- Ações no Hover do Canal de Voz -->
              <div class="channel-actions-hover voice-actions">
                {#if channel.id === appState.activeVoiceChannelId}
                  <!-- Botão de Desconectar Vermelho Rápido no Hover -->
                  <button
                    type="button"
                    class="chan-action-btn leave-red-action"
                    title="Desconectar do Canal"
                    aria-label="Desconectar do Canal {channel.name}"
                    onclick={(e) => {
                      e.stopPropagation();
                      appState.leaveVoiceChannel();
                    }}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                      <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
                      <line x1="2" y1="2" x2="22" y2="22" />
                    </svg>
                  </button>
                {/if}
                <!-- 1. Ícone de Chat de Texto (Imagem 1) -->
                <button
                  type="button"
                  class="chan-action-btn"
                  title="Abrir Chat de Texto"
                  aria-label="Abrir Chat de Texto de {channel.name}"
                  onclick={(e) => {
                    e.stopPropagation();
                    appState.selectChannel(channel);
                    appState.toggleVoiceChat(true);
                  }}
                >
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z" />
                  </svg>
                </button>

                <!-- 2. Ícone de Convidar Amigos 👤+ (Imagem 1) -->
                <button
                  type="button"
                  class="chan-action-btn"
                  title="Convidar para o Canal"
                  aria-label="Convidar para o Canal {channel.name}"
                  onclick={(e) => {
                    e.stopPropagation();
                    appState.openInviteModal(channel.id);
                  }}
                >
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                    <circle cx="8.5" cy="7" r="4" />
                    <line x1="20" y1="8" x2="20" y2="14" />
                    <line x1="23" y1="11" x2="17" y2="11" />
                  </svg>
                </button>

                <!-- 3. Ícone de Configurações ⚙️ (Editar Canal - Imagem 1) -->
                <button
                  type="button"
                  class="chan-action-btn"
                  title="Editar Canal"
                  aria-label="Editar Canal {channel.name}"
                  onclick={(e) => {
                    e.stopPropagation();
                    appState.openEditChannel(channel.id);
                  }}
                >
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="3" />
                    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
                  </svg>
                </button>
              </div>
            </div>

            <!-- Usuários Conectados neste Canal de Voz (você + amigos em tempo real) -->
            {#if channel.id === appState.activeVoiceChannelId || appState.getVoicePeers(channel.id).length > 0}
              <div class="connected-users-sublist">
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
                {#each appState.getVoicePeers(channel.id) as peer (peer.userId)}
                  <div class="connected-user-row">
                    <div class="avatar-ring">
                      <img src={peer.avatarUrl || '/loqui-logo.svg'} alt={peer.displayName} class="mini-avatar" />
                    </div>
                    <span class="user-name">{peer.displayName}</span>
                  </div>
                {/each}
              </div>
            {/if}
          {/each}
        </div>
      </div>
    </div>
  {/if}

  <!-- Banner de Conexão de Voz & Rodapé de Usuário -->
  <VoiceStatusBanner />
  <UserBar />
</nav>

<style>
  .channel-sidebar {
    width: 240px;
    height: 100%;
    background-color: var(--bg-sidebar-channels, #0d0a21);
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
    user-select: none;
    border-right: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.05));
    transition:
      background-color 0.2s ease,
      border-color 0.2s ease;
  }

  .server-header-wrap {
    position: relative;
  }

  .server-header {
    width: 100%;
    height: 56px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg-sidebar-channels, #0d0a21);
    border: none;
    border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.05));
    color: var(--text-primary, #f3f4f6);
    cursor: pointer;
    text-align: left;
  }

  .server-header:hover {
    background: rgba(172, 145, 255, 0.08);
  }

  .server-menu-backdrop {
    position: fixed;
    inset: 0;
    z-index: 90;
  }

  .server-header-menu {
    position: absolute;
    top: 58px;
    left: 10px;
    right: 10px;
    background: #120d2b;
    border: 1px solid rgba(172, 145, 255, 0.25);
    border-radius: 12px;
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.65);
    z-index: 100;
  }

  .server-menu-item {
    width: 100%;
    padding: 9px 10px;
    border-radius: 8px;
    border: none;
    background: transparent;
    color: #ededed;
    font-size: 0.84rem;
    font-weight: 500;
    text-align: left;
    cursor: pointer;
  }

  .server-menu-item:hover {
    background: rgba(172, 145, 255, 0.14);
  }

  .server-menu-item.primary {
    color: #c4b5fd;
    font-weight: 600;
  }

  .server-menu-item.primary:hover {
    background: rgba(104, 51, 255, 0.3);
    color: #ffffff;
  }

  .server-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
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
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    font-weight: 700;
    color: var(--text-muted, rgba(255, 255, 255, 0.45));
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  .add-channel-btn {
    background: transparent;
    border: none;
    color: var(--text-muted, #9999a7);
    cursor: pointer;
    padding: 2px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .add-channel-btn:hover {
    color: #6833ff;
    background-color: var(--bg-hover, rgba(142, 111, 255, 0.1));
  }

  .channel-group {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .channel-item-wrap {
    position: relative;
    display: flex;
    align-items: center;
    border-radius: 6px;
    transition: all 0.15s ease;
    border-left: 2px solid transparent;
  }

  .channel-item-wrap:hover {
    background-color: var(--bg-hover, rgba(255, 255, 255, 0.04));
  }

  .channel-item-wrap.active {
    background: var(--bg-active, rgba(142, 111, 255, 0.08));
    border-left: 2px solid #6833ff;
    border-top-left-radius: 2px;
    border-bottom-left-radius: 2px;
  }

  .channel-item-wrap.in-call {
    background: var(--bg-active, rgba(142, 111, 255, 0.12));
    border-left: 2px solid #6833ff;
  }

  .channel-actions-hover {
    position: absolute;
    right: 6px;
    top: 50%;
    transform: translateY(-50%);
    display: none;
    align-items: center;
    gap: 3px;
    background: var(--bg-card, #0f1218);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    padding: 2px 4px;
    border-radius: 6px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
  }

  .channel-item-wrap.active .channel-actions-hover,
  .channel-item-wrap.in-call .channel-actions-hover,
  .channel-item-wrap:hover .channel-actions-hover {
    display: flex;
  }

  .chan-action-btn {
    background: transparent;
    border: none;
    color: var(--text-secondary, #babcd8);
    cursor: pointer;
    padding: 3px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s;
  }

  .chan-action-btn:hover {
    color: #6833ff;
    background: var(--bg-hover, rgba(142, 111, 255, 0.15));
  }

  .leave-red-action {
    color: #f87171;
  }

  .leave-red-action:hover {
    background: rgba(239, 68, 68, 0.25) !important;
    color: #ef4444 !important;
  }

  .voice-channel-time {
    font-size: 11px;
    color: #949ba4;
    margin-left: auto;
    font-weight: 600;
  }

  .connected-users-sublist {
    display: flex;
    flex-direction: column;
    gap: 2px;
    margin-bottom: 4px;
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
    color: var(--text-secondary, #9ca3af);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
  }

  .channel-btn:hover {
    background-color: var(--bg-hover, rgba(172, 145, 255, 0.08));
    color: var(--text-primary, #e5e7eb);
  }

  .channel-btn.active {
    background-color: transparent;
    color: var(--text-primary, #ffffff);
    font-weight: 700;
  }

  .channel-btn.voice.in-call {
    color: #6833ff;
    background-color: var(--bg-active, rgba(172, 145, 255, 0.1));
  }

  .channel-icon {
    font-size: 18px;
    color: var(--text-muted, #6b7280);
    width: 16px;
  }

  .channel-icon-svg {
    color: var(--text-muted, #6b7280);
    flex-shrink: 0;
  }

  .channel-btn.active .channel-icon {
    color: #6833ff;
  }

  .channel-btn.voice.in-call .channel-icon-svg {
    color: #6833ff;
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
    box-shadow: 0 0 0 2px #8E6FFF;
  }

  .mini-avatar {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    display: block;
  }

  .user-name {
    font-size: 13px;
    color: var(--text-primary, #d1d5db);
    flex: 1;
  }

  .dm-category {
    margin-top: 4px;
  }

  .empty-dms-box {
    padding: 16px 12px;
    text-align: center;
  }

  .empty-dms-text {
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .dm-avatar-wrap {
    position: relative;
    width: 24px;
    height: 24px;
    flex-shrink: 0;
  }

  .dm-avatar-mini {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
    display: block;
  }

  .dm-status-pip {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #22c55e;
    border: 1.5px solid var(--bg-sidebar-channels, #0d0a21);
  }
</style>
