<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let activeSubTab = $state<'online' | 'all' | 'pending' | 'add'>('online');
  let friendSearchQuery = $state('');
  let addFriendInput = $state('');
  let addFriendFeedback = $state('');
  let addFriendError = $state('');
  let isAddingFriend = $state(false);

  let pendingCount = $derived(
    appState.incomingFriendRequests.length + appState.outgoingFriendRequests.length,
  );

  let filteredFriends = $derived(
    appState.friends
      .filter((f) => {
        if (activeSubTab === 'online') return f.status === 'online' || f.status === 'idle';
        return true;
      })
      .filter((f) => f.name.toLowerCase().includes(friendSearchQuery.toLowerCase())),
  );

  async function handleAddFriend(e: Event) {
    e.preventDefault();
    if (!addFriendInput.trim() || isAddingFriend) return;
    isAddingFriend = true;
    addFriendFeedback = '';
    addFriendError = '';
    try {
      const { contact, status } = await appState.addFriend(addFriendInput);
      addFriendInput = '';
      addFriendFeedback =
        status === 'accepted'
          ? `${contact.name} (@${contact.username}) agora está na sua lista de amigos!`
          : `Solicitação de amizade enviada para ${contact.name} (@${contact.username})!`;
      setTimeout(() => {
        addFriendFeedback = '';
      }, 4000);
    } catch (err) {
      addFriendError = err instanceof Error ? err.message : 'Não foi possível enviar solicitação.';
    } finally {
      isAddingFriend = false;
    }
  }
</script>

