<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let serverName = $state('');
  let isSubmitting = $state(false);
  let errorMessage = $state('');

  $effect(() => {
    if (appState.isCreateServerOpen) {
      serverName = '';
      errorMessage = '';
      isSubmitting = false;
    }
  });

  async function handleSubmit(event: Event) {
    event.preventDefault();
    if (!serverName.trim() || isSubmitting) return;
    isSubmitting = true;
    errorMessage = '';
    try {
      await appState.createServer(serverName);
    } catch (err) {
      errorMessage = err instanceof Error ? err.message : 'Não foi possível criar o servidor.';
    } finally {
      isSubmitting = false;
    }
  }
</script>

{#if appState.isCreateServerOpen}
  <div
    class="modal-backdrop"
    onclick={() => appState.closeCreateServer()}
    onkeydown={(e) => e.key === 'Escape' && appState.closeCreateServer()}
    role="button"
    tabindex="0"
    aria-label="Fechar modal de criar servidor"
  >
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="clean-modal-shell border_component"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-server-title"
      tabindex="-1"
    >
      <header class="pane-header">
        <div>
          <h2 id="create-server-title" class="pane-title">Criar Novo Servidor</h2>
          <p class="pane-subtitle">
            Crie um espaço dedicado com canais de texto e salas de voz.
          </p>
        </div>
        <button class="close-btn" onclick={() => appState.closeCreateServer()} aria-label="Fechar">
          ✕
        </button>
      </header>

      <form class="clean-form" onsubmit={handleSubmit} autocomplete="off">
        <div class="field-group">
          <label for="new-server-name" class="field-label">NOME DO SERVIDOR</label>
          <div class="input-box">
            <input
              id="new-server-name"
              type="text"
              bind:value={serverName}
              class="clean-input"
              required
            />
          </div>
        </div>

        {#if errorMessage}
          <div style="color:#fca5a5;font-size:0.84rem;margin-bottom:8px;" role="alert">{errorMessage}</div>
        {/if}

        <footer class="footer-actions">
          <button type="button" class="btn-ghost" onclick={() => appState.closeCreateServer()}>
            Cancelar
          </button>
          <button type="submit" class="btn-primary-orchid" disabled={!serverName.trim() || isSubmitting}>
            {isSubmitting ? 'Criando...' : 'Criar Servidor'}
          </button>
        </footer>
      </form>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(10px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1500;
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
    max-width: 440px;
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
    line-height: 1.4;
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

  .clean-form {
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .field-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #babcd8;
    letter-spacing: 0.06em;
  }

  .input-box {
    display: flex;
    align-items: center;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 0 14px;
    height: 44px;
  }

  .input-box:focus-within {
    border-color: #ac91ff;
    box-shadow: 0 0 0 3px rgba(142, 111, 255, 0.18);
  }

  .clean-input {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.9rem;
    font-family: inherit;
  }

  .footer-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding-top: 14px;
    border-top: 1px solid rgba(172, 145, 255, 0.12);
  }

  .btn-ghost {
    height: 40px;
    padding: 0 18px;
    border-radius: 999px;
    background: transparent;
    border: 1px solid rgba(172, 145, 255, 0.22);
    color: #babcd8;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
  }

  .btn-primary-orchid {
    height: 40px;
    padding: 0 22px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background-image: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 8px 24px rgba(94, 48, 255, 0.35);
  }

  .btn-primary-orchid:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
