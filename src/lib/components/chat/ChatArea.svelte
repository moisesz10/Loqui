<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';

  let inputContent = $state('');
  let pendingImageUrl = $state<string | undefined>(undefined);
  let fileInputEl = $state<HTMLInputElement | null>(null);

  let editingMessageId = $state<string | null>(null);
  let editingText = $state('');

  let isDmMode = $derived(appState.activeServerId === 'home' && appState.homeTab === 'dms');
  let dmPartner = $derived(appState.activeDmUser);
  let targetTitle = $derived(
    isDmMode ? dmPartner?.name || 'Mensagens Diretas' : appState.activeChannel?.name || 'chat',
  );

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function triggerImageUpload() {
    fileInputEl?.click();
  }

  async function handleImageSelected(e: Event) {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;
    try {
      pendingImageUrl = await apiClient.uploadImage(file);
    } catch (err) {
      appState.globalBroadcastAlert =
        err instanceof Error ? err.message : 'Não foi possível enviar a imagem.';
      clearPendingImage();
    }
  }

  function clearPendingImage() {
    pendingImageUrl = undefined;
    if (fileInputEl) fileInputEl.value = '';
  }

  function sendMessage() {
    const text = inputContent.trim();
    if (!text && !pendingImageUrl) return;
    appState.sendMessage(text, pendingImageUrl);
    inputContent = '';
    clearPendingImage();
  }

  function startEditMessage(msgId: string, currentText: string) {
    editingMessageId = msgId;
    editingText = currentText;
  }

  function saveEditMessage(channelId: string, msgId: string) {
    if (editingText.trim()) {
      appState.editMessage(channelId, msgId, editingText);
    }
    editingMessageId = null;
    editingText = '';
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
  <!-- Cabeçalho Limpo do Canal ou Mensagem Direta -->
  <header class="chat-header">
    <div class="channel-info">
      {#if isDmMode}
        <span class="hash">@</span>
        <h1 class="channel-title">{targetTitle}</h1>
        {#if dmPartner}
          <span class="topic-divider"></span>
          <p class="channel-topic">{dmPartner.activity}</p>
        {/if}
      {:else}
        <span class="hash">#</span>
        <h1 class="channel-title">{targetTitle}</h1>
        {#if appState.activeChannel?.topic}
          <span class="topic-divider"></span>
          <p class="channel-topic">{appState.activeChannel.topic}</p>
        {/if}
      {/if}
    </div>
  </header>

  {#if isDmMode && !dmPartner}
    <!-- Estado Vazio de Mensagens Diretas -->
    <div class="empty-dm-stage">
      <div class="welcome-icon">@</div>
      <h2>Suas Mensagens Diretas</h2>
      <p>Adicione um amigo na aba Amigos e clique em 💬 para iniciar uma conversa privada.</p>
      <button
        type="button"
        class="go-friends-btn"
        onclick={() => appState.selectHome('friends')}
      >
        Ir para Amigos
      </button>
    </div>
  {:else}
    <!-- Feed de Mensagens -->
    <div class="messages-area">
      <div class="channel-welcome">
        <div class="welcome-icon">{isDmMode ? '@' : '#'}</div>
        <h2>
          {isDmMode ? `Conversa com ${targetTitle}` : `Bem-vindo a #${targetTitle}!`}
        </h2>
        <p>
          {isDmMode
            ? `Este é o início do seu histórico de mensagens diretas com ${targetTitle}.`
            : `Este é o início do canal #${targetTitle}.`}
        </p>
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
                <button
                  type="button"
                  class="author-name"
                  style="border:none;background:transparent;padding:0;cursor:pointer;font:inherit;color:inherit;"
                  onclick={() => appState.openPublicProfile(message.author.id)}
                >
                  {message.author.displayName}
                </button>
                <span class="timestamp">{formatTime(message.createdAt)}</span>
                {#if message.edited}
                  <span class="edited-tag">(editado)</span>
                {/if}
              </div>

              {#if editingMessageId === message.id}
                <div class="edit-msg-box">
                  <input
                    type="text"
                    class="edit-msg-input"
                    bind:value={editingText}
                    onkeydown={(e) => {
                      if (e.key === 'Enter') saveEditMessage(message.channelId, message.id);
                      if (e.key === 'Escape') editingMessageId = null;
                    }}
                  />
                  <button
                    type="button"
                    class="msg-mini-btn save"
                    onclick={() => saveEditMessage(message.channelId, message.id)}
                  >
                    Salvar
                  </button>
                  <button
                    type="button"
                    class="msg-mini-btn"
                    onclick={() => (editingMessageId = null)}
                  >
                    Cancelar
                  </button>
                </div>
              {:else if message.content}
                <div class="message-body">
                  {message.content}
                </div>
              {/if}

              {#if message.imageUrl}
                <div class="message-image-wrap">
                  <img src={message.imageUrl} alt="Anexo enviado" class="message-attached-img" />
                </div>
              {/if}
            </div>

            {#if message.author.id === appState.currentUser.id && editingMessageId !== message.id}
              <div class="message-hover-actions">
                <button
                  type="button"
                  class="msg-action-btn"
                  title="Editar mensagem"
                  aria-label="Editar mensagem"
                  onclick={() => startEditMessage(message.id, message.content)}
                >
                  Editar
                </button>
                <button
                  type="button"
                  class="msg-action-btn danger"
                  title="Excluir mensagem"
                  aria-label="Excluir mensagem"
                  onclick={() => appState.deleteMessage(message.channelId, message.id)}
                >
                  Excluir
                </button>
              </div>
            {/if}
          </div>
        {/each}
      </div>
    </div>

    <!-- Barra de Envio com Suporte a Imagem -->
    <footer class="input-container">
      {#if pendingImageUrl}
        <div class="pending-image-bar">
          <img src={pendingImageUrl} alt="Prévia do anexo" class="pending-thumb" />
          <span class="pending-label">Imagem pronta para envio</span>
          <button type="button" class="remove-pending-btn" onclick={clearPendingImage}>
            Remover
          </button>
        </div>
      {/if}

      <div class="input-wrapper">
        <input
          bind:this={fileInputEl}
          type="file"
          accept="image/*"
          class="hidden-file-input"
          onchange={handleImageSelected}
        />
        <button
          type="button"
          class="attach-btn"
          onclick={triggerImageUpload}
          title="Anexar imagem"
          aria-label="Anexar imagem"
        >
          +
        </button>

        <input
          type="text"
          placeholder={`Conversar em ${isDmMode ? '@' : '#'}${targetTitle}`}
          aria-label={`Mensagem para ${targetTitle}`}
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
  {/if}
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

  .empty-dm-stage {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 32px;
    text-align: center;
    gap: 10px;
  }

  .empty-dm-stage h2 {
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .empty-dm-stage p {
    font-size: 0.88rem;
    color: var(--text-muted, #9999a7);
    max-width: 380px;
    margin: 0;
  }

  .go-friends-btn {
    margin-top: 8px;
    height: 40px;
    padding: 0 20px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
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
    font-size: 24px;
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
    gap: 10px;
  }

  .message-row {
    position: relative;
    display: flex;
    gap: 12px;
    padding: 8px 12px;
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
    object-fit: cover;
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

  .timestamp,
  .edited-tag {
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

  .message-image-wrap {
    margin-top: 6px;
  }

  .message-attached-img {
    max-width: 340px;
    max-height: 260px;
    border-radius: 12px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    object-fit: cover;
  }

  .message-hover-actions {
    display: none;
    align-items: center;
    gap: 6px;
    align-self: flex-start;
  }

  .message-row:hover .message-hover-actions {
    display: flex;
  }

  .msg-action-btn {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    color: var(--text-secondary, #babcd8);
    font-size: 11px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 6px;
    cursor: pointer;
  }

  .msg-action-btn:hover {
    color: var(--text-primary, #ededed);
    border-color: #6833ff;
  }

  .msg-action-btn.danger:hover {
    color: #ef4444;
    border-color: #ef4444;
  }

  .edit-msg-box {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 4px;
  }

  .edit-msg-input {
    flex: 1;
    height: 36px;
    padding: 0 12px;
    border-radius: 8px;
    background: var(--bg-input, rgba(237, 237, 237, 0.08));
    border: 1px solid #6833ff;
    color: var(--text-primary, #ededed);
    font-size: 13.5px;
    outline: none;
  }

  .msg-mini-btn {
    height: 32px;
    padding: 0 12px;
    border-radius: 6px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    background: transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .msg-mini-btn.save {
    background: #6833ff;
    border-color: #6833ff;
    color: #ffffff;
  }

  .input-container {
    position: relative;
    padding: 0 16px 20px 16px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .pending-image-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 12px;
    border-radius: 10px;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
  }

  .pending-thumb {
    width: 42px;
    height: 42px;
    border-radius: 8px;
    object-fit: cover;
  }

  .pending-label {
    flex: 1;
    font-size: 12.5px;
    color: var(--text-secondary, #babcd8);
    font-weight: 600;
  }

  .remove-pending-btn {
    background: transparent;
    border: 1px solid rgba(239, 68, 68, 0.35);
    color: #ef4444;
    font-size: 11.5px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
  }

  .hidden-file-input {
    display: none;
  }

  .input-wrapper {
    display: flex;
    align-items: center;
    gap: 10px;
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

  .attach-btn {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.28));
    background: var(--bg-hover, rgba(172, 145, 255, 0.1));
    color: var(--text-secondary, #babcd8);
    font-size: 16px;
    font-weight: 700;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .attach-btn:hover {
    color: #6833ff;
    border-color: #6833ff;
  }

  .input-wrapper input[type='text'] {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text-primary, #ededed);
    font-size: 14px;
    padding: 10px 0;
  }

  .input-wrapper input[type='text']::placeholder {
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
