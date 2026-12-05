<script lang="ts">
  import { untrack } from 'svelte';
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';

  let copied = $state(false);
  let inviteCode = $state('');
  let isGenerating = $state(false);
  let errorMessage = $state('');
  let wasOpen = false;

  let targetChannel = $derived(
    appState.activeServer?.channels.find((c) => c.id === appState.inviteTargetChannelId) ||
      appState.activeChannel,
  );

  let inviteUrl = $derived.by(() => {
    const origin = typeof window !== 'undefined' ? window.location.origin : 'https://loquichat.com.br';
    return inviteCode ? `${origin}/?invite=${encodeURIComponent(inviteCode)}` : '';
  });

  async function generateInvite() {
    const serverId = appState.activeServer?.id;
    if (!serverId) return;
    isGenerating = true;
    errorMessage = '';
    copied = false;
    try {
      const res = await apiClient.createInvite(serverId);
      inviteCode = res.code;
    } catch (err) {
      inviteCode = '';
      errorMessage =
        err instanceof Error ? err.message : 'Não foi possível gerar o link de convite.';
    } finally {
      isGenerating = false;
    }
  }

  $effect(() => {
    const isOpen = appState.isInviteModalOpen;
    if (isOpen && !wasOpen) {
      untrack(() => {
        inviteCode = '';
        errorMessage = '';
        copied = false;
        void generateInvite();
      });
    }
    wasOpen = isOpen;
  });

  function handleCopyLink() {
    if (!inviteUrl) return;
    navigator.clipboard?.writeText(inviteUrl);
    copied = true;
    setTimeout(() => {
      copied = false;
    }, 2500);
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeInviteModal()} />

{#if appState.isInviteModalOpen}
  <div class="modal-backdrop" onclick={() => appState.closeInviteModal()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="clean-modal-shell border_component"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Convidar amigos"
    >
      <header class="pane-header">
        <div>
          <h2 class="pane-title">Convidar para {appState.activeServer?.name || 'o Servidor'}</h2>
          <p class="pane-subtitle">
            Envie este link para seus amigos entrarem direto no servidor
            {#if targetChannel}
              ({targetChannel.type === 'voice' ? '🔊' : '#'}{targetChannel.name})
            {/if}.
          </p>
        </div>
        <button
          type="button"
          class="close-btn"
          onclick={() => appState.closeInviteModal()}
          aria-label="Fechar"
        >
          ✕
        </button>
      </header>

      {#if errorMessage}
        <div class="error-banner" role="alert">{errorMessage}</div>
      {:else}
        <div class="field-group">
          <span class="field-label">LINK DE CONVITE DIRETO</span>
          <div class="link-copy-row">
            <div class="input-box">
              <input
                type="text"
                readonly
                value={isGenerating ? 'Gerando link de convite...' : inviteUrl}
                class="clean-input"
              />
            </div>
            <button
              type="button"
              class="btn-primary-orchid"
              disabled={isGenerating || !inviteUrl}
              onclick={handleCopyLink}
            >
              {copied ? 'Copiado!' : 'Copiar Link'}
            </button>
          </div>
          {#if inviteCode}
            <div class="invite-footer-meta">
              <span>Código: <strong>{inviteCode}</strong></span>
              <button type="button" class="link-regen-btn" disabled={isGenerating} onclick={generateInvite}>
                Gerar novo link
              </button>
            </div>
          {/if}
        </div>
      {/if}
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(10px);
    z-index: 1500;
    display: flex;
    align-items: center;
    justify-content: center;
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
    background: linear-gradient(
      180deg,
      rgba(172, 145, 255, 0.32) 0%,
      rgba(172, 145, 255, 0.08) 100%
    );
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
    max-width: 480px;
    background: #0d0a21;
    border-radius: 20px;
    padding: 30px 32px;
    box-shadow: 0 28px 70px rgba(0, 0, 0, 0.72);
    display: flex;
    flex-direction: column;
    gap: 22px;
  }

  .pane-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
  }

  .pane-title {
    margin: 0;
    font-size: 1.25rem;
    font-weight: 700;
    color: #ededed;
    letter-spacing: -0.02em;
  }

  .pane-subtitle {
    margin: 4px 0 0;
    font-size: 0.84rem;
    color: #9999a7;
  }

  .close-btn {
    width: 32px;
    height: 32px;
    border-radius: 10px;
    border: 1px solid rgba(172, 145, 255, 0.16);
    background: rgba(255, 255, 255, 0.04);
    color: #babcd8;
    cursor: pointer;
    flex-shrink: 0;
    transition: all 0.16s ease;
  }

  .close-btn:hover {
    background: rgba(172, 145, 255, 0.15);
    color: #ffffff;
  }

  .error-banner {
    padding: 12px 14px;
    border-radius: 12px;
    background: rgba(248, 113, 113, 0.12);
    border: 1px solid rgba(248, 113, 113, 0.35);
    color: #fca5a5;
    font-size: 0.86rem;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .field-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #9999a7;
  }

  .link-copy-row {
    display: flex;
    gap: 10px;
    align-items: center;
  }

  .input-box {
    flex: 1;
    min-width: 0;
  }

  .clean-input {
    width: 100%;
    background: #080023;
    border: 1px solid rgba(172, 145, 255, 0.24);
    border-radius: 10px;
    padding: 11px 14px;
    color: #ededed;
    font-size: 0.88rem;
    font-family: 'JetBrains Mono', monospace;
    outline: none;
  }

  .btn-primary-orchid {
    background: #6833ff;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 11px 18px;
    font-weight: 600;
    font-size: 0.86rem;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.16s ease;
  }

  .btn-primary-orchid:hover:not(:disabled) {
    background: #7b4dff;
  }

  .btn-primary-orchid:disabled {
    opacity: 0.55;
    cursor: not-allowed;
  }

  .invite-footer-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.8rem;
    color: #9999a7;
    margin-top: 2px;
  }

  .invite-footer-meta strong {
    color: #ac91ff;
    font-family: 'JetBrains Mono', monospace;
  }

  .link-regen-btn {
    background: none;
    border: none;
    color: #ac91ff;
    font-size: 0.8rem;
    cursor: pointer;
    padding: 0;
  }

  .link-regen-btn:hover:not(:disabled) {
    text-decoration: underline;
    color: #ffffff;
  }
</style>
