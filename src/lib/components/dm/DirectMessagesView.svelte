<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { appState } from '../../services/app-state.svelte';
  import { realtimeService } from '../../services/realtime-service';
  import {
    dmService,
    type DmAttachment,
    type DmConversation,
    type DmMessage,
  } from '../../services/dm-service.svelte';
  import {
    formatConversationDayLabel,
    formatFileSize,
    formatMessageTime,
    isDifferentCalendarDay,
    shouldGroupWithPreviousMessage,
  } from '../../utils/dm-format';

  const QUICK_EMOJIS = ['👍', '❤️', '😂', '🔥', '😮', '🎉', '🙏', '👀', '🎮', '💜'];

  let searchQuery = $state('');
  let showArchived = $state(false);
  let newDmUsername = $state('');
  let isStartingDm = $state(false);
  let newDmError = $state('');

  let composerText = $state('');
  let replyTarget = $state<DmMessage | null>(null);
  let editingMessageId = $state<string | null>(null);
  let editingText = $state('');
  let showEmojiPicker = $state(false);
  let pendingAttachments = $state<DmAttachment[]>([]);
  let uploadProgress = $state<number | null>(null);
  let uploadError = $state('');
  let fileInputEl = $state<HTMLInputElement | null>(null);
  let messagesContainerEl = $state<HTMLDivElement | null>(null);
  let textareaEl = $state<HTMLTextAreaElement | null>(null);

  let showContactProfile = $state(false);
  let showReportModal = $state(false);
  let reportReason = $state('');
  let reportFeedback = $state('');
  let lightboxImageUrl = $state<string | null>(null);

  let searchDebounce: ReturnType<typeof setTimeout> | null = null;

  let activeConv = $derived(dmService.activeConversation);
  let messages = $derived(dmService.activeMessages);
  let visibleConversations = $derived(
    showArchived ? dmService.archivedConversations : dmService.conversations,
  );
  let activeTyping = $derived(
    dmService.activeConversationId ? dmService.typingByConversation[dmService.activeConversationId] : null,
  );
  let hasMore = $derived(
    dmService.activeConversationId ? Boolean(dmService.hasMoreByConversation[dmService.activeConversationId]) : false,
  );
  let isBlocked = $derived(Boolean(activeConv?.blockedByMe || activeConv?.blockedByPartner));

  onMount(() => {
    dmService.setCurrentUser(appState.currentUser.id, appState.currentUser.displayName);
    dmService.requestNotificationPermission();
    if (!realtimeService.isConnected) {
      realtimeService.connect();
    }
    void dmService.loadConversations('', false);

    // Fallback seguro: só sincroniza via HTTP se o WebSocket estiver desconectado
    const fallbackTimer = setInterval(() => {
      if (!realtimeService.isConnected && document.visibilityState === 'visible') {
        realtimeService.connect();
        void dmService.syncActiveState();
      }
    }, 4000);

    return () => {
      clearInterval(fallbackTimer);
    };
  });

  // Auto-scroll para a última mensagem ao receber/enviar na conversa ativa
  let lastMessageKey = $derived(
    messages.length > 0 ? `${dmService.activeConversationId}:${messages[messages.length - 1].id}` : '',
  );
  $effect(() => {
    if (lastMessageKey && messagesContainerEl) {
      void tick().then(() => {
        if (messagesContainerEl) {
          messagesContainerEl.scrollTop = messagesContainerEl.scrollHeight;
        }
      });
    }
  });

  function handleSearchChange() {
    if (searchDebounce) clearTimeout(searchDebounce);
    searchDebounce = setTimeout(() => {
      void dmService.loadConversations(searchQuery, showArchived);
    }, 220);
  }

  function toggleArchiveView(archived: boolean) {
    showArchived = archived;
    void dmService.loadConversations(searchQuery, archived);
  }

  async function handleStartNewDm(e: Event) {
    e.preventDefault();
    if (!newDmUsername.trim() || isStartingDm) return;
    isStartingDm = true;
    newDmError = '';
    try {
      await dmService.openConversationWithUser({ username: newDmUsername.trim() });
      newDmUsername = '';
      showArchived = false;
    } catch (err) {
      newDmError = err instanceof Error ? err.message : 'Não foi possível iniciar conversa.';
    } finally {
      isStartingDm = false;
    }
  }

  async function handleSelectConversation(conv: DmConversation) {
    replyTarget = null;
    editingMessageId = null;
    uploadError = '';
    await dmService.selectConversation(conv.id);
  }

  function handleComposerInput() {
    if (dmService.activeConversationId) {
      dmService.sendTyping(dmService.activeConversationId, composerText.trim().length > 0);
    }
    if (textareaEl) {
      textareaEl.style.height = 'auto';
      textareaEl.style.height = `${Math.min(textareaEl.scrollHeight, 140)}px`;
    }
  }

  function isMobileDevice(): boolean {
    return typeof window !== 'undefined' && window.innerWidth <= 768;
  }

  function handleComposerKeydown(e: KeyboardEvent) {
    // Desktop: Enter envia, Shift+Enter quebra linha. Mobile: Enter quebra linha e botão envia.
    if (e.key === 'Enter' && !e.shiftKey && !isMobileDevice()) {
      e.preventDefault();
      void handleSend();
    }
  }

  async function handleSend() {
    if (!activeConv || isBlocked) return;
    const text = composerText.trim();
    if (!text && pendingAttachments.length === 0) return;

    const toSendAttachments = [...pendingAttachments];
    const replyId = replyTarget?.id || null;
    composerText = '';
    pendingAttachments = [];
    replyTarget = null;
    showEmojiPicker = false;
    if (textareaEl) textareaEl.style.height = 'auto';

    dmService.sendTyping(activeConv.id, false);
    await dmService.sendMessage(activeConv.id, text, {
      replyToId: replyId,
      attachments: toSendAttachments,
    });
  }

  async function handleFileSelected(e: Event) {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;
    uploadError = '';
    uploadProgress = 0;
    try {
      const uploaded = await dmService.uploadAttachment(file, (pct) => {
        uploadProgress = pct;
      });
      pendingAttachments = [...pendingAttachments, uploaded];
    } catch (err) {
      uploadError = err instanceof Error ? err.message : 'Falha ao enviar anexo.';
    } finally {
      uploadProgress = null;
      if (fileInputEl) fileInputEl.value = '';
    }
  }

  function removePendingAttachment(id: string) {
    pendingAttachments = pendingAttachments.filter((a) => a.id !== id);
  }

  function startEdit(msg: DmMessage) {
    editingMessageId = msg.id;
    editingText = msg.content;
  }

  async function saveEdit(msgId: string) {
    if (!activeConv || !editingText.trim()) return;
    await dmService.editMessage(activeConv.id, msgId, editingText);
    editingMessageId = null;
    editingText = '';
  }

  async function handleSubmitReport(e: Event) {
    e.preventDefault();
    if (!activeConv || reportReason.trim().length < 5) return;
    try {
      await dmService.reportUser(activeConv.partner.id, reportReason.trim(), activeConv.id);
      reportFeedback = 'Denúncia registrada com sucesso para análise de segurança.';
      reportReason = '';
      setTimeout(() => {
        showReportModal = false;
        reportFeedback = '';
      }, 2200);
    } catch (err) {
      reportFeedback = err instanceof Error ? err.message : 'Erro ao enviar denúncia.';
    }
  }

  function handleGlobalKeydown(event: KeyboardEvent) {
    if (event.key !== 'Escape') return;
    if (lightboxImageUrl) {
      lightboxImageUrl = null;
    } else if (showReportModal) {
      showReportModal = false;
    } else if (showContactProfile) {
      showContactProfile = false;
    } else if (showEmojiPicker) {
      showEmojiPicker = false;
    }
  }
