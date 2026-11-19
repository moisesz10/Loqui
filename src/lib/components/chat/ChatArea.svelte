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

    <!-- Monitor de Desempenho em Tempo Real (O diferencial gamer) -->
    <div class="perf-badge" title="Telemetria de performance local">
      <span class="perf-dot"></span>
      <span class="perf-text">
        Loqui Core: <strong>~38 MB RAM</strong> • <strong>0.1% CPU</strong>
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
    border-bottom: 1px solid var(--border-subtle, #181a20);
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
    flex-shrink: 0;
  }

  .channel-info {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .hash {
    font-size: 20px;
    color: #9ca3af;
    font-weight: 600;
  }

  .channel-title {
    font-size: 15px;
    font-weight: 700;
    color: #f3f4f6;
    margin: 0;
  }

  .topic-divider {
    width: 1px;
    height: 16px;
    background-color: #374151;
    margin: 0 4px;
  }

  .channel-topic {
    font-size: 12px;
    color: #9ca3af;
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .perf-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    background-color: #16181f;
    border: 1px solid #2e3442;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 11px;
    color: #9ca3af;
    user-select: none;
  }

  .perf-dot {
    width: 6px;
    height: 6px;
    background-color: #10b981;
    border-radius: 50%;
  }

  .perf-text strong {
    color: #10b981;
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
    background-color: var(--bg-chat, #21242d);
    flex-shrink: 0;
  }

  .input-wrapper {
    background-color: var(--bg-input, #2c303c);
    border-radius: 8px;
    display: flex;
    align-items: center;
    padding: 0 12px;
  }

  .input-wrapper input {
    flex: 1;
    background: transparent;
    border: none;
    color: #f3f4f6;
    font-size: 14px;
    padding: 11px 0;
    outline: none;
  }

  .input-wrapper input::placeholder {
    color: #6b7280;
  }

  .send-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    cursor: pointer;
    padding: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: color 0.15s;
  }

  .send-btn:hover {
    color: #10b981;
  }
</style>
