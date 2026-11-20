<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import VoiceStatusBanner from '../voice/VoiceStatusBanner.svelte';
  import UserBar from './UserBar.svelte';

  let clickedVoiceChannelId = $state<string | null>(null);
</script>

<nav class="channel-sidebar" aria-label="Canais do Servidor">
  {#if appState.activeServerId === 'home'}
    <!-- LISTA DE MENSAGENS DIRETAS (DMs) -->
    <div class="channels-content home-nav-content">
      <!-- Seção: Mensagens Diretas (DMs) -->
      <div class="category dm-category">
        <div class="category-header">
          <span class="category-title">DIRECT MESSAGES</span>
          <button class="add-channel-btn" title="Create DM" aria-label="Criar Mensagem Direta">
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
          <button
            class="channel-btn dm-user-btn"
            onclick={() => {
              appState.selectServer('srv_1');
              appState.activeChannelId = 'ch_1';
            }}
          >
            <div class="dm-avatar-wrap">
              <img
                src="https://api.dicebear.com/7.x/bottts/svg?seed=fallen"
                alt="Avatar"
                class="dm-avatar"
              />
              <span class="dm-status online"></span>
            </div>
            <div class="dm-info">
              <span class="dm-name">FallenFan</span>
              <span class="dm-sub">Online no CS2</span>
            </div>
          </button>

          <button
            class="channel-btn dm-user-btn"
            onclick={() => {
              appState.selectServer('srv_1');
              appState.activeChannelId = 'ch_1';
            }}
          >
            <div class="dm-avatar-wrap">
              <img
                src="https://api.dicebear.com/7.x/bottts/svg?seed=ninja"
                alt="Avatar"
                class="dm-avatar"
              />
              <span class="dm-status idle"></span>
            </div>
            <div class="dm-info">
              <span class="dm-name">ShadowNinja</span>
              <span class="dm-sub">Ausente</span>
            </div>
          </button>
        </div>
      </div>
    </div>
  {:else}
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
          <span class="category-title">// ARENAS DE VOZ</span>
          <button
            class="add-channel-btn"
            onclick={() => appState.openCreateChannel('voice')}
            title="Criar Arena de Voz"
            aria-label="Criar Arena de Voz"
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
                    clickedVoiceChannelId = clickedVoiceChannelId === channel.id ? null : channel.id;
                  } else {
                    clickedVoiceChannelId = channel.id;
                  }
                  appState.selectChannel(channel);
                  appState.toggleVoiceChat(true);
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

              <!-- Botão Vermelho de Sair ao Clicar / Conectar no Canal de Voz -->
              {#if channel.id === appState.activeVoiceChannelId}
                <button
                  type="button"
                  class="chan-disconnect-pill-btn"
                  onclick={(e) => {
                    e.stopPropagation();
                    appState.leaveVoiceChannel();
                    clickedVoiceChannelId = null;
                  }}
                  title="Desconectar do canal de voz {channel.name}"
                >
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                    <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
                    <line x1="2" y1="2" x2="22" y2="22" />
                  </svg>
                  <span>Sair</span>
                </button>
              {/if}

              <!-- Ações no Hover do Canal de Voz -->
              <div class="channel-actions-hover voice-actions">
                {#if channel.id === appState.activeVoiceChannelId}
                  <!-- Botão de Desconectar Vermelho Rápido no Hover -->
                  <button
                    type="button"
                    class="chan-action-btn leave-red-action"
                    title="Desconectar do Canal"
                    onclick={(e) => {
                      e.stopPropagation();
                      appState.leaveVoiceChannel();
                      clickedVoiceChannelId = null;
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

            <!-- Usuários Conectados neste Canal de Voz (Imagem 6) -->
            {#if channel.name === 'Jogos' || channel.id === appState.activeVoiceChannelId}
              <div class="connected-users-sublist">
                <!-- MACABRO com badge SKIN -->
                <div class="connected-user-row">
                  <div class="avatar-ring speaking">
                    <img src="https://api.dicebear.com/7.x/bottts/svg?seed=macabro" alt="MACABRO" class="mini-avatar" />
                  </div>
                  <span class="user-name">MACABRO</span>
                  <span class="user-tag-skin">SKIN</span>
                </div>

                <!-- Moisés com badge CS2 -->
                <div class="connected-user-row">
                  <div class="avatar-ring">
                    <img src={appState.currentUser.avatarUrl} alt="Avatar" class="mini-avatar" />
                  </div>
                  <span class="user-name">{appState.currentUser.displayName}</span>
                  <span class="user-tag-cs">CS2</span>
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
    background-color: var(--bg-sidebar-channels, #0b0d13);
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
    user-select: none;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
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
    background: #0b0d13;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.3);
    color: #f3f4f6;
    cursor: pointer;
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
    color: rgba(255, 255, 255, 0.45);
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  .add-channel-btn {
    background: transparent;
    border: none;
    color: #64748b;
    cursor: pointer;
    padding: 2px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .add-channel-btn:hover {
    color: #00f59b;
    background-color: rgba(0, 245, 155, 0.1);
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
    background-color: rgba(255, 255, 255, 0.04);
  }

  .channel-item-wrap.active {
    background: rgba(0, 245, 155, 0.08);
    border-left: 2px solid #00f59b;
    border-top-left-radius: 2px;
    border-bottom-left-radius: 2px;
  }

  .channel-item-wrap.in-call {
    background: rgba(0, 245, 155, 0.12);
    border-left: 2px solid #00f59b;
  }

  .channel-actions-hover {
    position: absolute;
    right: 6px;
    top: 50%;
    transform: translateY(-50%);
    display: none;
    align-items: center;
    gap: 3px;
    background: #0f1218;
    border: 1px solid rgba(255, 255, 255, 0.08);
    padding: 2px 4px;
    border-radius: 6px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
  }

  .channel-item-wrap.active .channel-actions-hover {
    background: #11141c;
    border-color: rgba(0, 245, 155, 0.2);
  }

  .channel-item-wrap:hover .channel-actions-hover {
    display: flex;
  }

  .chan-action-btn {
    background: transparent;
    border: none;
    color: #94a3b8;
    cursor: pointer;
    padding: 3px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s;
  }

  .chan-action-btn:hover {
    color: #00f59b;
    background: rgba(0, 245, 155, 0.15);
  }

  .leave-red-action {
    color: #f87171;
  }

  .leave-red-action:hover {
    background: rgba(239, 68, 68, 0.25) !important;
    color: #ef4444 !important;
  }

  .chan-disconnect-pill-btn {
    position: absolute;
    right: 8px;
    top: 50%;
    transform: translateY(-50%);
    display: flex;
    align-items: center;
    gap: 5px;
    background: rgba(239, 68, 68, 0.2);
    border: 1px solid rgba(239, 68, 68, 0.55);
    color: #f87171;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 6px;
    cursor: pointer;
    box-shadow: 0 0 10px rgba(239, 68, 68, 0.25);
    transition: all 0.15s ease;
    z-index: 2;
    animation: chanLeavePop 0.18s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes chanLeavePop {
    from {
      opacity: 0;
      transform: translateY(-50%) scale(0.9);
    }
    to {
      opacity: 1;
      transform: translateY(-50%) scale(1);
    }
  }

  .chan-disconnect-pill-btn:hover {
    background: #ef4444;
    border-color: #ef4444;
    color: #ffffff;
    box-shadow: 0 0 16px rgba(239, 68, 68, 0.6);
    transform: translateY(-50%) scale(1.05);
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

  .user-tag-skin {
    background: linear-gradient(135deg, #06b6d4, #3b82f6);
    color: #ffffff;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 3px;
    margin-left: 2px;
  }

  .user-tag-cs {
    background: #f59e0b;
    color: #000000;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 3px;
    margin-left: 2px;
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

  .dm-category {
    margin-top: 4px;
  }

  .dm-user-btn {
    padding: 6px 10px;
  }

  .dm-avatar-wrap {
    position: relative;
    width: 32px;
    height: 32px;
    flex-shrink: 0;
  }

  .dm-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background-color: #2b2d31;
  }

  .dm-status {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    border: 2px solid var(--bg-sidebar-channels, #1a1c23);
  }

  .dm-status.online {
    background-color: #10b981;
  }

  .dm-status.idle {
    background-color: #f59e0b;
  }

  .dm-info {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .dm-name {
    font-size: 14px;
    font-weight: 500;
    color: #f2f3f5;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .dm-sub {
    font-size: 11px;
    color: var(--text-muted, #949ba4);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
</style>
