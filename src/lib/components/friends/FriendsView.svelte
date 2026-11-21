<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  interface FriendItem {
    id: string;
    name: string;
    tag: string;
    avatar: string;
    status: 'online' | 'idle' | 'offline';
    activity: string;
    game?: string;
  }

  let activeSubTab = $state<'online' | 'all' | 'pending' | 'add'>('online');
  let friendSearchQuery = $state('');
  let addFriendInput = $state('');
  let addFriendFeedback = $state('');
  let friends = $state<FriendItem[]>([]);

  let filteredFriends = $derived(
    friends
      .filter((f) => {
        if (activeSubTab === 'online') return f.status === 'online' || f.status === 'idle';
        return true;
      })
      .filter((f) => f.name.toLowerCase().includes(friendSearchQuery.toLowerCase()))
  );

  function handleAddFriend(e: Event) {
    e.preventDefault();
    const clean = addFriendInput.trim().replace(/^@/, '');
    if (!clean) return;

    friends = [
      ...friends,
      {
        id: `fr_${Date.now()}`,
        name: clean,
        tag: `#${Math.floor(1000 + Math.random() * 9000)}`,
        avatar: '/loqui-logo.svg',
        status: 'online',
        activity: 'Online no Loqui',
      },
    ];
    addFriendInput = '';
    addFriendFeedback = `Convite enviado e ${clean} foi adicionado à sua lista!`;
    setTimeout(() => {
      addFriendFeedback = '';
    }, 3000);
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
        Online ({friends.filter((f) => f.status !== 'offline').length})
      </button>

      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'all'}
        onclick={() => (activeSubTab = 'all')}
      >
        Todos ({friends.length})
      </button>

      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'pending'}
        onclick={() => (activeSubTab = 'pending')}
      >
        Pendentes (0)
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
          <p class="add-desc">Digite a Tag Gamer (@usuario) para adicionar à sua conexão tática.</p>
          <form class="add-friend-form" onsubmit={handleAddFriend}>
            <input
              type="text"
              class="add-friend-input"
              placeholder="Ex: @jogador"
              bind:value={addFriendInput}
            />
            <button type="submit" class="add-friend-submit">Adicionar</button>
          </form>
          {#if addFriendFeedback}
            <p class="add-feedback">{addFriendFeedback}</p>
          {/if}
        </div>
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
                  <span class="friend-tag">{friend.tag}</span>
                </div>
                <span class="friend-activity">{friend.activity}</span>
              </div>

              <div class="friend-actions">
                <button
                  type="button"
                  class="action-circle-btn"
                  onclick={() => {
                    appState.setHomeTab('dms');
                    appState.selectServer('srv_1');
                  }}
                  title="Enviar Mensagem"
                >
                  💬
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
    background-color: #07080b;
    color: #f1f5f9;
    overflow: hidden;
  }

  .friends-subbar {
    height: 48px;
    padding: 0 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    background: #090b0f;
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
    color: #94a3b8;
    font-size: 13px;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .friend-tab-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.05);
  }

  .friend-tab-btn.active {
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
  }

  .friend-tab-btn.add-btn {
    background: rgba(16, 185, 129, 0.14);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  .friends-search-input {
    background: #0d1117;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #f8fafc;
    font-size: 12px;
    padding: 6px 12px;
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
    background: #0b0f17;
    border: 1px solid rgba(255, 255, 255, 0.06);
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
    color: #f8fafc;
  }

  .empty-friends-state p {
    margin: 0;
    font-size: 0.8rem;
    color: #64748b;
  }

  .empty-add-btn {
    margin-top: 8px;
    background: #10b981;
    color: #042f22;
    border: none;
    border-radius: 8px;
    padding: 9px 16px;
    font-size: 0.78rem;
    font-weight: 800;
    cursor: pointer;
  }

  .add-friend-panel {
    background: #0b0f17;
    border: 1px solid rgba(255, 255, 255, 0.08);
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
  }

  .add-desc {
    margin: 0;
    font-size: 0.8rem;
    color: #94a3b8;
  }

  .add-friend-form {
    display: flex;
    gap: 10px;
  }

  .add-friend-input {
    flex: 1;
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 10px 14px;
    color: #f8fafc;
    font-size: 0.84rem;
    outline: none;
  }

  .add-friend-submit {
    background: #10b981;
    color: #042f22;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 0.8rem;
    font-weight: 800;
    cursor: pointer;
  }

  .add-feedback {
    margin: 0;
    color: #34d399;
    font-size: 0.78rem;
    font-weight: 700;
  }

  .list-section-header {
    font-size: 11px;
    font-weight: 800;
    color: #64748b;
    margin-bottom: 12px;
    letter-spacing: 0.06em;
  }

  .friends-rows {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .friend-card-row {
    background: #0b0f17;
    border: 1px solid rgba(255, 255, 255, 0.06);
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
    background: #10b981;
    border: 2px solid #0b0f17;
  }

  .friend-details {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .friend-name {
    font-size: 0.85rem;
    color: #f8fafc;
  }

  .friend-tag {
    font-size: 0.72rem;
    color: #64748b;
    margin-left: 4px;
  }

  .friend-activity {
    font-size: 0.72rem;
    color: #94a3b8;
  }

  .action-circle-btn {
    background: rgba(255, 255, 255, 0.06);
    border: none;
    border-radius: 8px;
    width: 32px;
    height: 32px;
    cursor: pointer;
  }
</style>
