<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let copied = $state(false);

  let targetChannel = $derived(
    appState.activeServer?.channels.find((c) => c.id === appState.inviteTargetChannelId) ||
      appState.activeChannel,
  );

  let inviteUrl = $derived(
    `${typeof window !== 'undefined' ? window.location.origin : 'https://loquichat.com.br'}/${(appState.activeServer?.name || 'servidor').toLowerCase().replace(/[^a-z0-9]/g, '')}/${targetChannel?.name || 'geral'}`,
  );

  function handleCopyLink() {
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
            Canal de destino: {targetChannel?.type === 'voice' ? '🔊' : '#'}{targetChannel?.name ||
              'geral'}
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

      <div class="field-group">
        <span class="field-label">LINK DE CONVITE DIRETO</span>
        <div class="link-copy-row">
          <div class="input-box">
            <input type="text" readonly value={inviteUrl} class="clean-input" />
          </div>
          <button type="button" class="btn-primary-orchid" onclick={handleCopyLink}>
            {copied ? 'Copiado!' : 'Copiar Link'}
          </button>
        </div>
      </div>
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
    box-shadow:
      0 32px 80px rgba(0, 0, 0, 0.8),
      0 0 60px rgba(94, 48, 255, 0.14);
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
    font-size: 1.35rem;
    font-weight: 600;
    color: #ededed;
    letter-spacing: -0.025em;
    margin: 0 0 4px;
  }

  .pane-subtitle {
    font-size: 0.85rem;
    color: #9999a7;
    margin: 0;
  }

  .close-btn {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid rgba(172, 145, 255, 0.18);
    background: rgba(237, 237, 237, 0.04);
    color: #babcd8;
    font-size: 0.9rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .field-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #babcd8;
    letter-spacing: 0.06em;
  }

  .link-copy-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .input-box {
    flex: 1;
    display: flex;
    align-items: center;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 0 14px;
    height: 44px;
  }

  .clean-input {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-family: 'Inconsolata', monospace;
    font-size: 0.86rem;
  }

  .btn-primary-orchid {
    height: 44px;
    padding: 0 22px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background-image: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
    box-shadow: 0 8px 24px rgba(94, 48, 255, 0.35);
  }
</style>
