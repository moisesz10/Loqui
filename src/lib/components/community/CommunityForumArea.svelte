<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { CommunityTopic } from '../../domain/models/community-topic';

  let searchQuery = $state('');
  let isComposerOpen = $state(false);
  let newTitle = $state('');
  let newTag = $state('');
  let newContent = $state('');

  let selectedTopicId = $state<string | null>(null);
  let replyText = $state('');
  let copiedTopicId = $state<string | null>(null);

  // Edição inline de tópico
  let isEditingTopic = $state(false);
  let editTitle = $state('');
  let editTag = $state('');
  let editContent = $state('');

  let filteredTopics = $derived.by(() => {
    const q = searchQuery.trim().toLowerCase();
    const list = appState.communityTopics.filter((t) =>
      !q
        ? true
        : t.title.toLowerCase().includes(q) ||
          t.content.toLowerCase().includes(q) ||
          (t.tag && t.tag.toLowerCase().includes(q)) ||
          t.author.displayName.toLowerCase().includes(q)
    );

    return [...list].sort((a, b) => {
      if (a.pinned && !b.pinned) return -1;
      if (!a.pinned && b.pinned) return 1;
      return 0;
    });
  });

  let selectedTopic = $derived<CommunityTopic | undefined>(
    appState.communityTopics.find((t) => t.id === selectedTopicId)
  );

  let topicParticipants = $derived.by(() => {
    if (!selectedTopic) return [];
    const seen = new Map<string, { id: string; name: string; avatar: string }>();
    seen.set(selectedTopic.author.id, {
      id: selectedTopic.author.id,
      name: selectedTopic.author.displayName,
      avatar: selectedTopic.author.avatarUrl,
    });
    for (const rep of selectedTopic.replies) {
      if (!seen.has(rep.author.id)) {
        seen.set(rep.author.id, {
          id: rep.author.id,
          name: rep.author.displayName,
          avatar: rep.author.avatarUrl,
        });
      }
    }
    return Array.from(seen.values());
  });

  function formatCount(n: number, singular: string, plural: string): string {
    return `${n} ${n === 1 ? singular : plural}`;
  }

  function handleCreateTopic(e: Event) {
    e.preventDefault();
    const created = appState.createCommunityTopic({
      title: newTitle,
      content: newContent,
      tag: newTag,
    });
    if (created) {
      newTitle = '';
      newTag = '';
      newContent = '';
      isComposerOpen = false;
      selectedTopicId = created.id;
    }
  }

  function startEditTopic(topic: CommunityTopic) {
    editTitle = topic.title;
    editTag = topic.tag || '';
    editContent = topic.content;
    isEditingTopic = true;
  }

  function saveEditTopic(e: Event) {
    e.preventDefault();
    if (!selectedTopicId) return;
    appState.editCommunityTopic(selectedTopicId, {
      title: editTitle,
      content: editContent,
      tag: editTag,
    });
    isEditingTopic = false;
  }

  function handleSendReply(e: Event) {
    e.preventDefault();
    if (!selectedTopicId || !replyText.trim()) return;
    appState.addTopicReply(selectedTopicId, replyText);
    replyText = '';
  }

  function handleReplyKeydown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (selectedTopicId && replyText.trim()) {
        appState.addTopicReply(selectedTopicId, replyText);
        replyText = '';
      }
    }
  }

  function copyTopicLink(topicId: string) {
    if (typeof navigator !== 'undefined' && navigator.clipboard) {
      navigator.clipboard.writeText(`${window.location.origin}/#comunidade/${topicId}`).catch(() => {});
    }
    copiedTopicId = topicId;
    setTimeout(() => {
      if (copiedTopicId === topicId) copiedTopicId = null;
    }, 1800);
  }
</script>

