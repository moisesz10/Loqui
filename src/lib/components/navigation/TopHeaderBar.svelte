<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  let isServerDropdownOpen = $state(false);
  let isQuickSearchOpen = $state(false);
  let quickSearchQuery = $state('');

  function handleKeydown(e: KeyboardEvent) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      isQuickSearchOpen = !isQuickSearchOpen;
      if (isQuickSearchOpen) quickSearchQuery = '';
    } else if (e.key === 'Escape' && isQuickSearchOpen) {
      isQuickSearchOpen = false;
    }
  }

  let quickSearchResults = $derived.by(() => {
    const q = quickSearchQuery.trim().toLowerCase();
    const list: Array<{
      id: string;
      title: string;
      sub: string;
      icon: string;
      action: () => void;
    }> = [];

    // Servidores & Canais
    for (const server of appState.servers) {
      if (!q || server.name.toLowerCase().includes(q)) {
        list.push({
          id: `srv_${server.id}`,
          title: server.name,
          sub: 'Servidor',
          icon: '🛡️',
          action: () => {
            appState.selectServer(server.id);
            isQuickSearchOpen = false;
          },
        });
      }
      for (const channel of server.channels || []) {
        if (!q || channel.name.toLowerCase().includes(q)) {
          list.push({
            id: `ch_${channel.id}`,
            title: (channel.type === 'voice' ? '🔊 ' : '# ') + channel.name,
            sub: `${server.name} • ${channel.type === 'voice' ? 'Voz' : 'Texto'}`,
            icon: channel.type === 'voice' ? '🔊' : '#',
            action: () => {
              appState.selectServer(server.id);
              appState.selectChannel(channel);
              if (channel.type === 'voice') appState.toggleVoiceChat(true);
              isQuickSearchOpen = false;
            },
          });
        }
      }
    }

    // Amigos
    const mockFriends = [
      { id: 'f_macabro', name: 'MACABRO', status: 'Counter-Strike 2' },
      { id: 'f_valkyrie', name: 'Valkyrie', status: 'Valorant' },
      { id: 'f_neomatrix', name: 'NeoMatrix', status: 'Cyberpunk 2077' },
    ];
    for (const friend of mockFriends) {
      if (!q || friend.name.toLowerCase().includes(q) || friend.status.toLowerCase().includes(q)) {
        list.push({
          id: friend.id,
          title: friend.name,
          sub: `Jogando ${friend.status}`,
          icon: '🎮',
          action: () => {
            appState.setHomeTab('friends');
            isQuickSearchOpen = false;
          },
        });
      }
    }

    return list.slice(0, 8);
  });

  let currentAppIcon = $derived(
    APP_ICONS.find((i) => i.id === appState.selectedAppIconId) || APP_ICONS[0]
  );
</script>

<svelte:window onkeydown={handleKeydown} />

