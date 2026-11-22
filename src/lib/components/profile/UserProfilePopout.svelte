<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { UserStatus } from '../../domain/models/user';

  let copiedToast = $state(false);
  let customThought = $state(appState.currentUser.customStatus || '');
  let isEditingThought = $state(false);

  function handleCopyUserId() {
    navigator.clipboard?.writeText(appState.currentUser.id || 'usr_loqui');
    copiedToast = true;
    setTimeout(() => {
      copiedToast = false;
    }, 2200);
  }

  function handleSaveThought() {
    appState.updateProfile({ customStatus: customThought.trim() });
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
        return 'Ausente';
      case 'dnd':
        return 'Ocupado';
      case 'invisible':
      case 'offline':
      default:
        return 'Invisível';
    }
  }
</script>

{#if appState.isUserPopoutOpen}
  <div
    class="popout-backdrop"
    onclick={() => appState.toggleUserPopout(false)}
    role="presentation"
  ></div>

  <div class="user-profile-popout" role="dialog" aria-label="Menu do Usuário">
    <div
      class="popout-banner"
      style="background-color: {appState.currentUser.bannerColor || '#150d38'};"
    ></div>

    <div class="popout-body">
      <div class="avatar-and-thought-row">
        <div class="popout-avatar-wrap">
          <img src={appState.currentUser.avatarUrl} alt="Avatar" class="popout-avatar-img" />
          <div class="popout-status-badge {appState.currentUser.status}"></div>
        </div>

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
              onclick={() => {
                customThought = appState.currentUser.customStatus || '';
                isEditingThought = true;
              }}
              title="Definir status"
            >
              <span class="plus-icon">+</span>
              <span class="thought-text">
                {appState.currentUser.customStatus || 'Definir status'}
              </span>
            </button>
          {/if}
        </div>
      </div>

      <div class="user-identity-card">
        <span class="user-display-name">{appState.currentUser.displayName}</span>
        <span class="username-tag">@{appState.currentUser.username}</span>
      </div>

      <div class="popout-divider"></div>

      <div class="popout-menu-list">
        <button class="popout-menu-item" onclick={() => appState.openProfileEditor()}>
          <span class="menu-label">Editar Perfil</span>
        </button>

        <button
          class="popout-menu-item"
          onclick={() => {
            appState.toggleUserPopout(false);
            appState.openSettings('account');
          }}
        >
          <span class="menu-label">Configurações</span>
        </button>

        <button
          class="popout-menu-item"
          onclick={() => {
            appState.toggleUserPopout(false);
            appState.selectHome('quests');
          }}
        >
          <span class="menu-label">Conquistas</span>
        </button>

        <button
          class="popout-menu-item has-submenu"
          class:active-sub={appState.userPopoutSubmenu === 'status'}
          onclick={() =>
            appState.setUserPopoutSubmenu(
              appState.userPopoutSubmenu === 'status' ? 'none' : 'status',
            )}
        >
          <div class="menu-left">
            <span class="status-dot {appState.currentUser.status}"></span>
            <span class="menu-label">{getStatusLabel(appState.currentUser.status)}</span>
          </div>
          <span class="menu-arrow">›</span>
        </button>

        <div class="menu-divider"></div>

        <button class="popout-menu-item" onclick={handleCopyUserId}>
          <span class="menu-label">Copiar ID do Usuário</span>
          {#if copiedToast}
            <span class="copied-badge">Copiado</span>
          {/if}
        </button>
      </div>
    </div>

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
          <span class="flyout-label">Ausente</span>
        </button>

        <button
          class="flyout-item"
          class:active={appState.currentUser.status === 'dnd'}
          onclick={() => handleSelectStatus('dnd')}
        >
          <span class="status-dot dnd"></span>
          <span class="flyout-label">Ocupado</span>
        </button>

        <button
          class="flyout-item"
          class:active={appState.currentUser.status === 'offline'}
          onclick={() => handleSelectStatus('offline')}
        >
          <span class="status-dot offline"></span>
          <span class="flyout-label">Invisível</span>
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
    bottom: 66px;
    left: 12px;
    width: 260px;
    background: #0d0a21;
    border-radius: 14px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.72);
    border: 1px solid rgba(172, 145, 255, 0.22);
    z-index: 1500;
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
    height: 54px;
    border-top-left-radius: 14px;
    border-top-right-radius: 14px;
  }

  .popout-body {
    padding: 0 14px 14px;
    position: relative;
  }

  .avatar-and-thought-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: -28px;
    margin-bottom: 10px;
  }

  .popout-avatar-wrap {
    position: relative;
    width: 56px;
    height: 56px;
    border-radius: 50%;
    border: 3px solid #0d0a21;
    background: #080023;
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
    width: 14px;
    height: 14px;
    border-radius: 50%;
    border: 2.5px solid #0d0a21;
  }

  .popout-status-badge.online,
  .status-dot.online {
    background: #ddff6f;
  }
  .popout-status-badge.idle,
  .status-dot.idle {
    background: #f59e0b;
  }
  .popout-status-badge.dnd,
  .status-dot.dnd {
    background: #ef4444;
  }
  .popout-status-badge.offline,
  .status-dot.offline {
    background: #71717a;
  }

  .thought-bubble-wrap {
    flex: 1;
    margin-left: 10px;
    margin-bottom: 4px;
  }

  .thought-bubble-btn {
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 999px;
    padding: 5px 11px;
    color: #babcd8;
    font-size: 11.5px;
    display: flex;
    align-items: center;
    gap: 5px;
    cursor: pointer;
    max-width: 100%;
    transition: all 0.15s ease;
  }

  .thought-bubble-btn:hover {
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
  }

  .thought-text {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .thought-input {
    background: #080023;
    border: 1px solid #ac91ff;
    border-radius: 999px;
    padding: 5px 11px;
    color: #ededed;
    font-size: 11.5px;
    width: 100%;
    outline: none;
  }

  .user-identity-card {
    background: #080023;
    border: 1px solid rgba(172, 145, 255, 0.14);
    border-radius: 10px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .user-display-name {
    font-size: 15px;
    font-weight: 700;
    color: #ededed;
  }

  .username-tag {
    font-family: 'Inconsolata', monospace;
    font-size: 12px;
    color: #9999a7;
  }

  .popout-divider {
    height: 1px;
    background: rgba(172, 145, 255, 0.12);
    margin: 10px 0 8px;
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
    border-radius: 8px;
    background: transparent;
    border: none;
    color: #babcd8;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
    width: 100%;
    text-align: left;
  }

  .popout-menu-item:hover,
  .popout-menu-item.active-sub {
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
  }

  .menu-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .menu-arrow {
    font-size: 15px;
    color: #9999a7;
  }

  .menu-divider {
    height: 1px;
    background: rgba(172, 145, 255, 0.1);
    margin: 4px 0;
  }

  .copied-badge {
    background: rgba(221, 255, 111, 0.16);
    color: #ddff6f;
    font-size: 10px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .flyout-submenu {
    position: absolute;
    left: 268px;
    bottom: 0;
    background: #0d0a21;
    border-radius: 12px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.72);
    border: 1px solid rgba(172, 145, 255, 0.22);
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

  .status-flyout {
    width: 180px;
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .flyout-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 7px;
    background: transparent;
    border: none;
    color: #babcd8;
    font-size: 13px;
    cursor: pointer;
    transition: background 0.12s ease;
    width: 100%;
    text-align: left;
  }

  .flyout-item:hover,
  .flyout-item.active {
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
  }

  .status-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }
</style>
