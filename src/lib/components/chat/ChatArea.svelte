<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { botService } from '../../services/bot-service.svelte';

  let inputContent = $state('');

  let matchingSlashCommands = $derived.by(() => {
    const raw = inputContent.trim();
    if (!raw.startsWith('/')) return [];
    const q = raw.split(' ')[0].toLowerCase();
    return botService.allSlashCommands.filter((c) => c.command.toLowerCase().startsWith(q));
  });

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Tab' && matchingSlashCommands.length > 0) {
      event.preventDefault();
      inputContent = `${matchingSlashCommands[0].command} `;
      return;
    }
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function selectSlashCommand(cmd: string) {
    inputContent = cmd;
    sendMessage();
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
      <button
        type="button"
        class="bots-manage-btn"
        onclick={() =>
          appState.openEditChannel(appState.activeChannel?.id || 'ch_1', 'integrations')}
        title="Gerenciar Bots, Comandos Slash e Webhooks deste canal"
      >
        <span class="bot-dot"></span>
        <span>Bots & Integrações ({botService.bots.filter((b) => b.enabled).length})</span>
      </button>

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
      <p>
        Este canal está pronto para conversar e receber eventos de bots. Digite
        <code>/help</code> ou <code>/ping</code> para testar o gateway de bots.
      </p>
    </div>

    <div class="messages-list">
      {#each appState.currentChannelMessages as message (message.id)}
        <div class="message-row" class:is-bot-msg={message.author.isBot}>
          <img
            src={message.author.avatarUrl}
            alt={message.author.displayName}
            class="message-avatar"
          />
          <div class="message-content">
            <div class="message-meta">
              <span class="author-name">{message.author.displayName}</span>
              {#if message.author.isBot}
                <span class="bot-badge-pill">{message.author.botTag || 'BOT'}</span>
              {/if}
              <span class="timestamp">{formatTime(message.createdAt)}</span>
            </div>

            {#if message.content}
              <div class="message-body">
                {message.content}
              </div>
            {/if}

            {#if message.embed}
              <div
                class="bot-embed-card"
                style="--embed-accent: {message.embed.color || '#ac91ff'};"
              >
                <div class="embed-header-row">
                  {#if message.embed.title}
                    <h4 class="embed-title">{message.embed.title}</h4>
                  {/if}
                  {#if message.embed.badge}
                    <span class="embed-status-pill">{message.embed.badge}</span>
                  {/if}
                </div>

                {#if message.embed.description}
                  <p class="embed-description">{message.embed.description}</p>
                {/if}

                {#if message.embed.fields && message.embed.fields.length > 0}
                  <div class="embed-fields-grid">
                    {#each message.embed.fields as field (`${field.name}_${field.value}`)}
                      <div class="embed-field-box" class:inline={field.inline}>
                        <span class="field-name">{field.name}</span>
                        <span class="field-val">{field.value}</span>
                      </div>
                    {/each}
                  </div>
                {/if}

                {#if message.embed.footer}
                  <div class="embed-footer">{message.embed.footer}</div>
                {/if}
              </div>
            {/if}
          </div>
        </div>
      {/each}
    </div>
  </div>

  <!-- Message Input Bar with Slash Command Autocomplete -->
  <footer class="input-container">
    {#if matchingSlashCommands.length > 0}
      <div class="slash-autocomplete-menu" role="listbox" aria-label="Comandos de Bot">
        <div class="slash-menu-header">
          <span>COMANDOS DE BOTS DISPONÍVEIS</span>
          <span class="slash-hint">Clique ou pressione Enter</span>
        </div>
        {#each matchingSlashCommands as cmd (cmd.command)}
          <button
            type="button"
            class="slash-cmd-item"
            onclick={() => selectSlashCommand(cmd.command)}
          >
            <div class="cmd-left">
              <span class="cmd-name">{cmd.command}</span>
              <span class="cmd-desc">{cmd.description}</span>
            </div>
            <span class="cmd-bot-tag">{cmd.botName}</span>
          </button>
        {/each}
      </div>
    {/if}

    <div class="input-wrapper">
      <input
        type="text"
        placeholder={`Conversar ou digitar / para comandos de bot em #${appState.activeChannel?.name || 'chat'}`}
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
    height: 48px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #080023;
    border-bottom: 1px solid rgba(172, 145, 255, 0.14);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.4);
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
    color: #8e6fff;
    font-weight: 700;
    text-shadow: 0 0 10px rgba(142, 111, 255, 0.4);
  }

  .channel-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #ededed;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .topic-divider {
    width: 1px;
    height: 16px;
    background-color: rgba(172, 145, 255, 0.2);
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

  .header-right-actions {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }

  .bots-manage-btn {
    display: flex;
    align-items: center;
    gap: 7px;
    background: linear-gradient(180deg, rgba(118, 85, 221, 0.2) 0%, rgba(88, 44, 223, 0.14) 100%);
    border: 1px solid rgba(172, 145, 255, 0.35);
    color: #ededed;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.18s ease;
  }

  .bots-manage-btn:hover {
    border-color: #ac91ff;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.35);
  }

  .bot-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #ddff6f;
    box-shadow: 0 0 8px #ddff6f;
  }

  .perf-badge {
    display: flex;
    align-items: center;
    gap: 7px;
    background: rgba(142, 111, 255, 0.06);
    border: 1px solid rgba(142, 111, 255, 0.22);
    padding: 4px 10px;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #cbd5e1;
    user-select: none;
  }

  .perf-dot {
    width: 6px;
    height: 6px;
    background-color: #8e6fff;
    border-radius: 50%;
    box-shadow: 0 0 8px #8e6fff;
  }

  .perf-text strong {
    color: #ac91ff;
    font-weight: 600;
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
    border-bottom: 1px solid rgba(172, 145, 255, 0.14);
    margin-bottom: 8px;
  }

  .welcome-icon {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: linear-gradient(135deg, #24113d, #352154);
    border: 1px solid rgba(172, 145, 255, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 26px;
    font-weight: 700;
    color: #ac91ff;
    margin-bottom: 12px;
  }

  .channel-welcome h2 {
    font-size: 22px;
    font-weight: 800;
    color: #ededed;
    margin-bottom: 4px;
  }

  .channel-welcome p {
    font-size: 13px;
    color: #babcd8;
  }

  .channel-welcome code {
    background: rgba(172, 145, 255, 0.15);
    color: #ddff6f;
    padding: 2px 6px;
    border-radius: 5px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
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
    background-color: rgba(172, 145, 255, 0.05);
  }

  .message-row.is-bot-msg {
    background-color: rgba(142, 111, 255, 0.04);
  }

  .message-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background-color: #130d33;
    flex-shrink: 0;
    border: 1px solid rgba(172, 145, 255, 0.25);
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
    color: #ededed;
  }

  .bot-badge-pill {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ddff6f;
    font-size: 10px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 4px;
    letter-spacing: 0.05em;
    border: 1px solid rgba(221, 255, 111, 0.35);
  }

  .timestamp {
    font-size: 11px;
    color: #9999a7;
  }

  .message-body {
    font-size: 14px;
    color: #ededed;
    line-height: 1.45;
    word-break: break-word;
    white-space: pre-wrap;
  }

  /* Bot Embed Card (Orchid Style) */
  .bot-embed-card {
    margin-top: 4px;
    max-width: 520px;
    background: #0d0a21;
    background-image: linear-gradient(
      180deg,
      rgba(255, 255, 255, 0.01) 0%,
      rgba(255, 255, 255, 0.05) 100%
    );
    border: 1px solid rgba(172, 145, 255, 0.22);
    border-left: 3.5px solid var(--embed-accent, #ac91ff);
    border-radius: 12px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .embed-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }

  .embed-title {
    margin: 0;
    font-size: 14px;
    font-weight: 800;
    color: #ededed;
  }

  .embed-status-pill {
    background: rgba(221, 255, 111, 0.14);
    border: 1px solid rgba(221, 255, 111, 0.35);
    color: #ddff6f;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 999px;
    letter-spacing: 0.04em;
  }

  .embed-description {
    margin: 0;
    font-size: 13px;
    color: #babcd8;
    line-height: 1.5;
    white-space: pre-wrap;
  }

  .embed-fields-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 8px;
  }

  .embed-field-box {
    background: rgba(8, 0, 35, 0.6);
    border: 1px solid rgba(172, 145, 255, 0.14);
    border-radius: 8px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .field-name {
    font-size: 10px;
    font-weight: 700;
    color: #9999a7;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }

  .field-val {
    font-size: 12.5px;
    font-weight: 700;
    color: #ededed;
  }

  .embed-footer {
    font-size: 11px;
    color: #9999a7;
    border-top: 1px solid rgba(172, 145, 255, 0.12);
    padding-top: 8px;
  }

  /* Input & Slash Command Autocomplete */
  .input-container {
    position: relative;
    padding: 0 16px 20px 16px;
  }

  .slash-autocomplete-menu {
    position: absolute;
    bottom: 72px;
    left: 16px;
    right: 16px;
    max-width: 540px;
    background: #0d0a21;
    border: 1px solid rgba(172, 145, 255, 0.35);
    border-radius: 12px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.75);
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    z-index: 50;
  }

  .slash-menu-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 10px 6px 10px;
    font-size: 10px;
    font-weight: 800;
    color: #ac91ff;
    letter-spacing: 0.06em;
  }

  .slash-hint {
    color: #9999a7;
    font-weight: 600;
  }

  .slash-cmd-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    background: transparent;
    border: none;
    border-radius: 8px;
    padding: 8px 10px;
    text-align: left;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .slash-cmd-item:hover {
    background: rgba(142, 111, 255, 0.16);
  }

  .cmd-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .cmd-name {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 800;
    color: #ddff6f;
  }

  .cmd-desc {
    font-size: 12.5px;
    color: #babcd8;
  }

  .cmd-bot-tag {
    font-size: 10px;
    font-weight: 700;
    color: #ac91ff;
    background: rgba(172, 145, 255, 0.12);
    padding: 2px 7px;
    border-radius: 999px;
  }

  .input-wrapper {
    display: flex;
    align-items: center;
    background-color: rgba(237, 237, 237, 0.08);
    border: 1.5px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 4px 12px;
    transition:
      border-color 0.2s,
      box-shadow 0.2s;
  }

  .input-wrapper:focus-within {
    border-color: #ac91ff;
    box-shadow: 0 0 0 3px rgba(172, 145, 255, 0.16);
  }

  .input-wrapper input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 14px;
    padding: 10px 0;
  }

  .input-wrapper input::placeholder {
    color: #9999a7;
  }

  .send-btn {
    background: transparent;
    border: none;
    color: #ac91ff;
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
    color: #ddff6f;
    background-color: rgba(172, 145, 255, 0.15);
  }
</style>
