<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';
  import { dmService } from '../../services/dm-service.svelte';

  interface PublicProfileData {
    id: string;
    username: string;
    displayName: string;
    avatarUrl: string;
    status: 'online' | 'idle' | 'dnd' | 'offline';
    customStatus: string;
    bio: string;
    bannerColor: string;
    role: string;
    isAdmin: boolean;
    createdAt?: string | null;
    mutualServersCount: number;
    friendshipStatus: 'none' | 'accepted' | 'outgoing' | 'incoming';
  }

  let profile = $state<PublicProfileData | null>(null);
  let isLoading = $state(false);
  let loadError = $state('');
  let actionFeedback = $state('');
  let isBusy = $state(false);
  let lastLoadedId = '';

  $effect(() => {
    const targetId = appState.viewingProfileUserId;
    if (!targetId) {
      profile = null;
      loadError = '';
      actionFeedback = '';
      lastLoadedId = '';
      return;
    }
    if (targetId === lastLoadedId) return;
    lastLoadedId = targetId;
    isLoading = true;
    loadError = '';
    actionFeedback = '';

    void apiClient
      .getPublicUserProfile(targetId)
      .then((data) => {
        if (appState.viewingProfileUserId !== targetId) return;
        profile = {
          ...data,
          avatarUrl: apiClient.resolveMediaUrl(data.avatarUrl) || '/loqui-logo.svg',
        };
      })
      .catch((err) => {
        if (appState.viewingProfileUserId !== targetId) return;
        loadError = err instanceof Error ? err.message : 'Não foi possível carregar o perfil.';
      })
      .finally(() => {
        if (appState.viewingProfileUserId === targetId) {
          isLoading = false;
        }
      });
  });

  function closeModal() {
    appState.closePublicProfile();
  }

  function formatMemberSince(iso?: string | null): string {
    if (!iso) return 'Recente';
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return 'Recente';
    return new Intl.DateTimeFormat('pt-BR', { month: 'short', year: 'numeric' }).format(d);
  }

  function statusLabel(status: string): string {
    if (status === 'online') return 'Online';
    if (status === 'idle') return 'Ausente';
    if (status === 'dnd') return 'Ocupado';
    return 'Offline';
  }

  function handleStartDm() {
    if (!profile) return;
    appState.openDirectMessage({
      id: profile.id,
      name: profile.displayName || profile.username,
      username: profile.username,
      avatar: profile.avatarUrl || '/loqui-logo.svg',
      status: profile.status === 'offline' ? 'offline' : profile.status === 'idle' ? 'idle' : 'online',
      activity: profile.customStatus || 'No Loqui',
    });
    closeModal();
  }

  async function handleFriendAction() {
    if (!profile || isBusy) return;
    isBusy = true;
    actionFeedback = '';
    try {
      if (profile.friendshipStatus === 'incoming') {
        await appState.acceptFriendRequest(profile.id);
        profile = { ...profile, friendshipStatus: 'accepted' };
        actionFeedback = 'Vocês agora são amigos!';
      } else {
        const res = await appState.addFriend(profile.username);
        profile = { ...profile, friendshipStatus: res.status === 'accepted' ? 'accepted' : 'outgoing' };
        actionFeedback =
          res.status === 'accepted'
            ? 'Vocês agora são amigos!'
            : `Solicitação enviada para @${profile.username}!`;
      }
    } catch (err) {
      actionFeedback = err instanceof Error ? err.message : 'Erro ao atualizar amizade.';
    } finally {
      isBusy = false;
    }
  }

  async function handleBlockUser() {
    if (!profile || isBusy) return;
    isBusy = true;
    try {
      await dmService.blockUser(profile.id);
      actionFeedback = `@${profile.username} foi bloqueado.`;
    } catch (err) {
      actionFeedback = err instanceof Error ? err.message : 'Não foi possível bloquear.';
    } finally {
      isBusy = false;
    }
  }
</script>

<svelte:window onkeydown={(e) => appState.viewingProfileUserId && e.key === 'Escape' && closeModal()} />

