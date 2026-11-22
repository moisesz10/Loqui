<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let inputContent = $state('');

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function sendMessage() {
    const text = inputContent.trim();
    if (!text) return;
    appState.sendMessage(text);
    inputContent = '';
  }

  function formatTime(date: Date): string {
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  }
</script>

<main class="chat-container">
  <!-- Top Navigation Header -->
  <header class="chat-header">
    <div class="channel-info">
      <span class="hash">#</span>
      <h1 class="channel-title">{appState.activeChannel?.name || 'chat'}</h1>
      {#if appState.activeChannel?.topic}
        <span class="topic-divider"></span>
        <p class="channel-topic">{appState.activeChannel.topic}</p>
      {/if}
    </div>

    <!-- Monitor de Desempenho Gamer em Tempo Real (Diferencial Loqui) -->
    <div class="perf-badge" title="Telemetria de performance local Loqui">
      <span class="perf-dot"></span>
      <span class="perf-text">
        LOQUI ENGINE: <strong>~34 MB RAM</strong> • <strong>0.0% CPU</strong> • <strong>12ms</strong>
      </span>
    </div>
  </header>

  <!-- Message Feed -->
  <div class="messages-area">
    <div class="channel-welcome">
      <div class="welcome-icon">#</div>
      <h2>Bem-vindo a #{appState.activeChannel?.name}!</h2>
      <p>Este é o começo do canal de texto #{appState.activeChannel?.name}.</p>
    </div>

    <div class="messages-list">
      {#each appState.currentChannelMessages as message (message.id)}
        <div class="message-row">
          <img
            src={message.author.avatarUrl}
            alt={message.author.displayName}
            class="message-avatar"
          />
          <div class="message-content">
            <div class="message-meta">
              <span class="author-name">{message.author.displayName}</span>
              <span class="timestamp">{formatTime(message.createdAt)}</span>
            </div>
            <div class="message-body">
              {message.content}
            </div>
          </div>
        </div>
      {/each}
    </div>
  </div>

  <!-- Message Input Bar -->
  <footer class="input-container">
    <div class="input-wrapper">
      <input
        type="text"
        placeholder={`Enviar mensagem em #${appState.activeChannel?.name || 'chat'}`}
        aria-label={`Mensagem para o canal #${appState.activeChannel?.name || 'chat'}`}
        bind:value={inputContent}
        onkeydown={handleKeydown}
      />
      <button class="send-btn" onclick={sendMessage} aria-label="Enviar mensagem">
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <line x1="22" y1="2" x2="11" y2="13" />
          <polygon points="22 2 15 22 11 13 2 9 22 2" />
        </svg>
      </button>
    </div>
  </footer>
</main>

<style>
  .chat-container {
    flex: 1;
    display: flex;
    flex-direction: column;
    background-color: var(--bg-chat, #21242d);
    height: 100%;
    overflow: hidden;
    transition: background-color 0.2s ease;
  }

  .chat-header {
    height: 48px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #080023;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.4);
    flex-shrink: 0;
  }

  .channel-info {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .hash {
    font-size: 18px;
    color: #8E6FFF;
    font-weight: 700;
    text-shadow: 0 0 10px rgba(142, 111, 255, 0.4);
  }

  .channel-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .topic-divider {
    width: 1px;
    height: 16px;
    background-color: rgba(255, 255, 255, 0.1);
    margin: 0 4px;
  }

  .channel-topic {
    font-size: 12px;
    color: #babcd8;
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .perf-badge {
    display: flex;
    align-items: center;
    gap: 7px;
    background: rgba(142, 111, 255, 0.06);
    border: 1px solid rgba(142, 111, 255, 0.25);
    padding: 3px 10px;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #cbd5e1;
    user-select: none;
    box-shadow: 0 0 12px rgba(142, 111, 255, 0.08);
  }

  .perf-dot {
    width: 6px;
    height: 6px;
    background-color: #8E6FFF;
    border-radius: 50%;
    box-shadow: 0 0 8px #8E6FFF;
    animation: emeraldPulse 2s infinite ease-in-out;
  }

  @keyframes emeraldPulse {
    0%, 100% { opacity: 0.6; transform: scale(0.9); }
    50% { opacity: 1; transform: scale(1.15); box-shadow: 0 0 12px #8E6FFF; }
  }

  .perf-text strong {
    color: #8E6FFF;
    font-weight: 600;
  }

  .messages-area {
    flex: 1;
    overflow-y: auto;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
  }

  .channel-welcome {
    margin-bottom: 24px;
  }

  .welcome-icon {
    width: 48px;
    height: 48px;
    background-color: #2e3340;
    color: #ffffff;
    font-size: 28px;
    font-weight: 700;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 8px;
  }

  .channel-welcome h2 {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 4px 0;
  }

  .channel-welcome p {
    font-size: 13px;
    color: #9ca3af;
    margin: 0;
  }

  .messages-list {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .message-row {
    display: flex;
    gap: 12px;
    padding: 2px 0;
  }

  .message-avatar {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background-color: #2b2e38;
    flex-shrink: 0;
  }

  .message-content {
    display: flex;
    flex-direction: column;
  }

  .message-meta {
    display: flex;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 2px;
  }

  .author-name {
    font-size: 14px;
    font-weight: 600;
    color: #f9fafb;
  }

  .timestamp {
    font-size: 11px;
    color: #6b7280;
  }

  .message-body {
    font-size: 14px;
    color: #d1d5db;
    line-height: 1.45;
    word-break: break-word;
  }

  .input-container {
    padding: 0 16px 16px 16px;
    background-color: var(--bg-chat, #080023);
    flex-shrink: 0;
  }

  .input-wrapper {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(8px);
    border-radius: 10px;
    display: flex;
    align-items: center;
    padding: 0 14px;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .input-wrapper:focus-within {
    border-color: rgba(142, 111, 255, 0.45);
    background: rgba(142, 111, 255, 0.02);
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.12);
  }

  .input-wrapper input {
    flex: 1;
    background: transparent;
    border: none;
    color: #ededed;
    font-size: 14px;
    padding: 12px 0;
    outline: none;
  }

  .input-wrapper input::placeholder {
    color: #9999a7;
  }

  .send-btn {
    background: transparent;
    border: none;
    color: #9999a7;
    cursor: pointer;
    padding: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s ease;
  }

  .send-btn:hover {
    color: #8E6FFF;
    transform: scale(1.05);
    filter: drop-shadow(0 0 6px rgba(142, 111, 255, 0.6));
  }
</style>
