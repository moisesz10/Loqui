<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { User } from '../../domain/models/user';

  const humanMembers = $derived(appState.activeServer?.members || []);
  let selectedMember = $state<User | null>(null);
  let actionFeedback = $state('');
  let isSendingRequest = $state(false);

  function openMemberCard(member: User) {
    selectedMember = member;
    actionFeedback = '';
  }

  function closeMemberCard() {
    selectedMember = null;
    actionFeedback = '';
  }

  function handleStartDm(member: User) {
    appState.openDirectMessage({
      id: member.id,
      name: member.displayName || member.username,
      username: member.username,
      avatar: member.avatarUrl || '/loqui-logo.svg',
      status: member.status === 'offline' ? 'offline' : member.status === 'idle' ? 'idle' : 'online',
      activity: member.customStatus || 'No Loqui',
    });
    closeMemberCard();
  }

  async function handleAddFriend(member: User) {
    if (isSendingRequest) return;
    isSendingRequest = true;
    actionFeedback = '';
    try {
      const { status } = await appState.addFriend(member.username);
      actionFeedback =
        status === 'accepted'
          ? 'Vocês agora são amigos!'
          : `Solicitação enviada para @${member.username}!`;
    } catch (err) {
      actionFeedback = err instanceof Error ? err.message : 'Não foi possível adicionar amigo.';
    } finally {
      isSendingRequest = false;
    }
  }

  let isAlreadyFriend = $derived(
    Boolean(selectedMember && appState.friends.some((f) => f.id === selectedMember?.id)),
  );
</script>