{#if appState.viewingProfileUserId}
  <div class="pub-backdrop" role="presentation" onclick={closeModal}>
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="pub-card"
      role="dialog"
      aria-modal="true"
      aria-labelledby="pub-profile-title"
      tabindex="-1"
      onclick={(e) => e.stopPropagation()}
    >
      {#if isLoading}
        <div class="pub-loading">
          <span class="loqui-spinner" aria-hidden="true"></span>
          <span>Carregando perfil...</span>
        </div>
      {:else if loadError || !profile}
        <div class="pub-loading">
          <p>{loadError || 'Perfil não encontrado.'}</p>
          <button type="button" class="pub-btn-secondary" onclick={closeModal}>Fechar</button>
        </div>
      {:else}
        <div
          class="pub-banner"
          style="background: {profile.bannerColor || 'linear-gradient(135deg, #3b1d8f 0%, #6833ff 100%)'};"
        >
          <button type="button" class="pub-close-btn" aria-label="Fechar perfil" onclick={closeModal}>
            ✕
          </button>
        </div>

        <div class="pub-body">
          <div class="pub-avatar-wrap">
            <img src={profile.avatarUrl || '/loqui-logo.svg'} alt={profile.displayName} class="pub-avatar" />
            <span class="pub-status-dot {profile.status}" title={statusLabel(profile.status)}></span>
          </div>

          <div class="pub-identity">
            <div class="pub-name-row">
              <h3 id="pub-profile-title" class="pub-display-name">{profile.displayName}</h3>
              {#if profile.isAdmin}
                <span class="pub-role-badge">Equipe Loqui</span>
              {/if}
            </div>
            <p class="pub-username">@{profile.username} • {statusLabel(profile.status)}</p>
          </div>

          {#if profile.customStatus}
            <div class="pub-status-pill">{profile.customStatus}</div>
          {/if}

          <div class="pub-section-box">
            <span class="pub-label">SOBRE MIM</span>
            <p class="pub-bio">{profile.bio || 'Membro da comunidade Loqui.'}</p>
          </div>

          <div class="pub-stats-grid">
            <div class="pub-stat">
              <span class="pub-label">MEMBRO DESDE</span>
              <span class="pub-stat-val tabular-nums">{formatMemberSince(profile.createdAt)}</span>
            </div>
            <div class="pub-stat">
              <span class="pub-label">SERVIDORES EM COMUM</span>
              <span class="pub-stat-val tabular-nums">{profile.mutualServersCount}</span>
            </div>
          </div>

          {#if actionFeedback}
            <p class="pub-feedback" role="status">{actionFeedback}</p>
          {/if}

          <div class="pub-actions">
            {#if profile.id === appState.currentUser.id}
              <button
                type="button"
                class="pub-btn-primary"
                onclick={() => {
                  closeModal();
                  appState.openProfileEditor();
                }}
              >
                Editar Meu Perfil
              </button>
            {:else}
              <button type="button" class="pub-btn-primary" onclick={handleStartDm}>
                Mensagem Direta
              </button>
              {#if profile.friendshipStatus === 'none'}
                <button type="button" class="pub-btn-secondary" disabled={isBusy} onclick={() => void handleFriendAction()}>
                  + Adicionar Amigo
                </button>
              {:else if profile.friendshipStatus === 'incoming'}
                <button type="button" class="pub-btn-secondary" disabled={isBusy} onclick={() => void handleFriendAction()}>
                  Aceitar Amizade
                </button>
              {:else if profile.friendshipStatus === 'outgoing'}
                <button type="button" class="pub-btn-secondary" disabled>Solicitação enviada</button>
              {:else}
                <span class="pub-friend-pill">✓ Amigos</span>
              {/if}
              <button type="button" class="pub-btn-danger" disabled={isBusy} onclick={() => void handleBlockUser()}>
                Bloquear
              </button>
            {/if}
          </div>
        </div>
      {/if}
    </div>
  </div>
{/if}

<style>
  .pub-backdrop {
    position: fixed;
    inset: 0;
    z-index: 2500;
    background: rgba(5, 0, 22, 0.76);
    backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }

  .pub-card {
    width: 100%;
    max-width: 400px;
    background: var(--loqui-bg-surface, #0f0a2b);
    border: 1px solid var(--loqui-border-medium, rgba(172, 145, 255, 0.28));
    border-radius: 18px;
    overflow: hidden;
    box-shadow: var(--loqui-shadow-card);
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .pub-loading {
    padding: 36px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: var(--loqui-text-secondary, #c5c7e3);
    font-size: 0.9rem;
  }

  .pub-banner {
    height: 92px;
    position: relative;
  }

  .pub-close-btn {
    position: absolute;
    top: 10px;
    right: 10px;
    width: 30px;
    height: 30px;
    border-radius: 50%;
    border: none;
    background: rgba(8, 0, 35, 0.65);
    color: #ffffff;
    cursor: pointer;
  }

  .pub-body {
    padding: 0 20px 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .pub-avatar-wrap {
    margin-top: -40px;
    width: 80px;
    height: 80px;
    position: relative;
  }

  .pub-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
    border: 4px solid var(--loqui-bg-surface, #0f0a2b);
    background: #1a1142;
  }

  .pub-status-dot {
    position: absolute;
    bottom: 4px;
    right: 4px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    border: 3px solid var(--loqui-bg-surface, #0f0a2b);
    background: #6b7280;
  }

  .pub-status-dot.online {
    background: #4ade80;
  }
  .pub-status-dot.idle {
    background: #facc15;
  }
  .pub-status-dot.dnd {
    background: #f87171;
  }

  .pub-name-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .pub-display-name {
    margin: 0;
    font-size: 1.15rem;
    font-weight: 700;
  }

  .pub-role-badge {
    font-size: 0.68rem;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(108, 70, 232, 0.28);
    color: #d6c8ff;
    border: 1px solid rgba(172, 145, 255, 0.35);
  }

  .pub-username {
    margin: 2px 0 0;
    font-size: 0.82rem;
    color: var(--loqui-text-muted, #a5a3c2);
  }

  .pub-status-pill {
    padding: 8px 12px;
    border-radius: 10px;
    background: rgba(172, 145, 255, 0.08);
    border: 1px solid rgba(172, 145, 255, 0.16);
    font-size: 0.84rem;
    color: var(--loqui-text-secondary, #c5c7e3);
  }

  .pub-section-box {
    padding: 10px 12px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.14));
  }

  .pub-label {
    display: block;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: var(--loqui-text-muted, #a5a3c2);
    margin-bottom: 4px;
  }

  .pub-bio {
    margin: 0;
    font-size: 0.86rem;
    line-height: 1.45;
    color: var(--loqui-text-secondary, #c5c7e3);
    white-space: pre-wrap;
    word-break: break-word;
  }

  .pub-stats-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .pub-stat {
    padding: 10px 12px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.14));
  }

  .pub-stat-val {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .pub-feedback {
    margin: 0;
    font-size: 0.8rem;
    color: var(--loqui-lime, #ddff6f);
  }

  .pub-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 4px;
  }

  .pub-btn-primary,
  .pub-btn-secondary,
  .pub-btn-danger {
    flex: 1;
    min-width: 110px;
    padding: 9px 12px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 700;
    cursor: pointer;
    border: 1px solid transparent;
  }

  .pub-btn-primary {
    background: var(--loqui-grad-cta);
    color: #ffffff;
  }

  .pub-btn-secondary {
    background: rgba(255, 255, 255, 0.06);
    border-color: var(--loqui-border-medium, rgba(172, 145, 255, 0.24));
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .pub-btn-danger {
    background: var(--loqui-danger-bg);
    border-color: var(--loqui-danger-border);
    color: #fecaca;
  }

  .pub-friend-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 9px 12px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 700;
    background: var(--loqui-success-bg);
    border: 1px solid var(--loqui-success-border);
    color: var(--loqui-lime, #ddff6f);
  }
</style>
