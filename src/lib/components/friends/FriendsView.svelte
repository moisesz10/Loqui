<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let activeSubTab = $state<'online' | 'all' | 'pending' | 'add'>('online');
  let friendSearchQuery = $state('');

  const mockFriends = [
    {
      id: 'f_1',
      name: 'FallenFan',
      tag: '#1020',
      avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=fallen',
      status: 'online',
      activity: 'Jogando Counter-Strike 2 • Competitivo',
      game: 'CS2',
    },
    {
      id: 'f_2',
      name: 'ShadowNinja',
      tag: '#8512',
      avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=shadow',
      status: 'idle',
      activity: 'No Lobby de Valorant • Ausente 15m',
      game: 'Valorant',
    },
    {
      id: 'f_3',
      name: 'GaulesBR',
      tag: '#7777',
      avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=gaules',
      status: 'online',
      activity: 'Em chamada de voz tática no Loqui Hub',
      game: 'CS2',
    },
  ];

  let filteredFriends = $derived(
    mockFriends.filter((f) => {
      if (activeSubTab === 'online') return f.status === 'online' || f.status === 'idle';
      return true;
    }).filter((f) => f.name.toLowerCase().includes(friendSearchQuery.toLowerCase()))
  );
</script>

<main class="friends-view-container" aria-label="Lista de Amigos">
  <!-- Top bar sub-abas -->
  <header class="friends-subbar">
    <div class="subtabs-group">
      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'online'}
        onclick={() => (activeSubTab = 'online')}
      >
        Online ({mockFriends.filter(f => f.status !== 'offline').length})
      </button>

      <button
        type="button"
        class="friend-tab-btn"
        class:active={activeSubTab === 'all'}
        onclick={() => (activeSubTab = 'all')}
      >
        Todos ({mockFriends.length})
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

    <!-- Campo de Busca -->
    <div class="friends-search-box">
      <input
        type="text"
        placeholder="Buscar amigo..."
        bind:value={friendSearchQuery}
        class="friends-search-input"
      />
    </div>
  </header>

  <!-- Corpo com Lista e Atividade -->
  <div class="friends-content-grid">
    <div class="friends-list-col">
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
                {#if friend.game}
                  <span class="game-tag-chip">🎮 {friend.game}</span>
                {/if}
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
              <button
                type="button"
                class="action-circle-btn call"
                onclick={() => {
                  appState.toggleVoiceChat(true);
                }}
                title="Puxar para Arena de Voz"
              >
                🎙️
              </button>
            </div>
          </div>
        {/each}
      </div>
    </div>

    <!-- Coluna Direita: Atividade Gamer Recente -->
    <aside class="activity-feed-col">
      <div class="feed-header">// ATIVIDADE ATUAL</div>
      <div class="activity-card">
        <div class="act-card-header">
          <span class="act-icon">🎯</span>
          <div>
            <h4 class="act-title">Counter-Strike 2</h4>
            <span class="act-time">FallenFan • 1h 24m em partida</span>
          </div>
        </div>
        <p class="act-desc">Dust II • Competitivo Premier (Rank 18,450)</p>
        <button
          type="button"
          class="spectate-btn"
          onclick={() => alert('Entrando como espectador na partida')}
        >
          Assistir Partida
        </button>
      </div>
    </aside>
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
    background: #181d26;
    color: #00f59b;
    border: 1px solid rgba(0, 245, 155, 0.25);
  }

  .friend-tab-btn.add-btn {
    background: rgba(0, 245, 155, 0.1);
    color: #00f59b;
    border: 1px solid rgba(0, 245, 155, 0.3);
  }

  .friend-tab-btn.add-btn:hover {
    background: #00f59b;
    color: #07080b;
  }

  .friends-search-box {
    width: 220px;
  }

  .friends-search-input {
    width: 100%;
    background: #11141c;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
    color: #f1f5f9;
    outline: none;
  }

  .friends-search-input:focus {
    border-color: rgba(0, 245, 155, 0.4);
  }

  .friends-content-grid {
    flex: 1;
    display: flex;
    overflow: hidden;
  }

  .friends-list-col {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .list-section-header {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.4);
    letter-spacing: 0.06em;
  }

  .friends-rows {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .friend-card-row {
    display: flex;
    align-items: center;
    gap: 14px;
    background: rgba(17, 20, 28, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 10px;
    padding: 12px 16px;
    transition: all 0.15s ease;
  }

  .friend-card-row:hover {
    background: rgba(22, 26, 36, 0.9);
    border-color: rgba(0, 245, 155, 0.25);
    transform: translateY(-1px);
  }

  .friend-avatar-wrap {
    position: relative;
    width: 42px;
    height: 42px;
    flex-shrink: 0;
  }

  .friend-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }

  .status-pip {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    border: 2px solid #07080b;
  }

  .status-pip.online { background: #10b981; }
  .status-pip.idle { background: #f59e0b; }

  .friend-details {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .friend-name-line {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .friend-name {
    font-size: 14px;
    font-weight: 700;
    color: #ffffff;
  }

  .friend-tag {
    font-size: 11px;
    color: #64748b;
  }

  .game-tag-chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    background: rgba(0, 245, 155, 0.1);
    color: #00f59b;
    padding: 1px 6px;
    border-radius: 4px;
    border: 1px solid rgba(0, 245, 155, 0.25);
  }

  .friend-activity {
    font-size: 12px;
    color: #94a3b8;
  }

  .friend-actions {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .action-circle-btn {
    width: 36px;
    height: 36px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    font-size: 15px;
    transition: all 0.15s;
  }

  .action-circle-btn:hover {
    background: rgba(0, 245, 155, 0.2);
    border-color: #00f59b;
    transform: scale(1.08);
  }

  .action-circle-btn.call:hover {
    background: rgba(6, 182, 212, 0.2);
    border-color: #06b6d4;
  }

  .activity-feed-col {
    width: 300px;
    border-left: 1px solid rgba(255, 255, 255, 0.06);
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    background: #080a0e;
  }

  .feed-header {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.4);
    letter-spacing: 0.06em;
  }

  .activity-card {
    background: #11141c;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .act-card-header {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .act-icon {
    font-size: 24px;
  }

  .act-title {
    font-size: 14px;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
  }

  .act-time {
    font-size: 11px;
    color: #64748b;
  }

  .act-desc {
    font-size: 12px;
    color: #94a3b8;
    margin: 0;
  }

  .spectate-btn {
    background: rgba(0, 245, 155, 0.1);
    border: 1px solid rgba(0, 245, 155, 0.3);
    color: #00f59b;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    align-self: flex-start;
  }

  .spectate-btn:hover {
    background: #00f59b;
    color: #07080b;
  }
</style>
