<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { UserStatus } from '../../domain/models/user';
  import ZipGem from '../common/ZipGem.svelte';

  let copiedToast = $state(false);
  let customThought = $state(appState.currentUser.customStatus || 'Shower thought?');
  let isEditingThought = $state(false);

  function handleCopyUserId() {
    navigator.clipboard?.writeText(appState.currentUser.id || 'usr_cherny8599');
    copiedToast = true;
    setTimeout(() => {
      copiedToast = false;
    }, 2500);
  }

  function handleSaveThought() {
    appState.updateProfile({ customStatus: customThought });
    isEditingThought = false;
  }

  function handleSelectStatus(s: UserStatus) {
    appState.setUserStatus(s);
  }

  function getStatusLabel(s: UserStatus): string {
    switch (s) {
      case 'online':
        return 'Online';
      case 'idle':
        return 'Idle';
      case 'dnd':
        return 'Do Not Disturb';
      case 'invisible':
      case 'offline':
      default:
        return 'Invisible';
    }
  }

  function getStatusIcon(s: UserStatus): string {
    switch (s) {
      case 'online':
        return '🟢';
      case 'idle':
        return '🌙';
      case 'dnd':
        return '⛔';
      case 'invisible':
      case 'offline':
      default:
        return '⚪';
    }
  }
</script>