<aside class="member-list" aria-label="Membros do Servidor">
  <span class="member-category">Membros — {humanMembers.length}</span>
  <div class="member-scroll">
    {#each humanMembers as member (member.id)}
      <button
        type="button"
        class="member-row"
        onclick={() => openMemberCard(member)}
        aria-label="Ver perfil de {member.displayName}"
      >
        <div class="avatar-wrapper">
          <img src={member.avatarUrl || '/loqui-logo.svg'} alt={member.displayName} class="member-avatar" />
          <span
            class="status-indicator"
            class:online={member.status === 'online'}
            class:idle={member.status === 'idle'}
          ></span>
        </div>
        <div class="member-info">
          <div class="name-line">
            <span class="member-name">{member.displayName}</span>
          </div>
          <span class="member-sub">
            {#if member.isSpeaking}
              <span class="speaking-tag">falando...</span>
            {:else if member.id === appState.currentUser.id}
              <span class="you-tag">você</span>
            {:else}
              <span class="handle-tag">@{member.username}</span>
            {/if}
          </span>
        </div>
      </button>
    {/each}
  </div>
</aside>

{#if selectedMember}
  <div
    class="member-modal-backdrop"
    onclick={closeMemberCard}
    onkeydown={(e) => e.key === 'Escape' && closeMemberCard()}
    role="button"
    tabindex="0"
    aria-label="Fechar perfil do membro"
  >
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="member-profile-card"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-label="Perfil de {selectedMember.displayName}"
      tabindex="-1"
    >
      <div
        class="member-card-banner"
        style="background: {selectedMember.bannerColor || 'linear-gradient(135deg, #3b1d8f 0%, #6833ff 100%)'};"
      >
        <button type="button" class="card-close-btn" onclick={closeMemberCard} aria-label="Fechar">
          ✕
        </button>
      </div>

      <div class="member-card-body">
        <div class="card-avatar-wrap">
          <img
            src={selectedMember.avatarUrl || '/loqui-logo.svg'}
            alt={selectedMember.displayName}
            class="card-avatar-img"
          />
          <span
            class="card-status-dot"
            class:online={selectedMember.status === 'online'}
            class:idle={selectedMember.status === 'idle'}
          ></span>
        </div>

        <h3 class="card-display-name">{selectedMember.displayName}</h3>
        <p class="card-username">@{selectedMember.username}</p>

        {#if selectedMember.customStatus}
          <p class="card-custom-status">{selectedMember.customStatus}</p>
        {/if}

        <div class="card-bio-box">
          <span class="card-bio-label">SOBRE</span>
          <p class="card-bio-text">{selectedMember.bio || 'Membro da comunidade Loqui.'}</p>
        </div>

        {#if actionFeedback}
          <p class="card-feedback">{actionFeedback}</p>
        {/if}

        {#if selectedMember.id !== appState.currentUser.id}
          <div class="card-actions">
            <button
              type="button"
              class="card-btn-primary"
              onclick={() => selectedMember && handleStartDm(selectedMember)}
            >
              💬 Mensagem Direta
            </button>
            {#if !isAlreadyFriend}
              <button
                type="button"
                class="card-btn-secondary"
                disabled={isSendingRequest}
                onclick={() => selectedMember && void handleAddFriend(selectedMember)}
              >
                {isSendingRequest ? 'Enviando...' : '+ Adicionar Amigo'}
              </button>
            {/if}
          </div>
        {:else}
          <div class="card-actions">
            <button
              type="button"
              class="card-btn-secondary"
              onclick={() => {
                closeMemberCard();
                appState.openProfileEditor();
              }}
            >
              Editar Meu Perfil
            </button>
          </div>
        {/if}
      </div>
    </div>
  </div>
{/if}

<style>
  .member-list {
    width: 230px;
    height: 100%;
    background-color: var(--bg-members, #0d0a21);
    display: flex;
    flex-direction: column;
    padding: 16px 10px;
    flex-shrink: 0;
    user-select: none;
    border-left: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
  }

  .member-category {
    font-size: 11px;
    font-weight: 800;
    color: var(--text-muted, #9999a7);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 0 6px 8px 6px;
  }

  .member-scroll {
    display: flex;
    flex-direction: column;
    gap: 4px;
    overflow-y: auto;
  }

  .member-row {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px;
    border-radius: 8px;
    border: none;
    background: transparent;
    text-align: left;
    cursor: pointer;
    transition: background-color 0.15s;
  }

  .member-row:hover {
    background-color: var(--bg-hover, rgba(172, 145, 255, 0.1));
  }

  .avatar-wrapper {
    position: relative;
    width: 32px;
    height: 32px;
    flex-shrink: 0;
  }

  .member-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
    background-color: #130d33;
  }

  .status-indicator {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    border: 2px solid var(--bg-members, #0d0a21);
    background-color: #6b7280;
  }

  .status-indicator.online {
    background-color: #22c55e;
  }

  .status-indicator.idle {
    background-color: #f59e0b;
  }

  .member-info {
    display: flex;
    flex-direction: column;
    min-width: 0;
    flex: 1;
  }

  .name-line {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .member-name {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-primary, #ededed);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .member-sub {
    font-size: 11px;
    color: var(--text-muted, #9999a7);
  }

  .speaking-tag {
    color: #4ade80;
    font-weight: 600;
  }

  .you-tag {
    color: #ac91ff;
  }

  .handle-tag {
    color: #9999a7;
  }

  .member-modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.72);
    backdrop-filter: blur(8px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1600;
    padding: 20px;
  }

  .member-profile-card {
    width: 100%;
    max-width: 360px;
    background: #0d0a21;
    border: 1px solid rgba(172, 145, 255, 0.25);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.75);
  }

  .member-card-banner {
    height: 76px;
    position: relative;
  }

  .card-close-btn {
    position: absolute;
    top: 10px;
    right: 10px;
    width: 28px;
    height: 28px;
    border-radius: 8px;
    border: none;
    background: rgba(8, 0, 35, 0.65);
    color: #ededed;
    cursor: pointer;
  }

  .member-card-body {
    padding: 0 20px 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .card-avatar-wrap {
    position: relative;
    width: 68px;
    height: 68px;
    margin-top: -34px;
  }

  .card-avatar-img {
    width: 68px;
    height: 68px;
    border-radius: 50%;
    object-fit: cover;
    border: 4px solid #0d0a21;
    background: #130d33;
  }

  .card-status-dot {
    position: absolute;
    bottom: 2px;
    right: 2px;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    border: 3px solid #0d0a21;
    background: #6b7280;
  }

  .card-status-dot.online {
    background: #22c55e;
  }

  .card-status-dot.idle {
    background: #f59e0b;
  }

  .card-display-name {
    margin: 4px 0 0;
    font-size: 1.15rem;
    font-weight: 700;
    color: #ededed;
  }

  .card-username {
    margin: 0;
    font-size: 0.84rem;
    color: #ac91ff;
  }

  .card-custom-status {
    margin: 2px 0 0;
    font-size: 0.84rem;
    color: #babcd8;
  }

  .card-bio-box {
    margin-top: 6px;
    padding: 10px 12px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(172, 145, 255, 0.14);
  }

  .card-bio-label {
    display: block;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #9999a7;
    margin-bottom: 4px;
  }

  .card-bio-text {
    margin: 0;
    font-size: 0.84rem;
    color: #ededed;
    line-height: 1.4;
  }

  .card-feedback {
    margin: 2px 0 0;
    font-size: 0.82rem;
    color: #c4b5fd;
  }

  .card-actions {
    display: flex;
    gap: 8px;
    margin-top: 8px;
  }

  .card-btn-primary {
    flex: 1;
    background: #6833ff;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 9px 12px;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
  }

  .card-btn-primary:hover {
    background: #7b4dff;
  }

  .card-btn-secondary {
    flex: 1;
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
    border: 1px solid rgba(172, 145, 255, 0.25);
    border-radius: 10px;
    padding: 9px 12px;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
  }

  .card-btn-secondary:hover:not(:disabled) {
    background: rgba(172, 145, 255, 0.24);
  }
</style>