<main class="community-shell">
  <!-- Barra Superior Editorial da Comunidade -->
  <header class="community-topbar">
    <div class="topbar-left">
      {#if selectedTopic}
        <button
          type="button"
          class="breadcrumb-back"
          onclick={() => {
            selectedTopicId = null;
            isEditingTopic = false;
          }}
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          <span>Todos os tópicos</span>
        </button>
        <span class="breadcrumb-sep">/</span>
        <span class="breadcrumb-current">{selectedTopic.title}</span>
      {:else}
        <div class="topbar-title-group">
          <div class="topbar-icon-badge" aria-hidden="true">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
            </svg>
          </div>
          <div>
            <h2 class="topbar-title">Comunidade</h2>
            <p class="topbar-subtitle">Discussões abertas e tópicos criados pelos membros</p>
          </div>
        </div>
      {/if}
    </div>

    <div class="topbar-actions">
      <button
        type="button"
        class="primary-cta-btn"
        onclick={() => {
          selectedTopicId = null;
          isEditingTopic = false;
          isComposerOpen = !isComposerOpen;
        }}
      >
        {#if isComposerOpen}
          <span>Fechar editor</span>
        {:else}
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="12" y1="5" x2="12" y2="19" />
            <line x1="5" y1="12" x2="19" y2="12" />
          </svg>
          <span>Novo Tópico</span>
        {/if}
      </button>
    </div>
  </header>

  {#if selectedTopic}
    <!-- ================================================================
         OPÇÃO 2: SPLIT-PANE ESTILO DISCORD FORUM / SLACK THREADS
         Esquerda: Lista rápida de tópicos | Direita: Discussão + Rodapé fixo
         ================================================================ -->
    <div class="split-workspace">
      <!-- Lista Lateral de Tópicos (Troca com 1 clique) -->
      <aside class="topics-rail" aria-label="Lista de tópicos da comunidade">
        <div class="rail-search-bar">
          <svg class="rail-search-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input
            type="text"
            class="rail-search-input"
            placeholder="Filtrar tópicos..."
            bind:value={searchQuery}
          />
        </div>

        <div class="rail-list">
          {#each filteredTopics as topic (topic.id)}
            <button
              type="button"
              class="rail-topic-item"
              class:active={topic.id === selectedTopic.id}
              onclick={() => {
                selectedTopicId = topic.id;
                isEditingTopic = false;
              }}
            >
              <div class="rail-item-top">
                <span class="rail-item-title">{topic.title}</span>
                {#if topic.tag}
                  <span class="rail-item-tag">{topic.tag}</span>
                {/if}
              </div>
              <p class="rail-item-preview">{topic.content}</p>
              <div class="rail-item-meta">
                <span>{topic.author.displayName}</span>
                <span class="rail-item-counts">
                  ▲ {topic.upvotes.length} · 💬 {topic.replies.length}
                </span>
              </div>
            </button>
          {/each}
        </div>
      </aside>

      <!-- Painel Principal da Thread Aberta -->
      <section class="thread-pane">
        <div class="thread-scroll">
          {#if isEditingTopic}
            <form class="edit-topic-panel" onsubmit={saveEditTopic}>
              <h4 class="edit-heading">Editar Tópico</h4>
              <div class="composer-row">
                <div class="field-wrap">
                  <label for="edit-topic-title" class="field-label">Título</label>
                  <input
                    id="edit-topic-title"
                    type="text"
                    class="clean-field"
                    bind:value={editTitle}
                    required
                  />
                </div>
                <div class="field-wrap">
                  <label for="edit-topic-tag" class="field-label">Assunto (opcional)</label>
                  <input
                    id="edit-topic-tag"
                    type="text"
                    class="clean-field"
                    bind:value={editTag}
                  />
                </div>
              </div>
              <div class="field-wrap">
                <label for="edit-topic-content" class="field-label">Conteúdo</label>
                <textarea
                  id="edit-topic-content"
                  class="clean-textarea"
                  rows="5"
                  bind:value={editContent}
                  required
                ></textarea>
              </div>
              <div class="composer-footer">
                <button type="button" class="btn-secondary" onclick={() => (isEditingTopic = false)}>
                  Cancelar
                </button>
                <button type="submit" class="primary-cta-btn">Salvar alterações</button>
              </div>
            </form>
          {:else}
            <!-- Post Principal (Limpo, sem excesso de bordas) -->
            <article class="thread-op">
              <div class="op-title-row">
                <h1 class="op-title">{selectedTopic.title}</h1>
                {#if selectedTopic.tag}
                  <span class="tag-pill">{selectedTopic.tag}</span>
                {/if}
              </div>

              <div class="op-meta-strip">
                <div class="op-author">
                  <img
                    src={selectedTopic.author.avatarUrl}
                    alt={selectedTopic.author.displayName}
                    class="op-avatar"
                  />
                  <span class="op-author-name">{selectedTopic.author.displayName}</span>
                  <span class="op-author-handle">@{selectedTopic.author.username}</span>
                  <span class="meta-dot">•</span>
                  <span class="op-time">{selectedTopic.createdAt}</span>
                </div>

                <!-- Avatares empilhados dos participantes -->
                <div class="participants-stack" title="{formatCount(topicParticipants.length, 'participante', 'participantes')}">
                  <div class="avatar-group">
                    {#each topicParticipants.slice(0, 4) as person (person.id)}
                      <img src={person.avatar} alt={person.name} class="stack-avatar" />
                    {/each}
                  </div>
                  <span class="stack-label">
                    {formatCount(topicParticipants.length, 'participante', 'participantes')}
                  </span>
                </div>
              </div>

              <div class="op-body">
                <p>{selectedTopic.content}</p>
              </div>

              <div class="op-actions-row">
                <div class="toolbar-left">
                  <button
                    type="button"
                    class="action-pill"
                    class:active={selectedTopic.upvotes.includes(appState.currentUser.id)}
                    onclick={() => appState.toggleTopicUpvote(selectedTopic.id)}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
                      <polyline points="18 15 12 9 6 15" />
                    </svg>
                    <span>{selectedTopic.upvotes.includes(appState.currentUser.id) ? 'Curtido' : 'Curtir'}</span>
                    <span class="pill-count">{selectedTopic.upvotes.length}</span>
                  </button>

                  <button
                    type="button"
                    class="action-pill"
                    onclick={() => copyTopicLink(selectedTopic.id)}
                  >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71" />
                      <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71" />
                    </svg>
                    <span>{copiedTopicId === selectedTopic.id ? 'Copiado' : 'Compartilhar'}</span>
                  </button>
                </div>

                {#if selectedTopic.author.id === appState.currentUser.id}
                  <div class="toolbar-right">
                    <button
                      type="button"
                      class="subtle-icon-action"
                      onclick={() => startEditTopic(selectedTopic)}
                    >
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" />
                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" />
                      </svg>
                      <span>Editar</span>
                    </button>

                    <button
                      type="button"
                      class="subtle-icon-action danger"
                      onclick={() => {
                        appState.deleteCommunityTopic(selectedTopic.id);
                        selectedTopicId = appState.communityTopics[0]?.id || null;
                      }}
                    >
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="3 6 5 6 21 6" />
                        <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
                      </svg>
                      <span>Excluir</span>
                    </button>
                  </div>
                {/if}
              </div>
            </article>

            <!-- Divisória de Respostas -->
            <div class="replies-divider">
              <span>{formatCount(selectedTopic.replies.length, 'resposta', 'respostas')}</span>
            </div>

            <!-- Lista de Respostas -->
            {#if selectedTopic.replies.length === 0}
              <p class="quiet-empty-replies">
                Nenhuma resposta ainda. Escreva abaixo para iniciar a discussão.
              </p>
            {:else}
              <div class="replies-stream">
                {#each selectedTopic.replies as reply (reply.id)}
                  <div class="reply-row">
                    <img src={reply.author.avatarUrl} alt={reply.author.displayName} class="reply-avatar" />
                    <div class="reply-content-col">
                      <div class="reply-meta-line">
                        <span class="reply-author-name">{reply.author.displayName}</span>
                        {#if reply.author.id === selectedTopic.author.id}
                          <span class="op-badge">Autor</span>
                        {/if}
                        <span class="reply-time">{reply.createdAt}</span>

                        {#if reply.author.id === appState.currentUser.id}
                          <button
                            type="button"
                            class="reply-delete-btn"
                            title="Excluir resposta"
                            aria-label="Excluir resposta"
                            onclick={() => appState.deleteTopicReply(selectedTopic.id, reply.id)}
                          >
                            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                              <polyline points="3 6 5 6 21 6" />
                              <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
                            </svg>
                          </button>
                        {/if}
                      </div>
                      <p class="reply-body-text">{reply.content}</p>
                    </div>
                  </div>
                {/each}
              </div>
            {/if}
          {/if}
        </div>

        <!-- Barra de Resposta Ancorada no Rodapé (Limpa, sem borda dupla) -->
        {#if !isEditingTopic}
          <form class="docked-reply-bar" onsubmit={handleSendReply}>
            <div class="docked-input-shell">
              <img
                src={appState.currentUser.avatarUrl}
                alt={appState.currentUser.displayName}
                class="docked-avatar"
              />
              <textarea
                class="docked-textarea"
                rows="1"
                placeholder="Responder neste tópico... (Enter para enviar)"
                bind:value={replyText}
                onkeydown={handleReplyKeydown}
              ></textarea>
              <button
                type="submit"
                class="docked-send-btn"
                disabled={!replyText.trim()}
                aria-label="Enviar resposta"
              >
                <span>Responder</span>
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                  <line x1="22" y1="2" x2="11" y2="13" />
                  <polygon points="22 2 15 22 11 13 2 9 22 2" />
                </svg>
              </button>
            </div>
          </form>
        {/if}
      </section>
    </div>
  {:else}
    <!-- ================================================================
         LISTAGEM DE TÓPICOS (LARGURA TOTAL)
         ================================================================ -->
    <div class="community-scroll">
      <div class="community-feed-full">
        <div class="main-column">
          {#if isComposerOpen}
            <form class="composer-card" onsubmit={handleCreateTopic}>
              <div class="composer-header">
                <h3>Iniciar um novo tópico</h3>
                <p>Escreva livremente sobre qualquer assunto para discutir com a comunidade.</p>
              </div>

              <div class="composer-row">
                <div class="field-wrap">
                  <label for="new-topic-title" class="field-label">Título do tópico</label>
                  <input
                    id="new-topic-title"
                    type="text"
                    class="clean-field"
                    placeholder="Ex: Ideia para melhorar a experiência..."
                    bind:value={newTitle}
                    required
                  />
                </div>

                <div class="field-wrap">
                  <label for="new-topic-tag" class="field-label">Assunto / Tag (opcional)</label>
                  <input
                    id="new-topic-tag"
                    type="text"
                    class="clean-field"
                    placeholder="Ex: Loja, Design, Dica..."
                    bind:value={newTag}
                  />
                </div>
              </div>

              <div class="field-wrap">
                <label for="new-topic-body" class="field-label">Mensagem</label>
                <textarea
                  id="new-topic-body"
                  class="clean-textarea"
                  rows="4"
                  placeholder="Detalhe sua ideia, pergunta ou assunto..."
                  bind:value={newContent}
                  required
                ></textarea>
              </div>

              <div class="composer-footer">
                <button type="button" class="btn-secondary" onclick={() => (isComposerOpen = false)}>
                  Cancelar
                </button>
                <button
                  type="submit"
                  class="primary-cta-btn"
                  disabled={!newTitle.trim() || !newContent.trim()}
                >
                  Publicar Tópico
                </button>
              </div>
            </form>
          {/if}

          <!-- Barra de Busca -->
          <div class="feed-controls">
            <div class="search-input-wrap">
              <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="11" cy="11" r="8" />
                <line x1="21" y1="21" x2="16.65" y2="16.65" />
              </svg>
              <input
                type="text"
                class="search-field"
                placeholder="Buscar tópicos, assuntos ou autores..."
                bind:value={searchQuery}
              />
            </div>
          </div>

          <!-- Feed de Tópicos -->
          {#if filteredTopics.length === 0}
            <div class="empty-feed-card">
              <div class="empty-icon-ring" aria-hidden="true">
                <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
                </svg>
              </div>
              <h4>
                {searchQuery
                  ? 'Nenhum tópico encontrado'
                  : 'A comunidade está pronta para começar'}
              </h4>
              <p>
                {searchQuery
                  ? 'Tente ajustar sua busca para ver todos os tópicos.'
                  : 'Crie o primeiro tópico para abrir uma conversa com outros usuários.'}
              </p>
              {#if !isComposerOpen && !searchQuery}
                <button
                  type="button"
                  class="primary-cta-btn"
                  onclick={() => (isComposerOpen = true)}
                >
                  + Criar Primeiro Tópico
                </button>
              {/if}
            </div>
          {:else}
            <div class="topics-list">
              {#each filteredTopics as topic (topic.id)}
                <article class="topic-card">
                  <button
                    type="button"
                    class="upvote-column"
                    class:voted={topic.upvotes.includes(appState.currentUser.id)}
                    onclick={() => appState.toggleTopicUpvote(topic.id)}
                    title="Curtir tópico"
                    aria-label="Curtir tópico {topic.title}"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
                      <polyline points="18 15 12 9 6 15" />
                    </svg>
                    <span>{topic.upvotes.length}</span>
                  </button>

                  <button
                    type="button"
                    class="topic-body-btn"
                    onclick={() => (selectedTopicId = topic.id)}
                  >
                    <div class="topic-top-line">
                      <h3 class="topic-title">{topic.title}</h3>
                      {#if topic.tag}
                        <span class="tag-pill compact">{topic.tag}</span>
                      {/if}
                    </div>

                    <p class="topic-excerpt">{topic.content}</p>

                    <div class="topic-meta-footer">
                      <div class="topic-author">
                        <img src={topic.author.avatarUrl} alt={topic.author.displayName} class="mini-avatar" />
                        <span class="mini-name">{topic.author.displayName}</span>
                        <span class="meta-dot">•</span>
                        <span>{topic.createdAt}</span>
                      </div>

                      <div class="topic-stats">
                        <span class="stat-item">
                          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                          </svg>
                          {formatCount(topic.replies.length, 'resposta', 'respostas')}
                        </span>
                      </div>
                    </div>
                  </button>
                </article>
              {/each}
            </div>
          {/if}
        </div>
      </div>
    </div>
  {/if}
</main>

<style>
  .community-shell {
    flex: 1;
    height: 100%;
    background-color: var(--bg-chat, #080023);
    display: flex;
    flex-direction: column;
    min-width: 0;
    overflow: hidden;
  }

  /* Barra Superior */
  .community-topbar {
    min-height: 64px;
    padding: 10px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    background: var(--bg-header, #080023);
    flex-shrink: 0;
  }

  .topbar-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }

  .topbar-title-group {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .topbar-icon-badge {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: rgba(142, 111, 255, 0.14);
    border: 1px solid rgba(172, 145, 255, 0.24);
    color: #ac91ff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .topbar-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--text-primary, #ffffff);
    margin: 0;
    letter-spacing: -0.02em;
  }

  .topbar-subtitle {
    font-size: 12.5px;
    color: var(--text-muted, #9999a7);
    margin: 2px 0 0;
  }

  .breadcrumb-back {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--bg-hover, rgba(172, 145, 255, 0.08));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    color: var(--text-primary, #ededed);
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
  }

  .breadcrumb-back:hover {
    border-color: #8e6fff;
    color: #ac91ff;
  }

  .breadcrumb-sep {
    color: var(--text-muted, #9999a7);
  }

  .breadcrumb-current {
    font-size: 14px;
    font-weight: 600;
    color: var(--text-secondary, #babcd8);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .primary-cta-btn {
    height: 36px;
    padding: 0 16px;
    border-radius: 10px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    font-size: 13.5px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    cursor: pointer;
    box-shadow: 0 6px 20px rgba(94, 48, 255, 0.28);
    transition: transform 0.15s ease;
    white-space: nowrap;
  }

  .primary-cta-btn:hover:not(:disabled) {
    transform: translateY(-1px);
  }

  .primary-cta-btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  .btn-secondary {
    height: 36px;
    padding: 0 16px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    background: transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
  }

  /* =========================================================================
     OPÇÃO 2: SPLIT-PANE (LISTA DE TÓPICOS À ESQUERDA + THREAD À DIREITA)
     ========================================================================= */
  .split-workspace {
    flex: 1;
    min-height: 0;
    display: grid;
    grid-template-columns: 320px minmax(0, 1fr);
    overflow: hidden;
  }

  .topics-rail {
    display: flex;
    flex-direction: column;
    border-right: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    background: var(--bg-sidebar-channels, #0b071e);
    min-height: 0;
    overflow: hidden;
  }

  .rail-search-bar {
    position: relative;
    padding: 14px 14px 10px;
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.1));
    flex-shrink: 0;
  }

  .rail-search-icon {
    position: absolute;
    left: 26px;
    top: 50%;
    transform: translateY(-35%);
    color: var(--text-muted, #9999a7);
    pointer-events: none;
  }

  .rail-search-input {
    width: 100%;
    height: 34px;
    padding: 0 12px 0 32px;
    border-radius: 8px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    background: var(--bg-input, rgba(237, 237, 237, 0.05));
    color: var(--text-primary, #ededed);
    font-size: 13px;
    outline: none;
  }

  .rail-search-input:focus {
    border-color: #8e6fff;
  }

  .rail-list {
    flex: 1;
    overflow-y: auto;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .rail-topic-item {
    width: 100%;
    text-align: left;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 12px 13px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 5px;
    transition: all 0.14s ease;
    color: inherit;
  }

  .rail-topic-item:hover {
    background: var(--bg-hover, rgba(172, 145, 255, 0.08));
  }

  .rail-topic-item.active {
    background: var(--bg-active, rgba(142, 111, 255, 0.14));
    border-color: rgba(142, 111, 255, 0.35);
  }

  .rail-item-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .rail-item-title {
    font-size: 14px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .rail-item-tag {
    font-size: 10.5px;
    font-weight: 600;
    padding: 1px 7px;
    border-radius: 999px;
    background: rgba(142, 111, 255, 0.16);
    color: #ac91ff;
    flex-shrink: 0;
  }

  .rail-item-preview {
    font-size: 12.5px;
    color: var(--text-muted, #9999a7);
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .rail-item-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11.5px;
    color: var(--text-muted, #9999a7);
    margin-top: 2px;
  }

  .rail-item-counts {
    font-weight: 600;
    color: var(--text-secondary, #babcd8);
  }

  /* Painel Direito: Thread + Rodapé Fixo */
  .thread-pane {
    display: flex;
    flex-direction: column;
    min-width: 0;
    min-height: 0;
    background: var(--bg-chat, #080023);
  }

  .thread-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 28px 36px 32px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  .thread-op {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .op-title-row {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }

  .op-title {
    font-size: 26px;
    font-weight: 700;
    line-height: 1.25;
    letter-spacing: -0.025em;
    color: var(--text-primary, #ffffff);
    margin: 0;
  }

  .op-meta-strip {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }

  .op-author {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
  }

  .op-avatar {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    object-fit: cover;
  }

  .op-author-name {
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .op-author-handle,
  .op-time {
    color: var(--text-muted, #9999a7);
  }

  .participants-stack {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .avatar-group {
    display: flex;
    align-items: center;
  }

  .stack-avatar {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid var(--bg-chat, #080023);
    margin-left: -6px;
  }

  .stack-avatar:first-child {
    margin-left: 0;
  }

  .stack-label {
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .op-body {
    font-size: 15.5px;
    line-height: 1.7;
    color: var(--text-secondary, #d8daf0);
    white-space: pre-wrap;
    padding: 4px 0;
  }

  .op-body p {
    margin: 0;
  }

  .op-actions-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    padding-top: 4px;
  }

  .toolbar-left,
  .toolbar-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .action-pill {
    height: 34px;
    padding: 0 13px;
    border-radius: 9px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    background: var(--bg-input, rgba(237, 237, 237, 0.04));
    color: var(--text-secondary, #babcd8);
    font-size: 13px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .action-pill:hover,
  .action-pill.active {
    border-color: #8e6fff;
    background: rgba(142, 111, 255, 0.16);
    color: var(--text-primary, #ffffff);
  }

  .pill-count {
    font-size: 12px;
    padding-left: 6px;
    border-left: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
  }

  .subtle-icon-action {
    height: 32px;
    padding: 0 10px;
    border-radius: 8px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-muted, #9999a7);
    font-size: 12.5px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .subtle-icon-action:hover {
    background: var(--bg-hover, rgba(172, 145, 255, 0.08));
    color: var(--text-primary, #ededed);
  }

  .subtle-icon-action.danger:hover {
    background: rgba(239, 68, 68, 0.12);
    color: #f87171;
  }

  /* Divisória Limpa de Respostas */
  .replies-divider {
    display: flex;
    align-items: center;
    gap: 12px;
    color: var(--text-muted, #9999a7);
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  .replies-divider::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border-subtle, rgba(172, 145, 255, 0.14));
  }

  .quiet-empty-replies {
    font-size: 13.5px;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  .replies-stream {
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  .reply-row {
    display: flex;
    gap: 14px;
    align-items: flex-start;
  }

  .reply-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
    margin-top: 2px;
  }

  .reply-content-col {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .reply-meta-line {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .reply-author-name {
    font-size: 14px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .op-badge {
    font-size: 10.5px;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 999px;
    background: rgba(142, 111, 255, 0.18);
    color: #ac91ff;
  }

  .reply-time {
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .reply-delete-btn {
    margin-left: auto;
    background: transparent;
    border: none;
    color: var(--text-muted, #9999a7);
    cursor: pointer;
    padding: 4px;
    border-radius: 6px;
    opacity: 0;
    transition: all 0.15s ease;
  }

  .reply-row:hover .reply-delete-btn {
    opacity: 1;
  }

  .reply-delete-btn:hover {
    color: #f87171;
    background: rgba(239, 68, 68, 0.12);
  }

  .reply-body-text {
    font-size: 14.5px;
    line-height: 1.55;
    color: var(--text-secondary, #cbcee6);
    margin: 0;
    white-space: pre-wrap;
  }

  /* Barra de Resposta Ancorada no Rodapé */
  .docked-reply-bar {
    padding: 14px 28px 18px;
    border-top: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    background: var(--bg-chat, #080023);
    flex-shrink: 0;
  }

  .docked-input-shell {
    display: flex;
    align-items: center;
    gap: 12px;
    background: var(--bg-card, #0f0b26);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    border-radius: 14px;
    padding: 8px 10px 8px 14px;
    transition: border-color 0.15s ease;
  }

  .docked-input-shell:focus-within {
    border-color: #8e6fff;
  }

  .docked-avatar {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
  }

  .docked-textarea {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text-primary, #ededed);
    font-family: inherit;
    font-size: 14px;
    line-height: 1.45;
    resize: none;
    padding: 4px 0;
    max-height: 120px;
  }

  .docked-textarea::placeholder {
    color: var(--text-muted, #9999a7);
  }

  .docked-send-btn {
    height: 36px;
    padding: 0 15px;
    border-radius: 10px;
    border: 1px solid rgba(172, 145, 255, 0.4);
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    flex-shrink: 0;
    transition: opacity 0.15s ease;
  }

  .docked-send-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  /* Edição de Tópico */
  .edit-topic-panel {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .edit-heading {
    font-size: 18px;
    font-weight: 700;
    color: var(--text-primary, #ffffff);
    margin: 0;
  }

  /* =========================================================================
     LISTAGEM EM LARGURA TOTAL
     ========================================================================= */
  .community-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 24px 28px 40px;
    width: 100%;
  }

  .community-feed-full {
    width: 100%;
  }

  .main-column {
    display: flex;
    flex-direction: column;
    gap: 18px;
    min-width: 0;
  }

  .feed-controls {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .search-input-wrap {
    position: relative;
    flex: 1;
  }

  .search-icon {
    position: absolute;
    left: 14px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-muted, #9999a7);
    pointer-events: none;
  }

  .search-field {
    width: 100%;
    height: 42px;
    padding: 0 14px 0 40px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-card, #0d0a21);
    color: var(--text-primary, #ededed);
    font-size: 14px;
    outline: none;
  }

  .search-field:focus {
    border-color: #8e6fff;
  }

  .composer-card {
    background: var(--bg-card, #0d0a21);
    border: 1px solid rgba(142, 111, 255, 0.3);
    border-radius: 16px;
    padding: 22px 24px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .composer-header h3 {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0 0 4px;
  }

  .composer-header p {
    font-size: 13px;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  .composer-row {
    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: 14px;
  }

  .field-wrap {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .field-label {
    font-size: 12px;
    font-weight: 600;
    color: var(--text-secondary, #babcd8);
  }

  .clean-field,
  .clean-textarea {
    width: 100%;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    background: var(--bg-input, rgba(237, 237, 237, 0.05));
    color: var(--text-primary, #ededed);
    padding: 10px 14px;
    font-family: inherit;
    font-size: 14px;
    outline: none;
  }

  .clean-field:focus,
  .clean-textarea:focus {
    border-color: #8e6fff;
  }

  .composer-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding-top: 4px;
  }

  .topics-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .topic-card {
    display: flex;
    align-items: stretch;
    gap: 16px;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.15));
    border-radius: 14px;
    padding: 18px 20px;
    transition: border-color 0.15s ease;
  }

  .topic-card:hover {
    border-color: rgba(142, 111, 255, 0.42);
  }

  .upvote-column {
    width: 48px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    background: var(--bg-input, rgba(237, 237, 237, 0.03));
    color: var(--text-secondary, #babcd8);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 3px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    flex-shrink: 0;
    transition: all 0.15s ease;
  }

  .upvote-column.voted,
  .upvote-column:hover {
    border-color: #8e6fff;
    background: rgba(142, 111, 255, 0.15);
    color: #ac91ff;
  }

  .topic-body-btn {
    flex: 1;
    background: transparent;
    border: none;
    text-align: left;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 8px;
    min-width: 0;
    color: inherit;
    padding: 0;
  }

  .topic-top-line {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .topic-title {
    font-size: 16.5px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
    letter-spacing: -0.015em;
  }

  .tag-pill {
    display: inline-flex;
    align-items: center;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 11px;
    border-radius: 999px;
    background: rgba(142, 111, 255, 0.16);
    border: 1px solid rgba(172, 145, 255, 0.26);
    color: #ac91ff;
    white-space: nowrap;
  }

  .tag-pill.compact {
    font-size: 11px;
    padding: 2px 9px;
  }

  .topic-excerpt {
    font-size: 14px;
    line-height: 1.5;
    color: var(--text-secondary, #babcd8);
    margin: 0;
    display: -webkit-box;
    line-clamp: 2;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .topic-meta-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-top: 4px;
  }

  .topic-author {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 12.5px;
    color: var(--text-muted, #9999a7);
  }

  .mini-avatar {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    object-fit: cover;
  }

  .mini-name {
    font-weight: 600;
    color: var(--text-secondary, #babcd8);
  }

  .meta-dot {
    opacity: 0.5;
  }

  .topic-stats {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .stat-item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--text-muted, #9999a7);
  }

  .empty-feed-card {
    background: var(--bg-card, #0d0a21);
    border: 1px dashed var(--border-subtle, rgba(172, 145, 255, 0.22));
    border-radius: 16px;
    padding: 52px 28px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
  }

  .empty-icon-ring {
    width: 54px;
    height: 54px;
    border-radius: 14px;
    background: rgba(142, 111, 255, 0.12);
    border: 1px solid rgba(172, 145, 255, 0.24);
    color: #ac91ff;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .empty-feed-card h4 {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .empty-feed-card p {
    font-size: 13.5px;
    color: var(--text-muted, #9999a7);
    margin: 0;
    max-width: 420px;
    line-height: 1.5;
  }

  @media (max-width: 960px) {
    .split-workspace {
      grid-template-columns: 1fr;
    }

    .topics-rail {
      display: none;
    }

    .composer-row {
      grid-template-columns: 1fr;
    }
  }
</style>
