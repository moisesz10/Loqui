<script lang="ts">
  import { untrack } from 'svelte';
  import { appState } from '../../services/app-state.svelte';

  let server = $derived(appState.activeServer);
  let activeTab = $state<'overview' | 'members' | 'danger'>('overview');
  let nameInput = $state('');
  let initialsInput = $state('');
  let isSaving = $state(false);
  let feedback = $state('');
  let errorMsg = $state('');
  let confirmDelete = $state(false);
  let lastOpenedServerId = '';

  let myMembership = $derived(
    server?.members.find((m) => m.id === appState.currentUser.id),
  );
  let isOwner = $derived(
    Boolean(server && (server.ownerId === appState.currentUser.id || myMembership?.serverRole === 'owner')),
  );
  let canManage = $derived(
    Boolean(isOwner || myMembership?.serverRole === 'moderator' || appState.currentUser.isAdmin),
  );

  $effect(() => {
    const sid = appState.isServerSettingsOpen && server ? server.id : '';
    if (sid && sid !== lastOpenedServerId) {
      untrack(() => {
        if (!server) return;
        nameInput = server.name;
        initialsInput = server.iconInitials;
        activeTab = 'overview';
        feedback = '';
        errorMsg = '';
        confirmDelete = false;
      });
    }
    lastOpenedServerId = sid;
  });

  async function handleSaveOverview(e: Event) {
    e.preventDefault();
    if (!server || !canManage || isSaving) return;
    isSaving = true;
    feedback = '';
    errorMsg = '';
    try {
      await appState.updateServerDetails(server.id, {
        name: nameInput.trim(),
        iconInitials: initialsInput.trim().toUpperCase(),
      });
      feedback = 'Configurações do servidor salvas!';
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Erro ao salvar servidor.';
    } finally {
      isSaving = false;
    }
  }

  async function handleToggleRole(memberId: string, currentRole?: string) {
    if (!server || !isOwner) return;
    errorMsg = '';
    try {
      const nextRole = currentRole === 'moderator' ? 'member' : 'moderator';
      await appState.setServerMemberRole(server.id, memberId, nextRole);
      feedback = nextRole === 'moderator' ? 'Membro promovido a Moderador.' : 'Cargo alterado para Membro.';
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Não foi possível alterar o cargo.';
    }
  }

  async function handleKick(memberId: string, displayName: string) {
    if (!server || !canManage) return;
    errorMsg = '';
    try {
      await appState.kickMemberFromServer(server.id, memberId);
      feedback = `${displayName} foi removido do servidor.`;
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Não foi possível remover o membro.';
    }
  }

  async function handleLeaveOrDelete() {
    if (!server) return;
    errorMsg = '';
    try {
      if (isOwner) {
        await appState.deleteActiveServer(server.id);
      } else {
        await appState.leaveActiveServer(server.id);
      }
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Não foi possível concluir a ação.';
    }
  }
</script>

<svelte:window onkeydown={(e) => appState.isServerSettingsOpen && e.key === 'Escape' && appState.closeServerSettings()} />