<main class="friends-view-container" aria-label="Lista de Amigos">
  <header class="friends-subbar">
    <div class="subtabs-group">
      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'online'}
        onclick={() => (activeSubTab = 'online')}
      >
        Online ({appState.friends.filter((f) => f.status !== 'offline').length})
      </button>

      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'all'}
        onclick={() => (activeSubTab = 'all')}
      >
        Todos ({appState.friends.length})
      </button>

      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'pending'}
        onclick={() => (activeSubTab = 'pending')}
      >
        Pendentes ({pendingCount})
      </button>

      <button
        type="button"
        class="friend-tab-btn add-btn"
        class:active={activeSubTab === 'add'}
        onclick={() => (activeSubTab = 'add')}
      >
        + Adicionar Amigo
      </button>
    </div>

    <div class="friends-search-box">
      <input
        type="text"
        placeholder="Buscar amigo..."
        bind:value={friendSearchQuery}
        class="friends-search-input"
      />
    </div>
  </header>

  <div class="friends-content-grid">
    <div class="friends-list-col">
      {#if activeSubTab === 'add'}
        <div class="add-friend-panel">
          <h3 class="add-title">Adicionar Amigo no Loqui</h3>
          <p class="add-desc">Digite o nome de usuário (@usuario) para adicionar e iniciar uma conversa.</p>
          <form class="add-friend-form" onsubmit={handleAddFriend} autocomplete="off">
            <input
              type="text"
              class="add-friend-input"
              bind:value={addFriendInput}
            />
            <button type="submit" class="add-friend-submit" disabled={!addFriendInput.trim() || isAddingFriend}>
              {isAddingFriend ? 'Enviando...' : 'Enviar Solicitação'}
            </button>
          </form>
          {#if addFriendFeedback}
            <p class="add-feedback">{addFriendFeedback}</p>
          {/if}
          {#if addFriendError}
            <p class="add-feedback" style="color: #fca5a5;">{addFriendError}</p>
          {/if}
        </div>
      {:else if activeSubTab === 'pending'}
        {#if pendingCount === 0}
          <div class="empty-friends-state">
            <span class="empty-icon">📩</span>
            <h4>Nenhuma solicitação pendente</h4>
            <p>Quando alguém enviar um pedido de amizade para você, ele aparecerá aqui na hora.</p>
          </div>
        {:else}
          {#if appState.incomingFriendRequests.length > 0}
            <div class="list-section-header">
              // SOLICITAÇÕES RECEBIDAS — {appState.incomingFriendRequests.length}
            </div>
            <div class="friends-rows">
              {#each appState.incomingFriendRequests as req (req.id)}
                <div class="friend-card-row">
                  <div class="friend-avatar-wrap">
                    <img src={req.avatar || '/loqui-logo.svg'} alt={req.name} class="friend-avatar-img" />
                  </div>
                  <div class="friend-info-meta">
                    <span class="friend-name-text">{req.name}</span>
                    <span class="friend-sub-text">@{req.username} • Quer ser seu amigo</span>
                  </div>
                  <div class="friend-actions-group">
                    <button
                      type="button"
                      class="add-friend-submit"
                      style="padding: 7px 14px; font-size: 0.82rem;"
                      onclick={() => void appState.acceptFriendRequest(req.id)}
                    >
                      Aceitar
                    </button>
                    <button
                      type="button"
                      class="friend-action-icon"
                      title="Recusar solicitação"
                      aria-label="Recusar solicitação de {req.name}"
                      onclick={() => void appState.removeFriend(req.id)}
                    >
                      ✕
                    </button>
                  </div>
                </div>
              {/each}
            </div>
          {/if}

          {#if appState.outgoingFriendRequests.length > 0}
            <div class="list-section-header" style="margin-top: 16px;">
              // SOLICITAÇÕES ENVIADAS — {appState.outgoingFriendRequests.length}
            </div>
            <div class="friends-rows">
              {#each appState.outgoingFriendRequests as req (req.id)}
                <div class="friend-card-row">
                  <div class="friend-avatar-wrap">
                    <img src={req.avatar || '/loqui-logo.svg'} alt={req.name} class="friend-avatar-img" />
                  </div>
                  <div class="friend-info-meta">
                    <span class="friend-name-text">{req.name}</span>
                    <span class="friend-sub-text">@{req.username} • Aguardando resposta</span>
                  </div>
                  <div class="friend-actions-group">
                    <button
                      type="button"
                      class="friend-action-icon"
                      title="Cancelar solicitação"
                      aria-label="Cancelar solicitação para {req.name}"
                      onclick={() => void appState.removeFriend(req.id)}
                    >
                      ✕
                    </button>
                  </div>
                </div>
              {/each}
            </div>
          {/if}
        {/if}
      {:else if filteredFriends.length === 0}
        <div class="empty-friends-state">
          <span class="empty-icon">👥</span>
          <h4>Nenhum amigo na lista ainda</h4>
          <p>Sua lista está limpa. Clique abaixo para adicionar amigos pelo usuário Loqui.</p>
          <button
            type="button"
            class="empty-add-btn"
            onclick={() => (activeSubTab = 'add')}
          >
            + Adicionar Amigo
          </button>
        </div>
      {:else}
        <div class="list-section-header">
          // {activeSubTab === 'online' ? 'AMIGOS ONLINE' : 'TODOS OS AMIGOS'} — {filteredFriends.length}
        </div>

        <div class="friends-rows">
          {#each filteredFriends as friend (friend.id)}
            <div class="friend-card-row">
              <div class="friend-avatar-wrap">
                <img src={friend.avatar} alt={friend.name} class="friend-avatar" />
                <span class="status-pip {friend.status}"></span>
              </div>

              <div class="friend-details">
                <div class="friend-name-line">
                  <strong class="friend-name">{friend.name}</strong>
                  <span class="friend-tag">@{friend.username}</span>
                </div>
                <span class="friend-activity">{friend.activity}</span>
              </div>

              <div class="friend-actions">
                <button
                  type="button"
                  class="action-circle-btn"
                  onclick={() => appState.openDirectMessage(friend)}
                  title="Abrir Mensagem Direta com {friend.name}"
                  aria-label="Abrir Mensagem Direta com {friend.name}"
                >
                  💬
                </button>
                <button
                  type="button"
                  class="action-circle-btn remove-btn"
                  onclick={() => appState.removeFriend(friend.id)}
                  title="Remover amigo"
                  aria-label="Remover {friend.name}"
                >
                  ✕
                </button>
              </div>
            </div>
          {/each}
        </div>
      {/if}
    </div>
  </div>
</main>

<style>
  .friends-view-container {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
    height: 100%;
    background-color: var(--bg-chat, #080023);
    color: var(--text-primary, #ededed);
    overflow: hidden;
  }

  .friends-subbar {
    height: 56px;
    padding: 0 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
    background: var(--bg-header, #080023);
    flex-shrink: 0;
  }

  .subtabs-group {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .friend-tab-btn {
    background: transparent;
    border: none;
    color: var(--text-secondary, #babcd8);
    font-size: 13px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .friend-tab-btn:hover {
    color: var(--text-primary, #ffffff);
    background: var(--bg-hover, rgba(255, 255, 255, 0.05));
  }

  .friend-tab-btn.active {
    background: var(--bg-active, rgba(255, 255, 255, 0.08));
    color: var(--text-primary, #ffffff);
  }

  .friend-tab-btn.add-btn {
    background: rgba(104, 51, 255, 0.14);
    color: #6833ff;
    border: 1px solid rgba(104, 51, 255, 0.3);
  }

  .friends-search-input {
    background: var(--bg-input, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    color: var(--text-primary, #ededed);
    font-size: 12px;
    padding: 7px 12px;
    border-radius: 7px;
    outline: none;
  }

  .friends-content-grid {
    flex: 1;
    display: flex;
    padding: 24px;
    overflow-y: auto;
  }

  .friends-list-col {
    flex: 1;
    max-width: 720px;
  }

  .empty-friends-state {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
    border-radius: 14px;
    padding: 48px 24px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }

  .empty-icon {
    font-size: 2rem;
  }

  .empty-friends-state h4 {
    margin: 0;
    font-size: 1rem;
    color: var(--text-primary, #ededed);
  }

  .empty-friends-state p {
    margin: 0;
    font-size: 0.8rem;
    color: var(--text-muted, #9999a7);
  }

  .empty-add-btn {
    margin-top: 8px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 9px 16px;
    font-size: 0.78rem;
    font-weight: 800;
    cursor: pointer;
  }

  .add-friend-panel {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    border-radius: 14px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .add-title {
    margin: 0;
    font-size: 1rem;
    font-weight: 800;
    color: var(--text-primary, #ededed);
  }

  .add-desc {
    margin: 0;
    font-size: 0.8rem;
    color: var(--text-secondary, #babcd8);
  }

  .add-friend-form {
    display: flex;
    gap: 10px;
  }

  .add-friend-input {
    flex: 1;
    background: var(--bg-input, #0a0426);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.1));
    border-radius: 8px;
    padding: 10px 14px;
    color: var(--text-primary, #ededed);
    font-size: 0.84rem;
    outline: none;
  }

  .add-friend-submit {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 0.8rem;
    font-weight: 800;
    cursor: pointer;
  }

  .add-feedback {
    margin: 0;
    color: #6833ff;
    font-size: 0.78rem;
    font-weight: 700;
  }

  .list-section-header {
    font-size: 11px;
    font-weight: 800;
    color: var(--text-muted, #9999a7);
    margin-bottom: 12px;
    letter-spacing: 0.06em;
  }

  .friends-rows {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .friend-card-row {
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
    border-radius: 10px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .friend-avatar-wrap {
    position: relative;
    width: 36px;
    height: 36px;
  }

  .friend-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
  }

  .status-pip {
    position: absolute;
    bottom: 0;
    right: 0;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #22c55e;
    border: 2px solid var(--bg-card, #0d0a21);
  }

  .friend-details {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .friend-name {
    font-size: 0.85rem;
    color: var(--text-primary, #ededed);
  }

  .friend-tag {
    font-family: 'Inconsolata', monospace;
    font-size: 0.75rem;
    color: var(--text-muted, #9999a7);
    margin-left: 4px;
  }

  .friend-activity {
    font-size: 0.72rem;
    color: var(--text-secondary, #babcd8);
  }

  .friend-actions {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .action-circle-btn {
    background: var(--bg-hover, rgba(255, 255, 255, 0.06));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.14));
    color: var(--text-secondary, #babcd8);
    border-radius: 8px;
    width: 34px;
    height: 34px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .action-circle-btn:hover {
    background: var(--bg-active, rgba(142, 111, 255, 0.18));
    color: var(--text-primary, #ededed);
  }

  .action-circle-btn.remove-btn:hover {
    background: rgba(239, 68, 68, 0.16);
    color: #ef4444;
    border-color: rgba(239, 68, 68, 0.35);
  }
</style>
