<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let searchQuery = $state('');
  let copied = $state(false);
  let invitedMap = $state<Record<string, boolean>>({});

  const serverMembers = [
    { id: 'm1', name: 'Nunes', tag: 'dev_nunes', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=nunes' },
    { id: 'm2', name: 'DEPAX', tag: 'iae_depax', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=depax' },
    { id: 'm3', name: 'EoBrad', tag: 'cobrad6823', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=eobrad' },
    { id: 'm4', name: 'Anderson Silva', tag: 'anderson85ps', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=anderson' },
    { id: 'm5', name: 'monza', tag: 'monza#4138', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=monza' },
  ];

  const externalFriends = [
    { id: 'e1', name: 'TEUZIN77', tag: 'teuzra', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=teuzin' },
    { id: 'e2', name: '-SLOW-', tag: 'br_slow', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=slow' },
    { id: 'e3', name: 'ziuzada', tag: 'ziuzada', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=ziu' },
    { id: 'e4', name: '✝ Cts ✝', tag: 'ctsziik', avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=cts' },
  ];

  let filteredServerMembers = $derived(
    serverMembers.filter((m) =>
      m.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      m.tag.toLowerCase().includes(searchQuery.toLowerCase())
    )
  );

  let filteredExternalFriends = $derived(
    externalFriends.filter((m) =>
      m.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      m.tag.toLowerCase().includes(searchQuery.toLowerCase())
    )
  );

  let targetChannel = $derived(
    appState.activeServer?.channels.find((c) => c.id === appState.inviteTargetChannelId) ||
    appState.activeChannel
  );

  function handleInvite(id: string) {
    invitedMap[id] = true;
    setTimeout(() => {
      // mantém como convidado
    }, 100);
  }

  function handleCopyLink() {
    const link = 'https://loqui.gg/hkFhjvUZQ';
    navigator.clipboard?.writeText(link);
    copied = true;
    setTimeout(() => {
      copied = false;
    }, 2500);
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeInviteModal()} />

{#if appState.isInviteModalOpen}
  <!-- Backdrop -->
  <div
    class="invite-backdrop"
    onclick={() => appState.closeInviteModal()}
    role="presentation"
  ></div>

  <!-- Modal de Convite (Conforme Imagem 5) -->
  <div class="invite-modal" role="dialog" aria-modal="true" aria-label="Convidar amigos">
    <!-- Cabeçalho -->
    <header class="invite-header">
      <div class="invite-title-col">
        <h2 class="invite-server-title">
          Invite friends to {appState.activeServer?.name || '🔥 INIMIGOS DO CS 2 🔥'}
        </h2>
        <span class="invite-landing-sub">
          Recipients will land in {targetChannel?.type === 'voice' ? '🔊' : '#'} {targetChannel?.name || 'Jogos'}
        </span>
      </div>
      <button
        type="button"
        class="close-btn"
        onclick={() => appState.closeInviteModal()}
        title="Fechar"
      >
        ✕
      </button>
    </header>

    <!-- Campo de Busca -->
    <div class="invite-search-box">
      <div class="search-input-wrap">
        <svg class="search-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
        <input
          type="text"
          placeholder="Search for friends"
          bind:value={searchQuery}
          class="invite-search-input"
        />
      </div>
    </div>

    <!-- Lista de Amigos com Rolagem -->
    <div class="friends-list-scroll">
      <!-- Seção: Server Members -->
      {#if filteredServerMembers.length > 0}
        <div class="friends-group-title">
          <span>Server Members</span>
          <span class="group-arrow">▾</span>
        </div>
        <div class="members-group-list">
          {#each filteredServerMembers as member (member.id)}
            <div class="member-invite-row">
              <div class="member-info-col">
                <img src={member.avatar} alt={member.name} class="member-avatar" />
                <div class="member-names">
                  <span class="member-display-name">{member.name}</span>
                  <span class="member-tag">{member.tag}</span>
                </div>
              </div>
              <button
                type="button"
                class="invite-action-btn"
                class:invited={invitedMap[member.id]}
                onclick={() => handleInvite(member.id)}
              >
                {invitedMap[member.id] ? 'Invited' : 'Invite'}
              </button>
            </div>
          {/each}
        </div>
      {/if}

      <!-- Seção: Invite to Server -->
      {#if filteredExternalFriends.length > 0}
        <div class="friends-group-title external-group">
          <span>Invite to Server</span>
          <span class="group-arrow">▾</span>
        </div>
        <div class="members-group-list">
          {#each filteredExternalFriends as friend (friend.id)}
            <div class="member-invite-row">
              <div class="member-info-col">
                <img src={friend.avatar} alt={friend.name} class="member-avatar" />
                <div class="member-names">
                  <span class="member-display-name">{friend.name}</span>
                  <span class="member-tag">{friend.tag}</span>
                </div>
              </div>
              <button
                type="button"
                class="invite-action-btn"
                class:invited={invitedMap[friend.id]}
                onclick={() => handleInvite(friend.id)}
              >
                {invitedMap[friend.id] ? 'Invited' : 'Invite'}
              </button>
            </div>
          {/each}
        </div>
      {/if}
    </div>

    <!-- Rodapé: Link de Convite -->
    <footer class="invite-footer">
      <span class="footer-label">Or, send a server invite link to a friend</span>
      <div class="invite-link-row">
        <input
          type="text"
          readonly
          value="https://loqui.gg/hkFhjvUZQ"
          class="link-readonly-input"
        />
        <button
          type="button"
          class="copy-link-btn"
          class:copied
          onclick={handleCopyLink}
        >
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
      <p class="invite-expire-hint">
        Your invite link expires in 30 days.
        <button type="button" class="edit-link-btn" onclick={() => alert('Configurações de validade de convite')}>
          Edit invite link.
        </button>
      </p>
    </footer>
  </div>
{/if}

<style>
  .invite-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.7);
    z-index: 1070;
    backdrop-filter: blur(4px);
  }

  .invite-modal {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 440px;
    max-width: 92vw;
    background: #313338;
    border-radius: 6px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
    z-index: 1080;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    animation: modalPop 0.16s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes modalPop {
    from {
      opacity: 0;
      transform: translate(-50%, -46%) scale(0.96);
    }
    to {
      opacity: 1;
      transform: translate(-50%, -50%) scale(1);
    }
  }

  .invite-header {
    padding: 18px 20px 12px;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
  }

  .invite-title-col {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .invite-server-title {
    font-size: 15px;
    font-weight: 800;
    color: #f2f3f5;
    margin: 0;
  }

  .invite-landing-sub {
    font-size: 12px;
    color: #949ba4;
  }

  .close-btn {
    background: transparent;
    border: none;
    color: #b5bac1;
    font-size: 16px;
    cursor: pointer;
    padding: 4px;
    border-radius: 4px;
    transition: color 0.15s;
  }

  .close-btn:hover {
    color: #ffffff;
  }

  .invite-search-box {
    padding: 0 20px 12px;
  }

  .search-input-wrap {
    position: relative;
    display: flex;
    align-items: center;
  }

  .search-icon {
    position: absolute;
    left: 10px;
    color: #949ba4;
    pointer-events: none;
  }

  .invite-search-input {
    width: 100%;
    background: #1e1f22;
    border: 1px solid rgba(0, 0, 0, 0.3);
    border-radius: 4px;
    padding: 8px 12px 8px 34px;
    font-size: 13px;
    color: #dbdee1;
    outline: none;
  }

  .invite-search-input:focus {
    border-color: #5865f2;
  }

  .friends-list-scroll {
    max-height: 280px;
    overflow-y: auto;
    padding: 0 14px 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .friends-list-scroll::-webkit-scrollbar {
    width: 6px;
  }

  .friends-list-scroll::-webkit-scrollbar-thumb {
    background: #1a1b1e;
    border-radius: 3px;
  }

  .friends-group-title {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    color: #949ba4;
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 0 6px;
  }

  .group-arrow {
    font-size: 10px;
  }

  .members-group-list {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .member-invite-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 8px;
    border-radius: 4px;
    transition: background 0.15s;
  }

  .member-invite-row:hover {
    background: rgba(255, 255, 255, 0.04);
  }

  .member-info-col {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .member-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: #1e1f22;
  }

  .member-names {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .member-display-name {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .member-tag {
    font-size: 11px;
    color: #949ba4;
  }

  .invite-action-btn {
    background: transparent;
    border: 1px solid #4e5058;
    color: #ffffff;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 14px;
    border-radius: 3px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .invite-action-btn:hover {
    border-color: #5865f2;
    background: #5865f2;
  }

  .invite-action-btn.invited {
    border-color: #248046;
    background: #248046;
    color: #ffffff;
  }

  /* Rodapé */
  .invite-footer {
    background: #2b2d31;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .footer-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    color: #b5bac1;
  }

  .invite-link-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .link-readonly-input {
    flex: 1;
    background: #1e1f22;
    border: 1px solid rgba(0, 0, 0, 0.3);
    border-radius: 4px;
    padding: 8px 12px;
    color: #dbdee1;
    font-size: 13px;
    outline: none;
  }

  .copy-link-btn {
    background: #5865f2;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s;
    min-width: 72px;
  }

  .copy-link-btn:hover {
    background: #4752c4;
  }

  .copy-link-btn.copied {
    background: #248046;
  }

  .invite-expire-hint {
    font-size: 11px;
    color: #949ba4;
    margin: 2px 0 0;
  }

  .edit-link-btn {
    background: none;
    border: none;
    color: #00a8fc;
    font-size: 11px;
    cursor: pointer;
    padding: 0;
    text-decoration: underline;
  }
</style>
