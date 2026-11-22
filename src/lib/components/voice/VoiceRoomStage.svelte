<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let textMessageInput = $state('');
  let showLeaveButton = $state(false);
  let isScreenSharing = $state(false);
  let isCameraOn = $state(false);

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
    <!-- Topbar do Canal de Voz com HUD Integrado Gamer -->
    <header class="voice-stage-header">
      <div class="channel-info-col">
        <!-- Trigger de Clique no Nome do Canal de Voz -->
        <button
          type="button"
          class="channel-title-clickable"
          onclick={() => (showLeaveButton = !showLeaveButton)}
          title="Clique para alternar o botão de desconectar do canal de voz"
        >
          <svg class="v-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
            <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
            <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
          </svg>
          <h1 class="v-title">{appState.activeVoiceChannel?.name || 'Jogos'}</h1>
          <span class="v-badge">ARENA DE VOZ</span>
          <span class="v-chevron-hint" class:open={showLeaveButton}>▾</span>
        </button>

        {#if showLeaveButton}
          <!-- BOTÃO VERMELHO PARA SAIR DO CANAL DE VOZ (Ao clicar no nome) -->
          <button
            type="button"
            class="header-red-leave-btn"
            onclick={() => appState.leaveVoiceChannel()}
            title="Desconectar do canal de voz agora"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
              <line x1="2" y1="2" x2="22" y2="22" />
            </svg>
            <span>Desconectar</span>
          </button>
        {/if}
      </div>

      <!-- Gamer Performance Telemetry HUD (Diferencial Exclusivo Loqui) -->
      <div class="voice-telemetry-hud" title="Monitor Gamer Loqui em Tempo Real">
        <span class="hud-item fps">🎮 CS2: 240 FPS</span>
        <span class="hud-sep">•</span>
        <span class="hud-item ram">⚡ Loqui: 34 MB</span>
        <span class="hud-sep">•</span>
        <span class="hud-item ping">📡 12ms</span>
        <span class="hud-sep">•</span>
        <span class="hud-item audio-rate">🔊 48kHz HD</span>
      </div>

      <div class="voice-stage-controls">
        <!-- Botão Vermelho Permanente de Desconectar Chamada -->
        <button
          type="button"
          class="stage-ctrl-btn disconnect-call-btn"
          title="Desconectar do canal de voz"
          onclick={() => appState.leaveVoiceChannel()}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
            <line x1="2" y1="2" x2="22" y2="22" />
          </svg>
          <span class="disconnect-label">Sair</span>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn"
          class:active={isScreenSharing}
          title={isScreenSharing ? 'Parar Compartilhamento de Tela' : 'Compartilhar Tela em 60 FPS'}
          onclick={() => (isScreenSharing = !isScreenSharing)}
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
          class:active={isCameraOn}
          title={isCameraOn ? 'Desligar Câmera' : 'Ligar Câmera'}
          onclick={() => (isCameraOn = !isCameraOn)}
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

    <!-- Grid de Participantes de Voz com Radar de Áudio e Molduras Cibernéticas -->
    <div class="participants-grid">
      <!-- Participante 1: MACABRO (Falando - com Radar de Áudio Waveform) -->
      <div class="participant-card speaking-card">
        <div class="cyber-corner top-left"></div>
        <div class="cyber-corner top-right"></div>
        <div class="cyber-corner bottom-left"></div>
        <div class="cyber-corner bottom-right"></div>

        <div class="participant-avatar-container">
          <!-- Anéis de Radar de Áudio Ondulante -->
          <div class="audio-radar-ring ring-1"></div>
          <div class="audio-radar-ring ring-2"></div>

          <div class="big-avatar-ring speaking">
            <img
              src="https://api.dicebear.com/7.x/bottts/svg?seed=macabro"
              alt="MACABRO"
              class="stage-big-avatar"
            />
          </div>
        </div>

        <!-- Barras de Equalizador de Áudio em Tempo Real (Visualizador Waveform) -->
        <div class="audio-waveform-bars" title="Detectando voz em tempo real">
          <span class="wave-bar bar-1"></span>
          <span class="wave-bar bar-2"></span>
          <span class="wave-bar bar-3"></span>
          <span class="wave-bar bar-4"></span>
          <span class="wave-bar bar-5"></span>
        </div>

        <div class="participant-bottom-tag">
          <span class="user-display">MACABRO</span>
          <span class="user-role-badge skin-badge">SKIN</span>
          <span class="audio-active-dot"></span>
        </div>
      </div>

      <!-- Participante 2: Moisés (Usuário Conectado) -->
      <div class="participant-card local-user-card" class:speaking-card={appState.currentUser.isSpeaking}>
        <div class="cyber-corner top-left"></div>
        <div class="cyber-corner top-right"></div>
        <div class="cyber-corner bottom-left"></div>
        <div class="cyber-corner bottom-right"></div>

        <div class="participant-avatar-container">
          <div class="big-avatar-ring" class:speaking={appState.currentUser.isSpeaking}>
            <img
              src={appState.currentUser.avatarUrl}
              alt={appState.currentUser.displayName}
              class="stage-big-avatar user-photo"
            />
          </div>
        </div>

        {#if appState.currentUser.isSpeaking}
          <div class="audio-waveform-bars">
            <span class="wave-bar bar-1"></span>
            <span class="wave-bar bar-2"></span>
            <span class="wave-bar bar-3"></span>
            <span class="wave-bar bar-4"></span>
            <span class="wave-bar bar-5"></span>
          </div>
        {/if}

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
          <button
            type="button"
            class="input-plus-circle"
            title="Adicionar arquivo"
            onclick={() => {
              textMessageInput += ' 📎 [anexo.png] ';
            }}
          >
            +
          </button>
          <input
            type="text"
            placeholder="Message {appState.activeVoiceChannel?.name || 'Jogos'}"
            bind:value={textMessageInput}
            onkeydown={handleKeydown}
            class="side-text-input"
          />
          <div class="input-icons-strip">
            <button
              type="button"
              class="input-sub-icon"
              title="Enviar Presente"
              onclick={() => appState.setHomeTab('shop')}
            >
              🎁
            </button>
            <button
              type="button"
              class="input-sub-icon gif"
              title="GIF"
              onclick={() => {
                textMessageInput += ' [GIF: Victory Royale 🏆] ';
              }}
            >
              GIF
            </button>
            <button
              type="button"
              class="input-sub-icon"
              title="Emoji"
              onclick={() => {
                textMessageInput += ' 🔥 😊 🎮 ';
              }}
            >
              😊
            </button>
            <button
              type="button"
              class="input-sub-icon"
              title="Apps & Games"
              onclick={() => appState.setHomeTab('quests')}
            >
              ❖
            </button>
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
    background: #080023;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  /* Telemetria HUD Gamer Integrada */
  .voice-telemetry-hud {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(13, 17, 23, 0.85);
    border: 1px solid rgba(142, 111, 255, 0.25);
    border-radius: 20px;
    padding: 4px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.1);
  }

  .hud-item.fps {
    color: #f59e0b;
  }

  .hud-item.ram {
    color: #8E6FFF;
  }

  .hud-item.ping {
    color: #38bdf8;
  }

  .hud-item.audio-rate {
    color: #a855f7;
  }

  .hud-sep {
    color: rgba(255, 255, 255, 0.2);
  }

  .channel-info-col {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .channel-title-clickable {
    display: flex;
    align-items: center;
    gap: 8px;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 4px 8px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .channel-title-clickable:hover {
    background: rgba(255, 255, 255, 0.06);
    border-color: rgba(255, 255, 255, 0.1);
  }

  .v-chevron-hint {
    font-size: 11px;
    color: #9999a7;
    transition: transform 0.2s ease;
  }

  .v-chevron-hint.open {
    transform: rotate(180deg);
    color: #ef4444;
  }

  /* BOTÃO VERMELHO AO CLICAR NO NOME */
  .header-red-leave-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(239, 68, 68, 0.2);
    border: 1px solid rgba(239, 68, 68, 0.6);
    color: #f87171;
    font-size: 12px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 6px;
    cursor: pointer;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.3);
    animation: leaveBtnPop 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    transition: all 0.15s ease;
  }

  @keyframes leaveBtnPop {
    from {
      opacity: 0;
      transform: scale(0.92) translateX(-4px);
    }
    to {
      opacity: 1;
      transform: scale(1) translateX(0);
    }
  }

  .header-red-leave-btn:hover {
    background: #ef4444;
    border-color: #ef4444;
    color: #ffffff;
    box-shadow: 0 0 20px rgba(239, 68, 68, 0.6);
    transform: translateY(-1px);
  }

  .disconnect-call-btn {
    width: auto !important;
    padding: 0 10px !important;
    gap: 6px !important;
    background: rgba(239, 68, 68, 0.15) !important;
    border-color: rgba(239, 68, 68, 0.4) !important;
    color: #f87171 !important;
  }

  .disconnect-call-btn:hover {
    background: #ef4444 !important;
    border-color: #ef4444 !important;
    color: #ffffff !important;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.5) !important;
  }

  .disconnect-label {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }

  .v-icon {
    color: #8E6FFF;
  }

  .v-title {
    font-size: 15px;
    font-weight: 800;
    color: #f2f3f5;
    margin: 0;
  }

  .v-badge {
    font-size: 9px;
    color: #8E6FFF;
    background: rgba(142, 111, 255, 0.1);
    border: 1px solid rgba(142, 111, 255, 0.3);
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 800;
    letter-spacing: 0.05em;
  }

  .voice-stage-controls {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .stage-ctrl-btn {
    width: 32px;
    height: 32px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.06);
    color: #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .stage-ctrl-btn:hover {
    background: rgba(142, 111, 255, 0.15);
    border-color: rgba(142, 111, 255, 0.4);
    color: #8E6FFF;
  }

  .stage-ctrl-btn.chat-toggle.active {
    background: rgba(142, 111, 255, 0.2);
    border-color: #8E6FFF;
    color: #8E6FFF;
    box-shadow: 0 0 10px rgba(142, 111, 255, 0.3);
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
    background: #0c0e14;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6);
    overflow: hidden;
  }

  .participant-card.speaking-card {
    border-color: rgba(142, 111, 255, 0.5);
    box-shadow: 0 0 30px rgba(142, 111, 255, 0.15), inset 0 0 40px rgba(142, 111, 255, 0.04);
  }

  /* Cantoneiras Estilo HUD Gamer */
  .cyber-corner {
    position: absolute;
    width: 10px;
    height: 10px;
    pointer-events: none;
    border-color: rgba(142, 111, 255, 0.5);
  }

  .cyber-corner.top-left {
    top: 6px;
    left: 6px;
    border-top: 2px solid #8E6FFF;
    border-left: 2px solid #8E6FFF;
  }

  .cyber-corner.top-right {
    top: 6px;
    right: 6px;
    border-top: 2px solid #8E6FFF;
    border-right: 2px solid #8E6FFF;
  }

  .cyber-corner.bottom-left {
    bottom: 6px;
    left: 6px;
    border-bottom: 2px solid #8E6FFF;
    border-left: 2px solid #8E6FFF;
  }

  .cyber-corner.bottom-right {
    bottom: 6px;
    right: 6px;
    border-bottom: 2px solid #8E6FFF;
    border-right: 2px solid #8E6FFF;
  }

  .participant-avatar-container {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* Radar de Áudio Ondulante */
  .audio-radar-ring {
    position: absolute;
    border-radius: 50%;
    border: 1.5px solid #8E6FFF;
    animation: radarPulse 2s cubic-bezier(0.2, 0.8, 0.2, 1) infinite;
    pointer-events: none;
  }

  .audio-radar-ring.ring-1 {
    width: 110px;
    height: 110px;
    animation-delay: 0s;
  }

  .audio-radar-ring.ring-2 {
    width: 140px;
    height: 140px;
    animation-delay: 0.8s;
  }

  @keyframes radarPulse {
    0% {
      transform: scale(0.85);
      opacity: 0.8;
    }
    100% {
      transform: scale(1.35);
      opacity: 0;
    }
  }

  .big-avatar-ring {
    width: 88px;
    height: 88px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #181d26;
    transition: all 0.2s ease;
    z-index: 2;
  }

  .big-avatar-ring.speaking {
    box-shadow: 0 0 0 3px #8E6FFF, 0 0 24px rgba(142, 111, 255, 0.7);
  }

  .stage-big-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
  }

  .user-photo {
    border: 2px solid #8E6FFF;
  }

  /* Barras Equalizadoras Waveform de Áudio */
  .audio-waveform-bars {
    position: absolute;
    bottom: 48px;
    display: flex;
    align-items: flex-end;
    gap: 3px;
    height: 20px;
    z-index: 3;
  }

  .wave-bar {
    width: 3px;
    background: linear-gradient(180deg, #8E6FFF, #06b6d4);
    border-radius: 2px;
    animation: waveBounce 0.8s ease-in-out infinite alternate;
  }

  .wave-bar.bar-1 { height: 8px; animation-delay: 0.1s; }
  .wave-bar.bar-2 { height: 16px; animation-delay: 0.3s; }
  .wave-bar.bar-3 { height: 20px; animation-delay: 0.05s; }
  .wave-bar.bar-4 { height: 12px; animation-delay: 0.25s; }
  .wave-bar.bar-5 { height: 6px; animation-delay: 0.4s; }

  @keyframes waveBounce {
    0% { height: 4px; }
    100% { height: 18px; }
  }

  .audio-active-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    box-shadow: 0 0 6px #8E6FFF;
    animation: blink 1s infinite alternate;
  }

  @keyframes blink {
    from { opacity: 0.4; }
    to { opacity: 1; }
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
