<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { CommunityTopic, CommunityTopicCategory } from '../../domain/models/community-topic';

  let activeFilter = $state<'all' | CommunityTopicCategory>('all');
  let searchQuery = $state('');
  let isComposerOpen = $state(false);
  let newTitle = $state('');
  let newContent = $state('');
  let newCategory = $state<CommunityTopicCategory>('sugestao');
  let selectedTopicId = $state<string | null>(null);
  let replyText = $state('');

  const CATEGORIES: Array<{ id: CommunityTopicCategory; label: string; badgeClass: string }> = [
    { id: 'sugestao', label: 'Sugestão', badgeClass: 'cat-sugestao' },
    { id: 'ideia', label: 'Ideia', badgeClass: 'cat-ideia' },
    { id: 'feedback', label: 'Feedback', badgeClass: 'cat-feedback' },
    { id: 'duvida', label: 'Dúvida', badgeClass: 'cat-duvida' },
  ];

  function getCategoryMeta(cat: CommunityTopicCategory) {
    return CATEGORIES.find((c) => c.id === cat) || CATEGORIES[0];
  }

  let channelTopics = $derived.by(() => {
    const chId = appState.activeChannelId;
    const q = searchQuery.trim().toLowerCase();
    return appState.communityTopics
      .filter((t) => t.channelId === chId)
      .filter((t) => (activeFilter === 'all' ? true : t.category === activeFilter))
      .filter((t) =>
        !q
          ? true
          : t.title.toLowerCase().includes(q) ||
            t.content.toLowerCase().includes(q) ||
            t.author.displayName.toLowerCase().includes(q)
      )
      .sort((a, b) => {
        if (a.pinned && !b.pinned) return -1;
        if (!a.pinned && b.pinned) return 1;
        return b.upvotes.length - a.upvotes.length;
      });
  });

  let selectedTopic = $derived<CommunityTopic | undefined>(
    appState.communityTopics.find((t) => t.id === selectedTopicId)
  );

  function handleCreateTopic(e: Event) {
    e.preventDefault();
    const created = appState.createCommunityTopic({
      title: newTitle,
      content: newContent,
      category: newCategory,
    });
    if (created) {
      newTitle = '';
      newContent = '';
      newCategory = 'sugestao';
      isComposerOpen = false;
      selectedTopicId = created.id;
    }
  }

  function handleSendReply(e: Event) {
    e.preventDefault();
    if (!selectedTopicId || !replyText.trim()) return;
    appState.addTopicReply(selectedTopicId, replyText);
    replyText = '';
  }
</script>

