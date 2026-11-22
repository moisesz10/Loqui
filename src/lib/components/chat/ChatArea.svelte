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

  function formatTime(date: Date | string): string {
    const d = date instanceof Date ? date : new Date(date);
    if (isNaN(d.getTime())) return '';
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(d);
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

    <div class="header-right-actions">
      <div class="perf-badge" title="Telemetria de performance local Loqui">
        <span class="perf-dot"></span>
        <span class="perf-text">
          LOQUI ENGINE: <strong>~34 MB RAM</strong> • <strong>11ms</strong>
        </span>
      </div>
    </div>
  </header>

  <!-- Message Feed -->
  <div class="messages-area">
    <div class="channel-welcome">
      <div class="welcome-icon">#</div>
      <h2>Bem-vindo a #{appState.activeChannel?.name}!</h2>
      <p>Este é o início do canal #{appState.activeChannel?.name}.</p>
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

            {#if message.content}
              <div class="message-body">
                {message.content}
              </div>
            {/if}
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
        placeholder={`Conversar em #${appState.activeChannel?.name || 'chat'}`}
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
    background-color: var(--bg-chat, #080023);
    height: 100%;
    overflow: hidden;
    transition: background-color 0.2s ease;
  }

  .chat-header {
    height: 56px;
    padding: 0 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg-header, #080023);
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    flex-shrink: 0;
    gap: 12px;
  }

  .channel-info {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .hash {
    font-size: 18px;
    color: #6833ff;
    font-weight: 700;
  }

  .channel-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
    letter-spacing: -0.01em;
  }

  .topic-divider {
    width: 1px;
    height: 16px;
    background-color: var(--border-subtle, rgba(172, 145, 255, 0.2));
    margin: 0 4px;
  }

  .channel-topic {
    font-size: 12px;
    color: var(--text-muted, #babcd8);
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .header-right-actions {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }

  .perf-badge {
    display: flex;
    align-items: center;
    gap: 7px;
    background: var(--bg-hover, rgba(142, 111, 255, 0.06));
    border: 1px solid var(--border-subtle, rgba(142, 111, 255, 0.22));
    padding: 4px 10px;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: var(--text-secondary, #cbd5e1);
    user-select: none;
  }

  .perf-dot {
    width: 6px;
    height: 6px;
    background-color: #6833ff;
    border-radius: 50%;
  }

  .perf-text strong {
    color: #6833ff;
    font-weight: 700;
  }

  .messages-area {
    flex: 1;
    padding: 20px 16px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .channel-welcome {
    padding: 16px 0;
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    margin-bottom: 8px;
  }

  .welcome-icon {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: var(--bg-active, rgba(142, 111, 255, 0.16));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.3));
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 26px;
    font-weight: 700;
    color: #6833ff;
    margin-bottom: 12px;
  }

  .channel-welcome h2 {
    font-size: 22px;
    font-weight: 800;
    color: var(--text-primary, #ededed);
    margin-bottom: 4px;
  }

  .channel-welcome p {
    font-size: 13px;
    color: var(--text-muted, #babcd8);
  }

  .messages-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .message-row {
    display: flex;
    gap: 12px;
    padding: 6px 10px;
    border-radius: 10px;
    transition: background-color 0.12s;
  }

  .message-row:hover {
    background-color: var(--bg-hover, rgba(172, 145, 255, 0.05));
  }

  .message-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background-color: var(--bg-card, #130d33);
    flex-shrink: 0;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.25));
  }

  .message-content {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
    flex: 1;
  }

  .message-meta {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .author-name {
    font-size: 14px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .timestamp {
    font-size: 11px;
    color: var(--text-muted, #9999a7);
  }

  .message-body {
    font-size: 14px;
    color: var(--text-primary, #ededed);
    line-height: 1.45;
    word-break: break-word;
    white-space: pre-wrap;
  }

  .input-container {
    position: relative;
    padding: 0 16px 20px 16px;
  }

  .input-wrapper {
    display: flex;
    align-items: center;
    background-color: var(--bg-input, rgba(237, 237, 237, 0.08));
    border: 1.5px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    border-radius: 10px;
    padding: 4px 12px;
    transition:
      border-color 0.2s,
      box-shadow 0.2s;
  }

  .input-wrapper:focus-within {
    border-color: #6833ff;
    box-shadow: 0 0 0 3px rgba(104, 51, 255, 0.16);
  }

  .input-wrapper input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text-primary, #ededed);
    font-size: 14px;
    padding: 10px 0;
  }

  .input-wrapper input::placeholder {
    color: var(--text-muted, #9999a7);
  }

  .send-btn {
    background: transparent;
    border: none;
    color: #6833ff;
    cursor: pointer;
    padding: 6px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition:
      color 0.15s,
      background-color 0.15s;
  }

  .send-btn:hover {
    color: #5e30ff;
    background-color: var(--bg-hover, rgba(172, 145, 255, 0.15));
  }
</style>
