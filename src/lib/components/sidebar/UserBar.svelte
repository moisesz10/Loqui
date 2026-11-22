<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import ZipGem from '../common/ZipGem.svelte';
</script>

<footer class="user-bar" aria-label="Controles do Usuário">
  <button
    class="user-info-btn"
    onclick={() => appState.toggleUserPopout()}
    title="Abrir Perfil e Opções"
  >
    <div class="avatar-container" class:speaking={appState.currentUser.isSpeaking}>
      <img src={appState.currentUser.avatarUrl} alt="Avatar" class="avatar-img" />
      <span
        class="status-badge"
        class:online={appState.currentUser.status === 'online'}
        class:idle={appState.currentUser.status === 'idle'}
        class:dnd={appState.currentUser.status === 'dnd'}
        class:offline={appState.currentUser.status === 'offline' ||
          appState.currentUser.status === 'invisible'}
      ></span>
    </div>
    <div class="user-names">
      <div class="display-name-row">
        <span class="display-name">{appState.currentUser.displayName}</span>
        <span class="status-indicator-tag">🌙</span>
      </div>
      <span class="username">{appState.currentUser.username}</span>
    </div>
  </button>

  <!-- Zip Quick Vault Pill (Identidade Exclusiva Loqui) -->
  <button
    type="button"
    class="zip-quick-pill"
    onclick={() => {
      appState.toggleUserPopout(true);
      appState.setUserPopoutSubmenu('zip');
    }}
    title="Cofre de Zip (Moeda do Loqui)"
  >
    <ZipGem size={14} glow={true} />
    <span class="zip-amount">{appState.currentUser.zip ?? 0}</span>
  </button>

  <div class="controls">
    <!-- Botão Microfone / Mute -->
    <button
      class="icon-button"
      class:active-red={appState.currentUser.isMuted}
      onclick={() => appState.toggleMute()}
      aria-label={appState.currentUser.isMuted ? 'Desmutar Microfone' : 'Mutar Microfone'}
      title={appState.currentUser.isMuted ? 'Desmutar Microfone' : 'Mutar Microfone'}
    >
      {#if appState.currentUser.isMuted}
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <line x1="2" y1="2" x2="22" y2="22" />
          <path d="M18.89 13.23A7.12 7.12 0 0 0 19 12v-2" />
          <path d="M5 10v2a7 7 0 0 0 12 5" />
          <line x1="12" y1="19" x2="12" y2="22" />
          <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V5a3 3 0 0 0-5.94-.6" />
        </svg>
      {:else}
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
          <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
          <line x1="12" y1="19" x2="12" y2="22" />
        </svg>
      {/if}
    </button>

    <!-- Botão Fone / Deafen -->
    <button
      class="icon-button"
      class:active-red={appState.currentUser.isDeafened}
      onclick={() => appState.toggleDeafen()}
      aria-label={appState.currentUser.isDeafened ? 'Desativar Áudio' : 'Ensurdecer'}
      title={appState.currentUser.isDeafened ? 'Desativar Áudio' : 'Ensurdecer'}
    >
      {#if appState.currentUser.isDeafened}
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <line x1="2" y1="2" x2="22" y2="22" />
          <path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 15-6.7" />
          <path d="M21 15.34V12a9 9 0 0 0-9-9" />
          <path d="M16 16v3a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2h-3" />
        </svg>
      {:else}
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path d="M3 18v-6a9 9 0 0 1 18 0v6" />
          <path
            d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"
          />
        </svg>
      {/if}
    </button>

    <!-- Botão Configurações -->
    <button
      class="icon-button"
      onclick={() => appState.openSettings()}
      aria-label="Configurações de Áudio e Atalhos"
      title="Configurações de Áudio e Atalhos"
    >
      <svg
        width="18"
        height="18"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
      >
        <path
          d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"
        />
        <circle cx="12" cy="12" r="3" />
      </svg>
    </button>
  </div>
</footer>

<style>
  .user-bar {
    height: 56px;
    background: #080023;
    padding: 0 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    flex-shrink: 0;
    transition: background-color 0.2s ease, border-color 0.2s ease;
  }

  .zip-quick-pill {
    display: flex;
    align-items: center;
    gap: 5px;
    background: rgba(142, 111, 255, 0.1);
    border: 1px solid rgba(142, 111, 255, 0.25);
    border-radius: 12px;
    padding: 3px 8px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .zip-quick-pill:hover {
    background: rgba(142, 111, 255, 0.2);
    border-color: #8E6FFF;
    box-shadow: 0 0 10px rgba(142, 111, 255, 0.35);
    transform: scale(1.05);
  }

  .zip-amount {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    color: #8E6FFF;
  }

  .user-info-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    background: transparent;
    border: none;
    padding: 3px 6px;
    margin-left: -4px;
    border-radius: 6px;
    cursor: pointer;
    text-align: left;
    transition: background-color 0.15s ease;
  }

  .user-info-btn:hover {
    background-color: rgba(255, 255, 255, 0.08);
  }

  .avatar-container {
    position: relative;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    transition: box-shadow 0.15s ease;
    flex-shrink: 0;
  }

  .avatar-container.speaking {
    box-shadow: 0 0 0 2px #8E6FFF;
  }

  .avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background-color: #272a30;
    display: block;
    object-fit: cover;
  }

  .status-badge {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 10px;
    height: 10px;
    background-color: #9ca3af;
    border: 2px solid #16181d;
    border-radius: 50%;
  }

  .status-badge.online {
    background-color: #23a55a;
  }

  .status-badge.idle {
    background-color: #f0b232;
  }

  .status-badge.dnd {
    background-color: #f23f43;
  }

  .status-badge.offline {
    background-color: #80848e;
  }

  .user-names {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .display-name-row {
    display: flex;
    align-items: center;
    gap: 4px;
    min-width: 0;
  }

  .status-indicator-tag {
    font-size: 11px;
    line-height: 1;
  }

  .display-name {
    font-size: 13px;
    font-weight: 600;
    color: #f3f4f6;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .username {
    font-size: 11px;
    color: #9ca3af;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .controls {
    display: flex;
    align-items: center;
    gap: 2px;
  }

  .icon-button {
    background: transparent;
    border: none;
    color: #9ca3af;
    cursor: pointer;
    padding: 6px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition:
      background-color 0.15s,
      color 0.15s;
  }

  .icon-button:hover {
    background-color: #272a33;
    color: #ffffff;
  }

  .icon-button.active-red {
    color: #ef4444;
  }

  .icon-button.active-red:hover {
    background-color: rgba(239, 68, 68, 0.15);
  }
</style>
