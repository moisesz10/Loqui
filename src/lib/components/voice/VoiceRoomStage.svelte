<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let textMessageInput = $state('');
  let isScreenSharing = $state(false);
  let isCameraOn = $state(false);

  let viewedVoiceChannel = $derived(
    appState.activeChannel?.type === 'voice' ? appState.activeChannel : appState.activeVoiceChannel,
  );
  let isConnectedToThisRoom = $derived(
    Boolean(viewedVoiceChannel && appState.activeVoiceChannelId === viewedVoiceChannel.id),
  );

  let voiceChannelMessages = $derived(
    appState.messages[viewedVoiceChannel?.id || 'ch_voice_1'] || [],
  );

  function handleSendVoiceMessage() {
    const text = textMessageInput.trim();
    if (!text || !appState.activeVoiceChannel) return;
    appState.appendMessage({
      id: `msg_${Date.now()}`,
      channelId: appState.activeVoiceChannel.id,
      author: appState.currentUser,
      content: text,
      createdAt: new Date(),
    });
    textMessageInput = '';
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendVoiceMessage();
    }
  }

  function formatTime(date: Date | string): string {
    const d = date instanceof Date ? date : new Date(date);
    if (isNaN(d.getTime())) return '';
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(d);
  }
</script>

<div class="voice-stage-layout">
  <section class="voice-main-stage">
    <header class="voice-stage-header">
      <div class="channel-info-col">
        <div class="channel-title-row">
          <svg
            class="v-icon"
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
            <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
            <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
          </svg>
          <h1 class="v-title">{viewedVoiceChannel?.name || 'Sala de Voz'}</h1>
          <span class="v-badge">OPUS 384K • {appState.pingMs}ms</span>
        </div>
      </div>

      <div class="voice-stage-controls">
        <button
          type="button"
          class="stage-ctrl-btn"
          class:active={isScreenSharing}
          title={isScreenSharing ? 'Parar compartilhamento' : 'Compartilhar tela'}
          aria-label="Compartilhar tela"
          onclick={() => (isScreenSharing = !isScreenSharing)}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="3" width="20" height="14" rx="2" />
            <line x1="8" y1="21" x2="16" y2="21" />
            <line x1="12" y1="17" x2="12" y2="21" />
          </svg>
          <span>Tela</span>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn"
          class:active={isCameraOn}
          title={isCameraOn ? 'Desligar câmera' : 'Ligar câmera'}
          aria-label="Alternar câmera"
          onclick={() => (isCameraOn = !isCameraOn)}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M23 7l-7 5 7 5V7z" />
            <rect x="1" y="5" width="15" height="14" rx="2" />
          </svg>
          <span>Câmera</span>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn"
          class:active={appState.isVoiceChatOpen}
          onclick={() => appState.toggleVoiceChat()}
          title="Alternar chat da sala"
          aria-label="Alternar chat da sala"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
          </svg>
          <span>Chat</span>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn disconnect-call-btn"
          title="Desconectar da sala de voz"
          aria-label="Desconectar da sala de voz"
          onclick={() => appState.leaveVoiceChannel()}
        >
          <span>Desconectar</span>
        </button>
      </div>
    </header>

    {#if !isConnectedToThisRoom}
      <div
        style="margin: 16px 24px 0; padding: 14px 18px; border-radius: 12px; background: rgba(248, 113, 113, 0.14); border: 1px solid rgba(248, 113, 113, 0.4); color: #fecaca; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;"
        role="alert"
      >
        <span style="font-size: 0.88rem;">
          {appState.globalBroadcastAlert || 'Você ainda não está conectado ao áudio desta sala. Autorize o microfone e clique em Conectar.'}
        </span>
        {#if viewedVoiceChannel}
          <button
            type="button"
            class="stage-ctrl-btn"
            style="background: #6833ff; color: #fff; border: none;"
            onclick={() => appState.joinVoiceChannel(viewedVoiceChannel.id)}
          >
            Conectar à Sala
          </button>
        {/if}
      </div>
    {/if}

    <!-- Grid Limpo de Participantes Conectados -->
    <div class="participants-grid">
      {#if isConnectedToThisRoom}
        <div
          class="participant-card border_component"
          class:speaking-card={appState.currentUser.isSpeaking}
        >
          <div class="participant-avatar-container">
            <div class="big-avatar-ring" class:speaking={appState.currentUser.isSpeaking}>
              <img
                src={appState.currentUser.avatarUrl}
                alt={appState.currentUser.displayName}
                class="stage-big-avatar"
              />
            </div>
          </div>

          <div class="participant-bottom-tag">
            <span class="user-display">{appState.currentUser.displayName}</span>
            {#if appState.currentUser.isMuted}
              <span class="muted-pill">Mutado</span>
            {:else}
              <span class="online-pill">Conectado</span>
            {/if}
          </div>
        </div>
      {/if}

      {#each appState.getVoicePeers(viewedVoiceChannel?.id) as peer (peer.userId)}
        <button
          type="button"
          class="participant-card border_component"
          style="cursor:pointer;text-align:inherit;color:inherit;"
          onclick={() => appState.openPublicProfile(peer.userId)}
          aria-label="Ver perfil de {peer.displayName}"
        >
          <div class="participant-avatar-container">
            <div class="big-avatar-ring">
              <img src={peer.avatarUrl || '/loqui-logo.svg'} alt={peer.displayName} class="stage-big-avatar" />
            </div>
          </div>

          <div class="participant-bottom-tag">
            <span class="user-display">{peer.displayName}</span>
            <span class="online-pill">Conectado</span>
          </div>
        </button>
      {/each}
    </div>
  </section>

  {#if appState.isVoiceChatOpen}
    <aside class="voice-side-chat" aria-label="Chat da Sala de Voz">
      <header class="side-chat-header">
        <div class="side-title-wrap">
          <span class="chat-hash">#</span>
          <h2 class="side-chat-title">{appState.activeVoiceChannel?.name || 'Chat da Sala'}</h2>
        </div>

        <button
          type="button"
          class="close-side-chat-btn"
          onclick={() => appState.toggleVoiceChat(false)}
          aria-label="Fechar chat lateral"
        >
          ✕
        </button>
      </header>

      <div class="side-messages-scroll">
        {#if voiceChannelMessages.length === 0}
          <div class="empty-voice-chat">
            <p>Nenhuma mensagem nesta sala de voz ainda.</p>
          </div>
        {:else}
          {#each voiceChannelMessages as msg (msg.id)}
            <div class="side-msg-row">
              <img
                src={msg.author.avatarUrl}
                alt={msg.author.displayName}
                class="side-msg-avatar"
              />
              <div class="side-msg-body">
                <div class="side-msg-meta">
                  <span class="author-name">{msg.author.displayName}</span>
                  <span class="msg-timestamp">{formatTime(msg.createdAt)}</span>
                </div>
                <div class="side-msg-text">{msg.content}</div>
              </div>
            </div>
          {/each}
        {/if}
      </div>

      <footer class="side-chat-input-bar">
        <div class="input-inner-shell">
          <input
            type="text"
            placeholder={`Mensagem em ${appState.activeVoiceChannel?.name || 'sala'}`}
            bind:value={textMessageInput}
            onkeydown={handleKeydown}
            class="side-text-input"
          />
          <button
            type="button"
            class="send-voice-msg-btn"
            onclick={handleSendVoiceMessage}
            aria-label="Enviar mensagem"
          >
            →
          </button>
        </div>
      </footer>
    </aside>
  {/if}
</div>

<style>
  .voice-stage-layout {
    flex: 1;
    display: flex;
    height: 100%;
    background: var(--bg-chat, #080023);
    overflow: hidden;
  }

  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    padding: 1px;
    background: linear-gradient(
      180deg,
      rgba(172, 145, 255, 0.3) 0%,
      rgba(172, 145, 255, 0.08) 100%
    );
    -webkit-mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
  }

  .voice-main-stage {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .voice-stage-header {
    height: 56px;
    padding: 0 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg-header, #080023);
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    gap: 16px;
  }

  .channel-title-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .v-icon {
    color: #6833ff;
  }

  .v-title {
    font-size: 15px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .v-badge {
    font-family: 'Inconsolata', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #6833ff;
    background: var(--bg-active, rgba(142, 111, 255, 0.14));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.25));
    padding: 2px 8px;
    border-radius: 999px;
  }

  .voice-stage-controls {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .stage-ctrl-btn {
    height: 36px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    background: var(--bg-hover, rgba(237, 237, 237, 0.05));
    color: var(--text-secondary, #babcd8);
    font-size: 12.5px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .stage-ctrl-btn:hover,
  .stage-ctrl-btn.active {
    background: var(--bg-active, rgba(142, 111, 255, 0.18));
    color: var(--text-primary, #ededed);
    border-color: #6833ff;
  }

  .disconnect-call-btn {
    background: rgba(239, 68, 68, 0.12);
    border-color: rgba(239, 68, 68, 0.35);
    color: #ef4444;
  }

  .disconnect-call-btn:hover {
    background: #ef4444;
    border-color: #ef4444;
    color: #ffffff;
  }

  .participants-grid {
    flex: 1;
    padding: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .participant-card {
    width: 100%;
    max-width: 420px;
    height: 280px;
    background: var(--bg-card, #0d0a21);
    border-radius: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 18px;
    position: relative;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.25);
  }

  .big-avatar-ring {
    width: 96px;
    height: 96px;
    border-radius: 50%;
    padding: 4px;
    border: 2px solid var(--border-subtle, rgba(172, 145, 255, 0.25));
    transition: all 0.18s ease;
  }

  .big-avatar-ring.speaking {
    border-color: #22c55e;
    box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.22);
  }

  .stage-big-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .participant-bottom-tag {
    display: flex;
    align-items: center;
    gap: 8px;
    background: var(--bg-chat, #080023);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    padding: 6px 14px;
    border-radius: 999px;
  }

  .user-display {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .online-pill {
    font-family: 'Inconsolata', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #22c55e;
  }

  .muted-pill {
    font-family: 'Inconsolata', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #ef4444;
  }

  /* Chat Lateral */
  .voice-side-chat {
    width: 340px;
    background: var(--bg-sidebar-channels, #0d0a21);
    border-left: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    display: flex;
    flex-direction: column;
  }

  .side-chat-header {
    height: 56px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
  }

  .side-title-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .chat-hash {
    color: #6833ff;
    font-weight: 700;
    font-size: 18px;
  }

  .side-chat-title {
    font-size: 14px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .close-side-chat-btn {
    width: 28px;
    height: 28px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-muted, #9999a7);
    cursor: pointer;
  }

  .side-messages-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .empty-voice-chat {
    margin: auto 0;
    text-align: center;
    color: var(--text-muted, #9999a7);
    font-size: 13px;
  }

  .side-msg-row {
    display: flex;
    gap: 10px;
  }

  .side-msg-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
  }

  .side-msg-body {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }

  .side-msg-meta {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .author-name {
    font-size: 13px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .msg-timestamp {
    font-size: 10.5px;
    color: var(--text-muted, #9999a7);
  }

  .side-msg-text {
    font-size: 13.5px;
    color: var(--text-primary, #ededed);
    line-height: 1.4;
    word-break: break-word;
  }

  .side-chat-input-bar {
    padding: 12px 16px 16px;
  }

  .input-inner-shell {
    display: flex;
    align-items: center;
    background: var(--bg-input, rgba(237, 237, 237, 0.08));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    border-radius: 10px;
    padding: 0 12px;
    height: 42px;
  }

  .side-text-input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text-primary, #ededed);
    font-size: 13.5px;
  }

  .send-voice-msg-btn {
    background: transparent;
    border: none;
    color: #6833ff;
    font-weight: 700;
    cursor: pointer;
    padding: 4px 6px;
  }
</style>