{#if appState.isUserPopoutOpen}
  <!-- Backdrop transparente para fechar ao clicar fora -->
  <div
    class="popout-backdrop"
    onclick={() => appState.toggleUserPopout(false)}
    role="presentation"
  ></div>

  <!-- Popout Principal do Usuário -->
  <div class="user-profile-popout" role="dialog" aria-label="Menu do Usuário">
    <!-- Banner do Perfil -->
    <div
      class="popout-banner"
      style="background-color: {appState.currentUser.bannerColor || '#111214'};"
    ></div>

    <!-- Conteúdo do Perfil -->
    <div class="popout-body">
      <!-- Avatar + Status + Balão de Pensamento -->
      <div class="avatar-and-thought-row">
        <div class="popout-avatar-wrap">
          <img src={appState.currentUser.avatarUrl} alt="Avatar" class="popout-avatar-img" />
          <div class="popout-status-badge {appState.currentUser.status}">
            {#if appState.currentUser.status === 'dnd'}
              <div class="dnd-minus"></div>
            {:else if appState.currentUser.status === 'idle'}
              <div class="idle-moon"></div>
            {/if}
          </div>
        </div>

        <!-- Balão "Shower thought?" (Conforme Captura 1) -->
        <div class="thought-bubble-wrap">
          {#if isEditingThought}
            <input
              type="text"
              class="thought-input"
              bind:value={customThought}
              onkeydown={(e) => e.key === 'Enter' && handleSaveThought()}
              onblur={handleSaveThought}
            />
          {:else}
            <button
              class="thought-bubble-btn"
              onclick={() => (isEditingThought = true)}
              title="Definir status personalizado"
            >
              <span class="plus-icon">+</span>
              <span class="thought-text">
                {appState.currentUser.customStatus || 'Shower thought?'}
              </span>
            </button>
          {/if}
        </div>
      </div>

      <!-- Nome e Tags do Usuário -->
      <div class="user-identity-card">
        <div class="name-row">
          <span class="user-display-name">{appState.currentUser.displayName}</span>
          <span class="identity-emoji">🌙</span>
        </div>
        <div class="handle-row">
          <span class="username-tag">{appState.currentUser.username} • Z</span>
          <span class="cs-badge">✦ CS2</span>
        </div>
      </div>

      <!-- Faixa de Badges (Conforme Captura 1) -->
      <div class="badges-strip">
        <button
          class="strip-badge-btn"
          title="Game Time"
          onclick={() => appState.openBadgesModal('game-time')}
        >
          ⚔️
        </button>
        <button
          class="strip-badge-btn"
          title="Game Variety"
          onclick={() => appState.openBadgesModal('game-variety')}
        >
          🎮
        </button>
        <button
          class="strip-badge-btn"
          title="Streaming"
          onclick={() => appState.openBadgesModal('streaming')}
        >
          🖥️
        </button>
        <button
          class="strip-badge-btn"
          title="Account Age"
          onclick={() => appState.openBadgesModal('account-age')}
        >
          🌱
        </button>
        <button
          class="strip-badge-btn"
          title="Legacy Username"
          onclick={() => appState.openBadgesModal('legacy-username')}
        >
          ＃
        </button>
        <button
          class="strip-badge-btn"
          title="Quests"
          onclick={() => appState.openBadgesModal('quests')}
        >
          🎖️
        </button>
      </div>

      <!-- Coleção de Jogos (Game Collection) -->
      <button type="button" class="game-collection-card" onclick={() => appState.openSettings('registered-games')}>
        <span class="gc-title">Coleção de Jogos</span>
        <div class="gc-covers-row">
          <div class="mini-cover cover-cs" title="Counter-Strike 2">
            <span class="mini-badge-text">CS2</span>
          </div>
          <div class="mini-cover cover-val" title="Valorant">
            <span class="mini-badge-text">VAL</span>
          </div>
          <div class="mini-cover cover-cp" title="Cyberpunk 2077">
            <span class="mini-badge-text">CP77</span>
          </div>
          <div class="mini-cover cover-more-shield" title="Mais 12 jogos">
            <span>+12</span>
          </div>
        </div>
      </button>

      <div class="popout-divider"></div>

      <!-- Menu de Ações (Conforme Captura 1) -->
      <div class="popout-menu-list">
        <!-- 1. Edit Profile -->
        <button class="popout-menu-item" onclick={() => appState.openProfileEditor()}>
          <span class="menu-icon">✏️</span>
          <span class="menu-label">Edit Profile</span>
        </button>

        <!-- 2. Status com Submenu (Conforme Capturas 1 e 3) -->
        <button
          class="popout-menu-item has-submenu"
          class:active-sub={appState.userPopoutSubmenu === 'status'}
          onclick={() =>
            appState.setUserPopoutSubmenu(
              appState.userPopoutSubmenu === 'status' ? 'none' : 'status',
            )}
        >
          <div class="menu-left">
            <span class="menu-icon">{getStatusIcon(appState.currentUser.status)}</span>
            <span class="menu-label">{getStatusLabel(appState.currentUser.status)}</span>
          </div>
          <div class="menu-right-meta">
            {#if appState.currentUser.status === 'dnd'}
              <span class="meta-icon">🔕</span>
            {/if}
            <span class="menu-arrow">›</span>
          </div>
        </button>

        <!-- 3. Badges -->
        <button class="popout-menu-item" onclick={() => appState.openBadgesModal('game-time')}>
          <span class="menu-icon">🎖️</span>
          <span class="menu-label">Badges</span>
        </button>

        <!-- 4. Zip (Moedas Loqui) com Submenu (Conforme Capturas 13 e 14) -->
        <button
          class="popout-menu-item has-submenu"
          class:active-sub={appState.userPopoutSubmenu === 'orbs' ||
            appState.userPopoutSubmenu === 'zip'}
          onclick={() =>
            appState.setUserPopoutSubmenu(
              appState.userPopoutSubmenu === 'zip' || appState.userPopoutSubmenu === 'orbs'
                ? 'none'
                : 'zip',
            )}
        >
          <div class="menu-left">
            <ZipGem size={18} glow={true} />
            <span class="menu-label">
              {appState.currentUser.zip ?? appState.currentUser.orbs ?? 0} Zip
            </span>
          </div>
          <span class="menu-arrow">›</span>
        </button>

        <div class="menu-divider"></div>

        <!-- 5. Switch Accounts com Submenu (Conforme Captura 15) -->
        <button
          class="popout-menu-item has-submenu"
          class:active-sub={appState.userPopoutSubmenu === 'switch-accounts'}
          onclick={() =>
            appState.setUserPopoutSubmenu(
              appState.userPopoutSubmenu === 'switch-accounts' ? 'none' : 'switch-accounts',
            )}
        >
          <div class="menu-left">
            <span class="menu-icon">👤</span>
            <span class="menu-label">Switch Accounts</span>
          </div>
          <span class="menu-arrow">›</span>
        </button>

        <!-- 6. Copy User ID -->
        <button class="popout-menu-item" onclick={handleCopyUserId}>
          <span class="menu-icon">🆔</span>
          <span class="menu-label">Copy User ID</span>
          {#if copiedToast}
            <span class="copied-badge">Copiado!</span>
          {/if}
        </button>
      </div>
    </div>

    <!-- SUBMENU: STATUS (Conforme Captura 3) -->
    {#if appState.userPopoutSubmenu === 'status'}
      <div class="flyout-submenu status-flyout">
        <button
          class="flyout-item"
          class:active={appState.currentUser.status === 'online'}
          onclick={() => handleSelectStatus('online')}
        >
          <span class="status-dot online"></span>
          <span class="flyout-label">Online</span>
        </button>

        <button
          class="flyout-item"
          class:active={appState.currentUser.status === 'idle'}
          onclick={() => handleSelectStatus('idle')}
        >
          <span class="status-dot idle"></span>
          <span class="flyout-label">Idle</span>
          <span class="flyout-arrow">›</span>
        </button>

        <button
          class="flyout-item"
          class:active={appState.currentUser.status === 'dnd'}
          onclick={() => handleSelectStatus('dnd')}
        >
          <div class="flyout-main-col">
            <div class="flyout-top-row">
              <span class="status-dot dnd"></span>
              <span class="flyout-label">Do Not Disturb</span>
            </div>
            <span class="flyout-subtext">You will not receive desktop notifications</span>
          </div>
          <span class="flyout-arrow">›</span>
        </button>

        <button
          class="flyout-item"
          class:active={appState.currentUser.status === 'offline'}
          onclick={() => handleSelectStatus('offline')}
        >
          <div class="flyout-main-col">
            <div class="flyout-top-row">
              <span class="status-dot offline"></span>
              <span class="flyout-label">Invisible</span>
            </div>
            <span class="flyout-subtext">You will appear offline</span>
          </div>
          <span class="flyout-arrow">›</span>
        </button>
      </div>
    {/if}

    <!-- SUBMENU: ZIP CHALLENGES (Conforme Captura 13 e 14) -->
    {#if appState.userPopoutSubmenu === 'orbs' || appState.userPopoutSubmenu === 'zip'}
      <div class="flyout-submenu orbs-flyout">
        <div class="orbs-header-row">
          <div class="orbs-big-gem">
            <ZipGem size={34} glow={true} />
          </div>
          <span class="orbs-balance-val">
            {appState.currentUser.zip ?? appState.currentUser.orbs ?? 0}
          </span>
        </div>

        <div class="challenges-section">
          <div class="challenges-title-row">
            <span class="challenges-title">Active Challenges</span>
            <span class="multiplier-pill">⚡ Unlock 1.2x</span>
          </div>

          <div class="challenge-item-card">
            <div class="ch-left">
              <div class="ch-icon">
                <ZipGem size={22} glow={false} />
              </div>
              <div class="ch-texts">
                <span class="ch-name">Buy a Shop item</span>
                <span class="ch-reward">Earn <ZipGem size={14} /> 2000 Zip</span>
              </div>
            </div>
            <span class="ch-arrow">›</span>
          </div>

          <div class="challenge-item-card">
            <div class="ch-left">
              <div class="ch-icon">
                <ZipGem size={22} glow={false} />
              </div>
              <div class="ch-texts">
                <span class="ch-name">Wishlist an item</span>
                <span class="ch-reward">Earn <ZipGem size={14} /> 150 Zip</span>
              </div>
            </div>
            <span class="ch-arrow">›</span>
          </div>
        </div>

        <div class="orbs-actions-row">
          <button
            class="orbs-nav-btn"
            onclick={() => {
              appState.setHomeTab('quests');
              appState.toggleUserPopout(false);
            }}
          >
            🎖️ Quests
          </button>
          <button
            class="orbs-nav-btn"
            onclick={() => {
              appState.setHomeTab('shop');
              appState.toggleUserPopout(false);
            }}
          >
            <ZipGem size={16} glow={false} /> Zip Shop
          </button>
        </div>

        <div class="orbs-footer-info">
          🏆 0 Zip redeemed all time • <a href="#help" onclick={(e) => e.preventDefault()}>
            Need help?
          </a>
        </div>
      </div>
    {/if}

    <!-- SUBMENU: SWITCH ACCOUNTS (Conforme Captura 15) -->
    {#if appState.userPopoutSubmenu === 'switch-accounts'}
      <div class="flyout-submenu switch-accounts-flyout">
        <div class="account-item-row current">
          <div class="acc-left">
            <img src={appState.currentUser.avatarUrl} alt="User" class="acc-avatar" />
            <span class="acc-username">{appState.currentUser.username}</span>
          </div>
          <span class="acc-check">✓</span>
        </div>

        <button
          class="manage-accounts-btn"
          onclick={() => alert('Gerenciamento de Múltiplas Contas Loqui')}
        >
          Manage Accounts
        </button>
      </div>
    {/if}
  </div>
{/if}

<style>
  .popout-backdrop {
    position: fixed;
    inset: 0;
    z-index: 999;
  }

  .user-profile-popout {
    position: fixed;
    bottom: 58px;
    left: 78px;
    width: 320px;
    background: #232428;
    border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.08);
    z-index: 1000;
    overflow: visible;
    animation: popoutIn 0.16s ease-out;
  }

  @keyframes popoutIn {
    from {
      opacity: 0;
      transform: translateY(8px) scale(0.97);
    }
    to {
      opacity: 1;
      transform: translateY(0) scale(1);
    }
  }

  .popout-banner {
    height: 60px;
    border-top-left-radius: 12px;
    border-top-right-radius: 12px;
  }

  .popout-body {
    padding: 0 16px 14px 16px;
    position: relative;
  }

  .avatar-and-thought-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: -32px;
    margin-bottom: 10px;
  }

  .popout-avatar-wrap {
    position: relative;
    width: 64px;
    height: 64px;
    border-radius: 50%;
    border: 4px solid #232428;
    background: #111214;
  }

  .popout-avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .popout-status-badge {
    position: absolute;
    bottom: 0;
    right: 0;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    border: 3px solid #232428;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .popout-status-badge.online {
    background: #23a55a;
  }
  .popout-status-badge.idle {
    background: #f0b232;
  }
  .popout-status-badge.dnd {
    background: #f23f43;
  }
  .popout-status-badge.offline {
    background: #80848e;
  }

  .dnd-minus {
    width: 8px;
    height: 2px;
    background: #ffffff;
    border-radius: 1px;
  }

  .thought-bubble-wrap {
    flex: 1;
    margin-left: 12px;
    margin-bottom: 6px;
  }

  .thought-bubble-btn {
    background: #111214;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 6px 12px;
    color: #949ba4;
    font-size: 12px;
    display: flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    max-width: 100%;
    transition: background 0.15s ease;
  }

  .thought-bubble-btn:hover {
    background: #2b2d31;
    color: #f2f3f5;
  }

  .thought-text {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .thought-input {
    background: #111214;
    border: 1px solid #5865f2;
    border-radius: 16px;
    padding: 6px 12px;
    color: #f2f3f5;
    font-size: 12px;
    width: 100%;
    outline: none;
  }

  .user-identity-card {
    background: #111214;
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 10px;
  }

  .name-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .user-display-name {
    font-size: 16px;
    font-weight: 800;
    color: #f2f3f5;
  }

  .identity-emoji {
    font-size: 14px;
  }

  .handle-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 2px;
  }

  .username-tag {
    font-size: 12px;
    color: #949ba4;
  }

  .cs-badge {
    background: rgba(255, 255, 255, 0.08);
    color: #f2f3f5;
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
  }

  .badges-strip {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #111214;
    border-radius: 8px;
    padding: 8px 12px;
    margin-bottom: 10px;
  }

  .strip-badge-btn {
    background: transparent;
    border: none;
    font-size: 18px;
    cursor: pointer;
    transition: transform 0.12s ease;
  }

  .strip-badge-btn:hover {
    transform: scale(1.2);
  }

  .game-collection-card {
    background: #111214;
    border: none;
    width: 100%;
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .game-collection-card:hover {
    background: #18191c;
  }

  .gc-title {
    font-size: 12px;
    font-weight: 700;
    color: #dbdee1;
  }

  .gc-covers-row {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .mini-cover {
    width: 26px;
    height: 26px;
    border-radius: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #2b2d31;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.4);
  }

  .cover-cs {
    background: linear-gradient(135deg, #d97706, #78350f);
  }
  .cover-val {
    background: linear-gradient(135deg, #ef4444, #7f1d1d);
  }
  .cover-cp {
    background: linear-gradient(135deg, #06b6d4, #0e7490);
  }

  .mini-badge-text {
    font-size: 8px;
    font-weight: 900;
    color: #ffffff;
    letter-spacing: -0.2px;
  }

  .cover-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .cover-more-shield {
    background: #1e1f22;
    border: 1.5px solid #b91c1c;
    box-shadow: inset 0 0 4px rgba(220, 38, 38, 0.3);
  }

  .cover-more-shield span {
    font-size: 10px;
    font-weight: 900;
    color: #ef4444;
    letter-spacing: -0.5px;
  }

  .popout-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.06);
    margin: 8px 0;
  }

  .popout-menu-list {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .popout-menu-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    border-radius: 6px;
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
    width: 100%;
    text-align: left;
  }

  .popout-menu-item:hover,
  .popout-menu-item.active-sub {
    background: #35373c;
    color: #ffffff;
  }

  .menu-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .menu-icon {
    font-size: 15px;
  }

  .menu-right-meta {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #949ba4;
  }

  .menu-arrow {
    font-size: 16px;
    color: #949ba4;
  }

  .menu-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.04);
    margin: 4px 0;
  }

  .copied-badge {
    background: #23a55a;
    color: white;
    font-size: 10px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
  }

  /* FLYOUT SUBMENUS (Ancorados à direita do popout) */
  .flyout-submenu {
    position: absolute;
    left: 326px;
    bottom: 0;
    background: #232428;
    border-radius: 12px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.08);
    z-index: 1001;
    animation: flyoutIn 0.15s ease-out;
  }

  @keyframes flyoutIn {
    from {
      opacity: 0;
      transform: translateX(-6px);
    }
    to {
      opacity: 1;
      transform: translateX(0);
    }
  }

  /* Status Flyout (Captura 3) */
  .status-flyout {
    width: 250px;
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .flyout-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    border-radius: 6px;
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    cursor: pointer;
    transition: background 0.12s ease;
    width: 100%;
    text-align: left;
  }

  .flyout-item:hover,
  .flyout-item.active {
    background: #35373c;
    color: white;
  }

  .status-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-right: 10px;
    flex-shrink: 0;
  }

  .status-dot.online {
    background: #23a55a;
  }
  .status-dot.idle {
    background: #f0b232;
  }
  .status-dot.dnd {
    background: #f23f43;
  }
  .status-dot.offline {
    background: #80848e;
  }

  .flyout-main-col {
    display: flex;
    flex-direction: column;
    flex: 1;
  }

  .flyout-top-row {
    display: flex;
    align-items: center;
  }

  .flyout-subtext {
    font-size: 11px;
    color: #949ba4;
    margin-left: 20px;
    margin-top: 2px;
  }

  .flyout-arrow {
    font-size: 16px;
    color: #949ba4;
  }

  /* Orbs Flyout (Captura 14) */
  .orbs-flyout {
    width: 280px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .orbs-header-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .orbs-big-gem {
    font-size: 28px;
  }

  .orbs-balance-val {
    font-size: 24px;
    font-weight: 900;
    color: #ffffff;
  }

  .challenges-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }

  .challenges-title {
    font-size: 11px;
    font-weight: 800;
    color: #949ba4;
    text-transform: uppercase;
  }

  .multiplier-pill {
    background: rgba(168, 85, 247, 0.2);
    color: #c084fc;
    font-size: 10px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 9999px;
  }

  .challenge-item-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #111214;
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 6px;
    cursor: pointer;
  }

  .challenge-item-card:hover {
    background: #1e1f22;
  }

  .ch-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .ch-icon {
    font-size: 18px;
  }

  .ch-texts {
    display: flex;
    flex-direction: column;
  }

  .ch-name {
    font-size: 13px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .ch-reward {
    font-size: 11px;
    color: #949ba4;
  }

  .ch-arrow {
    font-size: 16px;
    color: #949ba4;
  }

  .orbs-actions-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-top: 4px;
  }

  .orbs-nav-btn {
    background: #111214;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 8px 12px;
    color: #f2f3f5;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.12s ease;
  }

  .orbs-nav-btn:hover {
    background: #2b2d31;
  }

  .orbs-footer-info {
    font-size: 11px;
    color: #949ba4;
    text-align: center;
    margin-top: 4px;
  }

  .orbs-footer-info a {
    color: #00a8fc;
    text-decoration: none;
  }

  /* Switch Accounts Flyout (Captura 15) */
  .switch-accounts-flyout {
    width: 220px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .account-item-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #111214;
    padding: 8px 10px;
    border-radius: 6px;
  }

  .acc-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .acc-avatar {
    width: 24px;
    height: 24px;
    border-radius: 50%;
  }

  .acc-username {
    font-size: 13px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .acc-check {
    color: #5865f2;
    font-weight: 800;
  }

  .manage-accounts-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 12px;
    font-weight: 500;
    padding: 6px;
    border-radius: 4px;
    cursor: pointer;
    text-align: left;
  }

  .manage-accounts-btn:hover {
    background: #35373c;
    color: white;
  }
</style>
