<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { dmService } from '../../services/dm-service.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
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
      class:active={appState.activeServerId !== 'home'}
      onclick={() => appState.selectServer(appState.servers[0]?.id || 'srv_1')}
      title="Loqui Home ({currentAppIcon.name})"
    >
      <div class="brand-squircle {currentAppIcon.extraClass || ''}" style={currentAppIcon.bgStyle}>
        <LoquiLogo
          size={38}
          color={currentAppIcon.logoColor || '#ffffff'}
          glow={currentAppIcon.glow ?? true}
        />
      </div>
    </button>

    <!-- Divisor vertical discreto -->
    <div class="top-nav-cluster-separator"></div>

    <!-- NAVEGAÇÃO HORIZONTAL NO TOPO DO APP -->
    <nav class="top-main-nav-links" aria-label="Navegação Principal do Loqui">
      <!-- 👥 Amigos -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'friends'}
        aria-current={appState.activeServerId === 'home' && appState.homeTab === 'friends' ? 'page' : undefined}
        onclick={() => appState.selectHome('friends')}
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
          <circle cx="9" cy="7" r="4" />
          <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
        </svg>
        <span>Amigos</span>
      </button>

      <!-- 💬 Mensagens Diretas -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'dms'}
        aria-current={appState.activeServerId === 'home' && appState.homeTab === 'dms' ? 'page' : undefined}
        onclick={() => appState.selectHome('dms')}
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
        </svg>
        <span>Mensagens Diretas</span>
        {#if dmService.totalUnreadCount > 0}
          <span
            class="top-unread-badge tabular-nums"
            aria-label="{dmService.totalUnreadCount} mensagens não lidas"
          >
            {dmService.totalUnreadCount > 99 ? '99+' : dmService.totalUnreadCount}
          </span>
        {/if}
      </button>

      <!-- 💬 Comunidade (Aba Independente de Canais) -->
      <button
        type="button"
        class="top-nav-link"
        class:active={appState.activeServerId === 'home' && appState.homeTab === 'community'}
        aria-current={appState.activeServerId === 'home' && appState.homeTab === 'community' ? 'page' : undefined}
        onclick={() => appState.selectHome('community')}
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
        </svg>
        <span>Comunidade</span>
      </button>

      <!-- Servidores (Canais de Texto & Voz) -->
      <div class="top-server-dropdown-wrap">
        <button
          type="button"
          class="top-nav-link server-dropdown-btn"
          class:active={appState.activeServerId !== 'home'}
          aria-haspopup="menu"
          aria-expanded={isServerDropdownOpen}
          onclick={() => (isServerDropdownOpen = !isServerDropdownOpen)}
        >
          <span class="serv-icon" aria-hidden="true">#</span>
          <span>{appState.activeServerId !== 'home' ? appState.activeServer?.name : 'Servidores'}</span>
          <span class="dropdown-chevron" aria-hidden="true">{isServerDropdownOpen ? '▲' : '▼'}</span>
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
            {#if appState.activeServerId !== 'home' && appState.activeServer}
              <button
                type="button"
                class="menu-add-server-btn"
                onclick={() => {
                  isServerDropdownOpen = false;
                  appState.openInviteModal();
                }}
              >
                <span>🔗 Convidar Amigos (Link)</span>
              </button>
            {/if}
            <button
              type="button"
              class="menu-add-server-btn"
              onclick={() => {
                isServerDropdownOpen = false;
                appState.openDiscoverServers();
              }}
            >
              <span>🔍 Buscar / Explorar Servidores</span>
            </button>
            <button
              type="button"
              class="menu-add-server-btn"
              onclick={() => {
                isServerDropdownOpen = false;
                appState.openCreateServer();
              }}
            >
              <span>+ Criar Novo Servidor</span>
            </button>
          </div>
        {/if}
      </div>
    </nav>
  </div>

  <!-- 2. CENTRO: BUSCA & SUB-ABAS CONTEXTUAIS (Se estiver em Quests, exibe as abas da Imagem 2) -->
  <div class="top-center-section">
    <!-- Campo de Busca Global -->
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
        <span class="search-text-placeholder">Buscar canais ou conversas...</span>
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
  </div>

  <!-- 3. DIREITA: CONFIGURAÇÕES + SAIR -->
  <div class="top-right-section">
    <!-- Botão de Configurações do Loqui -->
    <button
      type="button"
      class="top-settings-icon-btn"
      onclick={() => appState.openSettings('account')}
      title="Configurações do Loqui"
      aria-label="Configurações do Loqui"
    >
      <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="3" />
        <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
      </svg>
    </button>

    <!-- Botão de Desconectar / Sair -->
    <button
      type="button"
      class="top-logout-icon-btn"
      onclick={() => appState.logout()}
      title="Sair da Conta (Voltar ao Login)"
      aria-label="Sair da Conta"
    >
      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
        <polyline points="16 17 21 12 16 7" />
        <line x1="21" y1="12" x2="9" y2="12" />
      </svg>
    </button>
  </div>
</header>

<style>
  .loqui-top-header {
    height: 86px;
    width: 100%;
    background-color: var(--bg-header, #080023);
    border-bottom: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 28px;
    flex-shrink: 0;
    user-select: none;
    z-index: 1000;
    gap: 20px;
    transition: background-color 0.2s ease, border-color 0.2s ease;
  }

  /* 1. CLUSTER ESQUERDA: MARCA & NAVEGAÇÃO PRINCIPAL */
  .top-nav-primary-cluster {
    display: flex;
    align-items: center;
    gap: 18px;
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
    width: 52px;
    height: 52px;
    background: linear-gradient(135deg, #683de8 0%, #8b28e0 48%, #4752e8 100%);
    border-radius: 15px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 22px rgba(139, 40, 224, 0.45);
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .top-brand-icon-btn:hover .brand-squircle {
    transform: scale(1.05);
    box-shadow: 0 0 26px rgba(142, 111, 255, 0.7);
  }

  /* Navegação Horizontal no Topo */
  .top-main-nav-links {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .top-nav-link {
    background: transparent;
    border: 1px solid transparent;
    color: var(--text-secondary, #babcd8);
    font-size: 15.5px;
    font-weight: 600;
    padding: 11px 18px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
  }

  .top-nav-link:hover {
    color: var(--text-primary, #ffffff);
    background: var(--bg-hover, rgba(255, 255, 255, 0.06));
  }

  .top-nav-link.active {
    background: var(--bg-active, rgba(142, 111, 255, 0.16));
    color: #d6c8ff;
    border: 1px solid rgba(172, 145, 255, 0.38);
  }

  .top-unread-badge {
    background: var(--loqui-primary, #6c46e8);
    color: #ffffff;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
    margin-left: 4px;
  }

  /* Dropdown de Servidores */
  .top-server-dropdown-wrap {
    position: relative;
  }

  .server-dropdown-btn {
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    background: var(--bg-hover, rgba(255, 255, 255, 0.02));
  }

  .serv-icon {
    font-size: 13px;
  }

  .dropdown-chevron {
    font-size: 8px;
    color: #9999a7;
    margin-left: 2px;
  }

  .dropdown-backdrop {
    position: fixed;
    inset: 0;
    z-index: 998;
  }

  .top-servers-menu {
    position: absolute;
    top: 48px;
    left: 0;
    z-index: 999;
    width: 250px;
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(142, 111, 255, 0.35));
    border-radius: 12px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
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
    color: var(--text-muted, rgba(255, 255, 255, 0.4));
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
    background: var(--bg-hover, rgba(255, 255, 255, 0.06));
  }

  .menu-server-item.active {
    background: var(--bg-active, rgba(142, 111, 255, 0.12));
    border: 1px solid var(--border-subtle, rgba(142, 111, 255, 0.3));
  }

  .server-avatar-mini {
    width: 32px;
    height: 32px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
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
    color: var(--text-primary, #ededed);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .server-item-chans {
    font-size: 10px;
    color: var(--text-muted, #9999a7);
  }

  .menu-divider {
    height: 1px;
    background: var(--border-subtle, rgba(255, 255, 255, 0.08));
    margin: 4px 0;
  }

  .menu-add-server-btn {
    background: transparent;
    border: 1px dashed rgba(104, 51, 255, 0.4);
    color: #6833ff;
    padding: 8px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    margin-top: 2px;
  }

  .menu-add-server-btn:hover {
    background: var(--bg-hover, rgba(142, 111, 255, 0.12));
    border-color: #6833ff;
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
    width: 280px;
    flex-shrink: 0;
  }

  .top-search-input-mock {
    width: 100%;
    height: 44px;
    background: var(--bg-input, rgba(237, 237, 237, 0.06));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.18));
    border-radius: 10px;
    padding: 0 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: var(--text-secondary, #babcd8);
    font-size: 13.5px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-search-input-mock:hover {
    border-color: #6833ff;
    color: var(--text-primary, #e2e8f0);
  }

  .search-text-placeholder {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .top-search-kbd {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    background: var(--bg-hover, rgba(255, 255, 255, 0.08));
    padding: 2px 5px;
    border-radius: 4px;
    color: var(--text-muted, #9999a7);
  }

  /* 3. DIREITA: AÇÕES */
  .top-right-section {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }

  .top-nav-cluster-separator {
    width: 1px;
    height: 36px;
    background: var(--border-subtle, rgba(255, 255, 255, 0.1));
    margin: 0 4px;
    flex-shrink: 0;
  }

  /* Botão de Configurações no Lado Direito */
  .top-settings-icon-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    background: var(--bg-hover, rgba(255, 255, 255, 0.04));
    color: var(--text-secondary, #babcd8);
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-settings-icon-btn:hover {
    background: var(--bg-active, rgba(255, 255, 255, 0.1));
    border-color: #6833ff;
    color: var(--text-primary, #ffffff);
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
    background: var(--bg-card, #0d0a21);
    border: 1px solid var(--border-subtle, rgba(142, 111, 255, 0.25));
    border-radius: 16px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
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
    background: var(--bg-header, #080023);
    border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
  }

  .search-input-icon {
    color: #6833ff;
    flex-shrink: 0;
  }

  .quick-search-field {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text-primary, #ffffff);
    font-size: 15px;
    font-weight: 500;
  }

  .quick-search-field::placeholder {
    color: #9999a7;
  }

  .quick-search-close {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: #babcd8;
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
    color: #9999a7;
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
    background: rgba(142, 111, 255, 0.1);
    border-color: rgba(142, 111, 255, 0.25);
  }

  .result-icon {
    font-size: 16px;
    width: 24px;
    text-align: center;
    color: #8E6FFF;
  }

  .result-texts {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .result-title {
    color: #ededed;
    font-size: 14px;
    font-weight: 600;
  }

  .result-sub {
    color: #9999a7;
    font-size: 12px;
  }

  .result-arrow {
    color: #9999a7;
    font-size: 12px;
    font-weight: 600;
    opacity: 0;
    transition: opacity 0.12s;
  }

  .search-result-item:hover .result-arrow {
    opacity: 1;
    color: #8E6FFF;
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
    .top-main-nav-links .top-nav-link span:not(.serv-icon) {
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
  }
  .top-logout-icon-btn {
    background: var(--bg-hover, transparent);
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
    color: var(--text-secondary, #babcd8);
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
</style>
