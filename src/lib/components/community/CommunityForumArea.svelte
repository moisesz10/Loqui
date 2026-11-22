<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { CommunityTopic } from '../../domain/models/community-topic';

  let searchQuery = $state('');
  let sortBy = $state<'recent' | 'popular' | 'discussed'>('recent');
  let activeTagFilter = $state<string | null>(null);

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

  // Tags dinâmicas criadas pelos próprios usuários
  let communityTags = $derived.by(() => {
    const counts = new Map<string, number>();
    for (const t of appState.communityTopics) {
      if (t.tag) {
        const clean = t.tag.trim();
        if (clean) counts.set(clean, (counts.get(clean) || 0) + 1);
      }
    }
    return Array.from(counts.entries())
      .sort((a, b) => b[1] - a[1])
      .map(([tag, count]) => ({ tag, count }));
  });

  let totalRepliesCount = $derived(
    appState.communityTopics.reduce((sum, t) => sum + t.replies.length, 0)
  );

  let filteredTopics = $derived.by(() => {
    const q = searchQuery.trim().toLowerCase();
    const list = appState.communityTopics
      .filter((t) => (!activeTagFilter ? true : t.tag?.toLowerCase() === activeTagFilter.toLowerCase()))
      .filter((t) =>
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
      if (sortBy === 'popular') return b.upvotes.length - a.upvotes.length;
      if (sortBy === 'discussed') return b.replies.length - a.replies.length;
      return 0; // recent: already stored newest-first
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
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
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
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          <span>Comunidade</span>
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

  <div class="community-scroll">
    {#if selectedTopic}
      <!-- ================================================================
           VISUALIZAÇÃO DE TÓPICO ABERTO (2 COLUNAS — ESTILO EDITORIAL)
           ================================================================ -->
      <div class="community-grid detail-grid">
        <div class="main-column">
          <article class="topic-article-card">
            {#if isEditingTopic}
              <form class="edit-topic-form" onsubmit={saveEditTopic}>
                <div class="edit-form-header">
                  <h4>Editar Tópico</h4>
                </div>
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
              <div class="article-header">
                <div class="article-badges">
                  {#if selectedTopic.tag}
                    <span class="tag-pill">{selectedTopic.tag}</span>
                  {/if}
                  {#if selectedTopic.pinned}
                    <span class="status-pill">Fixado</span>
                  {/if}
                </div>

                <h1 class="article-title">{selectedTopic.title}</h1>

                <div class="article-author-bar">
                  <img
                    src={selectedTopic.author.avatarUrl}
                    alt={selectedTopic.author.displayName}
                    class="article-avatar"
                  />
                  <div class="article-author-meta">
                    <div class="author-line">
                      <span class="author-display">{selectedTopic.author.displayName}</span>
                      <span class="author-handle">@{selectedTopic.author.username}</span>
                    </div>
                    <span class="author-timestamp">Publicado {selectedTopic.createdAt.toLowerCase()}</span>
                  </div>
                </div>
              </div>

              <div class="article-body">
                <p>{selectedTopic.content}</p>
              </div>

              <footer class="article-toolbar">
                <div class="toolbar-left">
                  <button
                    type="button"
                    class="action-pill vote-action"
                    class:active={selectedTopic.upvotes.includes(appState.currentUser.id)}
                    onclick={() => appState.toggleTopicUpvote(selectedTopic.id)}
                  >
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3">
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
                    <span>{copiedTopicId === selectedTopic.id ? 'Link copiado' : 'Compartilhar'}</span>
                  </button>
                </div>

                {#if selectedTopic.author.id === appState.currentUser.id}
                  <div class="toolbar-right">
                    <button
                      type="button"
                      class="subtle-icon-action"
                      onclick={() => startEditTopic(selectedTopic)}
                      title="Editar tópico"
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
                        selectedTopicId = null;
                      }}
                      title="Excluir tópico"
                    >
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="3 6 5 6 21 6" />
                        <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
                        <path d="M10 11v6M14 11v6" />
                      </svg>
                      <span>Excluir</span>
                    </button>
                  </div>
                {/if}
              </footer>
            {/if}
          </article>

          <!-- Seção de Respostas (Thread Timeline) -->
          <section class="discussion-section">
            <div class="discussion-header">
              <h3>{formatCount(selectedTopic.replies.length, 'Resposta', 'Respostas')}</h3>
            </div>

            {#if selectedTopic.replies.length === 0}
              <div class="empty-discussion-box">
                <p>Ainda não há respostas neste tópico. Seja o primeiro a contribuir com a discussão.</p>
              </div>
            {:else}
              <div class="thread-list">
                {#each selectedTopic.replies as reply (reply.id)}
                  <div class="thread-item">
                    <div class="thread-rail">
                      <img src={reply.author.avatarUrl} alt={reply.author.displayName} class="thread-avatar" />
                      <div class="thread-line"></div>
                    </div>

                    <div class="thread-card">
                      <div class="thread-card-header">
                        <div class="thread-author-info">
                          <span class="thread-author-name">{reply.author.displayName}</span>
                          {#if reply.author.id === selectedTopic.author.id}
                            <span class="op-badge">Autor</span>
                          {/if}
                          <span class="thread-time">• {reply.createdAt}</span>
                        </div>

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
                      <p class="thread-text">{reply.content}</p>
                    </div>
                  </div>
                {/each}
              </div>
            {/if}

            <!-- Caixa de Resposta Profissional com Avatar -->
            <form class="reply-composer-card" onsubmit={handleSendReply}>
              <img
                src={appState.currentUser.avatarUrl}
                alt={appState.currentUser.displayName}
                class="composer-user-avatar"
              />
              <div class="reply-composer-main">
                <textarea
                  class="reply-textarea"
                  rows="3"
                  placeholder="Adicione sua resposta ou opinião sobre este tópico..."
                  bind:value={replyText}
                  onkeydown={handleReplyKeydown}
                ></textarea>
                <div class="reply-composer-footer">
                  <span class="shortcut-hint">Ctrl + Enter para enviar</span>
                  <button type="submit" class="primary-cta-btn compact" disabled={!replyText.trim()}>
                    Publicar resposta
                  </button>
                </div>
              </div>
            </form>
          </section>
        </div>

        <!-- Coluna Lateral Direita: Metadados do Tópico -->
        <aside class="side-column">
          <div class="side-card">
            <h4 class="side-card-title">DETALHES DO TÓPICO</h4>

            <div class="meta-rows">
              <div class="meta-row">
                <span class="meta-label">Autor</span>
                <span class="meta-value">{selectedTopic.author.displayName}</span>
              </div>
              <div class="meta-row">
                <span class="meta-label">Publicado</span>
                <span class="meta-value">{selectedTopic.createdAt}</span>
              </div>
              <div class="meta-row">
                <span class="meta-label">Curtidas</span>
                <span class="meta-value">{selectedTopic.upvotes.length}</span>
              </div>
              <div class="meta-row">
                <span class="meta-label">Respostas</span>
                <span class="meta-value">{selectedTopic.replies.length}</span>
              </div>
              {#if selectedTopic.tag}
                <div class="meta-row">
                  <span class="meta-label">Assunto</span>
                  <span class="tag-pill compact">{selectedTopic.tag}</span>
                </div>
              {/if}
            </div>
          </div>

          <div class="side-card">
            <h4 class="side-card-title">
              PARTICIPANTES ({topicParticipants.length})
            </h4>
            <div class="participants-list">
              {#each topicParticipants as person (person.id)}
                <div class="participant-row">
                  <img src={person.avatar} alt={person.name} class="participant-avatar" />
                  <span class="participant-name">{person.name}</span>
                </div>
              {/each}
            </div>
          </div>
        </aside>
      </div>
    {:else}
      <!-- ================================================================
           LISTAGEM DE TÓPICOS (2 COLUNAS — FEED + PAINEL LATERAL)
           ================================================================ -->
      <div class="community-grid">
        <div class="main-column">
          <!-- Formulário de Novo Tópico -->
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

          <!-- Barra de Busca & Ordenação -->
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

            <div class="sort-segmented" role="tablist" aria-label="Ordenar tópicos">
              <button
                type="button"
                class="sort-btn"
                class:active={sortBy === 'recent'}
                onclick={() => (sortBy = 'recent')}
              >
                Recentes
              </button>
              <button
                type="button"
                class="sort-btn"
                class:active={sortBy === 'popular'}
                onclick={() => (sortBy = 'popular')}
              >
                Mais curtidos
              </button>
              <button
                type="button"
                class="sort-btn"
                class:active={sortBy === 'discussed'}
                onclick={() => (sortBy = 'discussed')}
              >
                Mais comentados
              </button>
            </div>
          </div>

          {#if activeTagFilter}
            <div class="active-filter-bar">
              <span>Filtrando por assunto:</span>
              <span class="tag-pill compact">{activeTagFilter}</span>
              <button
                type="button"
                class="clear-filter-btn"
                onclick={() => (activeTagFilter = null)}
              >
                Limpar filtro
              </button>
            </div>
          {/if}

          <!-- Feed de Tópicos -->
          {#if filteredTopics.length === 0}
            <div class="empty-feed-card">
              <div class="empty-icon-ring" aria-hidden="true">
                <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
                </svg>
              </div>
              <h4>
                {searchQuery || activeTagFilter
                  ? 'Nenhum tópico encontrado'
                  : 'A comunidade está pronta para começar'}
              </h4>
              <p>
                {searchQuery || activeTagFilter
                  ? 'Tente ajustar sua busca ou limpar o filtro para ver todos os tópicos.'
                  : 'Crie o primeiro tópico para abrir uma conversa com outros usuários.'}
              </p>
              {#if !isComposerOpen && !searchQuery && !activeTagFilter}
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

        <!-- Coluna Lateral Direita: Resumo & Assuntos da Comunidade -->
        <aside class="side-column">
          <div class="side-card">
            <h4 class="side-card-title">VISÃO GERAL</h4>
            <div class="stats-grid">
              <div class="stat-tile">
                <span class="stat-number">{appState.communityTopics.length}</span>
                <span class="stat-label">{appState.communityTopics.length === 1 ? 'Tópico' : 'Tópicos'}</span>
              </div>
              <div class="stat-tile">
                <span class="stat-number">{totalRepliesCount}</span>
                <span class="stat-label">{totalRepliesCount === 1 ? 'Resposta' : 'Respostas'}</span>
              </div>
            </div>
          </div>

          <div class="side-card">
            <h4 class="side-card-title">ASSUNTOS CRIADOS</h4>
            {#if communityTags.length === 0}
              <p class="side-empty-note">
                Os assuntos adicionados pelos usuários nos tópicos aparecerão aqui automaticamente.
              </p>
            {:else}
              <div class="tags-cloud">
                {#each communityTags as item (item.tag)}
                  <button
                    type="button"
                    class="tag-filter-btn"
                    class:active={activeTagFilter?.toLowerCase() === item.tag.toLowerCase()}
                    onclick={() =>
                      (activeTagFilter =
                        activeTagFilter?.toLowerCase() === item.tag.toLowerCase() ? null : item.tag)
                    }
                  >
                    <span>{item.tag}</span>
                    <span class="tag-count">{item.count}</span>
                  </button>
                {/each}
              </div>
            {/if}
          </div>
        </aside>
      </div>
    {/if}
  </div>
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

  /* Barra Superior Editorial */
  .community-topbar {
    min-height: 68px;
    padding: 12px 28px;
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
    width: 38px;
    height: 38px;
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
  }

  .breadcrumb-back:hover {
    border-color: #8e6fff;
    color: #ac91ff;
  }

  .breadcrumb-sep {
    color: var(--text-muted, #9999a7);
    font-size: 14px;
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
    height: 38px;
    padding: 0 18px;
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
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    white-space: nowrap;
  }

  .primary-cta-btn.compact {
    height: 34px;
    padding: 0 15px;
    font-size: 13px;
  }

  .primary-cta-btn:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(94, 48, 255, 0.4);
  }

  .primary-cta-btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  .btn-secondary {
    height: 38px;
    padding: 0 16px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    background: transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
  }

  /* Área Principal em Largura Total (Full Width) */
  .community-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 24px 28px 40px;
    width: 100%;
  }

  .community-grid {
    width: 100%;
    max-width: none;
    margin: 0;
    display: grid;
    grid-template-columns: minmax(0, 1fr) 320px;
    gap: 24px;
    align-items: start;
  }

  .main-column {
    display: flex;
    flex-direction: column;
    gap: 18px;
    min-width: 0;
  }

  .side-column {
    display: flex;
    flex-direction: column;
    gap: 16px;
    position: sticky;
    top: 0;
  }

  /* Cards Laterais */
  .side-card {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.15));
    border-radius: 14px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .side-card-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  .stats-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .stat-tile {
    background: var(--bg-input, rgba(237, 237, 237, 0.04));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.12));
    border-radius: 10px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .stat-number {
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    letter-spacing: -0.02em;
  }

  .stat-label {
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .side-empty-note {
    font-size: 12.5px;
    line-height: 1.5;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  .tags-cloud {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .tag-filter-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 10px;
    border-radius: 8px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-input, rgba(237, 237, 237, 0.04));
    color: var(--text-secondary, #babcd8);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .tag-filter-btn:hover,
  .tag-filter-btn.active {
    background: rgba(142, 111, 255, 0.16);
    border-color: #8e6fff;
    color: var(--text-primary, #ffffff);
  }

  .tag-count {
    font-size: 11px;
    opacity: 0.7;
  }

  /* Controles do Feed */
  .feed-controls {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }

  .search-input-wrap {
    position: relative;
    flex: 1;
    min-width: 240px;
  }

  .search-icon {
    position: absolute;
    left: 13px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-muted, #9999a7);
    pointer-events: none;
  }

  .search-field {
    width: 100%;
    height: 40px;
    padding: 0 14px 0 38px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-card, #0d0a21);
    color: var(--text-primary, #ededed);
    font-size: 13.5px;
    outline: none;
    transition: border-color 0.15s ease;
  }

  .search-field:focus {
    border-color: #8e6fff;
  }

  .sort-segmented {
    display: inline-flex;
    padding: 3px;
    border-radius: 10px;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    gap: 2px;
  }

  .sort-btn {
    height: 32px;
    padding: 0 12px;
    border-radius: 7px;
    border: none;
    background: transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .sort-btn.active {
    background: rgba(142, 111, 255, 0.18);
    color: var(--text-primary, #ffffff);
  }

  .active-filter-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    color: var(--text-muted, #9999a7);
  }

  .clear-filter-btn {
    background: transparent;
    border: none;
    color: #ac91ff;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
  }

  /* Composer de Novo Tópico / Edição */
  .composer-card,
  .edit-topic-form {
    background: var(--bg-card, #0d0a21);
    border: 1px solid rgba(142, 111, 255, 0.3);
    border-radius: 16px;
    padding: 22px 24px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .edit-topic-form {
    border: none;
    padding: 0;
  }

  .composer-header h3,
  .edit-form-header h4 {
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
    transition: border-color 0.15s ease;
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

  /* Cards de Tópico na Listagem */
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
    transition: border-color 0.15s ease, background-color 0.15s ease;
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

  /* Empty State */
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

  /* Visualização do Tópico Aberto (Editorial) */
  .topic-article-card {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    border-radius: 16px;
    padding: 28px 30px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .article-header {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .article-badges {
    display: flex;
    align-items: center;
    gap: 8px;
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

  .status-pill {
    font-size: 11px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 999px;
    background: var(--bg-input, rgba(237, 237, 237, 0.08));
    color: var(--text-secondary, #babcd8);
  }

  .article-title {
    font-size: 24px;
    font-weight: 700;
    line-height: 1.25;
    letter-spacing: -0.025em;
    color: var(--text-primary, #ffffff);
    margin: 0;
  }

  .article-author-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    padding-top: 2px;
  }

  .article-avatar {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    object-fit: cover;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.25));
  }

  .article-author-meta {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .author-line {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .author-display {
    font-size: 14px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .author-handle {
    font-size: 12.5px;
    color: var(--text-muted, #9999a7);
  }

  .author-timestamp {
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .article-body {
    font-size: 15px;
    line-height: 1.7;
    color: var(--text-secondary, #d2d4ea);
    white-space: pre-wrap;
  }

  .article-body p {
    margin: 0;
  }

  .article-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding-top: 16px;
    border-top: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.12));
    flex-wrap: wrap;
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
    padding-left: 4px;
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

  /* Thread de Respostas */
  .discussion-section {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-top: 6px;
  }

  .discussion-header h3 {
    font-size: 15px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .empty-discussion-box {
    background: var(--bg-card, #0d0a21);
    border: 1px dashed var(--border-subtle, rgba(172, 145, 255, 0.16));
    border-radius: 12px;
    padding: 20px;
    font-size: 13.5px;
    color: var(--text-muted, #9999a7);
  }

  .empty-discussion-box p {
    margin: 0;
  }

  .thread-list {
    display: flex;
    flex-direction: column;
    gap: 0;
  }

  .thread-item {
    display: flex;
    gap: 14px;
  }

  .thread-rail {
    display: flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
    width: 34px;
  }

  .thread-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    object-fit: cover;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    z-index: 1;
  }

  .thread-line {
    width: 2px;
    flex: 1;
    min-height: 16px;
    background: var(--border-subtle, rgba(172, 145, 255, 0.14));
    margin: 4px 0;
  }

  .thread-item:last-child .thread-line {
    display: none;
  }

  .thread-card {
    flex: 1;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .thread-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .thread-author-info {
    display: flex;
    align-items: center;
    gap: 7px;
  }

  .thread-author-name {
    font-size: 13.5px;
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

  .thread-time {
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .reply-delete-btn {
    background: transparent;
    border: none;
    color: var(--text-muted, #9999a7);
    cursor: pointer;
    padding: 4px;
    border-radius: 6px;
    opacity: 0;
    transition: all 0.15s ease;
  }

  .thread-card:hover .reply-delete-btn {
    opacity: 1;
  }

  .reply-delete-btn:hover {
    color: #f87171;
    background: rgba(239, 68, 68, 0.12);
  }

  .thread-text {
    font-size: 14px;
    line-height: 1.55;
    color: var(--text-secondary, #babcd8);
    margin: 0;
    white-space: pre-wrap;
  }

  /* Reply Composer */
  .reply-composer-card {
    display: flex;
    gap: 14px;
    align-items: flex-start;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    border-radius: 14px;
    padding: 16px 18px;
  }

  .composer-user-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
  }

  .reply-composer-main {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .reply-textarea {
    width: 100%;
    background: var(--bg-input, rgba(237, 237, 237, 0.04));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    border-radius: 10px;
    padding: 10px 14px;
    color: var(--text-primary, #ededed);
    font-family: inherit;
    font-size: 14px;
    line-height: 1.5;
    resize: vertical;
    outline: none;
  }

  .reply-textarea:focus {
    border-color: #8e6fff;
  }

  .reply-composer-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .shortcut-hint {
    font-size: 11.5px;
    color: var(--text-muted, #9999a7);
  }

  /* Sidebar de Detalhes do Tópico */
  .meta-rows {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 13px;
  }

  .meta-label {
    color: var(--text-muted, #9999a7);
  }

  .meta-value {
    font-weight: 600;
    color: var(--text-primary, #ededed);
  }

  .participants-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .participant-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .participant-avatar {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    object-fit: cover;
  }

  .participant-name {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-secondary, #babcd8);
  }

  /* Responsividade */
  @media (max-width: 980px) {
    .community-grid {
      grid-template-columns: 1fr;
    }

    .side-column {
      position: static;
    }

    .composer-row {
      grid-template-columns: 1fr;
    }
  }
</style>