</script>

<svelte:window onkeydown={handleGlobalKeydown} />

<div class="dm-shell" class:has-active-chat={Boolean(activeConv)}>
  <!-- SIDEBAR DE CONVERSAS (DESKTOP FIXA / MOBILE TELA 1) -->
  <aside class="dm-sidebar" aria-label="Conversas Diretas">
    <div class="dm-sidebar-header">
      <h2 class="dm-sidebar-title">Mensagens Diretas</h2>
      <div class="dm-tabs-row" role="group" aria-label="Filtrar conversas">
        <button
          type="button"
          class="dm-filter-pill tabular-nums"
          class:active={!showArchived}
          aria-pressed={!showArchived}
          onclick={() => toggleArchiveView(false)}
        >
          Recentes ({dmService.conversations.length})
        </button>
        <button
          type="button"
          class="dm-filter-pill"
          class:active={showArchived}
          aria-pressed={showArchived}
          onclick={() => toggleArchiveView(true)}
        >
          Arquivadas
        </button>
      </div>

      <input
        type="search"
        class="dm-search-input"
        placeholder="Buscar conversa por @usuário..."
        bind:value={searchQuery}
        oninput={handleSearchChange}
        aria-label="Buscar conversa"
      />

      <form class="dm-new-form" onsubmit={handleStartNewDm} autocomplete="off">
        <input
          type="text"
          class="dm-new-input"
          placeholder="Iniciar DM com @usuario..."
          aria-label="Nome de usuário para iniciar conversa direta"
          bind:value={newDmUsername}
        />
        <button
          type="submit"
          class="dm-new-btn"
          aria-label="Iniciar conversa direta"
          disabled={!newDmUsername.trim() || isStartingDm}
        >
          {isStartingDm ? '...' : '+'}
        </button>
      </form>
      {#if newDmError}
        <p class="dm-inline-error" role="alert">{newDmError}</p>
      {/if}
    </div>

    <div class="dm-list-scroll">
      {#if dmService.isLoadingConversations && visibleConversations.length === 0}
        <div class="dm-empty-list">Carregando conversas...</div>
      {:else if visibleConversations.length === 0}
        <div class="dm-empty-list">
          {showArchived ? 'Nenhuma conversa arquivada.' : 'Nenhuma conversa ainda. Digite um @usuário acima para começar.'}
        </div>
      {:else}
        {#each visibleConversations as conv (conv.id)}
          <div class="dm-conv-row" class:active={conv.id === dmService.activeConversationId}>
            <button
              type="button"
              class="dm-conv-main-btn"
              onclick={() => void handleSelectConversation(conv)}
            >
              <div class="dm-avatar-wrap">
                <img src={conv.partner.avatarUrl || '/loqui-logo.svg'} alt={conv.partner.displayName} class="dm-avatar" />
                <span class="dm-status-dot {conv.partner.status}"></span>
              </div>
              <div class="dm-conv-meta">
                <div class="dm-conv-top">
                  <span class="dm-conv-name">
                    {conv.partner.displayName}
                    {#if conv.muted}
                      <span title="Silenciada">🔇</span>
                    {/if}
                  </span>
                  <span class="dm-conv-time tabular-nums">{formatMessageTime(conv.lastMessageAt)}</span>
                </div>
                <div class="dm-conv-bottom">
                  <span class="dm-conv-preview">
                    {#if dmService.typingByConversation[conv.id]}
                      <em>digitando...</em>
                    {:else}
                      {conv.lastMessagePreview || `@${conv.partner.username}`}
                    {/if}
                  </span>
                  {#if conv.unreadCount > 0}
                    <span class="dm-unread-badge tabular-nums" aria-label="{conv.unreadCount} não lidas">
                      {conv.unreadCount > 99 ? '99+' : conv.unreadCount}
                    </span>
                  {/if}
                </div>
              </div>
            </button>

            <div class="dm-conv-hover-actions">
              <button
                type="button"
                class="dm-mini-icon-btn"
                title={conv.archived ? 'Desarquivar' : 'Arquivar'}
                aria-label={conv.archived ? 'Desarquivar conversa' : 'Arquivar conversa'}
                onclick={() => void dmService.updateConversationSettings(conv.id, { archived: !conv.archived })}
              >
                {conv.archived ? '📤' : '📥'}
              </button>
              <button
                type="button"
                class="dm-mini-icon-btn"
                title="Remover da minha lista"
                aria-label="Remover conversa da lista"
                onclick={() => void dmService.hideConversation(conv.id)}
              >
                ✕
              </button>
            </div>
          </div>
        {/each}
      {/if}
    </div>
  </aside>

  <!-- ÁREA PRINCIPAL DE MENSAGENS (DESKTOP DIREITA / MOBILE TELA 2) -->
  <section class="dm-chat-pane" aria-label="Conversa Privada">
    {#if !activeConv}
      <div class="dm-empty-stage">
        <div class="dm-empty-glyph">@</div>
        <h2>Suas Mensagens Diretas</h2>
        <p>Selecione uma conversa à esquerda ou inicie uma nova digitando o @usuário do seu amigo.</p>
      </div>
    {:else}
      <!-- Cabeçalho do contato -->
      <header class="dm-chat-header">
        <div class="dm-header-left">
          <button
            type="button"
            class="dm-mobile-back-btn"
            onclick={() => (dmService.activeConversationId = null)}
            aria-label="Voltar para conversas"
          >
            ←
          </button>
          <button
            type="button"
            class="dm-contact-trigger"
            onclick={() => (showContactProfile = true)}
            title="Ver perfil de {activeConv.partner.displayName}"
          >
            <div class="dm-avatar-wrap small">
              <img src={activeConv.partner.avatarUrl || '/loqui-logo.svg'} alt={activeConv.partner.displayName} class="dm-avatar small" />
              <span class="dm-status-dot {activeConv.partner.status}"></span>
            </div>
            <div class="dm-header-identity">
              <span class="dm-header-name">{activeConv.partner.displayName}</span>
              <span class="dm-header-sub">
                @{activeConv.partner.username} •
                {#if activeConv.partner.status === 'online'}
                  Online
                {:else if activeConv.partner.status === 'idle'}
                  Ausente
                {:else}
                  Offline
                {/if}
              </span>
            </div>
          </button>
        </div>

        <div class="dm-header-actions">
          <button
            type="button"
            class="dm-hdr-btn"
            class:active={activeConv.muted}
            aria-pressed={activeConv.muted}
            aria-label={activeConv.muted ? 'Reativar notificações da conversa' : 'Silenciar conversa'}
            title={activeConv.muted ? 'Reativar notificações' : 'Silenciar conversa'}
            onclick={() => void dmService.updateConversationSettings(activeConv.id, { muted: !activeConv.muted })}
          >
            {activeConv.muted ? '🔇 Silenciada' : '🔔'}
          </button>
          <button
            type="button"
            class="dm-hdr-btn"
            title={activeConv.archived ? 'Desarquivar' : 'Arquivar conversa'}
            onclick={() => void dmService.updateConversationSettings(activeConv.id, { archived: !activeConv.archived })}
          >
            {activeConv.archived ? 'Desarquivar' : 'Arquivar'}
          </button>
          <button
            type="button"
            class="dm-hdr-btn"
            onclick={() => (showContactProfile = true)}
          >
            Perfil
          </button>
        </div>
      </header>

      {#if dmService.errorBanner}
        <div class="dm-error-bar" role="alert">
          <span>{dmService.errorBanner}</span>
          <button type="button" aria-label="Fechar aviso de erro" onclick={() => (dmService.errorBanner = '')}>✕</button>
        </div>
      {/if}

      <!-- Histórico de Mensagens -->
      <div class="dm-messages-scroll" bind:this={messagesContainerEl}>
        {#if hasMore}
          <div class="dm-load-more-wrap">
            <button
              type="button"
              class="dm-load-more-btn"
              disabled={dmService.isLoadingOlder}
              onclick={() => void dmService.loadOlderMessages(activeConv.id)}
            >
              {dmService.isLoadingOlder ? 'Carregando...' : 'Carregar mensagens anteriores'}
            </button>
          </div>
        {/if}

        {#if dmService.isLoadingMessages && messages.length === 0}
          <div class="dm-empty-list">Carregando histórico...</div>
        {:else if messages.length === 0}
          <div class="dm-welcome-banner">
            <img src={activeConv.partner.avatarUrl || '/loqui-logo.svg'} alt={activeConv.partner.displayName} class="dm-welcome-avatar" />
            <h3>{activeConv.partner.displayName}</h3>
            <p>Este é o início da sua conversa privada com <strong>@{activeConv.partner.username}</strong>.</p>
          </div>
        {:else}
          {#each messages as msg, idx (msg.id)}
            {#if isDifferentCalendarDay(messages, idx)}
              <div class="dm-day-divider"><span>{formatConversationDayLabel(msg.createdAt)}</span></div>
            {/if}

            {@const grouped = shouldGroupWithPreviousMessage(messages, idx)}
            {@const isMine = msg.senderId === appState.currentUser.id}

            <div class="dm-msg-row" class:grouped class:mine={isMine}>
              {#if !grouped}
                <img
                  src={msg.sender?.avatarUrl || (isMine ? appState.currentUser.avatarUrl : activeConv.partner.avatarUrl) || '/loqui-logo.svg'}
                  alt="Avatar"
                  class="dm-msg-avatar"
                />
              {:else}
                <span class="dm-msg-gutter-time tabular-nums">{formatMessageTime(msg.createdAt)}</span>
              {/if}

              <div class="dm-msg-body">
                {#if !grouped}
                  <div class="dm-msg-meta">
                    <span class="dm-msg-author">
                      {msg.sender?.displayName || (isMine ? appState.currentUser.displayName : activeConv.partner.displayName)}
                    </span>
                    <span class="dm-msg-time tabular-nums">{formatMessageTime(msg.createdAt)}</span>
                    {#if msg.edited && !msg.deleted}
                      <span class="dm-msg-edited">(editada)</span>
                    {/if}
                    {#if isMine && !msg.deleted}
                      <span
                        class="dm-receipt-icon {msg.receiptStatus}"
                        title={msg.receiptStatus === 'read'
                          ? 'Visualizada'
                          : msg.receiptStatus === 'delivered'
                            ? 'Entregue'
                            : msg.receiptStatus === 'sending'
                              ? 'Enviando...'
                              : msg.receiptStatus === 'failed'
                                ? 'Falha no envio'
                                : 'Enviada'}
                      >
                        {#if msg.receiptStatus === 'sending'}⏳{:else if msg.receiptStatus === 'failed'}⚠️{:else if msg.receiptStatus === 'read'}✓✓{:else if msg.receiptStatus === 'delivered'}✓✓{:else}✓{/if}
                      </span>
                    {/if}
                  </div>
                {/if}

                {#if msg.replyTo}
                  <div class="dm-reply-quote">
                    <span class="dm-reply-author">↩ {msg.replyTo.senderName}</span>
                    <span class="dm-reply-text">{msg.replyTo.content}</span>
                  </div>
                {/if}

                {#if msg.deleted}
                  <p class="dm-msg-deleted">Mensagem excluída</p>
                {:else if editingMessageId === msg.id}
                  <div class="dm-edit-box">
                    <input
                      type="text"
                      class="dm-edit-input"
                      bind:value={editingText}
                      onkeydown={(e) => {
                        if (e.key === 'Enter') void saveEdit(msg.id);
                        if (e.key === 'Escape') editingMessageId = null;
                      }}
                    />
                    <button type="button" class="dm-edit-save" onclick={() => void saveEdit(msg.id)}>Salvar</button>
                    <button type="button" class="dm-edit-cancel" onclick={() => (editingMessageId = null)}>Cancelar</button>
                  </div>
                {:else}
                  {#if msg.content}
                    <p class="dm-msg-text">{msg.content}</p>
                  {/if}
                  {#if msg.receiptStatus === 'failed' && isMine}
                    <button
                      type="button"
                      class="dm-hdr-btn dm-retry-btn"
                      onclick={() => void dmService.retryFailedMessage(activeConv.id, msg)}
                    >
                      ⚠️ Falha no envio — Tentar novamente
                    </button>
                  {/if}

                  {#if msg.attachments && msg.attachments.length > 0}
                    <div class="dm-attachments-grid">
                      {#each msg.attachments as att (att.id)}
                        {@const fullUrl = dmService.resolveAttachmentUrl(att.url)}
                        {#if att.kind === 'image'}
                          <button
                            type="button"
                            class="dm-img-att-btn"
                            onclick={() => (lightboxImageUrl = fullUrl)}
                          >
                            <img src={fullUrl} alt={att.originalName} class="dm-img-att" loading="lazy" />
                          </button>
                        {:else if att.kind === 'video'}
                          <video src={fullUrl} controls class="dm-video-att">
                            <track kind="captions" />
                          </video>
                        {:else}
                          <a href={fullUrl} target="_blank" rel="noopener noreferrer" class="dm-doc-att">
                            <span class="dm-doc-icon">📄</span>
                            <div class="dm-doc-meta">
                              <span class="dm-doc-name">{att.originalName}</span>
                              <span class="dm-doc-size tabular-nums">{formatFileSize(att.fileSize)}</span>
                            </div>
                          </a>
                        {/if}
                      {/each}
                    </div>
                  {/if}

                  {#if msg.reactions && msg.reactions.length > 0}
                    <div class="dm-reactions-row">
                      {#each msg.reactions as react (react.emoji)}
                        <button
                          type="button"
                          class="dm-reaction-chip"
                          class:mine={react.userIds.includes(appState.currentUser.id)}
                          onclick={() => void dmService.toggleReaction(activeConv.id, msg.id, react.emoji)}
                        >
                          <span>{react.emoji}</span>
                          <span>{react.count}</span>
                        </button>
                      {/each}
                    </div>
                  {/if}
                {/if}
              </div>

              {#if !msg.deleted && !msg.id.startsWith('temp_')}
                <div class="dm-msg-hover-toolbar">
                  <button type="button" title="Reagir 👍" aria-label="Reagir com curtir" onclick={() => void dmService.toggleReaction(activeConv.id, msg.id, '👍')}>👍</button>
                  <button type="button" title="Reagir ❤️" aria-label="Reagir com coração" onclick={() => void dmService.toggleReaction(activeConv.id, msg.id, '❤️')}>❤️</button>
                  <button type="button" title="Responder" aria-label="Responder mensagem" onclick={() => (replyTarget = msg)}>↩</button>
                  {#if isMine}
                    <button type="button" title="Editar" aria-label="Editar mensagem" onclick={() => startEdit(msg)}>✏️</button>
                    <button type="button" title="Excluir" aria-label="Excluir mensagem" onclick={() => void dmService.deleteMessage(activeConv.id, msg.id)}>🗑️</button>
                  {/if}
                </div>
              {/if}
            </div>
          {/each}
        {/if}
      </div>

      <!-- Indicador de digitação -->
      <div class="dm-typing-slot" aria-live="polite" aria-atomic="true">
        {#if activeTyping}
          <span class="dm-typing-text">{activeTyping.displayName} está digitando...</span>
        {/if}
      </div>

      <!-- Barra de Composição -->
      <div class="dm-composer-area">
        {#if isBlocked}
          <div class="dm-blocked-banner">
            {#if activeConv.blockedByMe}
              <span>Você bloqueou @{activeConv.partner.username}.</span>
              <button type="button" class="dm-unblock-inline" onclick={() => void dmService.unblockUser(activeConv.partner.id)}>
                Desbloquear
              </button>
            {:else}
              <span>Você não pode enviar mensagens nesta conversa no momento.</span>
            {/if}
          </div>
        {:else}
          {#if replyTarget}
            <div class="dm-reply-bar">
              <span>Respondendo a <strong>{replyTarget.sender?.displayName || 'mensagem'}</strong>: {replyTarget.content.slice(0, 80)}</span>
              <button type="button" onclick={() => (replyTarget = null)}>✕</button>
            </div>
          {/if}

          {#if uploadProgress !== null}
            <div class="dm-upload-progress">
              <div class="dm-upload-fill" style="width: {uploadProgress}%"></div>
              <span>Enviando anexo... {uploadProgress}%</span>
            </div>
          {/if}
          {#if uploadError}
            <p class="dm-inline-error" role="alert">{uploadError}</p>
          {/if}

          {#if pendingAttachments.length > 0}
            <div class="dm-pending-atts">
              {#each pendingAttachments as att (att.id)}
                <div class="dm-pending-chip">
                  <span>{att.kind === 'image' ? '🖼️' : att.kind === 'video' ? '🎬' : '📄'} {att.originalName}</span>
                  <button type="button" onclick={() => removePendingAttachment(att.id)}>✕</button>
                </div>
              {/each}
            </div>
          {/if}

          {#if showEmojiPicker}
            <div class="dm-emoji-popover">
              {#each QUICK_EMOJIS as emo (emo)}
                <button
                  type="button"
                  class="dm-emoji-btn"
                  onclick={() => {
                    composerText += emo;
                    textareaEl?.focus();
                  }}
                >
                  {emo}
                </button>
              {/each}
            </div>
          {/if}

          <div class="dm-composer-box">
            <input
              type="file"
              bind:this={fileInputEl}
              onchange={handleFileSelected}
              accept=".png,.jpg,.jpeg,.webp,.gif,.mp4,.webm,.pdf,.txt,.csv,.json,.zip,.docx"
              style="display: none;"
            />
            <button
              type="button"
              class="dm-tool-btn"
              title="Anexar imagem, vídeo ou documento"
              onclick={() => fileInputEl?.click()}
            >
              📎
            </button>
            <button
              type="button"
              class="dm-tool-btn"
              title="Inserir emoji"
              onclick={() => (showEmojiPicker = !showEmojiPicker)}
            >
              😊
            </button>
            <textarea
              bind:this={textareaEl}
              bind:value={composerText}
              oninput={handleComposerInput}
              onkeydown={handleComposerKeydown}
              rows="1"
              placeholder="Conversar com @{activeConv.partner.username}..."
              class="dm-textarea"
            ></textarea>
            <button
              type="button"
              class="dm-send-btn"
              disabled={!composerText.trim() && pendingAttachments.length === 0}
              onclick={() => void handleSend()}
              aria-label="Enviar mensagem"
            >
              Enviar
            </button>
          </div>
        {/if}
      </div>
    {/if}
  </section>
</div>

<!-- MODAL PERFIL DO CONTATO (Bloquear / Denunciar / Silenciar) -->
{#if showContactProfile && activeConv}
  <div class="dm-modal-backdrop" onclick={() => (showContactProfile = false)} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="dm-profile-modal"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="dm-contact-modal-title"
      tabindex="-1"
    >
      <div class="dm-modal-banner" style="background: {activeConv.partner.bannerColor || '#3b1d8f'};">
        <button
          type="button"
          class="dm-modal-close"
          aria-label="Fechar perfil do contato"
          onclick={() => (showContactProfile = false)}
        >
          ✕
        </button>
      </div>
      <div class="dm-modal-body">
        <img src={activeConv.partner.avatarUrl || '/loqui-logo.svg'} alt={activeConv.partner.displayName} class="dm-modal-avatar" />
        <h3 id="dm-contact-modal-title">{activeConv.partner.displayName}</h3>
        <p class="dm-modal-handle">@{activeConv.partner.username}</p>
        <p class="dm-modal-bio">{activeConv.partner.bio || 'Membro da comunidade Loqui.'}</p>

        <div class="dm-modal-actions">
          {#if activeConv.blockedByMe}
            <button
              type="button"
              class="dm-btn-secondary"
              onclick={() => void dmService.unblockUser(activeConv.partner.id)}
            >
              Desbloquear Usuário
            </button>
          {:else}
            <button
              type="button"
              class="dm-btn-danger"
              onclick={() => void dmService.blockUser(activeConv.partner.id)}
            >
              Bloquear Usuário
            </button>
          {/if}
          <button
            type="button"
            class="dm-btn-secondary"
            onclick={() => {
              showContactProfile = false;
              showReportModal = true;
            }}
          >
            Denunciar
          </button>
        </div>
      </div>
    </div>
  </div>
{/if}

<!-- MODAL DENÚNCIA -->
{#if showReportModal && activeConv}
  <div class="dm-modal-backdrop" onclick={() => (showReportModal = false)} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="dm-profile-modal"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="dm-report-modal-title"
      tabindex="-1"
    >
      <form class="dm-modal-body dm-report-form" onsubmit={handleSubmitReport}>
        <h3 id="dm-report-modal-title">Denunciar @{activeConv.partner.username}</h3>
        <p class="dm-modal-bio">Descreva o motivo da denúncia (spam, abuso, assédio):</p>
        <textarea
          bind:value={reportReason}
          rows="3"
          class="dm-search-input"
          placeholder="Explique o ocorrido (mínimo 5 caracteres)..."
          required
        ></textarea>
        {#if reportFeedback}
          <p class="dm-modal-handle">{reportFeedback}</p>
        {/if}
        <div class="dm-modal-actions">
          <button type="button" class="dm-btn-secondary" onclick={() => (showReportModal = false)}>Cancelar</button>
          <button type="submit" class="dm-btn-danger" disabled={reportReason.trim().length < 5}>Enviar Denúncia</button>
        </div>
      </form>
    </div>
  </div>
{/if}

<!-- LIGHTBOX DE IMAGEM -->
{#if lightboxImageUrl}
  <div class="dm-modal-backdrop" onclick={() => (lightboxImageUrl = null)} role="presentation">
    <img src={lightboxImageUrl} alt="Pré-visualização" class="dm-lightbox-img" />
  </div>
{/if}

<style>
  .dm-shell {
    flex: 1;
    display: flex;
    height: 100%;
    min-height: 0;
    background: #080023;
    color: #ededed;
    overflow: hidden;
  }

  .dm-sidebar {
    width: 300px;
    flex-shrink: 0;
    background: #0d0a21;
    border-right: 1px solid rgba(172, 145, 255, 0.14);
    display: flex;
    flex-direction: column;
    min-height: 0;
  }

  .dm-sidebar-header {
    padding: 14px;
    border-bottom: 1px solid rgba(172, 145, 255, 0.1);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .dm-sidebar-title {
    margin: 0;
    font-size: 1rem;
    font-weight: 700;
  }

  .dm-tabs-row {
    display: flex;
    gap: 6px;
  }

  .dm-filter-pill {
    flex: 1;
    padding: 6px 8px;
    border-radius: 8px;
    border: 1px solid rgba(172, 145, 255, 0.16);
    background: transparent;
    color: #9999a7;
    font-size: 0.78rem;
    font-weight: 600;
    cursor: pointer;
  }

  .dm-filter-pill.active {
    background: rgba(104, 51, 255, 0.24);
    border-color: rgba(172, 145, 255, 0.38);
    color: #ffffff;
  }

  .dm-search-input,
  .dm-new-input {
    width: 100%;
    background: #080023;
    border: 1px solid rgba(172, 145, 255, 0.2);
    border-radius: 9px;
    padding: 8px 11px;
    color: #ededed;
    font-size: 0.84rem;
    outline: none;
  }

  .dm-new-form {
    display: flex;
    gap: 6px;
  }

  .dm-new-btn {
    width: 36px;
    flex-shrink: 0;
    border-radius: 9px;
    border: none;
    background: #6833ff;
    color: #ffffff;
    font-weight: 700;
    font-size: 1.05rem;
    cursor: pointer;
  }

  .dm-new-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .dm-inline-error {
    margin: 0;
    font-size: 0.78rem;
    color: #fca5a5;
  }

  .dm-list-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .dm-empty-list {
    padding: 24px 14px;
    text-align: center;
    color: #9999a7;
    font-size: 0.84rem;
  }

  .dm-conv-row {
    position: relative;
    display: flex;
    align-items: center;
    border-radius: 10px;
    transition: background 0.14s;
  }

  .dm-conv-row:hover {
    background: rgba(172, 145, 255, 0.08);
  }

  .dm-conv-row.active {
    background: rgba(104, 51, 255, 0.22);
  }

  .dm-conv-main-btn {
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 9px 10px;
    border: none;
    background: transparent;
    color: inherit;
    text-align: left;
    cursor: pointer;
  }

  .dm-avatar-wrap {
    position: relative;
    width: 38px;
    height: 38px;
    flex-shrink: 0;
  }

  .dm-avatar-wrap.small {
    width: 32px;
    height: 32px;
  }

  .dm-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
    background: #130d33;
  }

  .dm-status-dot {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    border: 2px solid #0d0a21;
    background: #6b7280;
  }

  .dm-status-dot.online {
    background: #22c55e;
  }

  .dm-status-dot.idle {
    background: #f59e0b;
  }

  .dm-conv-meta {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .dm-conv-top,
  .dm-conv-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .dm-conv-name {
    font-size: 0.88rem;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .dm-conv-time {
    font-size: 0.72rem;
    color: #9999a7;
    flex-shrink: 0;
  }

  .dm-conv-preview {
    font-size: 0.78rem;
    color: #9999a7;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .dm-unread-badge {
    background: #6833ff;
    color: #ffffff;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
    flex-shrink: 0;
  }

  .dm-conv-hover-actions {
    display: none;
    gap: 2px;
    padding-right: 6px;
  }

  .dm-conv-row:hover .dm-conv-hover-actions {
    display: flex;
  }

  .dm-mini-icon-btn {
    border: none;
    background: rgba(8, 0, 35, 0.7);
    color: #babcd8;
    border-radius: 6px;
    padding: 4px 6px;
    font-size: 0.74rem;
    cursor: pointer;
  }

  .dm-chat-pane {
    flex: 1;
    min-width: 0;
    min-height: 0;
    display: flex;
    flex-direction: column;
    background: #080023;
  }

  .dm-empty-stage {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 32px;
    color: #9999a7;
  }

  .dm-empty-glyph {
    width: 64px;
    height: 64px;
    border-radius: 20px;
    background: rgba(104, 51, 255, 0.16);
    color: #ac91ff;
    font-size: 2rem;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
  }

  .dm-chat-header {
    height: 58px;
    padding: 0 18px;
    border-bottom: 1px solid rgba(172, 145, 255, 0.14);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-shrink: 0;
  }

  .dm-header-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }

  .dm-mobile-back-btn {
    display: none;
    border: 1px solid rgba(172, 145, 255, 0.22);
    background: rgba(255, 255, 255, 0.04);
    color: #ededed;
    border-radius: 8px;
    padding: 6px 10px;
    cursor: pointer;
  }

  .dm-contact-trigger {
    display: flex;
    align-items: center;
    gap: 10px;
    border: none;
    background: transparent;
    color: inherit;
    text-align: left;
    cursor: pointer;
    padding: 4px 6px;
    border-radius: 8px;
  }

  .dm-contact-trigger:hover {
    background: rgba(172, 145, 255, 0.08);
  }

  .dm-header-identity {
    display: flex;
    flex-direction: column;
  }

  .dm-header-name {
    font-size: 0.94rem;
    font-weight: 700;
  }

  .dm-header-sub {
    font-size: 0.76rem;
    color: #9999a7;
  }

  .dm-header-actions {
    display: flex;
    gap: 6px;
    flex-shrink: 0;
  }

  .dm-hdr-btn {
    border: 1px solid rgba(172, 145, 255, 0.2);
    background: rgba(255, 255, 255, 0.04);
    color: #ededed;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 0.78rem;
    cursor: pointer;
    white-space: nowrap;
  }

  .dm-retry-btn {
    margin-top: 4px;
    border-color: rgba(248, 113, 113, 0.45);
    color: #fecaca;
  }

  .dm-report-form {
    padding-top: 22px;
  }

  .dm-hdr-btn.active {
    background: rgba(104, 51, 255, 0.25);
    border-color: #8e6fff;
  }

  .dm-error-bar {
    background: rgba(248, 113, 113, 0.14);
    border-bottom: 1px solid rgba(248, 113, 113, 0.35);
    color: #fecaca;
    padding: 8px 18px;
    font-size: 0.82rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .dm-error-bar button {
    border: none;
    background: transparent;
    color: inherit;
    cursor: pointer;
  }

  .dm-messages-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .dm-load-more-wrap {
    display: flex;
    justify-content: center;
    margin-bottom: 12px;
  }

  .dm-load-more-btn {
    border: 1px solid rgba(172, 145, 255, 0.25);
    background: rgba(172, 145, 255, 0.08);
    color: #ededed;
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 0.78rem;
    cursor: pointer;
  }

  .dm-welcome-banner {
    padding: 28px 0 16px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .dm-welcome-avatar {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    object-fit: cover;
  }

  .dm-day-divider {
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 14px 0 8px;
  }

  .dm-day-divider span {
    background: #130d33;
    border: 1px solid rgba(172, 145, 255, 0.18);
    color: #9999a7;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 2px 10px;
    border-radius: 999px;
  }

  .dm-msg-row {
    position: relative;
    display: flex;
    gap: 12px;
    padding: 6px 8px;
    border-radius: 10px;
  }

  .dm-msg-row.grouped {
    padding-top: 2px;
    padding-bottom: 2px;
  }

  .dm-msg-row:hover {
    background: rgba(172, 145, 255, 0.05);
  }

  .dm-msg-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
  }

  .dm-msg-gutter-time {
    width: 36px;
    flex-shrink: 0;
    font-size: 0.68rem;
    color: transparent;
    text-align: right;
    padding-top: 3px;
  }

  .dm-msg-row:hover .dm-msg-gutter-time {
    color: #9999a7;
  }

  .dm-msg-body {
    flex: 1;
    min-width: 0;
  }

  .dm-msg-meta {
    display: flex;
    align-items: baseline;
    gap: 8px;
    margin-bottom: 2px;
  }

  .dm-msg-author {
    font-weight: 700;
    font-size: 0.9rem;
    color: #ffffff;
  }

  .dm-msg-time,
  .dm-msg-edited {
    font-size: 0.72rem;
    color: #9999a7;
  }

  .dm-receipt-icon {
    font-size: 0.75rem;
    color: #9999a7;
  }

  .dm-receipt-icon.read {
    color: #7dd7e0;
  }

  .dm-receipt-icon.failed {
    color: #f87171;
  }

  .dm-reply-quote {
    border: 1px solid rgba(172, 145, 255, 0.24);
    padding: 4px 10px;
    margin-bottom: 4px;
    background: rgba(172, 145, 255, 0.07);
    border-radius: 6px;
    font-size: 0.78rem;
    display: flex;
    gap: 6px;
    color: #c5c7e3;
  }

  .dm-reply-author {
    color: #ac91ff;
    font-weight: 600;
  }

  .dm-msg-text {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.45;
    white-space: pre-wrap;
    word-break: break-word;
  }

  .dm-msg-deleted {
    margin: 0;
    font-style: italic;
    font-size: 0.84rem;
    color: #7e7e94;
  }

  .dm-edit-box {
    display: flex;
    gap: 6px;
    margin-top: 4px;
  }

  .dm-edit-input {
    flex: 1;
    background: #0d0a21;
    border: 1px solid #8e6fff;
    border-radius: 8px;
    padding: 6px 10px;
    color: #ededed;
  }

  .dm-edit-save {
    background: #6833ff;
    color: #fff;
    border: none;
    border-radius: 8px;
    padding: 6px 10px;
    cursor: pointer;
  }

  .dm-edit-cancel {
    background: transparent;
    color: #9999a7;
    border: 1px solid rgba(172, 145, 255, 0.2);
    border-radius: 8px;
    padding: 6px 10px;
    cursor: pointer;
  }

  .dm-attachments-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 6px;
  }

  .dm-img-att-btn {
    border: none;
    padding: 0;
    background: transparent;
    cursor: zoom-in;
  }

  .dm-img-att {
    max-width: 300px;
    max-height: 240px;
    border-radius: 10px;
    border: 1px solid rgba(172, 145, 255, 0.2);
    object-fit: cover;
  }

  .dm-video-att {
    max-width: 340px;
    max-height: 240px;
    border-radius: 10px;
    background: #000;
  }

  .dm-doc-att {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    border-radius: 10px;
    background: #130d33;
    border: 1px solid rgba(172, 145, 255, 0.2);
    color: #ededed;
    text-decoration: none;
  }

  .dm-doc-meta {
    display: flex;
    flex-direction: column;
  }

  .dm-doc-name {
    font-size: 0.84rem;
    font-weight: 600;
  }

  .dm-doc-size {
    font-size: 0.72rem;
    color: #9999a7;
  }

  .dm-reactions-row {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-top: 5px;
  }

  .dm-reaction-chip {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 7px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.2);
    background: rgba(172, 145, 255, 0.08);
    color: #ededed;
    font-size: 0.76rem;
    cursor: pointer;
  }

  .dm-reaction-chip.mine {
    border-color: #8e6fff;
    background: rgba(104, 51, 255, 0.26);
  }

  .dm-msg-hover-toolbar {
    display: none;
    position: absolute;
    top: -12px;
    right: 10px;
    background: #130d33;
    border: 1px solid rgba(172, 145, 255, 0.24);
    border-radius: 8px;
    padding: 2px 4px;
    gap: 2px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
  }

  .dm-msg-row:hover .dm-msg-hover-toolbar {
    display: flex;
  }

  .dm-msg-hover-toolbar button {
    border: none;
    background: transparent;
    color: #ededed;
    padding: 4px 6px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.82rem;
  }

  .dm-msg-hover-toolbar button:hover {
    background: rgba(172, 145, 255, 0.16);
  }

  .dm-typing-slot {
    height: 20px;
    padding: 0 20px;
    display: flex;
    align-items: center;
  }

  .dm-typing-text {
    font-size: 0.76rem;
    color: #ac91ff;
    font-style: italic;
  }

  .dm-composer-area {
    padding: 8px 18px 16px;
    position: relative;
    flex-shrink: 0;
  }

  .dm-blocked-banner {
    padding: 12px 16px;
    border-radius: 12px;
    background: rgba(248, 113, 113, 0.12);
    border: 1px solid rgba(248, 113, 113, 0.35);
    color: #fecaca;
    font-size: 0.86rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .dm-unblock-inline {
    background: #6833ff;
    color: #fff;
    border: none;
    border-radius: 8px;
    padding: 6px 12px;
    cursor: pointer;
  }

  .dm-reply-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 6px 12px;
    margin-bottom: 6px;
    border-radius: 8px;
    background: rgba(172, 145, 255, 0.1);
    font-size: 0.8rem;
    color: #babcd8;
  }

  .dm-reply-bar button {
    border: none;
    background: transparent;
    color: #ededed;
    cursor: pointer;
  }

  .dm-upload-progress {
    position: relative;
    height: 22px;
    border-radius: 8px;
    background: #130d33;
    overflow: hidden;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.76rem;
  }

  .dm-upload-fill {
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    background: rgba(104, 51, 255, 0.45);
    transition: width 0.12s;
  }

  .dm-upload-progress span {
    position: relative;
    z-index: 1;
  }

  .dm-pending-atts {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 8px;
  }

  .dm-pending-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 8px;
    background: #130d33;
    border: 1px solid rgba(172, 145, 255, 0.25);
    font-size: 0.78rem;
  }

  .dm-pending-chip button {
    border: none;
    background: transparent;
    color: #fca5a5;
    cursor: pointer;
  }

  .dm-emoji-popover {
    position: absolute;
    bottom: 72px;
    left: 18px;
    background: #130d33;
    border: 1px solid rgba(172, 145, 255, 0.28);
    border-radius: 12px;
    padding: 8px;
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
    z-index: 20;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.6);
  }

  .dm-emoji-btn {
    border: none;
    background: transparent;
    font-size: 1.2rem;
    padding: 4px 6px;
    border-radius: 6px;
    cursor: pointer;
  }

  .dm-emoji-btn:hover {
    background: rgba(172, 145, 255, 0.18);
  }

  .dm-composer-box {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    background: #0d0a21;
    border: 1px solid rgba(172, 145, 255, 0.22);
    border-radius: 14px;
    padding: 8px 10px;
  }

  .dm-tool-btn {
    border: none;
    background: transparent;
    font-size: 1.1rem;
    padding: 6px;
    border-radius: 8px;
    cursor: pointer;
  }

  .dm-tool-btn:hover {
    background: rgba(172, 145, 255, 0.14);
  }

  .dm-textarea {
    flex: 1;
    border: none;
    background: transparent;
    color: #ededed;
    font-size: 0.92rem;
    font-family: inherit;
    resize: none;
    outline: none;
    padding: 6px 4px;
    max-height: 140px;
  }

  .dm-send-btn {
    background: #6833ff;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 0.84rem;
    cursor: pointer;
  }

  .dm-send-btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  .dm-modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(8px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1700;
    padding: 20px;
  }

  .dm-profile-modal {
    width: 100%;
    max-width: 380px;
    background: #0d0a21;
    border: 1px solid rgba(172, 145, 255, 0.26);
    border-radius: 18px;
    overflow: hidden;
  }

  .dm-modal-banner {
    height: 76px;
    position: relative;
  }

  .dm-modal-close {
    position: absolute;
    top: 10px;
    right: 10px;
    border: none;
    background: rgba(8, 0, 35, 0.7);
    color: #ededed;
    width: 28px;
    height: 28px;
    border-radius: 8px;
    cursor: pointer;
  }

  .dm-modal-body {
    padding: 0 20px 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .dm-modal-avatar {
    width: 68px;
    height: 68px;
    border-radius: 50%;
    border: 4px solid #0d0a21;
    margin-top: -34px;
    object-fit: cover;
  }

  .dm-modal-handle {
    margin: 0;
    color: #ac91ff;
    font-size: 0.84rem;
  }

  .dm-modal-bio {
    margin: 0;
    color: #babcd8;
    font-size: 0.84rem;
  }

  .dm-modal-actions {
    display: flex;
    gap: 8px;
    margin-top: 8px;
  }

  .dm-btn-danger {
    flex: 1;
    background: rgba(239, 68, 68, 0.2);
    border: 1px solid rgba(239, 68, 68, 0.45);
    color: #fecaca;
    border-radius: 10px;
    padding: 9px 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .dm-btn-secondary {
    flex: 1;
    background: rgba(172, 145, 255, 0.14);
    border: 1px solid rgba(172, 145, 255, 0.25);
    color: #ededed;
    border-radius: 10px;
    padding: 9px 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .dm-lightbox-img {
    max-width: 92vw;
    max-height: 90vh;
    border-radius: 12px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.8);
  }

  /* RESPONSIVIDADE MOBILE (navegação intuitiva Lista <-> Chat) */
  @media (max-width: 768px) {
    .dm-sidebar {
      width: 100%;
    }

    .dm-shell.has-active-chat .dm-sidebar {
      display: none;
    }

    .dm-shell:not(.has-active-chat) .dm-chat-pane {
      display: none;
    }

    .dm-mobile-back-btn {
      display: inline-flex;
      align-items: center;
    }

    .dm-header-actions {
      gap: 4px;
    }

    .dm-hdr-btn {
      padding: 5px 8px;
      font-size: 0.74rem;
    }
  }
</style>