<main class="community-forum-area">
  <!-- Cabeçalho do Canal de Fórum / Comunidade -->
  <header class="forum-header">
    <div class="header-left">
      <span class="forum-icon" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
        </svg>
      </span>
      <h3 class="forum-title">{appState.activeChannel?.name || 'sugestoes-e-ideias'}</h3>
      {#if appState.activeChannel?.topic}
        <span class="topic-divider"></span>
        <span class="forum-subtitle">{appState.activeChannel.topic}</span>
      {/if}
    </div>

    <button
      type="button"
      class="new-topic-cta"
      onclick={() => {
        selectedTopicId = null;
        isComposerOpen = !isComposerOpen;
      }}
    >
      <span>{isComposerOpen ? 'Fechar' : '+ Novo Tópico'}</span>
    </button>
  </header>

  <div class="forum-body">
    {#if selectedTopic}
      <!-- VISUALIZAÇÃO DO TÓPICO ABERTO + RESPOSTAS -->
      <div class="topic-detail-container">
        <button
          type="button"
          class="back-to-list-btn"
          onclick={() => (selectedTopicId = null)}
        >
          ← Voltar para todos os tópicos
        </button>

        <article class="topic-detail-card">
          <div class="topic-detail-top">
            <div class="detail-meta-left">
              <span class="category-pill {getCategoryMeta(selectedTopic.category).badgeClass}">
                {getCategoryMeta(selectedTopic.category).label}
              </span>
              {#if selectedTopic.pinned}
                <span class="pinned-badge">Fixado</span>
              {/if}
            </div>

            {#if selectedTopic.author.id === appState.currentUser.id}
              <button
                type="button"
                class="delete-topic-btn"
                onclick={() => {
                  appState.deleteCommunityTopic(selectedTopic.id);
                  selectedTopicId = null;
                }}
              >
                Excluir Tópico
              </button>
            {/if}
          </div>

          <h1 class="detail-title">{selectedTopic.title}</h1>

          <div class="detail-author-row">
            <img src={selectedTopic.author.avatarUrl} alt={selectedTopic.author.displayName} class="author-avatar" />
            <div class="author-info">
              <span class="author-name">{selectedTopic.author.displayName}</span>
              <span class="author-date">{selectedTopic.createdAt}</span>
            </div>
          </div>

          <p class="detail-content">{selectedTopic.content}</p>

          <div class="detail-actions-bar">
            <button
              type="button"
              class="upvote-pill"
              class:voted={selectedTopic.upvotes.includes(appState.currentUser.id)}
              onclick={() => appState.toggleTopicUpvote(selectedTopic.id)}
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <polyline points="18 15 12 9 6 15" />
              </svg>
              <span>Apoiar ({selectedTopic.upvotes.length})</span>
            </button>
            <span class="replies-counter">{selectedTopic.replies.length} comentários</span>
          </div>
        </article>

        <!-- Lista de Comentários / Respostas -->
        <section class="replies-section">
          <h4 class="replies-heading">COMENTÁRIOS DA COMUNIDADE ({selectedTopic.replies.length})</h4>

          {#if selectedTopic.replies.length === 0}
            <div class="no-replies-card">
              Nenhum comentário ainda. Seja o primeiro a dar sua opinião sobre este tópico!
            </div>
          {:else}
            <div class="replies-list">
              {#each selectedTopic.replies as reply (reply.id)}
                <div class="reply-card">
                  <img src={reply.author.avatarUrl} alt={reply.author.displayName} class="reply-avatar" />
                  <div class="reply-body">
                    <div class="reply-header">
                      <span class="reply-author">{reply.author.displayName}</span>
                      <span class="reply-time">{reply.createdAt}</span>
                    </div>
                    <p class="reply-text">{reply.content}</p>
                  </div>
                </div>
              {/each}
            </div>
          {/if}

          <form class="reply-form" onsubmit={handleSendReply}>
            <input
              type="text"
              class="reply-input"
              placeholder="Escreva um comentário ou sugestão neste tópico..."
              bind:value={replyText}
            />
            <button type="submit" class="reply-submit-btn" disabled={!replyText.trim()}>
              Comentar
            </button>
          </form>
        </section>
      </div>
    {:else}
      <!-- BARRA DE FILTROS E BUSCA DE TÓPICOS -->
      <div class="forum-toolbar">
        <div class="filter-tabs">
          <button
            type="button"
            class="filter-chip"
            class:active={activeFilter === 'all'}
            onclick={() => (activeFilter = 'all')}
          >
            Todos
          </button>
          {#each CATEGORIES as cat (cat.id)}
            <button
              type="button"
              class="filter-chip"
              class:active={activeFilter === cat.id}
              onclick={() => (activeFilter = cat.id)}
            >
              {cat.label}
            </button>
          {/each}
        </div>

        <div class="topic-search-box">
          <input
            type="text"
            class="topic-search-input"
            placeholder="Pesquisar tópicos ou sugestões..."
            bind:value={searchQuery}
          />
        </div>
      </div>

      <!-- FORMULÁRIO DE CRIAR NOVO TÓPICO / SUGESTÃO -->
      {#if isComposerOpen}
        <form class="topic-composer-card" onsubmit={handleCreateTopic}>
          <div class="composer-header">
            <h4>Criar Novo Tópico na Comunidade</h4>
            <p>Compartilhe uma sugestão, ideia de melhoria ou abra uma discussão.</p>
          </div>

          <div class="composer-categories">
            {#each CATEGORIES as cat (cat.id)}
              <button
                type="button"
                class="cat-select-btn"
                class:active={newCategory === cat.id}
                onclick={() => (newCategory = cat.id)}
              >
                {cat.label}
              </button>
            {/each}
          </div>

          <input
            type="text"
            class="composer-title-input"
            placeholder="Título do tópico ou sugestão..."
            bind:value={newTitle}
            required
          />

          <textarea
            class="composer-textarea"
            rows="4"
            placeholder="Descreva sua ideia, sugestão ou dúvida com detalhes..."
            bind:value={newContent}
            required
          ></textarea>

          <div class="composer-actions">
            <button type="button" class="btn-cancel" onclick={() => (isComposerOpen = false)}>
              Cancelar
            </button>
            <button
              type="submit"
              class="btn-publish"
              disabled={!newTitle.trim() || !newContent.trim()}
            >
              Publicar Tópico
            </button>
          </div>
        </form>
      {/if}

      <!-- LISTA DE TÓPICOS E SUGESTÕES -->
      <div class="topics-feed">
        {#if channelTopics.length === 0}
          <div class="empty-topics-state">
            <h4>Nenhum tópico encontrado</h4>
            <p>Clique em <strong>+ Novo Tópico</strong> para publicar a primeira sugestão ou ideia neste espaço.</p>
          </div>
        {:else}
          {#each channelTopics as topic (topic.id)}
            <div class="topic-row-card">
              <!-- Botão de Voto Lateral -->
              <button
                type="button"
                class="vote-box"
                class:voted={topic.upvotes.includes(appState.currentUser.id)}
                onclick={() => appState.toggleTopicUpvote(topic.id)}
                title="Apoiar esta ideia"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
                  <polyline points="18 15 12 9 6 15" />
                </svg>
                <span class="vote-count">{topic.upvotes.length}</span>
              </button>

              <!-- Conteúdo Clicável do Tópico -->
              <button
                type="button"
                class="topic-main-click"
                onclick={() => (selectedTopicId = topic.id)}
              >
                <div class="topic-badges-row">
                  <span class="category-pill {getCategoryMeta(topic.category).badgeClass}">
                    {getCategoryMeta(topic.category).label}
                  </span>
                  {#if topic.pinned}
                    <span class="pinned-badge">Fixado</span>
                  {/if}
                </div>

                <h4 class="topic-card-title">{topic.title}</h4>
                <p class="topic-card-excerpt">{topic.content}</p>

                <div class="topic-card-footer">
                  <div class="topic-author-mini">
                    <img src={topic.author.avatarUrl} alt={topic.author.displayName} class="mini-author-img" />
                    <span>{topic.author.displayName}</span>
                    <span>•</span>
                    <span>{topic.createdAt}</span>
                  </div>

                  <div class="topic-replies-pill">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                    </svg>
                    <span>{topic.replies.length}</span>
                  </div>
                </div>
              </button>
            </div>
          {/each}
        {/if}
      </div>
    {/if}
  </div>
</main>

<style>
  .community-forum-area {
    flex: 1;
    height: 100%;
    background-color: var(--bg-chat, #080023);
    display: flex;
    flex-direction: column;
    min-width: 0;
    overflow: hidden;
  }

  .forum-header {
    height: 56px;
    padding: 0 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    background: var(--bg-header, #080023);
    flex-shrink: 0;
    gap: 16px;
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }

  .forum-icon {
    color: #8e6fff;
    display: flex;
    align-items: center;
  }

  .forum-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--text-primary, #ffffff);
    margin: 0;
    white-space: nowrap;
  }

  .topic-divider {
    width: 1px;
    height: 16px;
    background-color: var(--border-subtle, rgba(255, 255, 255, 0.12));
  }

  .forum-subtitle {
    font-size: 13px;
    color: var(--text-muted, #9999a7);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .new-topic-cta {
    height: 36px;
    padding: 0 16px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.4);
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    flex-shrink: 0;
    box-shadow: 0 6px 18px rgba(94, 48, 255, 0.3);
    transition: transform 0.15s ease;
  }

  .new-topic-cta:hover {
    transform: translateY(-1px);
  }

  .forum-body {
    flex: 1;
    overflow-y: auto;
    padding: 24px 28px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    max-width: 980px;
    width: 100%;
    margin: 0 auto;
  }

  .forum-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }

  .filter-tabs {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .filter-chip {
    height: 34px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-card, rgba(237, 237, 237, 0.04));
    color: var(--text-secondary, #babcd8);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .filter-chip.active,
  .filter-chip:hover {
    background: rgba(142, 111, 255, 0.16);
    border-color: #8e6fff;
    color: var(--text-primary, #ffffff);
  }

  .topic-search-box {
    min-width: 240px;
    flex: 1;
    max-width: 320px;
  }

  .topic-search-input {
    width: 100%;
    height: 36px;
    padding: 0 14px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-input, rgba(237, 237, 237, 0.06));
    color: var(--text-primary, #ededed);
    font-size: 13px;
    outline: none;
  }

  .topic-search-input:focus {
    border-color: #8e6fff;
  }

  /* Composer */
  .topic-composer-card {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.25));
    border-radius: 16px;
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .composer-header h4 {
    font-size: 16px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0 0 4px;
  }

  .composer-header p {
    font-size: 13px;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  .composer-categories {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }

  .cat-select-btn {
    height: 30px;
    padding: 0 12px;
    border-radius: 8px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .cat-select-btn.active {
    background: rgba(142, 111, 255, 0.18);
    border-color: #8e6fff;
    color: var(--text-primary, #ffffff);
  }

  .composer-title-input,
  .composer-textarea {
    width: 100%;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-input, rgba(237, 237, 237, 0.06));
    color: var(--text-primary, #ededed);
    padding: 10px 14px;
    font-family: inherit;
    font-size: 14px;
    outline: none;
  }

  .composer-title-input:focus,
  .composer-textarea:focus {
    border-color: #8e6fff;
  }

  .composer-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }

  .btn-cancel {
    height: 36px;
    padding: 0 16px;
    border-radius: 999px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    background: transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  .btn-publish {
    height: 36px;
    padding: 0 18px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.4);
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  /* Lista de Tópicos */
  .topics-feed {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .topic-row-card {
    display: flex;
    align-items: stretch;
    gap: 14px;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    border-radius: 14px;
    padding: 16px 18px;
    transition: border-color 0.15s ease, transform 0.15s ease;
  }

  .topic-row-card:hover {
    border-color: rgba(142, 111, 255, 0.45);
  }

  .vote-box {
    width: 48px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    background: var(--bg-input, rgba(237, 237, 237, 0.04));
    color: var(--text-secondary, #babcd8);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
    cursor: pointer;
    flex-shrink: 0;
    transition: all 0.15s ease;
  }

  .vote-box.voted,
  .vote-box:hover {
    border-color: #8e6fff;
    background: rgba(142, 111, 255, 0.16);
    color: #ac91ff;
  }

  .vote-count {
    font-size: 13px;
    font-weight: 700;
  }

  .topic-main-click {
    flex: 1;
    background: transparent;
    border: none;
    text-align: left;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
    color: inherit;
  }

  .topic-badges-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .category-pill {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 9px;
    border-radius: 999px;
    letter-spacing: 0.02em;
  }

  .cat-sugestao {
    background: rgba(142, 111, 255, 0.18);
    color: #ac91ff;
  }

  .cat-ideia {
    background: rgba(125, 215, 224, 0.16);
    color: #7dd7e0;
  }

  .cat-feedback {
    background: rgba(221, 255, 111, 0.16);
    color: #ddff6f;
  }

  .cat-duvida {
    background: rgba(255, 139, 251, 0.16);
    color: #ff8bfb;
  }

  .pinned-badge {
    font-size: 11px;
    font-weight: 600;
    color: var(--text-muted, #9999a7);
  }

  .topic-card-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .topic-card-excerpt {
    font-size: 13.5px;
    color: var(--text-secondary, #babcd8);
    margin: 0;
    line-height: 1.45;
    display: -webkit-box;
    line-clamp: 2;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .topic-card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 4px;
  }

  .topic-author-mini {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: var(--text-muted, #9999a7);
  }

  .mini-author-img {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    object-fit: cover;
  }

  .topic-replies-pill {
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 12px;
    font-weight: 600;
    color: var(--text-secondary, #babcd8);
  }

  .empty-topics-state {
    background: var(--bg-card, #0d0a21);
    border: 1px dashed var(--border-subtle, rgba(172, 145, 255, 0.22));
    border-radius: 16px;
    padding: 36px 24px;
    text-align: center;
  }

  .empty-topics-state h4 {
    font-size: 16px;
    color: var(--text-primary, #ededed);
    margin: 0 0 6px;
  }

  .empty-topics-state p {
    font-size: 13.5px;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  /* Visualização de Tópico Aberto */
  .topic-detail-container {
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  .back-to-list-btn {
    align-self: flex-start;
    background: transparent;
    border: none;
    color: #ac91ff;
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
    padding: 4px 0;
  }

  .topic-detail-card {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    border-radius: 16px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .topic-detail-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .detail-meta-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .delete-topic-btn {
    background: rgba(239, 68, 68, 0.12);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #f87171;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 8px;
    cursor: pointer;
  }

  .detail-title {
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .detail-author-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .author-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    object-fit: cover;
  }

  .author-info {
    display: flex;
    flex-direction: column;
  }

  .author-name {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .author-date {
    font-size: 11.5px;
    color: var(--text-muted, #9999a7);
  }

  .detail-content {
    font-size: 14.5px;
    line-height: 1.6;
    color: var(--text-secondary, #babcd8);
    margin: 4px 0;
    white-space: pre-wrap;
  }

  .detail-actions-bar {
    display: flex;
    align-items: center;
    gap: 16px;
    padding-top: 10px;
    border-top: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.12));
  }

  .upvote-pill {
    height: 34px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    background: transparent;
    color: var(--text-secondary, #babcd8);
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  .upvote-pill.voted {
    background: rgba(142, 111, 255, 0.18);
    border-color: #8e6fff;
    color: #ac91ff;
  }

  .replies-counter {
    font-size: 13px;
    color: var(--text-muted, #9999a7);
  }

  .replies-section {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .replies-heading {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: var(--text-muted, #9999a7);
    letter-spacing: 0.06em;
    margin: 0;
  }

  .no-replies-card {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    border-radius: 12px;
    padding: 18px;
    font-size: 13px;
    color: var(--text-muted, #9999a7);
  }

  .replies-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .reply-card {
    display: flex;
    gap: 12px;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    border-radius: 12px;
    padding: 14px 16px;
  }

  .reply-avatar {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
  }

  .reply-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .reply-header {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .reply-author {
    font-size: 13px;
    font-weight: 700;
    color: var(--text-primary, #ededed);
  }

  .reply-time {
    font-size: 11px;
    color: var(--text-muted, #9999a7);
  }

  .reply-text {
    font-size: 13.5px;
    color: var(--text-secondary, #babcd8);
    margin: 0;
    line-height: 1.45;
  }

  .reply-form {
    display: flex;
    gap: 10px;
    margin-top: 4px;
  }

  .reply-input {
    flex: 1;
    height: 42px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.2));
    background: var(--bg-input, rgba(237, 237, 237, 0.06));
    color: var(--text-primary, #ededed);
    padding: 0 14px;
    font-size: 13.5px;
    outline: none;
  }

  .reply-input:focus {
    border-color: #8e6fff;
  }

  .reply-submit-btn {
    height: 42px;
    padding: 0 20px;
    border-radius: 10px;
    border: 1px solid rgba(172, 145, 255, 0.4);
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
  }

  .reply-submit-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
