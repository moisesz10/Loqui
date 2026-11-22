<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { audioManager } from '../../services/audio-manager';

  // O HUD flutuante só aparece se o usuário está conectado em voz,
  // mas NÃO está com a tela cheia de voz (VoiceRoomStage) aberta.
  let isConnectedToVoice = $derived(!!appState.activeVoiceChannelId);
  let isViewingVoiceRoom = $derived(appState.activeChannel?.type === 'voice');

  let shouldShowHUD = $derived(isConnectedToVoice && !isViewingVoiceRoom);

  let activeChannel = $derived(appState.activeVoiceChannel);
  let connectedUsers = $derived(activeChannel?.connectedUsers || []);

  function handleOpenVoiceStage(): void {
    if (appState.activeVoiceChannelId) {
      // Abre o canal de voz em destaque
      const targetChannelId = appState.activeVoiceChannelId;
      for (const server of appState.servers) {
        const found = server.channels.find((c) => c.id === targetChannelId);
        if (found) {
          appState.selectServer(server.id);
          appState.selectChannel(found);
          return;
        }
      }
    }
  }
</script>

{#if shouldShowHUD && activeChannel}
  <aside
    class="floating-voice-hud"
    class:pinned={appState.isGameOverlayPinned}
    aria-label="Controle de Voz Flutuante Gaming"
  >
    <div class="hud-capsule">
      <!-- Indicador de Status RTC & Canal -->
      <button
        type="button"
        class="hud-channel-info-btn"
        onclick={handleOpenVoiceStage}
        title="Clique para abrir a Sala de Voz em tela cheia"
      >
        <div class="hud-signal-radar">
          <span class="radar-wave"></span>
          <span class="radar-dot"></span>
        </div>
        <div class="hud-text-block">
          <div class="hud-channel-name">
            <span class="hud-vol-icon">🔊</span>
            <span class="hud-name-truncate">{activeChannel.name}</span>
          </div>
          <div class="hud-connection-status">
            <span class="hud-rtc-tag">RTC CONECTADO</span>
            <span class="hud-ping-dot">•</span>
            <span class="hud-ping">{appState.pingMs}ms</span>
          </div>
        </div>
      </button>

      <!-- Lista de Avatars Falando / Presentes -->
      <div class="hud-speakers-cluster" title="Membros na sala de voz">
        <!-- Avatar do próprio usuário -->
        <div
          class="speaker-avatar-wrap"
          class:speaking={appState.currentUser.isSpeaking}
          class:muted={appState.currentUser.isMuted}
          title="{appState.currentUser.displayName} (Você)"
        >
          <img
            src={appState.currentUser.avatarUrl}
            alt={appState.currentUser.displayName}
            class="speaker-avatar-img"
          />
          {#if appState.currentUser.isMuted}
            <span class="speaker-muted-badge">✕</span>
          {/if}
        </div>

        <!-- Demais membros da sala -->
        {#each connectedUsers.slice(0, 3) as user (user.id)}
          <div
            class="speaker-avatar-wrap"
            class:speaking={user.isSpeaking}
            class:muted={user.isMuted}
            title={user.displayName}
          >
            <img src={user.avatarUrl} alt={user.displayName} class="speaker-avatar-img" />
            {#if user.isMuted}
              <span class="speaker-muted-badge">✕</span>
            {/if}
          </div>
        {/each}

        {#if connectedUsers.length > 3}
          <div class="speaker-extra-count">+{connectedUsers.length - 3}</div>
        {/if}
      </div>

      <!-- Divisor elegante -->
      <div class="hud-vertical-divider"></div>

      <!-- Ações Rápidas de Áudio -->
      <div class="hud-actions-group">
        <!-- Mute Mic -->
        <button
          type="button"
          class="hud-action-btn"
          class:danger-active={appState.currentUser.isMuted}
          onclick={() => appState.toggleMute()}
          title={appState.currentUser.isMuted ? 'Desmutar Microfone' : 'Mutar Microfone'}
        >
          {#if appState.currentUser.isMuted}
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <line x1="2" y1="2" x2="22" y2="22" />
              <path d="M18.89 13.23A7.12 7.12 0 0 0 19 12v-2" />
              <path d="M5 10v2a7 7 0 0 0 12 5" />
              <line x1="12" y1="19" x2="12" y2="22" />
              <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V5a3 3 0 0 0-5.94-.6" />
            </svg>
          {:else}
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
              <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
              <line x1="12" y1="19" x2="12" y2="22" />
            </svg>
          {/if}
        </button>

        <!-- Deafen Fone -->
        <button
          type="button"
          class="hud-action-btn"
          class:danger-active={appState.currentUser.isDeafened}
          onclick={() => appState.toggleDeafen()}
          title={appState.currentUser.isDeafened ? 'Desativar Fone' : 'Ensurdecer'}
        >
          {#if appState.currentUser.isDeafened}
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <line x1="2" y1="2" x2="22" y2="22" />
              <path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3" />
            </svg>
          {:else}
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M3 18v-6a9 9 0 0 1 18 0v6" />
              <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z" />
            </svg>
          {/if}
        </button>

        <!-- Botão Abrir Stage da Sala -->
        <button
          type="button"
          class="hud-action-btn stage-open-btn"
          onclick={handleOpenVoiceStage}
          title="Ir para o palco da Sala de Voz"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M15 3h6v6" />
            <path d="M10 14 21 3" />
            <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
          </svg>
          <span class="stage-btn-label">Palco</span>
        </button>

        <!-- Botão Fixar Overlay Gamer -->
        <button
          type="button"
          class="hud-action-btn pin-btn"
          class:pin-active={appState.isGameOverlayPinned}
          onclick={() => appState.toggleGameOverlayPin()}
          title={appState.isGameOverlayPinned ? 'Desafixar Game Overlay' : 'Fixar Game Overlay no Topo'}
        >
          📌
        </button>

        <!-- Botão Desconectar de Voz (Vermelho Neon) -->
        <button
          type="button"
          class="hud-disconnect-btn"
          onclick={() => appState.leaveVoiceChannel()}
          title="Desconectar da chamada de voz"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
            <line x1="2" y1="2" x2="22" y2="22" />
          </svg>
        </button>
      </div>
    </div>
  </aside>
{/if}

<style>
  .floating-voice-hud {
    position: fixed;
    bottom: 22px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 9990;
    pointer-events: auto;
    animation: hudSlideUp 0.28s cubic-bezier(0.16, 1, 0.3, 1);
    transition: all 0.25s ease;
  }

  .floating-voice-hud.pinned {
    top: 80px;
    bottom: auto;
    right: 24px;
    left: auto;
    transform: none;
    box-shadow: 0 0 24px rgba(172, 145, 255, 0.35);
  }

  .floating-voice-hud.pinned .hud-capsule {
    border-color: #8E6FFF;
    background: rgba(10, 13, 18, 0.94);
  }

  .pin-btn.pin-active {
    background: rgba(172, 145, 255, 0.2);
    border-color: #8E6FFF;
  }

  @keyframes hudSlideUp {
    from {
      opacity: 0;
      transform: translate(-50%, 20px) scale(0.96);
    }
    to {
      opacity: 1;
      transform: translate(-50%, 0) scale(1);
    }
  }

  .hud-capsule {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(12, 14, 19, 0.88);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(142, 111, 255, 0.28);
    box-shadow:
      0 12px 40px rgba(0, 0, 0, 0.75),
      0 0 24px rgba(142, 111, 255, 0.15),
      inset 0 1px 0 rgba(255, 255, 255, 0.1);
    padding: 7px 14px 7px 12px;
    border-radius: 999px;
    user-select: none;
    transition: all 0.2s ease;
  }

  .hud-capsule:hover {
    border-color: rgba(142, 111, 255, 0.5);
    box-shadow:
      0 16px 44px rgba(0, 0, 0, 0.82),
      0 0 30px rgba(142, 111, 255, 0.25);
  }

  /* Info do Canal */
  .hud-channel-info-btn {
    display: flex;
    align-items: center;
    gap: 10px;
    background: transparent;
    border: none;
    color: inherit;
    cursor: pointer;
    text-align: left;
    padding: 4px 8px;
    border-radius: 8px;
    transition: background-color 0.15s ease;
  }

  .hud-channel-info-btn:hover {
    background: rgba(255, 255, 255, 0.06);
  }

  .hud-signal-radar {
    position: relative;
    width: 14px;
    height: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .radar-dot {
    width: 8px;
    height: 8px;
    background-color: #8E6FFF;
    border-radius: 50%;
    box-shadow: 0 0 8px #8E6FFF;
  }

  .radar-wave {
    position: absolute;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 1.5px solid #8E6FFF;
    animation: radarPulse 1.8s infinite ease-out;
  }

  @keyframes radarPulse {
    0% {
      transform: scale(0.6);
      opacity: 1;
    }
    100% {
      transform: scale(2.2);
      opacity: 0;
    }
  }

  .hud-text-block {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .hud-channel-name {
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 13px;
    font-weight: 700;
    color: #f9fafb;
    line-height: 1.2;
  }

  .hud-name-truncate {
    max-width: 130px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .hud-vol-icon {
    font-size: 12px;
  }

  .hud-connection-status {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.5px;
  }

  .hud-rtc-tag {
    color: #8E6FFF;
  }

  .hud-ping-dot {
    color: rgba(255, 255, 255, 0.3);
  }

  .hud-ping {
    color: #949ba4;
    font-family: monospace;
  }

  /* Cluster de Avatars */
  .hud-speakers-cluster {
    display: flex;
    align-items: center;
    margin-left: 2px;
  }

  .speaker-avatar-wrap {
    position: relative;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    margin-left: -6px;
    border: 2px solid #0d0a21;
    transition: all 0.15s ease;
  }

  .speaker-avatar-wrap:first-child {
    margin-left: 0;
  }

  .speaker-avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .speaker-avatar-wrap.speaking {
    border-color: #8E6FFF;
    box-shadow: 0 0 8px rgba(142, 111, 255, 0.7);
    transform: scale(1.08);
    z-index: 2;
  }

  .speaker-muted-badge {
    position: absolute;
    bottom: -2px;
    right: -2px;
    background: #ef4444;
    color: #ffffff;
    font-size: 8px;
    font-weight: 900;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #0d0a21;
  }

  .speaker-extra-count {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #1e222b;
    color: #d1d5db;
    font-size: 10px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-left: -5px;
    border: 2px solid #0d0a21;
  }

  .hud-vertical-divider {
    width: 1px;
    height: 22px;
    background: rgba(255, 255, 255, 0.12);
    margin: 0 4px;
  }

  /* Ações */
  .hud-actions-group {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .hud-action-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.05);
    color: #e5e7eb;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .hud-action-btn:hover {
    background: rgba(255, 255, 255, 0.12);
    color: #ffffff;
    transform: translateY(-1px);
  }

  .hud-action-btn.danger-active {
    background: rgba(239, 68, 68, 0.18);
    border-color: rgba(239, 68, 68, 0.4);
    color: #f87171;
  }

  .hud-action-btn.danger-active:hover {
    background: rgba(239, 68, 68, 0.3);
    color: #ffffff;
  }

  .stage-open-btn {
    width: auto;
    border-radius: 999px;
    padding: 0 12px;
    gap: 6px;
    background: rgba(142, 111, 255, 0.12);
    border-color: rgba(142, 111, 255, 0.3);
    color: #8E6FFF;
    font-weight: 700;
    font-size: 12px;
  }

  .stage-open-btn:hover {
    background: rgba(142, 111, 255, 0.22);
    border-color: #8E6FFF;
    color: #ffffff;
    box-shadow: 0 0 12px rgba(142, 111, 255, 0.3);
  }

  .stage-btn-label {
    letter-spacing: 0.3px;
  }

  .hud-disconnect-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 1px solid rgba(239, 68, 68, 0.4);
    background: rgba(239, 68, 68, 0.18);
    color: #ef4444;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .hud-disconnect-btn:hover {
    background: #ef4444;
    border-color: #ef4444;
    color: #ffffff;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.5);
    transform: translateY(-1px);
  }
</style>