{#if appState.isServerSettingsOpen && server}
  <div class="srv-backdrop" role="presentation" onclick={() => appState.closeServerSettings()}>
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="srv-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="srv-settings-title"
      tabindex="-1"
      onclick={(e) => e.stopPropagation()}
    >
      <header class="srv-header">
        <div>
          <h2 id="srv-settings-title">Configurações de {server.name}</h2>
          <p class="srv-sub">Gerencie identidade, membros, cargos e canais do servidor.</p>
        </div>
        <button
          type="button"
          class="srv-close-btn"
          aria-label="Fechar configurações do servidor"
          onclick={() => appState.closeServerSettings()}
        >
          ✕
        </button>
      </header>

      <div class="srv-tabs" role="tablist" aria-label="Seções do servidor">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'overview'}
          class="srv-tab"
          class:active={activeTab === 'overview'}
          onclick={() => (activeTab = 'overview')}
        >
          Visão Geral
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'members'}
          class="srv-tab tabular-nums"
          class:active={activeTab === 'members'}
          onclick={() => (activeTab = 'members')}
        >
          Membros ({server.members.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'danger'}
          class="srv-tab"
          class:active={activeTab === 'danger'}
          onclick={() => (activeTab = 'danger')}
        >
          {isOwner ? 'Excluir Servidor' : 'Sair do Servidor'}
        </button>
      </div>

      {#if errorMsg}
        <div class="srv-alert error" role="alert">{errorMsg}</div>
      {/if}
      {#if feedback}
        <div class="srv-alert success" role="status">{feedback}</div>
      {/if}

      <div class="srv-body">
        {#if activeTab === 'overview'}
          <form class="srv-form" onsubmit={handleSaveOverview}>
            <div class="srv-field">
              <label for="srv-name-in">NOME DO SERVIDOR</label>
              <input
                id="srv-name-in"
                type="text"
                bind:value={nameInput}
                disabled={!canManage}
                minlength="2"
                maxlength="100"
                required
              />
            </div>

            <div class="srv-field">
              <label for="srv-init-in">SIGLA / ÍCONE (ATÉ 4 LETRAS)</label>
              <input
                id="srv-init-in"
                type="text"
                bind:value={initialsInput}
                disabled={!canManage}
                maxlength="4"
              />
            </div>

            <div class="srv-quick-actions">
              <button
                type="button"
                class="srv-btn-secondary"
                onclick={() => {
                  appState.closeServerSettings();
                  appState.openInviteModal();
                }}
              >
                🔗 Gerar Link de Convite
              </button>
              {#if canManage}
                <button
                  type="button"
                  class="srv-btn-secondary"
                  onclick={() => {
                    appState.closeServerSettings();
                    appState.openCreateChannel('text');
                  }}
                >
                  # Novo Canal de Texto
                </button>
                <button
                  type="button"
                  class="srv-btn-secondary"
                  onclick={() => {
                    appState.closeServerSettings();
                    appState.openCreateChannel('voice');
                  }}
                >
                  🔊 Nova Sala de Voz
                </button>
              {/if}
            </div>

            {#if canManage}
              <div class="srv-footer">
                <button type="submit" class="srv-btn-primary" disabled={isSaving}>
                  {isSaving ? 'Salvando...' : 'Salvar Alterações'}
                </button>
              </div>
            {/if}
          </form>
        {:else if activeTab === 'members'}
          <div class="srv-members-list">
            {#each server.members as member (member.id)}
              {@const mRole = member.id === server.ownerId ? 'owner' : member.serverRole || 'member'}
              <div class="srv-member-row">
                <button
                  type="button"
                  class="srv-member-id"
                  onclick={() => {
                    appState.closeServerSettings();
                    appState.openPublicProfile(member.id);
                  }}
                >
                  <img src={member.avatarUrl || '/loqui-logo.svg'} alt={member.displayName} class="srv-member-avatar" />
                  <div>
                    <div class="srv-member-name">
                      {member.displayName}
                      <span class="srv-role-tag {mRole}">
                        {mRole === 'owner' ? 'Dono' : mRole === 'moderator' ? 'Moderador' : 'Membro'}
                      </span>
                    </div>
                    <div class="srv-member-handle">@{member.username}</div>
                  </div>
                </button>

                {#if member.id !== server.ownerId && member.id !== appState.currentUser.id}
                  <div class="srv-member-actions">
                    {#if isOwner}
                      <button
                        type="button"
                        class="srv-btn-mini"
                        onclick={() => void handleToggleRole(member.id, mRole)}
                      >
                        {mRole === 'moderator' ? 'Remover Mod' : 'Tornar Mod'}
                      </button>
                    {/if}
                    {#if isOwner || (canManage && mRole === 'member')}
                      <button
                        type="button"
                        class="srv-btn-mini danger"
                        onclick={() => void handleKick(member.id, member.displayName)}
                      >
                        Expulsar
                      </button>
                    {/if}
                  </div>
                {/if}
              </div>
            {/each}
          </div>
        {:else}
          <div class="srv-danger-box">
            {#if isOwner}
              <h3>Excluir servidor "{server.name}"</h3>
              <p>
                Esta ação apaga permanentemente todos os canais e mensagens deste servidor para todos os membros e não
                pode ser desfeita.
              </p>
              {#if !confirmDelete}
                <button type="button" class="srv-btn-danger" onclick={() => (confirmDelete = true)}>
                  Excluir Servidor
                </button>
              {:else}
                <div class="srv-confirm-row">
                  <button type="button" class="srv-btn-danger" onclick={() => void handleLeaveOrDelete()}>
                    Confirmar Exclusão Permanente
                  </button>
                  <button type="button" class="srv-btn-secondary" onclick={() => (confirmDelete = false)}>
                    Cancelar
                  </button>
                </div>
              {/if}
            {:else}
              <h3>Sair de "{server.name}"</h3>
              <p>Você perderá acesso aos canais deste servidor até receber um novo convite.</p>
              <button type="button" class="srv-btn-danger" onclick={() => void handleLeaveOrDelete()}>
                Sair do Servidor
              </button>
            {/if}
          </div>
        {/if}
      </div>
    </div>
  </div>
{/if}

<style>
  .srv-backdrop {
    position: fixed;
    inset: 0;
    z-index: 2400;
    background: rgba(5, 0, 22, 0.78);
    backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }

  .srv-modal {
    width: 100%;
    max-width: 580px;
    max-height: 84vh;
    background: var(--loqui-bg-surface, #0f0a2b);
    border: 1px solid var(--loqui-border-medium, rgba(172, 145, 255, 0.28));
    border-radius: 18px;
    box-shadow: var(--loqui-shadow-card);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .srv-header {
    padding: 18px 22px 14px;
    border-bottom: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.14));
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
  }

  .srv-header h2 {
    margin: 0;
    font-size: 1.1rem;
    font-weight: 700;
  }

  .srv-sub {
    margin: 4px 0 0;
    font-size: 0.8rem;
    color: var(--loqui-text-muted, #a5a3c2);
  }

  .srv-close-btn {
    border: 1px solid var(--loqui-border-subtle);
    background: rgba(255, 255, 255, 0.04);
    color: var(--loqui-text-secondary);
    border-radius: 8px;
    width: 32px;
    height: 32px;
    cursor: pointer;
  }

  .srv-tabs {
    display: flex;
    gap: 8px;
    padding: 12px 22px 0;
    border-bottom: 1px solid var(--loqui-border-subtle);
  }

  .srv-tab {
    border: none;
    background: transparent;
    color: var(--loqui-text-muted, #a5a3c2);
    font-size: 0.84rem;
    font-weight: 600;
    padding: 8px 12px 10px;
    cursor: pointer;
    border-bottom: 2px solid transparent;
  }

  .srv-tab.active {
    color: #d6c8ff;
    border-bottom-color: var(--loqui-lavender, #ac91ff);
  }

  .srv-alert {
    margin: 12px 22px 0;
    padding: 9px 12px;
    border-radius: 10px;
    font-size: 0.82rem;
  }

  .srv-alert.error {
    background: var(--loqui-danger-bg);
    border: 1px solid var(--loqui-danger-border);
    color: #fecaca;
  }

  .srv-alert.success {
    background: var(--loqui-success-bg);
    border: 1px solid var(--loqui-success-border);
    color: var(--loqui-lime);
  }

  .srv-body {
    padding: 18px 22px 22px;
    overflow-y: auto;
  }

  .srv-form {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .srv-field {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .srv-field label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    color: var(--loqui-text-muted, #a5a3c2);
  }

  .srv-field input {
    background: var(--loqui-bg-input);
    border: 1px solid var(--loqui-border-subtle);
    border-radius: 10px;
    padding: 10px 12px;
    color: #ffffff;
    font-size: 0.9rem;
  }

  .srv-quick-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 4px;
  }

  .srv-footer {
    display: flex;
    justify-content: flex-end;
    margin-top: 8px;
  }

  .srv-btn-primary,
  .srv-btn-secondary,
  .srv-btn-danger,
  .srv-btn-mini {
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 0.82rem;
    font-weight: 700;
    cursor: pointer;
    border: 1px solid transparent;
  }

  .srv-btn-primary {
    background: var(--loqui-grad-cta);
    color: #ffffff;
  }

  .srv-btn-secondary {
    background: rgba(255, 255, 255, 0.05);
    border-color: var(--loqui-border-medium);
    color: var(--loqui-text-primary);
  }

  .srv-btn-danger {
    background: var(--loqui-danger-bg);
    border-color: var(--loqui-danger-border);
    color: #fecaca;
  }

  .srv-members-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .srv-member-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 8px 10px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--loqui-border-subtle);
  }

  .srv-member-id {
    display: flex;
    align-items: center;
    gap: 10px;
    border: none;
    background: transparent;
    color: inherit;
    text-align: left;
    cursor: pointer;
    padding: 0;
  }

  .srv-member-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
  }

  .srv-member-name {
    font-weight: 700;
    font-size: 0.88rem;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .srv-member-handle {
    font-size: 0.76rem;
    color: var(--loqui-text-muted);
  }

  .srv-role-tag {
    font-size: 0.66rem;
    padding: 1px 6px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.08);
    color: var(--loqui-text-secondary);
  }

  .srv-role-tag.owner {
    background: rgba(108, 70, 232, 0.3);
    color: #d6c8ff;
  }

  .srv-role-tag.moderator {
    background: rgba(221, 255, 111, 0.14);
    color: var(--loqui-lime);
  }

  .srv-member-actions {
    display: flex;
    gap: 6px;
  }

  .srv-btn-mini {
    padding: 6px 10px;
    font-size: 0.74rem;
    background: rgba(255, 255, 255, 0.06);
    border-color: var(--loqui-border-subtle);
    color: var(--loqui-text-primary);
  }

  .srv-btn-mini.danger {
    background: var(--loqui-danger-bg);
    border-color: var(--loqui-danger-border);
    color: #fecaca;
  }

  .srv-danger-box {
    display: flex;
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .srv-danger-box h3 {
    margin: 0;
    font-size: 1rem;
  }

  .srv-danger-box p {
    margin: 0;
    font-size: 0.86rem;
    color: var(--loqui-text-secondary);
    line-height: 1.5;
  }

  .srv-confirm-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
</style>
