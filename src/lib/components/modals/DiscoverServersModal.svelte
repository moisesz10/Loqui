<script lang="ts">
  import { untrack } from 'svelte';
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';

  interface DiscoverServerItem {
    id: string;
    name: string;
    iconInitials: string;
    memberCount: number;
    channelCount: number;
    isMember: boolean;
  }

  let searchQuery = $state('');
  let inviteCode = $state('');
  let results = $state<DiscoverServerItem[]>([]);
  let isLoading = $state(false);
  let joiningId = $state<string | null>(null);
  let isJoiningInvite = $state(false);
  let feedbackError = $state('');
  let wasOpen = false;
  let debounceTimer: ReturnType<typeof setTimeout> | null = null;

  async function loadServers(query = '') {
    isLoading = true;
    feedbackError = '';
    try {
      results = await apiClient.discoverServers(query);
    } catch (err) {
      feedbackError = err instanceof Error ? err.message : 'Não foi possível buscar servidores.';
      results = [];
    } finally {
      isLoading = false;
    }
  }

  $effect(() => {
    const isOpen = appState.isDiscoverServersOpen;
    if (isOpen && !wasOpen) {
      untrack(() => {
        searchQuery = '';
        inviteCode = '';
        feedbackError = '';
        void loadServers('');
      });
    }
    wasOpen = isOpen;
  });

  function handleSearchInput() {
    if (debounceTimer) clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      void loadServers(searchQuery);
    }, 240);
  }

  async function handleJoinOrOpen(srv: DiscoverServerItem) {
    if (srv.isMember) {
      appState.selectServer(srv.id);
      appState.closeDiscoverServers();
      return;
    }
    joiningId = srv.id;
    feedbackError = '';
    try {
      await appState.joinServerById(srv.id);
    } catch (err) {
      feedbackError = err instanceof Error ? err.message : 'Não foi possível entrar no servidor.';
    } finally {
      joiningId = null;
    }
  }

  async function handleJoinInvite(e: Event) {
    e.preventDefault();
    if (!inviteCode.trim() || isJoiningInvite) return;
    isJoiningInvite = true;
    feedbackError = '';
    try {
      await appState.joinServerByInvite(inviteCode);
    } catch (err) {
      feedbackError = err instanceof Error ? err.message : 'Convite inválido ou expirado.';
    } finally {
      isJoiningInvite = false;
    }
  }
</script>