<header class="loqui-top-header" aria-label="Loqui Gaming HUD Topbar">
  <!-- 1. ESQUERDA: MARCA LOQUI + PERFIL DO USUÁRIO + NAVEGAÇÃO PRINCIPAL -->
  <div class="top-nav-primary-cluster">
    <!-- Botão de Marca Loqui -->
    <button
      type="button"
      class="top-brand-icon-btn"
      class:active={appState.activeServerId === 'home' && appState.homeTab === 'quests'}
      onclick={() => appState.selectHome('quests')}
      title="Loqui Home / Quests ({currentAppIcon.name})"
    >
      <div class="brand-squircle {currentAppIcon.extraClass || ''}" style={currentAppIcon.bgStyle}>
        <LoquiLogo
          size={30}
          color={currentAppIcon.logoColor || '#ffffff'}
          glow={currentAppIcon.glow ?? true}
        />
      </div>
    </button>

    <!-- PERFIL DO USUÁRIO NO LADO ESQUERDO (Identidade Gamer) -->
    <div class="top-left-user-pod">
      <button
        type="button"
        class="top-user-pill"
        onclick={() => (appState.isUserPopoutOpen = !appState.isUserPopoutOpen)}
        title="Abrir menu de perfil de {appState.currentUser.displayName}"
      >
        <div class="user-avatar-mini-wrap">
          <img src={appState.currentUser.avatarUrl} alt="Avatar" class="mini-avatar-img" />
          <span class="user-status-dot {appState.currentUser.status}"></span>
        </div>
        <div class="user-name-col">
          <span class="user-name-short">{appState.currentUser.displayName}</span>
          <span class="user-status-label">Online</span>
        </div>
      </button>

      <!-- Controles Rápidos de Microfone e Fone Integrados ao Perfil -->
      <div class="top-quick-audio-cluster" aria-label="Controles Rápidos de Comunicação">
        <button
          type="button"
          class="top-icon-action-btn"
          class:danger-active={appState.currentUser.isMuted}
          onclick={() => appState.toggleMute()}
          title={appState.currentUser.isMuted ? 'Desmutar Microfone' : 'Mutar Microfone'}
        >
          {#if appState.currentUser.isMuted}
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="2" y1="2" x2="22" y2="22" />
              <path d="M18.89 13.23A7.12 7.12 0 0 0 19 12v-2" />
              <path d="M5 10v2a7 7 0 0 0 12 5" />
              <line x1="12" y1="19" x2="12" y2="22" />
              <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V5a3 3 0 0 0-5.94-.6" />
            </svg>
          {:else}
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
              <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
              <line x1="12" y1="19" x2="12" y2="22" />
            </svg>
          {/if}
        </button>

        <button
          type="button"
          class="top-icon-action-btn"
          class:danger-active={appState.currentUser.isDeafened}
          onclick={() => appState.toggleDeafen()}
          title={appState.currentUser.isDeafened ? 'Desativar Fone' : 'Ensurdecer'}
        >
          {#if appState.currentUser.isDeafened}
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="2" y1="2" x2="22" y2="22" />
              <path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3" />
            </svg>
          {:else}
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 18v-6a9 9 0 0 1 18 0v6" />
              <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z" />
            </svg>
          {/if}
        </button>
      </div>
    </div>

    <!-- Divisor vertical discreto -->
    <div class="top-nav-cluster-separator"></div>

    <!-- NAVEGAÇÃO HORIZONTAL NO TOPO DO APP -->
    <nav class="top-main-nav-links" aria-label="Navegação Principal do Loqui">
      <!-- 👥 Friends -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'friends'}
        onclick={() => appState.setHomeTab('friends')}
      >
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
          <circle cx="9" cy="7" r="4" />
          <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
        </svg>
        <span>Friends</span>
      </button>

      <!-- ⚡ Loqui Speed -->
      <button
        type="button"
        class="top-nav-link speed-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'speed'}
        onclick={() => appState.setHomeTab('speed')}
      >
        <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
          <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
        </svg>
        <span>Loqui Speed</span>
        <span class="speed-pill-tag">SPEED</span>
      </button>

      <!-- 🛍️ Shop -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'shop'}
        onclick={() => appState.setHomeTab('shop')}
      >
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z" />
          <line x1="3" y1="6" x2="21" y2="6" />
          <path d="M16 10a4 4 0 0 1-8 0" />
        </svg>
        <span>Shop</span>
      </button>

      <!-- 🏅 Quests -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'quests'}
        onclick={() => appState.setHomeTab('quests')}
      >
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="8" r="7" />
          <polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88" />
        </svg>
        <span>Quests</span>
      </button>

      <!-- 💬 Direct Messages -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'dms'}
        onclick={() => appState.setHomeTab('dms')}
      >
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
        </svg>
        <span>Direct Messages</span>
        <span class="dms-online-count">2</span>
      </button>

      <!-- 🛡️ Dropdown de Servidores -->
      <div class="top-server-dropdown-wrap">
        <button
          type="button"
          class="top-nav-link server-dropdown-btn"
          class:active={appState.activeServerId !== 'home'}
          onclick={() => (isServerDropdownOpen = !isServerDropdownOpen)}
        >
          <span class="serv-icon">🛡️</span>
          <span>{appState.activeServerId !== 'home' ? appState.activeServer?.name : 'Servidores'}</span>
          <span class="dropdown-chevron">{isServerDropdownOpen ? '▲' : '▼'}</span>
        </button>

        {#if isServerDropdownOpen}
          <div class="dropdown-backdrop" onclick={() => (isServerDropdownOpen = false)} role="presentation"></div>
          <div class="top-servers-menu" role="menu">
            <div class="menu-kicker">// SEUS SERVIDORES</div>
            {#each appState.servers as server (server.id)}
              <button
                type="button"
                class="menu-server-item"
                class:active={server.id === appState.activeServerId}
                onclick={() => {
                  appState.selectServer(server.id);
                  isServerDropdownOpen = false;
                }}
              >
                <div class="server-avatar-mini">{server.iconInitials}</div>
                <div class="server-item-text">
                  <span class="server-item-name">{server.name}</span>
                  <span class="server-item-chans">{server.channels.length} canais</span>
                </div>
              </button>
            {/each}

            <div class="menu-divider"></div>
            <button
              type="button"
              class="menu-add-server-btn"
              onclick={() => {
                isServerDropdownOpen = false;
                appState.openCreateServer();
              }}
            >
              <span>+ Adicionar Servidor</span>
            </button>
          </div>
        {/if}
      </div>
    </nav>
  </div>

  <!-- 2. CENTRO: BUSCA & SUB-ABAS CONTEXTUAIS (Se estiver em Quests, exibe as abas da Imagem 2) -->
  <div class="top-center-section">
    <!-- Campo de Busca Global "Find or start a conversation" -->
    <div class="top-search-container">
      <button
        type="button"
        class="top-search-input-mock"
        onclick={() => {
          isQuickSearchOpen = true;
          quickSearchQuery = '';
        }}
        title="Buscar ou iniciar conversa (Ctrl+K)"
      >
        <span class="search-text-placeholder">Find or start a conversation</span>
        <kbd class="top-search-kbd">⌘K</kbd>
      </button>

      {#if isQuickSearchOpen}
        <div class="quick-search-backdrop" onclick={() => (isQuickSearchOpen = false)} role="presentation"></div>
        <div class="quick-search-modal" role="dialog" aria-label="Busca Rápida">
          <div class="quick-search-header">
            <svg class="search-input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8" />
              <line x1="21" y1="21" x2="16.65" y2="16.65" />
            </svg>
            <input
              type="text"
              class="quick-search-field"
              placeholder="Para onde você quer ir? (canais, amigos, servidores)..."
              bind:value={quickSearchQuery}
            />
            <button class="quick-search-close" onclick={() => (isQuickSearchOpen = false)}>ESC</button>
          </div>

          <div class="quick-search-results">
            {#if quickSearchResults.length === 0}
              <div class="search-empty-state">Nenhum resultado para "{quickSearchQuery}"</div>
            {:else}
              {#each quickSearchResults as item (item.id)}
                <button type="button" class="search-result-item" onclick={item.action}>
                  <span class="result-icon">{item.icon}</span>
                  <div class="result-texts">
                    <span class="result-title">{item.title}</span>
                    <span class="result-sub">{item.sub}</span>
                  </div>
                  <span class="result-arrow">↵ Ir</span>
                </button>
              {/each}
            {/if}
          </div>
        </div>
      {/if}
    </div>

    {#if appState.activeServerId === 'home' && appState.homeTab === 'quests'}
      <!-- ABAS DE QUESTS & CONQUISTAS (Exatamente como na Imagem 2) -->
      <div class="quests-top-nav-cluster">
        <button
          type="button"
          class="top-gear-icon-btn"
          onclick={() => appState.openSettings('activity-privacy')}
          title="Configurações de Quests"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="3" />
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
          </svg>
        </button>

        <button
          type="button"
          class="top-pill-tab"
          class:active={appState.questsSubTab === 'all'}
          onclick={() => appState.setQuestsSubTab('all')}
        >
          All Quests
        </button>

        <button
          type="button"
          class="top-pill-tab"
          class:active={appState.questsSubTab === 'claimed'}
          onclick={() => appState.setQuestsSubTab('claimed')}
        >
          Claimed Quests
        </button>

        <button
          type="button"
          class="top-pill-tab"
          class:active={appState.questsSubTab === 'achievements'}
          onclick={() => appState.setQuestsSubTab('achievements')}
        >
          🏆 Conquistas
        </button>
      </div>
    {/if}
  </div>

  <!-- 3. DIREITA: CONFIGURAÇÕES + ADMIN + ZIP VAULT + TELEMETRIA -->
  <div class="top-right-section">
    {#if appState.isAdmin}
      <!-- Botão Painel do Fundador / Master Admin -->
      <button
        type="button"
        class="top-admin-crown-btn"
        onclick={() => appState.openAdminPanel()}
        title="Painel do Fundador e Master Admin"
      >
        <span class="crown-icon">👑</span>
        <span>Painel Admin</span>
      </button>
    {/if}

    <!-- Botão de Configurações do Loqui -->
    <button
      type="button"
      class="top-settings-icon-btn"
      onclick={() => appState.openSettings('appearance')}
      title="Configurações do Loqui"
    >
      <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="3" />
        <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
      </svg>
    </button>

    <!-- Pílula de Saldo do Zip Vault -->
    <button
      type="button"
      class="top-zip-pill"
      onclick={() => appState.setHomeTab('shop')}
      title="Seu saldo de Zip - Clique para acessar a Loja e Vault"
    >
      <ZipGem size={18} glow={true} />
      <span class="zip-amount">{appState.currentUser.zip ?? 0}</span>
      <span class="zip-tag">ZIP</span>
    </button>

    <!-- Telemetria Ultra-Light Loqui -->
    <div class="top-perf-pill" title="Loqui Ultra-light Engine Performance">
      <span class="perf-glow-dot"></span>
      <span class="perf-stats">34 MB • 12ms</span>
    </div>

    <!-- Botão de Desconectar / Sair -->
    <button
      type="button"
      class="top-logout-icon-btn"
      onclick={() => appState.logout()}
      title="Sair da Conta (Trocar Usuário)"
    >
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
        <polyline points="16 17 21 12 16 7" />
        <line x1="21" y1="12" x2="9" y2="12" />
      </svg>
    </button>
  </div>
</header>

{#if appState.globalBroadcastAlert}
  <div class="top-global-broadcast-ribbon">
    <span class="ribbon-glow"></span>
    <span class="ribbon-text">📢 {appState.globalBroadcastAlert}</span>
    <button
      type="button"
      class="ribbon-dismiss-btn"
      onclick={() => appState.setGlobalBroadcast(null)}
      title="Fechar Alerta"
    >
      ✕
    </button>
  </div>
{/if}

<style>
  .loqui-top-header {
    height: 70px;
    width: 100%;
    background-color: #07080b;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 24px;
    flex-shrink: 0;
    user-select: none;
    z-index: 1000;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.7);
    gap: 16px;
  }

  /* 1. CLUSTER ESQUERDA: MARCA & NAVEGAÇÃO PRINCIPAL */
  .top-nav-primary-cluster {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-shrink: 0;
  }

  .top-brand-icon-btn {
    background: transparent;
    border: none;
    padding: 0;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .brand-squircle {
    width: 44px;
    height: 44px;
    background: #00f59b;
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 20px rgba(0, 245, 155, 0.45);
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .top-brand-icon-btn:hover .brand-squircle {
    transform: scale(1.05);
    box-shadow: 0 0 24px rgba(0, 245, 155, 0.7);
  }

  /* Navegação Horizontal no Topo */
  .top-main-nav-links {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .top-nav-link {
    background: transparent;
    border: none;
    color: #94a3b8;
    font-size: 14.5px;
    font-weight: 600;
    padding: 9px 15px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    gap: 9px;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
  }

  .top-nav-link:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.06);
  }

  .top-nav-link.active {
    background: rgba(0, 245, 155, 0.12);
    color: #00f59b;
    border: 1px solid rgba(0, 245, 155, 0.3);
    box-shadow: 0 0 12px rgba(0, 245, 155, 0.15);
  }

  .speed-link {
    color: #cbd5e1;
  }

  .speed-link.active {
    color: #00f59b;
  }

  .speed-pill-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    font-weight: 900;
    background: #00f59b;
    color: #07080b;
    padding: 2px 7px;
    border-radius: 4px;
    letter-spacing: 0.05em;
  }

  .dms-online-count {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    background: rgba(0, 245, 155, 0.15);
    color: #00f59b;
    padding: 2px 7px;
    border-radius: 999px;
  }

  /* Dropdown de Servidores */
  .top-server-dropdown-wrap {
    position: relative;
  }

  .server-dropdown-btn {
    border: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.02);
  }

  .serv-icon {
    font-size: 13px;
  }

  .dropdown-chevron {
    font-size: 8px;
    color: #64748b;
    margin-left: 2px;
  }

  .dropdown-backdrop {
    position: fixed;
    inset: 0;
    z-index: 998;
  }

  .top-servers-menu {
    position: absolute;
    top: 44px;
    left: 0;
    z-index: 999;
    width: 250px;
    background: #0b0d13;
    border: 1px solid rgba(0, 245, 155, 0.35);
    border-radius: 12px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.8), 0 0 24px rgba(0, 245, 155, 0.18);
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    animation: menuFade 0.15s ease-out;
  }

  @keyframes menuFade {
    from { opacity: 0; transform: translateY(-6px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .menu-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 9px;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.4);
    letter-spacing: 0.08em;
    padding: 4px 8px;
  }

  .menu-server-item {
    display: flex;
    align-items: center;
    gap: 10px;
    background: transparent;
    border: none;
    padding: 8px 10px;
    border-radius: 8px;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
  }

  .menu-server-item:hover {
    background: rgba(255, 255, 255, 0.06);
  }

  .menu-server-item.active {
    background: rgba(0, 245, 155, 0.12);
    border: 1px solid rgba(0, 245, 155, 0.3);
  }

  .server-avatar-mini {
    width: 32px;
    height: 32px;
    background: #181d26;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #ffffff;
    font-weight: 800;
    font-size: 13px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .server-item-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .server-item-name {
    font-size: 13px;
    font-weight: 700;
    color: #f1f5f9;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .server-item-chans {
    font-size: 10px;
    color: #64748b;
  }

  .menu-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
    margin: 4px 0;
  }

  .menu-add-server-btn {
    background: transparent;
    border: 1px dashed rgba(0, 245, 155, 0.35);
    color: #00f59b;
    padding: 8px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    margin-top: 2px;
  }

  .menu-add-server-btn:hover {
    background: rgba(0, 245, 155, 0.12);
    border-color: #00f59b;
  }

  /* 2. CENTRO: BUSCA & SUB-ABAS */
  .top-center-section {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
    min-width: 0;
  }

  .top-search-container {
    width: 250px;
    flex-shrink: 0;
  }

  .top-search-input-mock {
    width: 100%;
    height: 38px;
    background: #11141c;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #94a3b8;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-search-input-mock:hover {
    border-color: rgba(0, 245, 155, 0.35);
    color: #e2e8f0;
    background: #151924;
  }

  .search-text-placeholder {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .top-search-kbd {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    background: rgba(255, 255, 255, 0.08);
    padding: 2px 5px;
    border-radius: 4px;
    color: #64748b;
  }

  /* Abas de Quests e Conquistas (Imagem 2) */
  .quests-top-nav-cluster {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .top-gear-icon-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    cursor: pointer;
    width: 36px;
    height: 36px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s;
  }

  .top-gear-icon-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  .top-pill-tab {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 13.5px;
    font-weight: 600;
    padding: 7px 15px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
  }

  .top-pill-tab:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.05);
  }

  .top-pill-tab.active {
    background: #2b2d31;
    color: #ffffff;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
  }

  /* 3. DIREITA: TELEMETRIA + ZIP VAULT + PERFIL */
  .top-right-section {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }

  .top-perf-pill {
    display: flex;
    align-items: center;
    gap: 7px;
    background: rgba(0, 245, 155, 0.06);
    border: 1px solid rgba(0, 245, 155, 0.2);
    padding: 7px 14px;
    border-radius: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #cbd5e1;
  }

  .perf-glow-dot {
    width: 8px;
    height: 8px;
    background-color: #00f59b;
    border-radius: 50%;
    box-shadow: 0 0 10px #00f59b;
  }

  .perf-stats {
    font-size: 12px;
    color: #cbd5e1;
  }

  .top-zip-pill {
    background: #11141c;
    border: 1px solid rgba(0, 245, 155, 0.4);
    box-shadow: 0 0 14px rgba(0, 245, 155, 0.15);
    border-radius: 20px;
    padding: 7px 16px;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .top-zip-pill:hover {
    border-color: #00f59b;
    box-shadow: 0 0 20px rgba(0, 245, 155, 0.35);
    transform: scale(1.02);
  }

  .zip-amount {
    font-family: 'JetBrains Mono', monospace;
    font-size: 13.5px;
    font-weight: 800;
    color: #00f59b;
  }

  .zip-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #94a3b8;
  }

  /* POD DE USUÁRIO NO TOPO ESQUERDO */
  .top-left-user-pod {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    padding: 4px 10px 4px 5px;
    transition: all 0.15s ease;
  }

  .top-left-user-pod:hover {
    background: rgba(255, 255, 255, 0.06);
    border-color: rgba(0, 245, 155, 0.25);
  }

  .top-nav-cluster-separator {
    width: 1px;
    height: 36px;
    background: rgba(255, 255, 255, 0.1);
    margin: 0 4px;
    flex-shrink: 0;
  }

  /* Perfil do Usuário */
  .top-user-pill {
    display: flex;
    align-items: center;
    gap: 10px;
    background: transparent;
    border: none;
    padding: 4px 10px 4px 4px;
    border-radius: 20px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-user-pill:hover {
    background: rgba(255, 255, 255, 0.06);
  }

  .user-avatar-mini-wrap {
    position: relative;
    width: 34px;
    height: 34px;
    flex-shrink: 0;
  }

  .mini-avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    display: block;
    object-fit: cover;
  }

  .user-status-dot {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    border: 2px solid #07080b;
  }

  .user-status-dot.online { background-color: #10b981; }
  .user-status-dot.dnd { background-color: #ef4444; }
  .user-status-dot.idle { background-color: #f59e0b; }
  .user-status-dot.offline { background-color: #64748b; }

  .user-name-col {
    display: flex;
    flex-direction: column;
    text-align: left;
    line-height: 1.15;
  }

  .user-name-short {
    font-size: 14px;
    font-weight: 700;
    color: #f1f5f9;
    letter-spacing: -0.01em;
  }

  .user-status-label {
    font-size: 11px;
    font-weight: 600;
    color: #10b981;
  }

  /* Controles Rápidos de Áudio (Mic, Fone) */
  .top-quick-audio-cluster {
    display: flex;
    align-items: center;
    gap: 4px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 999px;
    padding: 3px 5px;
  }

  .top-icon-action-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: none;
    background: transparent;
    color: #94a3b8;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-icon-action-btn:hover {
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }

  .top-icon-action-btn.danger-active {
    background: rgba(239, 68, 68, 0.2);
    color: #f87171;
  }

  .top-icon-action-btn.danger-active:hover {
    background: rgba(239, 68, 68, 0.35);
    color: #ffffff;
  }

  /* Botão de Configurações no Lado Direito */
  .top-settings-icon-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.04);
    color: #94a3b8;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-settings-icon-btn:hover {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(255, 255, 255, 0.18);
    color: #ffffff;
    transform: translateY(-1px);
  }

  .top-settings-icon-btn:hover {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(255, 255, 255, 0.18);
    color: #ffffff;
    transform: translateY(-1px);
  }

  /* Quick Search Modal */
  .quick-search-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.65);
    backdrop-filter: blur(4px);
    z-index: 9998;
  }

  .quick-search-modal {
    position: fixed;
    top: 15%;
    left: 50%;
    transform: translateX(-50%);
    width: 90%;
    max-width: 580px;
    background: #11141c;
    border: 1px solid rgba(0, 245, 155, 0.25);
    border-radius: 12px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8), 0 0 30px rgba(0, 245, 155, 0.15);
    z-index: 9999;
    overflow: hidden;
    animation: qsFadeIn 0.15s ease-out;
  }

  @keyframes qsFadeIn {
    from {
      opacity: 0;
      transform: translate(-50%, -10px);
    }
    to {
      opacity: 1;
      transform: translate(-50%, 0);
    }
  }

  .quick-search-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 16px;
    background: #0d1017;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  .search-input-icon {
    color: #00f59b;
    flex-shrink: 0;
  }

  .quick-search-field {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: #ffffff;
    font-size: 15px;
    font-weight: 500;
  }

  .quick-search-field::placeholder {
    color: #64748b;
  }

  .quick-search-close {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: #94a3b8;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
    cursor: pointer;
  }

  .quick-search-results {
    max-height: 380px;
    overflow-y: auto;
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .search-empty-state {
    padding: 24px;
    text-align: center;
    color: #64748b;
    font-size: 13px;
  }

  .search-result-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    cursor: pointer;
    text-align: left;
    transition: all 0.12s ease;
    width: 100%;
  }

  .search-result-item:hover {
    background: rgba(0, 245, 155, 0.1);
    border-color: rgba(0, 245, 155, 0.25);
  }

  .result-icon {
    font-size: 16px;
    width: 24px;
    text-align: center;
    color: #00f59b;
  }

  .result-texts {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .result-title {
    color: #f1f5f9;
    font-size: 14px;
    font-weight: 600;
  }

  .result-sub {
    color: #64748b;
    font-size: 12px;
  }

  .result-arrow {
    color: #64748b;
    font-size: 12px;
    font-weight: 600;
    opacity: 0;
    transition: opacity 0.12s;
  }

  .search-result-item:hover .result-arrow {
    opacity: 1;
    color: #00f59b;
  }

  /* Responsividade para Viewports Compactos / Split-screen Gamer */
  @media (max-width: 1280px) {
    .loqui-top-header {
      padding: 0 12px;
      gap: 10px;
    }

    .top-nav-primary-cluster {
      gap: 10px;
    }

    .top-main-nav-links {
      gap: 4px;
    }

    .top-search-input-mock {
      width: 160px;
    }

    .search-text-placeholder {
      font-size: 11px;
    }
  }

  @media (max-width: 1080px) {
    .top-user-name {
      display: none;
    }

    .top-main-nav-links .top-nav-link span:not(.dms-online-count):not(.serv-icon) {
      display: none;
    }

    .speed-pill-tag {
      display: none;
    }

    .dropdown-chevron {
      display: none;
    }

    .top-search-input-mock {
      width: 40px;
      padding: 0;
      justify-content: center;
    }

    .search-text-placeholder,
    .top-search-kbd {
      display: none;
    }

    .top-perf-pill .perf-stats {
      font-size: 11px;
    }
  }
  /* BOTÃO ADMIN CROWN */
  .top-admin-crown-btn {
    background: linear-gradient(135deg, rgba(234, 179, 8, 0.2), rgba(16, 185, 129, 0.2));
    border: 1px solid rgba(234, 179, 8, 0.5);
    border-radius: 8px;
    padding: 6px 12px;
    color: #fef08a;
    font-size: 0.75rem;
    font-weight: 800;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 0 12px rgba(234, 179, 8, 0.25);
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .top-admin-crown-btn:hover {
    background: linear-gradient(135deg, rgba(234, 179, 8, 0.35), rgba(16, 185, 129, 0.35));
    border-color: #facc15;
    transform: translateY(-1px);
    box-shadow: 0 0 18px rgba(234, 179, 8, 0.45);
  }

  .top-logout-icon-btn {
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #94a3b8;
    border-radius: 8px;
    padding: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s;
  }

  .top-logout-icon-btn:hover {
    color: #f87171;
    border-color: rgba(239, 68, 68, 0.3);
    background: rgba(239, 68, 68, 0.1);
  }

  /* GLOBAL BROADCAST RIBBON */
  .top-global-broadcast-ribbon {
    position: relative;
    background: linear-gradient(90deg, #064e3b, #047857);
    color: #ecfdf5;
    padding: 8px 24px;
    font-size: 0.78rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4);
    z-index: 999;
  }

  .ribbon-text {
    letter-spacing: 0.02em;
  }

  .ribbon-dismiss-btn {
    position: absolute;
    right: 18px;
    background: transparent;
    border: none;
    color: #a7f3d0;
    font-size: 0.9rem;
    cursor: pointer;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .ribbon-dismiss-btn:hover {
    color: #fff;
    background: rgba(0, 0, 0, 0.2);
  }
</style>
