<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let textMessageInput = $state('');

  function handleSendVoiceMessage() {
    const text = textMessageInput.trim();
    if (!text) return;
    appState.sendMessage(text);
    textMessageInput = '';
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendVoiceMessage();
    }
  }

  function formatTime(date: Date): string {
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  }
</script>

<div class="voice-stage-layout">
  <!-- Centro: Palco Principal de Voz & Vídeo (Voice Grid) -->
  <section class="voice-main-stage">
    <!-- Topbar do Canal de Voz -->
    <header class="voice-stage-header">
      <div class="channel-info-col">
        <svg class="v-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
          <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
          <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
        </svg>
        <h1 class="v-title">{appState.activeVoiceChannel?.name || 'Jogos'}</h1>
        <span class="v-badge">18:38</span>
      </div>

      <div class="voice-stage-controls">
        <button
          type="button"
          class="stage-ctrl-btn"
          title="Compartilhar Tela"
          onclick={() => alert('Compartilhamento de tela ultra-rápido ativado!')}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="3" width="20" height="14" rx="2" />
            <line x1="8" y1="21" x2="16" y2="21" />
            <line x1="12" y1="17" x2="12" y2="21" />
          </svg>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn"
          title="Ligar Câmera"
          onclick={() => alert('Câmera conectada')}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M23 7l-7 5 7 5V7z" />
            <rect x="1" y="5" width="15" height="14" rx="2" />
          </svg>
        </button>

        <!-- Botão para alternar Chat de Texto do Lado (Imagem 6) -->
        <button
          type="button"
          class="stage-ctrl-btn chat-toggle"
          class:active={appState.isVoiceChatOpen}
          onclick={() => appState.toggleVoiceChat()}
          title="Alternar Chat de Texto do Canal"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z" />
          </svg>
        </button>
      </div>
    </header>

    <!-- Grid de Participantes de Voz (Conforme Imagem 6) -->
    <div class="participants-grid">
      <!-- Participante 1: MACABRO -->
      <div class="participant-card">
        <div class="participant-avatar-container">
          <div class="big-avatar-ring speaking">
            <img
              src="https://api.dicebear.com/7.x/bottts/svg?seed=macabro"
              alt="MACABRO"
              class="stage-big-avatar"
            />
          </div>
        </div>
        <div class="participant-bottom-tag">
          <span class="user-display">MACABRO</span>
          <span class="user-role-badge skin-badge">SKIN</span>
        </div>
      </div>

      <!-- Participante 2: Moisés (Usuário Conectado) -->
      <div class="participant-card local-user-card">
        <div class="participant-avatar-container">
          <div class="big-avatar-ring">
            <img
              src={appState.currentUser.avatarUrl}
              alt={appState.currentUser.displayName}
              class="stage-big-avatar user-photo"
            />
          </div>
        </div>
        <div class="participant-bottom-tag">
          <span class="user-display">{appState.currentUser.displayName}</span>
          <span class="user-role-badge cs-badge">CS2</span>
        </div>
      </div>
    </div>
  </section>

  <!-- Painel Lateral: Chat de Texto do Canal ("E UM TEXTO DO LADO" - Imagem 6) -->
  {#if appState.isVoiceChatOpen}
    <aside class="voice-side-chat" aria-label="Chat de Texto do Canal">
      <!-- Header do Chat Lateral -->
      <header class="side-chat-header">
        <div class="side-title-wrap">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" class="chat-hash">
            <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z" />
          </svg>
          <h2 class="side-chat-title">{appState.activeVoiceChannel?.name || 'Jogos'}</h2>
        </div>

        <button
          type="button"
          class="close-side-chat-btn"
          onclick={() => appState.toggleVoiceChat(false)}
          title="Fechar Chat Lateral"
        >
          ✕
        </button>
      </header>

      <!-- Lista de Mensagens do Chat Lateral com Estilização da Imagem 6 -->
      <div class="side-messages-scroll">
        <!-- Separador: March 14, 2026 -->
        <div class="date-divider">
          <span class="divider-line"></span>
          <span class="divider-pill">March 14, 2026</span>
          <span class="divider-line"></span>
        </div>

        <!-- Mensagem 1: Link do Threads por Anderson Silva -->
        <div class="side-msg-row">
          <img
            src="https://api.dicebear.com/7.x/bottts/svg?seed=anderson"
            alt="Anderson Silva"
            class="side-msg-avatar"
          />
          <div class="side-msg-body">
            <div class="side-msg-meta">
              <span class="author-name">Anderson Silva</span>
              <span class="msg-timestamp">5:32 PM</span>
            </div>
            <div class="side-msg-text">
              <a
                href="https://www.threads.com/@yasmin_cu_3/post/DV2GHwTKeLv"
                target="_blank"
                rel="noreferrer"
                class="threads-link"
              >
                https://www.threads.com/@yasmin_cu_3/post/DV2GHwTKeLv?xmt=AQF0Bmbc2yLBJs0kUqxurPdpb1Z5TsvtL4ATat rH1lJ1EbRBMp7qbcsm3kYKiB3QZhAuvbo&slof=1
              </a>
            </div>
          </div>
        </div>

        <!-- Separador: May 20, 2026 -->
        <div class="date-divider">
          <span class="divider-line"></span>
          <span class="divider-pill">May 20, 2026</span>
          <span class="divider-line"></span>
        </div>

        <!-- Mensagem 2: Card de Vídeo TikTok com Play Button (Imagem 6) -->
        <div class="side-msg-row">
          <img
            src="https://api.dicebear.com/7.x/bottts/svg?seed=anderson"
            alt="Anderson Silva"
            class="side-msg-avatar"
          />
          <div class="side-msg-body">
            <div class="side-msg-meta">
              <span class="author-name">Anderson Silva</span>
              <span class="msg-timestamp">5:45 PM</span>
            </div>

            <!-- Reações da mensagem -->
            <div class="msg-reactions-bar">
              <span class="reaction-tag">😂 1</span>
              <span class="reaction-tag">❤️ 1</span>
              <span class="reaction-tag">🔥 2</span>
            </div>

            <!-- Card de Prévia de Vídeo TikTok -->
            <div class="tiktok-video-preview">
              <div class="tiktok-thumb-container">
                <img
                  src="https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=500&auto=format&fit=crop&q=80"
                  alt="TikTok Video"
                  class="tiktok-thumb-img"
                />
                <button type="button" class="video-play-overlay-btn" title="Reproduzir Vídeo">
                  <span class="play-triangle">▶</span>
                </button>
                <div class="tiktok-watermark">
                  <span>TikTok</span>
                </div>
                <button type="button" class="download-icon-btn" title="Baixar">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                    <polyline points="7 10 12 15 17 10" />
                    <line x1="12" y1="15" x2="12" y2="3" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Separador: August 21, 2026 -->
        <div class="date-divider">
          <span class="divider-line"></span>
          <span class="divider-pill">August 21, 2026</span>
          <span class="divider-line"></span>
        </div>

        <!-- Mensagem 3: Stream Request Card de MACABRO (Imagem 6) -->
        <div class="side-msg-row">
          <img
            src="https://api.dicebear.com/7.x/bottts/svg?seed=macabro"
            alt="MACABRO"
            class="side-msg-avatar"
          />
          <div class="side-msg-body">
            <div class="side-msg-meta">
              <span class="author-name">MACABRO</span>
              <span class="user-role-badge skin-badge">SKIN</span>
              <span class="mention-pill">@Moisés</span>
              <span class="msg-timestamp">10:26 PM</span>
            </div>

            <!-- Card de Pedido de Transmissão (Stream Request) -->
            <div class="stream-request-card">
              <div class="sr-header-tag">Stream Request</div>
              <div class="sr-game-row">
                <div class="sr-game-icon">
                  <span class="cs-soldier-art">🔫</span>
                </div>
                <div class="sr-game-meta">
                  <span class="sr-game-title">Counter-Strike 2</span>
                  <span class="sr-game-desc">MACABRO asked you to stream</span>
                </div>
              </div>
              <button type="button" class="sr-expired-btn">
                Request expired
              </button>
            </div>
          </div>
        </div>

        <!-- Mensagens dinâmicas enviadas pelo usuário -->
        {#each appState.messages[appState.activeVoiceChannel?.id || 'ch_voice_jogos'] || [] as msg (msg.id)}
          {#if !['msg_v1', 'msg_v2', 'msg_v3'].includes(msg.id)}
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
          {/if}
        {/each}
      </div>

      <!-- Barra de Mensagem Inferior ("+ Message Jogos" - Imagem 6) -->
      <footer class="side-chat-input-bar">
        <div class="input-inner-shell">
          <button type="button" class="input-plus-circle" title="Adicionar arquivo">+</button>
          <input
            type="text"
            placeholder="Message {appState.activeVoiceChannel?.name || 'Jogos'}"
            bind:value={textMessageInput}
            onkeydown={handleKeydown}
            class="side-text-input"
          />
          <div class="input-icons-strip">
            <button type="button" class="input-sub-icon" title="Enviar Presente">🎁</button>
            <button type="button" class="input-sub-icon gif" title="GIF">GIF</button>
            <button type="button" class="input-sub-icon" title="Emoji">😊</button>
            <button type="button" class="input-sub-icon" title="Apps">❖</button>
          </div>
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
    background: #111214;
    overflow: hidden;
  }

  /* Centro */
  .voice-main-stage {
    flex: 1;
    display: flex;
    flex-direction: column;
    background: #18191c;
    position: relative;
    overflow: hidden;
  }

  .voice-stage-header {
    height: 48px;
    padding: 0 16px;
    background: #1e1f22;
    border-bottom: 1px solid rgba(0, 0, 0, 0.4);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .channel-info-col {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .v-icon {
    color: #10b981;
  }

  .v-title {
    font-size: 15px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0;
  }

  .v-badge {
    font-size: 11px;
    color: #949ba4;
    background: #2b2d31;
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 600;
  }

  .voice-stage-controls {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .stage-ctrl-btn {
    width: 32px;
    height: 32px;
    border-radius: 4px;
    background: transparent;
    border: none;
    color: #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .stage-ctrl-btn:hover {
    background: #35373c;
    color: #ffffff;
  }

  .stage-ctrl-btn.chat-toggle.active {
    background: rgba(16, 185, 129, 0.2);
    color: #10b981;
  }

  /* Grid de Vídeo / Voz */
  .participants-grid {
    flex: 1;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    overflow-y: auto;
  }

  .participant-card {
    flex: 1;
    min-height: 220px;
    background: #111214;
    border-radius: 8px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
  }

  .participant-avatar-container {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .big-avatar-ring {
    width: 88px;
    height: 88px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #2b2d31;
    transition: box-shadow 0.15s ease;
  }

  .big-avatar-ring.speaking {
    box-shadow: 0 0 0 3px #10b981, 0 0 16px rgba(16, 185, 129, 0.6);
  }

  .stage-big-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
  }

  .user-photo {
    border: 2px solid #23a55a;
  }

  .participant-bottom-tag {
    position: absolute;
    bottom: 12px;
    left: 14px;
    background: rgba(0, 0, 0, 0.65);
    padding: 4px 8px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    gap: 6px;
    backdrop-filter: blur(4px);
  }

  .user-display {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .user-role-badge {
    font-size: 10px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 3px;
    letter-spacing: 0.05em;
  }

  .skin-badge {
    background: linear-gradient(135deg, #06b6d4, #3b82f6);
    color: #ffffff;
  }

  .cs-badge {
    background: #f59e0b;
    color: #000000;
  }

  /* Painel Lateral de Chat ("E UM TEXTO DO LADO" - Imagem 6) */
  .voice-side-chat {
    width: 420px;
    max-width: 45vw;
    background: #313338;
    border-left: 1px solid #1f2023;
    display: flex;
    flex-direction: column;
    animation: sideChatSlideIn 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes sideChatSlideIn {
    from {
      transform: translateX(40px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }

  .side-chat-header {
    height: 48px;
    padding: 0 14px;
    border-bottom: 1px solid rgba(0, 0, 0, 0.3);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .side-title-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .chat-hash {
    color: #949ba4;
  }

  .side-chat-title {
    font-size: 15px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0;
  }

  .close-side-chat-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 15px;
    cursor: pointer;
    padding: 4px;
    border-radius: 4px;
    transition: color 0.15s;
  }

  .close-side-chat-btn:hover {
    color: #ffffff;
  }

  .side-messages-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 16px 14px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .date-divider {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 8px 0;
  }

  .divider-line {
    flex: 1;
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
  }

  .divider-pill {
    font-size: 11px;
    font-weight: 700;
    color: #949ba4;
  }

  .side-msg-row {
    display: flex;
    gap: 12px;
  }

  .side-msg-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    flex-shrink: 0;
    background: #1e1f22;
  }

  .side-msg-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .side-msg-meta {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .author-name {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .msg-timestamp {
    font-size: 10px;
    color: #949ba4;
  }

  .mention-pill {
    background: rgba(88, 101, 242, 0.3);
    color: #c9cdfb;
    font-size: 11px;
    font-weight: 600;
    padding: 1px 4px;
    border-radius: 3px;
  }

  .side-msg-text {
    font-size: 13px;
    color: #dbdee1;
    line-height: 1.4;
    word-break: break-all;
  }

  .threads-link {
    color: #00a8fc;
    text-decoration: underline;
  }

  .msg-reactions-bar {
    display: flex;
    gap: 4px;
    margin-top: 4px;
  }

  .reaction-tag {
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 2px 6px;
    font-size: 11px;
    color: #dbdee1;
  }

  /* Card Vídeo TikTok */
  .tiktok-video-preview {
    margin-top: 6px;
    max-width: 260px;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
    position: relative;
  }

  .tiktok-thumb-container {
    position: relative;
    width: 100%;
    height: 320px;
    background: #111214;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .tiktok-thumb-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .video-play-overlay-btn {
    position: absolute;
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.6);
    border: 2px solid #ffffff;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .video-play-overlay-btn:hover {
    transform: scale(1.1);
  }

  .play-triangle {
    font-size: 16px;
    margin-left: 3px;
  }

  .tiktok-watermark {
    position: absolute;
    bottom: 12px;
    left: 12px;
    font-size: 11px;
    font-weight: 800;
    color: #ffffff;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
  }

  .download-icon-btn {
    position: absolute;
    top: 10px;
    right: 10px;
    background: rgba(0, 0, 0, 0.5);
    border: none;
    color: #ffffff;
    border-radius: 4px;
    padding: 4px;
    cursor: pointer;
  }

  /* Stream Request Card */
  .stream-request-card {
    background: #2b2d31;
    border-radius: 6px;
    padding: 12px;
    margin-top: 6px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .sr-header-tag {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    color: #b5bac1;
  }

  .sr-game-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .sr-game-icon {
    width: 36px;
    height: 36px;
    background: #f59e0b;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
  }

  .sr-game-meta {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .sr-game-title {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .sr-game-desc {
    font-size: 11px;
    color: #949ba4;
  }

  .sr-expired-btn {
    width: 100%;
    background: #3b82f6;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px;
    font-size: 12px;
    font-weight: 700;
    cursor: not-allowed;
    opacity: 0.8;
  }

  /* Input Inferior */
  .side-chat-input-bar {
    padding: 0 14px 16px;
    background: #313338;
  }

  .input-inner-shell {
    background: #383a40;
    border-radius: 8px;
    padding: 2px 8px;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .input-plus-circle {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #4e5058;
    color: #dbdee1;
    border: none;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }

  .side-text-input {
    flex: 1;
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    padding: 10px 4px;
    outline: none;
  }

  .input-icons-strip {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .input-sub-icon {
    background: transparent;
    border: none;
    color: #b5bac1;
    font-size: 15px;
    cursor: pointer;
    padding: 2px;
  }

  .input-sub-icon.gif {
    font-size: 11px;
    font-weight: 800;
    border: 1px solid #b5bac1;
    border-radius: 3px;
    padding: 1px 3px;
  }
</style>