{#if appState.isDiscoverServersOpen}
  <div
    class="modal-backdrop"
    onclick={() => appState.closeDiscoverServers()}
    onkeydown={(e) => e.key === 'Escape' && appState.closeDiscoverServers()}
    role="button"
    tabindex="0"
    aria-label="Fechar modal de buscar servidores"
  >
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="clean-modal-shell border_component"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="discover-servers-title"
      tabindex="-1"
    >
      <header class="pane-header">
        <div>
          <h2 id="discover-servers-title" class="pane-title">Explorar Servidores</h2>
          <p class="pane-subtitle">Busque servidores pelo nome ou entre usando um código de convite.</p>
        </div>
        <button
          type="button"
          class="close-btn"
          onclick={() => appState.closeDiscoverServers()}
          aria-label="Fechar"
        >
          ✕
        </button>
      </header>

      <div class="search-section">
        <label for="discover-server-search" class="field-label">BUSCAR POR NOME</label>
        <div class="input-box">
          <input
            id="discover-server-search"
            type="text"
            bind:value={searchQuery}
            oninput={handleSearchInput}
            placeholder="Digite o nome do servidor..."
            class="clean-input"
            autocomplete="off"
          />
        </div>
      </div>

      {#if feedbackError}
        <div class="error-banner" role="alert">{feedbackError}</div>
      {/if}

      <div class="servers-list-wrap">
        {#if isLoading}
          <div class="empty-state">Buscando servidores...</div>
        {:else if results.length === 0}
          <div class="empty-state">
            Nenhum servidor encontrado{searchQuery.trim() ? ` para "${searchQuery.trim()}"` : ''}.
          </div>
        {:else}
          {#each results as srv (srv.id)}
            <div class="discover-card">
              <div class="discover-card-left">
                <div class="server-badge">{srv.iconInitials}</div>
                <div class="server-meta">
                  <span class="server-name">{srv.name}</span>
                  <span class="server-stats">
                    {srv.memberCount} {srv.memberCount === 1 ? 'membro' : 'membros'} • {srv.channelCount}
                    {srv.channelCount === 1 ? 'canal' : 'canais'}
                  </span>
                </div>
              </div>
              <button
                type="button"
                class={srv.isMember ? 'btn-secondary-open' : 'btn-primary-join'}
                disabled={joiningId === srv.id}
                onclick={() => handleJoinOrOpen(srv)}
              >
                {#if joiningId === srv.id}
                  Entrando...
                {:else if srv.isMember}
                  Abrir
                {:else}
                  Entrar
                {/if}
              </button>
            </div>
          {/each}
        {/if}
      </div>

      <div class="divider-line"></div>

      <form class="invite-form" onsubmit={handleJoinInvite} autocomplete="off">
        <label for="discover-invite-code" class="field-label">OU ENTRAR COM CÓDIGO DE CONVITE</label>
        <div class="invite-row">
          <input
            id="discover-invite-code"
            type="text"
            bind:value={inviteCode}
            placeholder="Cole o código do convite..."
            class="clean-input invite-input"
          />
          <button
            type="submit"
            class="btn-primary-join"
            disabled={!inviteCode.trim() || isJoiningInvite}
          >
            {isJoiningInvite ? 'Entrando...' : 'Usar Convite'}
          </button>
        </div>
      </form>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(10px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1500;
    padding: 24px;
  }

  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    padding: 1px;
    background: linear-gradient(180deg, rgba(172, 145, 255, 0.32) 0%, rgba(172, 145, 255, 0.08) 100%);
    -webkit-mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
  }

  .clean-modal-shell {
    width: 100%;
    max-width: 520px;
    max-height: 85vh;
    background: #0d0a21;
    border-radius: 20px;
    padding: 28px 30px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    box-shadow: 0 28px 70px rgba(0, 0, 0, 0.72);
  }

  .pane-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
  }

  .pane-title {
    margin: 0;
    font-size: 1.25rem;
    font-weight: 700;
    color: #ededed;
  }

  .pane-subtitle {
    margin: 4px 0 0;
    font-size: 0.84rem;
    color: #9999a7;
  }

  .close-btn {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(172, 145, 255, 0.16);
    color: #babcd8;
    width: 32px;
    height: 32px;
    border-radius: 10px;
    cursor: pointer;
    flex-shrink: 0;
  }

  .close-btn:hover {
    background: rgba(172, 145, 255, 0.14);
    color: #ffffff;
  }

  .field-label {
    display: block;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #9999a7;
    margin-bottom: 6px;
  }

  .input-box {
    display: flex;
  }

  .clean-input {
    width: 100%;
    background: #080023;
    border: 1px solid rgba(172, 145, 255, 0.22);
    border-radius: 10px;
    padding: 10px 14px;
    color: #ededed;
    font-size: 0.9rem;
    outline: none;
  }

  .clean-input:focus {
    border-color: #8e6fff;
    box-shadow: 0 0 0 3px rgba(104, 51, 255, 0.2);
  }

  .error-banner {
    padding: 10px 12px;
    border-radius: 10px;
    background: rgba(248, 113, 113, 0.12);
    border: 1px solid rgba(248, 113, 113, 0.35);
    color: #fca5a5;
    font-size: 0.84rem;
  }

  .servers-list-wrap {
    display: flex;
    flex-direction: column;
    gap: 10px;
    overflow-y: auto;
    max-height: 280px;
    padding-right: 4px;
  }

  .empty-state {
    padding: 28px 16px;
    text-align: center;
    color: #9999a7;
    font-size: 0.86rem;
    background: rgba(255, 255, 255, 0.02);
    border: 1px dashed rgba(172, 145, 255, 0.18);
    border-radius: 12px;
  }

  .discover-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 14px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(172, 145, 255, 0.14);
  }

  .discover-card:hover {
    border-color: rgba(172, 145, 255, 0.3);
    background: rgba(172, 145, 255, 0.06);
  }

  .discover-card-left {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .server-badge {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: linear-gradient(135deg, #5e30ff 0%, #8e6fff 100%);
    color: #ffffff;
    font-weight: 800;
    font-size: 0.88rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .server-meta {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .server-name {
    color: #ededed;
    font-weight: 600;
    font-size: 0.92rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .server-stats {
    color: #9999a7;
    font-size: 0.78rem;
  }

  .btn-primary-join {
    background: #6833ff;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 0.84rem;
    cursor: pointer;
    flex-shrink: 0;
  }

  .btn-primary-join:hover:not(:disabled) {
    background: #7b4dff;
  }

  .btn-primary-join:disabled {
    opacity: 0.55;
    cursor: not-allowed;
  }

  .btn-secondary-open {
    background: rgba(172, 145, 255, 0.12);
    color: #ededed;
    border: 1px solid rgba(172, 145, 255, 0.25);
    border-radius: 10px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 0.84rem;
    cursor: pointer;
    flex-shrink: 0;
  }

  .btn-secondary-open:hover {
    background: rgba(172, 145, 255, 0.22);
  }

  .divider-line {
    height: 1px;
    background: rgba(172, 145, 255, 0.14);
  }

  .invite-row {
    display: flex;
    gap: 10px;
  }

  .invite-input {
    flex: 1;
  }
</style>
